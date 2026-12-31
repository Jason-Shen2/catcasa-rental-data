'use strict'
;(() => {
  // No requests, storage, location parameters, cookies or analytics.
  const form = document.querySelector('#quotes')
  if (!form || !window.Intl || !window.Intl.NumberFormat) return
  const units = new Intl.NumberFormat(document.documentElement.lang, {
    style:'currency', currency:'EUR', minimumFractionDigits:0, maximumFractionDigits:2
  })
  function money(cents) { return units.format(cents / 100) }
  function toCents(value, least) {
    const matched = value.trim().match(/^(\d{1,9})(?:[.,](\d{1,2}))?$/)
    if (!matched) return null
    const result = Number(matched[1])*100+Number((matched[2]||'').padEnd(2,'0'))
    return result < least ? null : result
  }
  const fields = ['rent-a','deposit-a','rent-b','deposit-b','months'].map(id=>document.getElementById(id))
  const answers = document.getElementById('answers')
  const note = document.getElementById('invalid')
  const line = document.getElementById('turn')
  const delta = (diff) => diff ?
    (diff>0?answers.dataset.bank:answers.dataset.lower).replace('{d}',money(Math.abs(diff))) :
    answers.dataset.even
  function show(id, value) { document.getElementById(id).textContent=value }
  function count(focus) {
    const values=fields.map((f,i)=>i===4 ?
      (/^[1-9]\d{0,2}$/.test(f.value.trim())&&Number(f.value)<=120?Number(f.value):null) :
      toCents(f.value, i%2===0?1:0))
    const bad=values.findIndex(v=>v===null)
    for(let i=0;i<fields.length;i++){
      const f=fields[i]
      if(values[i]===null){
        f.setAttribute('aria-invalid','true')
        f.setAttribute('aria-describedby','invalid')
      }else{
        f.removeAttribute('aria-invalid')
        f.removeAttribute('aria-describedby')
      }
    }
    note.hidden=bad<0
    answers.hidden=bad>=0
    if(bad>=0){
      if(focus)fields[bad].focus()
      return
    }
    const [ra,da,rb,db,n]=values
    for(const [id,term] of [['first',1],['whole',n]]){
      const a=term*ra+da, b=term*rb+db
      show(id+'-a',money(a))
      show(id+'-b',money(b))
      show(id+'-difference',delta(b-a))
    }
    // Only show a future catch-up for B when B has a lower rent, needs
    // more at month 1 and reaches parity within the 120-month horizon.
    const step=ra-rb
    const m=step>0?Math.ceil((db-da)/step):0
    line.hidden=!(m>=2 && m<=120)
    line.textContent=line.hidden?'':answers.dataset.parity.replace('{n}',String(m))
  }
  form.addEventListener('input',()=>count(false))
  form.addEventListener('submit',e=>{e.preventDefault();count(true)})
  form.addEventListener('reset',()=>setTimeout(()=>count(false),0))
  form.querySelector('fieldset').disabled=false
  form.querySelector('.tools').hidden=false
  count(false)
})()

// Keep the jump targets and live filters in the HTML. No additional requests are needed for a row.
;(() => {
  const byId = key => document.getElementById(key)
  const card = byId('local-card')
  const report = byId('evidence')
  const select = byId('select-area')
  const go = byId('go')
  if (!card || !report || !select || !go) return
  const rows = new Map(Array.from(document.querySelectorAll('.area-row'), row => [row.id, row]))
  const original = card.previousElementSibling
  const buttons = new Map()
  const base = document.querySelector('link[rel="canonical"]').href
  const languages = Array.from(document.querySelectorAll('.languages a'), a => [a,a.href])
  const label = report.dataset
  const field = byId('area-text')
  const result = byId('copy-state')
  const citation = byId('area-citation')
  const renderText = (template,row) => template.replace(/\{(n|p|hi|some|all|m)\}/g, (_,k) => row.dataset[k])
  let selected = ''
  let revision = 0
  function update(row,explicit) {
    if (!rows.has(row.id)) return
    for (const [link,url] of languages) link.href = url + (explicit ? '#' + row.id : '')
    select.value = row.id
    if (selected === row.id) return
    ++revision
    result.textContent = ''
    citation.open = false
    if (buttons.has(selected)) buttons.get(selected).setAttribute('aria-current','false')
    selected = row.id
    buttons.get(row.id).setAttribute('aria-current','true')
    byId('area-title').textContent = row.dataset.heading
    byId('area-count').textContent = renderText(label.quote,row)
    byId('area-starts').textContent = renderText(label.subset,row)
    byId('amount-100').textContent = row.dataset.hundred
    byId('amount-500').textContent = row.dataset.five
    byId('area-search').href = row.querySelector('.direct-search').href
    byId('area-source').href = base + '#' + selected
    const tiers = Array.from(report.querySelectorAll('dl > div'), block =>
      block.querySelector('dt').textContent + ' — ' + block.querySelector('dd').textContent)
    field.textContent = [
      row.dataset.heading, byId('area-count').textContent, tiers.join(' · '),
      byId('area-starts').textContent,label.scope,report.querySelector('.area-caution').textContent,
      byId('area-stamp').textContent,byId('area-source').href
    ].join('\n')
    if (row.nextElementSibling !== card) row.after(card)
  }
  function fromLink() {
    const target = rows.get(location.hash.slice(1))
    if (target) update(target,true)
    else update(original,false)
  }
  function choose(row) {
    update(row,true)
    if (location.hash!=='#'+row.id) location.hash = row.id
    row.focus({preventScroll:true})
    if (row.scrollIntoView) row.scrollIntoView({block:'start',inline:'nearest'})
  }
  for (const row of rows.values()) {
    const jump = row.querySelector('.read-anchor')
    const amount = jump.querySelector('b')
    const button = document.createElement('button')
    button.type = 'button'
    button.className = 'read-figure'
    button.setAttribute('aria-label',amount.textContent+' · '+label.label+' · '+row.dataset.heading)
    button.setAttribute('aria-current','false')
    button.setAttribute('aria-controls',report.id)
    button.addEventListener('click',()=>choose(row))
    jump.replaceWith(button)
    button.append(amount)
    buttons.set(row.id,button)
  }
  for (const text of document.querySelectorAll('.fixed-figures')) text.remove()
  byId('area-help').textContent = byId('area-help').dataset.enhanced
  const copy = byId('area-copy')
  copy.hidden = false
  copy.addEventListener('click',async()=>{
    const tick = ++revision
    result.textContent = ''
    try {
      await navigator.clipboard.writeText(field.textContent)
      if (revision===tick) result.textContent = label.copied
    } catch {
      if (revision!==tick) return
      citation.open = true
      result.textContent = label.help
      const selection = window.getSelection()
      if (selection) {
        const range = document.createRange()
        range.selectNodeContents(field)
        selection.removeAllRanges()
        selection.addRange(range)
      }
    }
  })
  go.addEventListener('click',()=>{
    const row = rows.get(select.value)
    if (row) choose(row)
  })
  select.parentElement.hidden = false
  update(original,false)
  fromLink()
  window.addEventListener('hashchange',fromLink)
})()
