// Progressive enhancement. No network requests, persistent storage or URL state for money.
(() => {
  'use strict'
  const zh = document.documentElement.lang.startsWith('zh')
  const text = (en, cn) => zh ? cn : en
  const id = key => document.getElementById(key)
  const selected = key => id(key).value
  const locale = zh ? 'zh-Hans' : 'en'
  const collator = new Intl.Collator(locale, {sensitivity:'base'})
  const integer = new Intl.NumberFormat(locale)
  const price = new Intl.NumberFormat(locale, {style:'currency', currency:'EUR', minimumFractionDigits:0, maximumFractionDigits:2})
  const precise = new Intl.NumberFormat(locale, {style:'currency',currency:'EUR',minimumFractionDigits:2,maximumFractionDigits:2})
  const money = cents => (cents%100 ? precise : price).format(cents/100)
  const normalize = s => s.normalize('NFKD').replace(/\p{M}/gu,'').toLowerCase().replace(/[^a-z0-9\p{L}]/gu,'')
  const aliases = [
    [['barcelona','barcellona'], 'Barcelona Barcellona 巴塞罗那 巴塞隆納'],
    [['alicante','alacant','alicante-alacant'], 'Alicante Alacant 阿利坎特 阿里坎特'],
    [['bruxelles'], 'Brussels Bruxelles Brüssel Brussel 布鲁塞尔 布魯塞爾'],
    [['valencia'], 'Valencia València 瓦伦西亚 瓦倫西亞'],
    [['milan'], 'Milan Milano 米兰 米蘭'], [['lisbon'], 'Lisbon Lisboa 里斯本'],
    [['cologne'], 'Köln Cologne 科隆'], [['munich'], 'München Munich 慕尼黑'],
    [['vienna'], 'Vienna Wien 维也纳 維也納'], [['rome'], 'Rome Roma 罗马 羅馬'],
    [['paris'], 'Paris 巴黎'], [['porto'], 'Porto 波尔图 波爾圖'], [['madrid'], 'Madrid 马德里 馬德里'],
    [['berlin'], 'Berlin 柏林'], [['venice'], 'Venice Venezia 威尼斯']
  ]
  const aliasesById = new Map(aliases.flatMap(([ids,s])=>ids.map(x=>[x,s])))
  const body = id('data').tBodies[0]
  const rows = [...body.rows].map(el => {
    const {area,unit,country,low,mid,high,total,label,name}=el.dataset
    const countryName = el.querySelector('small').textContent
    const search = [area,label,name,aliasesById.get(area)||''].map(normalize)
    return {el,area,unit,name,label,country,countryName,search,low:+low,mid:+mid,high:+high,n:+total}
  })
  if (rows.length!==265 || rows.some(r=>!(r.n>=10&&r.low>0&&r.low<=r.mid&&r.mid<=r.high))) return
  const modes = {
    room: {pair:['milan','madrid'],label:text('private rooms','单间')},
    studio: {pair:['porto','lisbon'],label:text('studios','开间')},
    apartment: {pair:['graz','vienna'],label:text('apartments','整套')}
  }
  const order = (x,y) => collator.compare(x.name,y.name)||x.area.localeCompare(y.area)
  let unit = 'room', places, last=null, page=0
  const perPage=12

  function refreshPlaces(kind, pair=modes[kind].pair) {
    unit=kind
    id('type').value=id('table-type').value=kind
    const candidates=rows.filter(r=>r.unit===kind).sort(order)
    places=new Map(candidates.map(r=>[r.area,r]))
    for (const [index,key] of ['a','b'].entries()) {
      const opts=candidates.map(r=>new Option((r.label===r.name?r.name:r.name+' · '+r.label)+' ('+r.country+')',r.area))
      id(key).replaceChildren(...opts)
      id(key).value=pair[index]
    }
    updatePair()
  }
  function updatePair(){
    for(const [x,y] of [['a','b'],['b','a']]){
      for(const option of id(x).options) option.disabled=option.value===selected(y)
    }
    modes[unit].pair=[selected('a'),selected('b')]
  }
  function readMoney(key) {
    const s=selected(key).trim()
    // Require ungrouped numbers. A lone comma is a decimal separator.
    if (!/^\d{1,7}(?:[.,]\d{1,2})?$/.test(s)) return null
    const [whole,fraction='']=s.split(/[.,]/)
    return 100*Number(whole)+Number(fraction.padEnd(2,'0'))
  }
  function values() {
    const [budget,bills,oneoff]=['budget','bills','oneoff'].map(readMoney)
    const raw=selected('months').trim()
    const months=/^\d{1,3}$/.test(raw)&&+raw>=1&&+raw<=120?Number(raw):null
    const invalid=['budget','bills','oneoff','months'].filter((key,i)=>{
      const ok=[budget,bills,oneoff,months][i]!==null
      id(key).setAttribute('aria-invalid',String(!ok))
      return !ok
    })
    if (invalid.length) return {error:invalid.includes('months')?
      text('Enter a whole number of months from 1 to 120.','计租月数请填 1 到 120 的整数。'):
      text('Enter each amount without thousands separators, using up to two decimal places. Enter 0 for no charge.','金额请填非负数，最多两位小数。请勿写千位分隔符。没有此项费用时填 0。')}
    const cap=Math.floor(((budget-bills)*months-oneoff)/months)
    if(cap<=0) return {error:text('There is no room left for rent. Check the budget, bills and fees.','扣除其他费用后，没有剩余预算可付房租。请核对总预算和支出。')}
    return {budget,bills,oneoff,months,cap}
  }
  function liveSearch(r,cap) {
    const path=r.area==='milan'?'/explore':r.area==='paris'?'/paris':'/cities/'+r.area
    const u=new URL(path,'https://catcasa.io')
    u.search=new URLSearchParams({term:'long',types:r.unit==='apartment'?'one-bedroom,multi-bedroom':r.unit,
      lang:zh?'zh':'en',max:String(cap/100)})
    return u.href
  }
  // Reused by the term, exchange and budget tools. Never read personal amounts here.
  function rentExample(link,guide,type,months,limitCents,place) {
    if (!link) return
    link.hidden=true
    link.removeAttribute('href')
    link.removeAttribute('hreflang')
    link.removeAttribute('aria-label')
    if (!Number.isInteger(months) || months<1 || months>12 || !['room','studio','apartment'].includes(type)) return
    const url=new URL(guide)
    if (url.pathname.endsWith('/tokyo')) return
    if (url.origin!=='https://catcasa.io' || !/^\/(en|zh|it|fr|es|de|pt)\/[a-z0-9-]+$/.test(url.pathname)) return
    const code=url.pathname.split('/')[1]
    const other=code!==document.documentElement.lang.split('-')[0]
    const types=type==='apartment'?'one-bedroom,multi-bedroom':type
    url.search=new URLSearchParams({term:'long',types,rentMonths:String(months)})
    if (limitCents!==undefined) {
      if (!Number.isInteger(limitCents) || limitCents<=0 || limitCents>5000000) return
      url.searchParams.set('max',String(limitCents/100))
    }
    url.hash='rent-budget'
    link.href=url.href
    link.hreflang=code
    const label=months===1?link.dataset.one:link.dataset.many.replace('{n}',String(months))
    link.textContent=label+(other?' · '+code.toUpperCase():'')+' ↗'
    if (place) link.setAttribute('aria-label',link.textContent.slice(0,-2)+' · '+place)
    link.hidden=false
  }
  function panel(r,key,cap,upper,months) {
    const node=id('place-'+key)
    const target=attr=>node.querySelector('[data-'+attr+']')
    const pct=v=>(v*100/upper).toFixed(5)+'%'
    const diff=cap-r.mid
    target('place').textContent=r.name
    target('place').href=r.el.querySelector('th a').href
    target('sample').textContent=integer.format(r.n)+text(' ads',' 条挂牌')
    target('median').textContent=money(r.mid)
    target('gap').className='delta '+(diff<0?'over':'under')
    target('gap').textContent=diff===0?text('At your limit','正好达到上限'):
      (diff>0?text(money(diff)+' below budget','比预算低 '+money(diff)):
        text(money(-diff)+' over budget','比预算高 '+money(-diff)))
    target('range').textContent=text('Middle 50%','中间 50%')+' · '+money(r.low)+'–'+money(r.high)
    target('band').style.left=pct(r.low)
    target('band').style.width=pct(r.high-r.low)
    target('tick').style.left=pct(r.mid)
    target('pin').style.left=pct(cap)
    const mapLink=target('listings')
    if (cap<=5000000) mapLink.href=liveSearch(r,cap)
    else mapLink.removeAttribute('href')
    mapLink.hidden=cap>5000000
    rentExample(target('stay'),target('place').href,r.unit,months,cap,r.name)
    target('listings').textContent=text('Find '+modes[unit].label+' up to '+money(cap),
      '查找 '+money(cap)+' 以内的'+modes[unit].label)+' ↗'
  }
  function renderPair(v) {
    const ok=!v.error
    if (id('search-limit')) id('search-limit').hidden=!ok||v.cap<=5000000
    id('error').hidden=id('stale').hidden=ok
    id('error').textContent=ok?'':v.error
    id('equation').hidden=id('comparison').hidden=id('scope').hidden=!ok
    id('coverage').disabled=!ok
    if(!ok){
      document.querySelectorAll('[data-stay]').forEach(a=>rentExample(a))
      return
    }
    const {budget,bills,oneoff,months,cap}=v
    id('limit').textContent=money(cap)
    id('math').textContent=money(budget)+' − '+money(bills)+' − ('+money(oneoff)+' ÷ '+months+')'
    const [a,b]=modes[unit].pair.map(x=>places.get(x))
    const upper=Math.ceil(Math.max(a.high,b.high,cap)*1.08/10000)*10000
    id('scale').textContent='€0–'+money(upper)
    panel(a,'a',cap,upper,months)
    panel(b,'b',cap,upper,months)
    const [larger,smaller]=a.mid>=b.mid?[a,b]:[b,a]
    const change=larger.mid-smaller.mid
    const period=text(months===1?'one month':months+' months',months+' 个月')
    const wording=text('For '+modes[unit].label+', the monthly median in '+larger.name+' was '+money(change)+' higher than in '+smaller.name+'. Over '+period+' the difference is '+money(change*months)+'.',
      larger.name+'的'+modes[unit].label+'月租中位数比'+smaller.name+'高 '+money(change)+'。按 '+period+'计，相差 '+money(change*months)+'。')
    id('gap').textContent=change===0?text('Both medians were '+money(a.mid)+' a month. Compare the middle ranges and the sample sizes before choosing.',
      '两地的月租中位数都是 '+money(a.mid)+'。选择时再比较中间价格区间和样本量。'):wording
  }

  function tier(r,cap) {
    return r.mid<=cap?'median':r.low<=cap?'lower':'out'
  }
  function summary(list,cap){
    const counts=['median','lower','out'].map(key=>list.filter(r=>tier(r,cap)===key).length)
    const [m]=counts
    id('stat').textContent=text('Median rent for '+modes[unit].label+' is at or below '+money(cap)+' in '+m+' of '+list.length+' area filters.',
      list.length+' 个'+modes[unit].label+'地区筛选项中，'+m+' 个的月租中位数不超过 '+money(cap)+'。')
    id('segments').hidden=list.length===0
    const labels=text(['Median in range','Only P25 in range','Below P25'],['达到中位数','仅达到 P25','未达到 P25'])
    for(const [i,n] of counts.entries()){
      id('segments').children[i].style.width=(list.length?100*n/list.length:0)+'%'
      id('budget-key').children[i].textContent=labels[i]+' · '+integer.format(n)
    }
  }
  function renderTable() {
    const country=selected('country'),query=normalize(selected('search')),sample=+selected('sample')
    const current=[...places.values()].filter(r=>(!country||r.country===country)&&r.n>=sample&&r.search.some(k=>k.includes(query)))
    if (!last.error) summary(current,last.cap)
    const filter=last.error?'all':selected('coverage'), sort=selected('sort')
    const list=current.filter(r=>filter==='all'||tier(r,last.cap)===filter)
    if (sort==='cheap') list.sort((x,y)=>x.mid-y.mid||order(x,y))
    if (sort==='sample') list.sort((x,y)=>y.n-x.n||order(x,y))
    const count=list.length,pages=Math.ceil(count/perPage)
    page=Math.max(0,Math.min(page,pages-1))
    const showAll=id('all-rows').checked
    const visible=showAll?list:list.slice(page*perPage,page*perPage+perPage)
    // Keep every public row in the document even if just a subset is visible.
    const shown=new Set(visible)
    for(const row of rows)row.el.hidden=!shown.has(row)
    body.prepend(...visible.map(r=>r.el))
    id('paging').textContent=count===0?'':text('Page '+(page+1)+' of '+pages+' · '+count+' rows',
      '第 '+(page+1)+' / '+pages+' 页 · 共 '+count+' 行')
    id('caption').textContent=text(integer.format(count)+' matching rows · monthly asking rent in euros',
      '共 '+count+' 行 · 挂牌月租，单位为欧元')
    id('prev').disabled=page===0
    id('next').disabled=page+1>=pages
    id('paging').parentElement.hidden=showAll||pages<=1
    id('empty').hidden=!!count
    id('empty').textContent=count?'':text('No rows match these filters. Change the country, type or minimum sample size, or clear the filters.',
      '没有符合这些筛选条件的样本。可更换房型、调整样本量或重置表格筛选。')
  }
  function render(){
    last=values()
    renderPair(last)
    page=0
    renderTable()
  }
  function clear(){
    for(const key of ['country','search','sort','sample','coverage']) {
      if(key==='search') id(key).value=''
      else id(key).selectedIndex=0
    }
    id('all-rows').checked=false
    page=0
  }
  function switchUnit(kind) {
    refreshPlaces(kind)
    render()
  }
  function focusPair(){
    id('type').focus()
    id('type').scrollIntoView?.({block:'center'})
  }
  id('reset').addEventListener('click',()=>{
    for(const box of id('costs').querySelectorAll('input')) box.value=box.defaultValue
    clear()
    refreshPlaces('room',['milan','madrid'])
    render()
  })
  id('clear').addEventListener('click',()=>{clear();renderTable()})
  for (const btn of document.querySelectorAll('[data-preset]')){
    btn.addEventListener('click',()=>{
      const [type,a,b]=btn.dataset.preset.split('/')
      refreshPlaces(type,[a,b])
      render()
      focusPair()
    })
  }
  for(const key of ['a','b']) id(key).addEventListener('change',()=>{ updatePair();renderPair(last) })
  for(const key of ['type','table-type']) id(key).addEventListener('change',()=>switchUnit(selected(key)))
  for(const key of ['search','country','sample','sort','coverage','all-rows']) {
    id(key).addEventListener(key==='search'?'input':'change',()=>{page=0;renderTable()})
  }
  id('costs').addEventListener('input',render)
  for(const n of [-1,1])id(n<0?'prev':'next').addEventListener('click',()=>{
    page+=n
    renderTable()
    id('data').parentElement.focus()
    id('data').parentElement.scrollIntoView?.({block:'start'})
  })
  // A permanent sample link never includes a personal budget.
  function showLinkedRow() {
    const selectedRow=rows.find(r=>r.el.id===location.hash.slice(1))
    if (!selectedRow) return
    clear()
    switchUnit(selectedRow.unit)
    page=Math.floor([...places.values()].indexOf(selectedRow)/perPage)
    renderTable()
    selectedRow.el.scrollIntoView?.({block:'center'})
  }
  addEventListener('hashchange',showLinkedRow)
  refreshPlaces('room')
  render()
  document.documentElement.classList.add('ready')
  showLinkedRow()
})()
