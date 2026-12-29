(() => {
  'use strict'
  const byId = id => document.getElementById(id)
  const data = JSON.parse(byId('source').textContent)
  const {words:w, centres, lang, types, guide} = data
  const set = (id, value) => { byId(id).textContent = String(value) }
  const keys = ['city','campus','layout','limit','a','b']
  const choices = keys.map(key => byId('sel-' + key))
  const languages = [...document.querySelectorAll('a[data-locale]')].map(a => [a,a.href])
  const school = k => lang === 'zh' ? centres[k].zh : centres[k].name
  const cityName = city => w.types[city === 'milan' ? 0 : 1]
  const unitName = code => w.types[2 + Object.keys(types).indexOf(code)]
  const amount = n => n ? '€' + n : w.results[1]
  const groups = data.groups.map(([campus,layout,limit,n,values,routes,pairs]) => ({
    city:centres[campus].city,campus,layout,limit:String(limit),n,
    lines:new Map(routes.map((name,i) => [name,values[i]])),
    pairs:pairs.map(([a,b,shared]) => [routes[a],routes[b],shared]),
  }))
  const fmt = (s,v) => s.replace(/\{([a-z]+)\}/g,(_,key) => String(v[key]))
  const enc = a => a.replace(' ','-')
  const token = v => [v.campus,v.layout,v.limit,enc(v.a),enc(v.b)].join('/')
  const allowed = new Map()
  for(const g of groups) for(const [line,other,both] of g.pairs) {
    for(const [a,b] of [[line,other],[other,line]]) {
      const first=g.lines.get(a), second=g.lines.get(b)
      const v={city:g.city,campus:g.campus,layout:g.layout,limit:g.limit,total:g.n,first,second,a,b,both,
               one:first-both,extra:second-both,either:first+second-both,other:g.n-first-second+both}
      allowed.set(token(v),v)
    }
  }
  const numberOrder = new Intl.Collator(data.locale,{numeric:true})
  const compare = (a,b) => numberOrder.compare(a,b)
  function nextLines(g,first) {
    return g.pairs.filter(([a,b]) => first===a || first===b).map(([a,b,both]) => {
      const line = first===a ? b : a
      return {line,extra:g.lines.get(line)-both,total:g.lines.get(first)+g.lines.get(line)-both}
    }).sort((v,t) => t.extra-v.extra || compare(v.line,t.line))
  }
  function optionList(el, entries, chosen) {
    const nodes = entries.map(([key,name]) => {
      const opt=document.createElement('option')
      opt.value=key
      opt.textContent=name
      opt.selected=key===chosen
      return opt
    })
    el.replaceChildren(...nodes)
    return el.value
  }
  function resolve(values) {
    const current={...values}
    let matches=groups
    const names=[cityName,school,unitName,n=>amount(+n)]
    for (let i=0; i<4; i++) {
      const key=keys[i]
      const opts=[...new Set(matches.map(g => g[key]))]
      if (i===1) opts.sort((a,b)=>compare(school(a),school(b)))
      const list=opts.map(k => [k,names[i](k)])
      current[key]=optionList(choices[i],list,current[key])
      matches=matches.filter(g => g[key]===current[key])
    }
    const g=matches[0]
    const routes=[...g.lines.keys()].sort(compare)
    current.a=optionList(choices[4],routes.map(a=>[a,a]),current.a)
    const possible=nextLines(g,current.a)
    current.b=optionList(choices[5],possible.map(t=>[t.line,t.line+' (+'+t.extra+')']),current.b)
    return [allowed.get(token(current)),possible]
  }
  function listing(v, mode) {
    const root='https://catcasa.io/'+(v.city==='milan'?'explore':'paris')
    const search = new URLSearchParams({location:v.campus,term:'long',types:types[v.layout]})
    if (+v.limit) search.set('max',v.limit)
    if (mode==='pair') search.set('lines',[v.a,v.b].sort().join(','))
    if (mode==='first') search.set('lines',v.a)
    search.set('lang',guide)
    return root+'?'+search.toString()
  }
  function reference(v) {
    const {city,campus}=v, place=centres[campus]
    const q=data.questions[city]
    byId('address').href=place.source
    set('address',w.go[3]+' · '+place.place+' ↗')
    byId('area').href='https://catcasa.io/'+guide+'/'+city+'/near-'+campus+'#zone-rents'
    byId('plan').href=data.planners[city]
    set('plan',data.operator[city]+' ↗')
    set('campus-label',school(campus))
    byId('ask').lang=q[0]
    set('ask',q[1])
  }
  const number = document.querySelectorAll('.bar > span')
  let state
  function update(settings, write=true) {
    const [v,alternatives]=resolve(settings)
    if (!v) return
    state=v
    const hash='#'+token(v)
    if(write && location.hash!==hash) {
      try { history.replaceState(null,'',hash) } catch { location.hash=hash }
    }
    set('city',cityName(v.city))
    set('school',school(v.campus))
    set('cap',unitName(v.layout)+' · '+amount(+v.limit))
    set('extra','+'+v.extra)
    set('difference',fmt(w.results[2],v))
    set('description',fmt(w.explain,v))
    set('total',v.total)
    set('union',v.either)
    ;[v.one,v.both,v.extra,v.other].forEach((n,i)=>{
      set('part-'+i,fmt(w.pieces[i],v))
      set('n-'+i,n)
      number[i].style.width=(100*n/v.total).toFixed(8)+'%'
    })
    byId('both').href=listing(v,'pair')
    byId('just').href=listing(v,'first')
    byId('all').href=listing(v,'all')
    set('just',fmt(w.go[1],v)+' ↗')
    reference(v)
    set('message','')
    byId('fallback').hidden=true
    byId('alternatives').hidden=alternatives.length<2
    set('rank-heading',fmt(w.ranking[0],v))
    const buttons=alternatives.map(({line,extra,total})=>{
      const button=document.createElement('button')
      button.type='button'
      button.dataset.other=line
      button.setAttribute('aria-pressed',String(line===v.b))
      const add=document.createElement('strong')
      add.textContent='+'+extra
      const union=document.createElement('span')
      union.textContent=w.ranking[3]+' '+total
      button.append(line,add,union)
      button.setAttribute('aria-label',[w.more[10],line,w.ranking[2],extra,w.ranking[3],total].join(' '))
      return button
    })
    byId('other-lines').replaceChildren(...buttons)
    for (const [a,url] of languages) a.href=url+hash
  }
  const load = () => {
    const fragment=location.hash.slice(1)
    if(state && ['compare','examples','data'].includes(fragment)) return
    update(allowed.get(fragment)||allowed.get(data.initial),false)
  }
  load()
  choices.forEach((select,i)=>select.addEventListener('change', () => {
    const updated={...state,[keys[i]]:select.value}
    update(updated)
  }))
  byId('other-lines').addEventListener('click',e => {
    const button=e.target.closest('button[data-other]')
    if(!button) return
    update({...state,b:button.dataset.other})
    byId('other-lines').querySelector('[aria-pressed="true"]').focus({preventScroll:true})
  })
  byId('swap').addEventListener('click',()=>update({...state,a:state.b,b:state.a}))
  byId('share').addEventListener('click', async () => {
    const url=data.url+'#'+token(state)
    try{
      await navigator.clipboard.writeText(url)
      if(url!==data.url+'#'+token(state))return
      byId('fallback').hidden=true
      set('message',w.actions[2])
    }catch{
      if(url!==data.url+'#'+token(state))return
      const input=byId('fallback')
      input.value=url
      input.hidden=false
      input.focus()
      input.select()
      set('message',w.actions[4])
    }
  })
  byId('print').addEventListener('click',()=>window.print())
  for (const a of document.querySelectorAll('[data-state]')) {
    if(!allowed.has(a.dataset.state)) continue
    a.href='#'+a.dataset.state
    a.addEventListener('click',e=>{
      if(e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || e.button) return
      e.preventDefault()
      update(allowed.get(a.dataset.state))
      byId('compare').focus({preventScroll:true})
      byId('compare').scrollIntoView({block:'start'})
    })
  }
  window.addEventListener('hashchange',load)
  for (const id of ['filters','swap','tools']) byId(id).hidden=false
})()
