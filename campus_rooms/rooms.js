(() => {
  'use strict'
  const doc = document, q = (s, r = doc) => r.querySelector(s)
  const all = (s, r = doc) => Array.from(r.querySelectorAll(s))
  const caps=all('input[name="budget"]'), chooser=q('#place')
  const prices = caps.map(x=>x.value)
  const currency = new Map(caps.map(x=>[x.value,x.nextElementSibling.textContent]))
  const locale = doc.body.dataset.lang, ui = JSON.parse(doc.body.dataset.ui)
  const rows = new Map(all('details.location').map(x=>[x.id,x]))
  const bandRows = all('.line[data-band]').map(el=>[el,JSON.parse(el.dataset.pairs)])
  const searches = all('[data-source]')
  const integer = n => String(n).replace(/\B(?=(\d{3})+(?!\d))/g, ['en','zh'].includes(locale)?',':['fr','pt'].includes(locale)?'\u202f':'.')
  let budget='700', selected=''
  function suffix(id) {return '#'+id+'-'+budget}
  function switchPrice(v) {
    const index=prices.indexOf(v)
    if(index<0)return
    budget=v
    caps[index].checked=true
    for(const [el,counts]of bandRows){
      const [ads,pins]=counts[index]
      q('[data-qty]',el).textContent=integer(ads)
      q('[data-pins]',el).textContent=integer(pins)
      q('.spark i',el).style.width=(100*ads/Number(el.dataset.ads)).toFixed(2)+'%'
    }
    for(const r of all('[data-cap]'))r.classList.toggle('set',r.dataset.cap===budget)
    for(const a of searches) {
      const minimum=Number(a.dataset.from)
      const capped=minimum>0 && minimum<=Number(v)
      a.href=a.dataset.source+(capped?'&max='+v:'')
      q('span',a).textContent=capped?currency.get(v):ui.uncapped
    }
    for(const r of all('[data-budget]'))r.textContent=currency.get(v)
    for(const r of all('.notice'))r.textContent=''
    for(const r of all('.fallback')){r.value='';r.hidden=true}
    carry()
  }
  function carry(){
    const id=selected||'compare'
    for(const a of all('nav a[hreflang]'))a.hash=suffix(id)
  }
  function write(id) {
    selected=rows.has(id)?id:''
    if(selected)chooser.value=selected
    carry()
    try { window.history.replaceState(null,'',suffix(selected||'compare')) }catch {}
  }
  function reveal(id, focus) {
    if(!rows.has(id))return
    const block=rows.get(id)
    block.open=true
    selected=id
    chooser.value=id
    carry()
    if(focus)q('summary',block).focus({preventScroll:true})
    block.scrollIntoView?.({block:'start',behavior:'instant'})
  }
  function restore() {
    const match=/^#([a-z]+)(?:-([0-9]{3,4}))?$/.exec(location.hash)
    if(!match||(!rows.has(match[1])&&match[1]!=='compare'))return
    const [,id,v]=match
    if(v && !prices.includes(v))return
    if(v)switchPrice(v)
    if(id==='compare'){
      selected='';carry()
      q('#compare').scrollIntoView?.({block:'start',behavior:'instant'})
    }else reveal(id,false)
  }
  for(const option of caps)option.addEventListener('change',()=>{
    if(option.checked){switchPrice(option.value);write('')}
  })
  q('#open').addEventListener('click',()=>{const id=chooser.value;write(id);reveal(id,true)})
  for(const [id,row] of rows) {
    const summary=q('summary',row)
    // Opening via a real click, including the keyboard, keeps other rows available for comparison.
    summary.addEventListener('click',()=>{queueMicrotask(()=>{if(row.open)write(id);else if(id===selected)write('')})})
    const btn=q('.copy',row), output=q('.notice',row), manual=q('.fallback',row)
    btn.hidden=false
    btn.addEventListener('click',async()=>{
      write(id)
      const link=q('link[rel="canonical"]').href+suffix(id)
      manual.hidden=true
      try {
        await navigator.clipboard.writeText(link)
        output.textContent=ui.copied
      }catch{
        output.textContent=ui.manual
        manual.hidden=false;manual.value=link;manual.focus();manual.select()
      }
    })
  }
  for(const a of all('.example-name a,.weight-example a'))a.addEventListener('click',ev=>{
    if(ev.defaultPrevented||ev.metaKey||ev.ctrlKey||ev.shiftKey||ev.altKey||ev.button!==0)return
    ev.preventDefault()
    const id=a.hash.slice(1)
    write(id);reveal(id,true)
  })
  window.addEventListener('hashchange',restore)
  q('#print').hidden=false
  q('#print').addEventListener('click',()=>window.print())
  q('#controls').hidden=false
  switchPrice('700')
  restore()
})()
