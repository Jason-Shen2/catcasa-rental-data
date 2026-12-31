// Progressive enhancement only. No account, network calls, response storage or tracking.
(() => {
  'use strict'
  const $ = (s, root = document) => root.querySelector(s)
  const all = (s, root = document) => [...root.querySelectorAll(s)]
  const group = $('#exercises')
  const fields = all('[data-q]')
  const edits = all('.change')
  const player = $('#player')
  const places = all('[data-go]')
  const jumps = all('[data-play]')
  const back = $('#return')
  const worked = all('.worked')
  const label = $('#key')
  let wanted = 0, request = 0, beforePrint

  // Keep a chapter or exercise when switching language, never carry answers or arbitrary query text.
  const known = new Set(['film','print','cite','top',...places.map(a=>a.dataset.go)])
  function carry(){
    const fragment=location.hash.slice(1)
    for(const link of all('header nav a')) link.hash=known.has(fragment) ? fragment : ''
  }
  window.addEventListener('hashchange',carry)
  carry()

  function mark(i) {
    const name = places[i].dataset.go
    back.href = '#' + name
    $('span', back).textContent = $('b', places[i]).textContent
    for (const a of places) {
      if (a.dataset.go === name) a.setAttribute('aria-current','location')
      else a.removeAttribute('aria-current')
    }
  }
  function active(){
    if (!Number.isFinite(player.currentTime)) return
    let i = 0
    for (const [j, b] of jumps.entries()) {
      if (+b.dataset.start <= player.currentTime) i = j
    }
    if (!places[i].hasAttribute('aria-current')) mark(i)
  }
  // An unloaded player can discard a seek before the first metadata event.
  function seek(){
    if (!wanted) return
    const t = +wanted.dataset.start
    if (Number.isFinite(player.duration) && player.duration <= t) return
    try {
      player.currentTime = t
      if (player.readyState >= 1) wanted = null
    } catch { /* Native controls remain available. */ }
  }
  player.addEventListener('loadedmetadata', seek)
  player.addEventListener('timeupdate',active)
  player.addEventListener('seeked',active)
  for(const [i,btn] of jumps.entries()){
    btn.hidden = false
    btn.addEventListener('click',() => {
      const token = ++request
      mark(i)
      wanted = btn
      $('#film').scrollIntoView({block:'nearest'})
      $('#film').scrollTop = 0
      player.focus({preventScroll:true})
      seek()
      try {
        const promise = player.play()
        if (promise) promise.catch(() => {
          if (request === token) player.focus({preventScroll:true})
        })
      } catch { player.focus({preventScroll:true}) }
    })
  }

  function refresh(){
    let count = 0
    for (const box of fields) {
      const choice = $('input:checked',box)
      const result = $('.check',box)
      const correct = choice && choice.value === box.dataset.correct
      const value = !choice ? '' : (correct ? group.dataset.ok : group.dataset.retry)
      if (result.textContent !== value) result.textContent = value
      box.classList.toggle('ok', !!correct)
      if (choice) count++
    }
    $('#done').value = count
    $('#count').textContent = count+' / '+fields.length
  }
  function calculate(box){
    const choice = $('select',box).value
    for(const item of all('[data-price]',box)) item.hidden = choice !== item.dataset.price
    $('[data-out]',box).hidden = !choice
  }
  for (const container of edits) {
    container.hidden = false
    $('select',container).addEventListener('change',() => calculate(container))
  }
  for(const f of fields) f.addEventListener('change',refresh)
  function reset(){
    for(const input of all('input[type="radio"]',group)) input.checked=false
    for(const box of edits) {
      $('select',box).selectedIndex = 0
      calculate(box)
    }
    for(const d of worked) d.open = false
    refresh()
  }
  reset()
  $('.reset').addEventListener('click',reset)
  for(const root of ['.controls','#saved','.copy-box','.print-controls']) $(root).hidden = false
  $('#copy').addEventListener('click',async e => {
    const copy=e.currentTarget.dataset
    const text=$('#citation')
    try {
      await navigator.clipboard.writeText(text.textContent)
      $('#copied').textContent = copy.ok
    } catch {
      const selected=window.getSelection()
      if (selected) selected.selectAllChildren(text)
      $('#copied').textContent = copy.fallback
    }
  })
  function printView(){
    if(beforePrint) return
    beforePrint=worked.map(n=>n.open)
    for(const node of worked)node.open=label.checked
    document.documentElement.classList.toggle('with-key',label.checked)
  }
  function restore(){
    if(!beforePrint) return
    worked.forEach((n,i)=>{n.open=beforePrint[i]})
    beforePrint=null
    document.documentElement.classList.remove('with-key')
  }
  window.addEventListener('beforeprint',printView)
  window.addEventListener('afterprint',restore)
  $('#print-sheet').addEventListener('click',() => {
    printView()
    try { window.print() }
    catch { restore() }
  })
  window.addEventListener('pageshow',()=>{refresh();edits.forEach(calculate)})
})()
