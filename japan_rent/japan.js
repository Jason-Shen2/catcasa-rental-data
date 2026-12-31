(() => {
  'use strict'
  const el = id => document.getElementById(id)
  const { rows, caps, preset, language, map, done, manual } = JSON.parse(el('study').textContent)
  const [index, initial, allowance] = preset
  const market = el('market'), budget = el('budget'), extra = el('extra')
  const point = ['it','de','nl','vi','id','es'].includes(language)
  const thin = ['fr','pt'].includes(language)
  const yen = n => {
    const value = String(n).replace(/\B(?=(\d{3})+(?!\d))/g,point?'.':thin?'\u202f':',')
    return language==='ja'?value+'円':(thin||point)?value+'\u00a0JPY':'¥'+value
  }
  function parse(value){
    const raw=value.trim().replace(/[，]/g,',').replace(/[\u00a0\u202f]/g,' ').replace(/[０-９०-९၀-၉௦-௯]/g,ch=>{
      const code=ch.codePointAt(0)
      const zero=[0x0966,0x0be6,0x1040,0xff10].find(start=>start<=code && code<start+10)
      return String(code-zero)
    })
    // Accept whole yen and grouped thousands. Never drop an arbitrary sign
    // or decimal separator. Indic number grouping is accepted in three editions.
    const numeric=/^\d+$/.test(raw)
    const grouped=/^[1-9]\d{0,2}([, ])\d{3}(?:\1\d{3})?$/.test(raw)
      || (point && /^[1-9]\d{0,2}\.\d{3}(?:\.\d{3})?$/.test(raw))
      || (['hi','ne','ta'].includes(language) && /^[1-9]\d?(?:,\d\d){1,2},\d{3}$/.test(raw))
    if(!numeric && !grouped)return null
    const n=Number(raw.replace(/[., ]/g,''))
    return Number.isSafeInteger(n) && n<=1000000 ? n : null
  }
  function bound(row,limit){
    if(limit===0)return [0,0]
    const i=caps.findIndex(cap=>cap>=limit)
    if(i===-1)return [row.atMost[row.atMost.length-1],row.n]
    const top=row.atMost[i]
    return [limit===caps[i]?top:(i===0?0:row.atMost[i-1]),top]
  }
  function bar(text,meter,row,limit) {
    const [lo,hi]=bound(row,limit)
    el(text).textContent=lo===hi ? String(lo) : lo+'–'+hi
    el(meter).max=row.n
    el(meter).value=lo
    el(meter).hidden=lo!==hi
    return {exact:lo===hi,hi}
  }
  function show(){
    const row=rows.find(x=>x.key===market.value)
    if(row)for(const a of document.querySelectorAll('.editions a')) a.hash='area='+row.key
    const total=parse(budget.value),other=parse(extra.value)
    const invalid=!row||total===null||other===null||other>total
    el('invalid').hidden=!invalid
    el('result').hidden=invalid
    budget.setAttribute('aria-invalid',String(total===null))
    extra.setAttribute('aria-invalid',String(other===null||(total!==null && other>total)))
    el('receipt').textContent=''
    const search=el('search')
    if(invalid){search.removeAttribute('href');return}
    const limit=total-other
    el('selected').textContent=row.title
    el('cap').textContent=yen(limit)
    const left=bar('gross','g',row,total)
    const right=bar('after','a',row,limit)
    el('interval').hidden=left.exact && right.exact
    el('guide').href=row.guide
    search.hidden=limit===0||right.hi===0
    search.querySelector('span').textContent=map.replace('{net}',yen(limit))
    if(!search.hidden)search.href=row.search.replace('VALUE',String(limit))
    else search.removeAttribute('href')
    for(const tr of document.querySelectorAll('tbody tr')){
      tr.classList.toggle('pinned', tr.id==='row-'+row.key)
    }
  }
  function select(){
    const match=/^#area=([a-z0-9-]+)$/.exec(location.hash)
    if(match && rows.some(row=>row.key===match[1]))market.value=match[1]
    show()
  }
  function preserve(){
    if(!rows.some(row=>row.key===market.value))return
    try{history.replaceState(null,'','#area='+market.value)}catch{}
  }
  el('reset').addEventListener('click',()=>{
    market.value=rows[index].key
    budget.value=initial
    extra.value=allowance
    preserve()
    show()
    market.focus()
  })
  market.addEventListener('change',()=>{preserve();show()})
  for(const node of [budget,extra])node.addEventListener('input',show)
  el('copy').addEventListener('click',async()=>{
    try{
      await navigator.clipboard.writeText(el('jp').textContent.trim())
      el('receipt').textContent=done
    }catch{
      const range=document.createRange(),selection=window.getSelection()
      if(selection){range.selectNodeContents(el('jp'));selection.removeAllRanges();selection.addRange(range)}
      el('receipt').textContent=manual
    }
  })
  window.addEventListener('hashchange',select)
  window.addEventListener('pageshow',select)
  select()
  el('inputs').hidden=false
  el('copy').hidden=false
})()
