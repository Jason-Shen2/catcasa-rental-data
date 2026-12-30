// The comparison only reads a finite set of published aggregates. No data is submitted.
(() => {
  'use strict'
  const el = id => document.getElementById(id)
  const store = JSON.parse(el('state').textContent)
  const {rows,limits,initial,caps,caption,questions,countries,mapLang} = store
  const format = new Intl.NumberFormat(store.locale)
  const asNumber = n => format.format(n)
  const ask = new Map(store.ask.map(([cc,...details]) => [cc,details]))
  const controls = ['first','second','months','limit'].map(el)
  const read = () => controls.map(s => s.value)
  const own = key => Object.prototype.hasOwnProperty.call(rows,key)
  const secondFor = first => first !== initial[1] ? initial[1] : initial[0]
  const valid = ([a,b,month,limit]) => own(a) && own(b) && /^(?:[1-9]|1[0-2])$/.test(month) && limits.includes(limit)
  function fragment() {
    const text = location.hash
    if (!text.startsWith('#compare/') || text.length > 155) return
    const parts = text.slice(9).split('/')
    if (parts.length === 1 && own(parts[0])) {
      const first = parts[0]
      // Direct directory links specify an area, not a budget. Use the same home type.
      return [first,rows[first].peer,'5','all']
    }
    if (parts.length === 4 && valid(parts)) return parts
  }
  function mapTarget(r,limit) {
    const city = r.city
    const slug = city === 'milan' ? '/explore' : city === 'paris' ? '/paris' : '/cities/'+city
    const search = new URLSearchParams({term:'long'})
    if (limit !== 'all') search.set('max',limit)
    search.set('types',r.typ === 'apartment' ? 'one-bedroom,multi-bedroom' : r.typ)
    search.set('lang',mapLang)
    return 'https://catcasa.io'+slug+'?'+search
  }
  function result(id,key,index,m,scale) {
    const r = rows[key]
    const current = r.v[index]
    const size = current[0]
    const accepted = current[m]
    const panel = el(id)
    const get = selector => panel.querySelector(selector)
    const put = (selector,value) => { get(selector).textContent = value }
    put('h3', r.n)
    put('.place', countries[r.c])
    put('.type', r.unit)
    const counts = {sample:r.v.at(-1)[0],within:size,passed:accepted,longer:size-accepted-current[13]}
    for (const [field,value] of Object.entries(counts)) put('[data-field="'+field+'"]',asNumber(value))
    const values = panel.querySelectorAll('.exact dd')
    panel.querySelectorAll('.bars li').forEach((bar,i) => {
      const n = current[i+1]
      bar.querySelector('i').style.height = (n*100/scale).toFixed(1)+'%'
      bar.classList.toggle('current',m===i+1)
      bar.title = i+1+' · '+asNumber(n)
      values[i].textContent = asNumber(n)
    })
    const matchIndex = r.v.findIndex(entry=>entry[m]>0)
    const firstHit = current.slice(1,13).findIndex(n=>n>0)
    get('.empty').hidden = accepted>0
    put('.first-cap',matchIndex<0 ? store.noHit : caps[limits[matchIndex]])
    put('.first-month',firstHit<0 ? store.noHit : String(firstHit+1))
    function change(selector,value,delta) {
      const node = get(selector)
      node.hidden = delta === null
      node.querySelector('strong').textContent = value
      node.querySelector('dd').textContent = delta === null ? '' : '+'+asNumber(delta)
    }
    const later = m < 12
    const more = index+1 < limits.length
    change('.extra',later ? m+1 : '',later ? current[m+1]-accepted : null)
    change('.next',more ? caps[limits[index+1]] : '',more ? r.v[index+1][m]-accepted : null)
    get('.options').hidden = !(later || more)
    const map = mapTarget(r,limits[index])
    get('.map').href = map
    // Older cached pages only have the map action.
    const examples=get('.examples-link')
    if (examples && store.local && store.outputs) {
      const destLang = store.local.includes(r.city) ? store.edition : mapLang
      const target = new URL(map)
      target.pathname = '/'+destLang+'/'+r.city
      target.searchParams.delete('lang')
      target.searchParams.set('rentMonths',String(m))
      target.hash = 'rent-budget'
      examples.href = target.href
      examples.hreflang = store.outputs[destLang][0]
      get('.examples-link span').textContent = store.outputs[destLang][1]
    }
    const [tag,lang,name] = ask.get(r.c)
    put('.ask span',name)
    get('blockquote').lang = lang
    put('blockquote',questions[tag])
    return [r.n,r.unit,caption.within,asNumber(size),caption.passed,asNumber(accepted)].join(' · ')
  }

  function render(selected,remember=false) {
    if (!valid(selected)) return
    ++generation
    const [a,b,months,cap] = selected
    const index = limits.indexOf(cap)
    const [m,scale] = [+months,Math.max(1,rows[a].v[index][0],rows[b].v[index][0])]
    controls.forEach((s,i)=>{s.value=selected[i]})
    el('selection').textContent = caption.cap+' · '+caps[cap]+'   /   '+caption.months+' · '+m
    const left = result('set-a',a,index,m,scale)
    const right = result('set-b',b,index,m,scale)
    el('live').textContent = [el('selection').textContent,left,right].join('. ')
    const hash = '#compare/'+selected.join('/')
    for (const link of document.querySelectorAll('#languages a')) {
      link.hash = hash
    }
    if (remember && location.hash !== hash) {
      try {history.replaceState(null,'',hash)} catch {}
    }
    el('manual').hidden=true
    el('status').hidden=true
  }
  function focusComparison(){
    el('compare').scrollIntoView({block:'start'})
    el('compare').focus({preventScroll:true})
  }
  function load() {
    const selected=fragment()
    if (selected) {
      render(selected)
      focusComparison()
    } else if (!location.hash || location.hash.startsWith('#compare/')) {
      render(initial)
    }
  }
  let generation=0
  let timer
  let lastButton
  function close(){
    el('manual').hidden=true
    lastButton?.focus()
  }
  async function copy(value,button){
    const ownGeneration=++generation
    clearTimeout(timer)
    lastButton=button
    el('manual').hidden=true
    el('status').hidden=true
    let copied=false
    try {
      await navigator.clipboard.writeText(value)
      copied=true
    } catch {}
    if (ownGeneration !== generation || !button.isConnected) return
    if (copied) {
      el('status').textContent=store.copied
      el('status').hidden=false
      timer=setTimeout(()=>{el('status').hidden=true},2300)
    } else {
      el('paste').value=value
      el('manual').hidden=false
      el('paste').focus()
      el('paste').select()
    }
  }
  const canonical = document.querySelector('link[rel="canonical"]').href
  el('share').addEventListener('click',e=>copy(canonical+'#compare/'+read().join('/'),e.currentTarget))
  el('close').addEventListener('click',close)
  document.addEventListener('keydown',e=>{
    if(e.key==='Escape'){
      if(!el('manual').hidden)close()
      if (el('languages').open) {
        el('languages').open=false
        el('languages').querySelector('summary').focus()
      }
    }
  })
  document.addEventListener('click',e=>{if(!el('languages').contains(e.target))el('languages').open=false})
  for(const select of controls) select.addEventListener('change',()=>render(read(),true))
  for(const button of document.querySelectorAll('.copy-ask')){
    button.addEventListener('click',()=>copy(button.parentElement.querySelector('blockquote').textContent,button))
  }
  el('table').addEventListener('click',event=>{
    const key=event.target.closest('button[data-key]')?.dataset.key
    if(!own(key))return
    const [old,b,m,limit]=read()
    render([key,key!==b ? b : old!==key ? old : secondFor(key),m,limit],true)
    focusComparison()
  })
  render(initial)
  load()
  window.addEventListener('hashchange',load)
  window.addEventListener('pageshow',e=>{ if(e.persisted)render(read()) })
  for (const n of document.querySelectorAll('#share,#controls,.use,.copy-ask'))n.hidden=false
})()
