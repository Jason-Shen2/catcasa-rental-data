// This lesson runs entirely in the document. No forms, analytics, cookies or storage.
(() => {
  'use strict'
  const el = id => document.getElementById(id)
  const all = q => Array.from(document.querySelectorAll(q))
  const inputs = all('.question input')
  const player = el('player')
  const score = el('score')
  const lines = all('[data-line]')
  const controls = all('.replay')
  const normal = v => v.trim().toLowerCase()
  const keys = all('#key h3').map(x => x.textContent.trim().replace(/^\d+\s+/,'').split(' or '))
  if (keys.length !== 10 || inputs.length !== keys.length) return
  const get = (x,i) => {
    const value = normal(x.value)
    if (!value) return 'empty'
    return keys[i].includes(value) ? 'right' : 'retry'
  }
  const draw = (i,state) => {
    const label = el('result-'+(i+1))
    label.textContent = ({right:'Correct',retry:'Try again',empty:'Not answered'})[state] || ''
    const parent = el('item-'+(i+1))
    parent.dataset.result = state
    parent.querySelector('a').hidden = !state
    if (state === 'retry') inputs[i].setAttribute('aria-invalid','true')
    else inputs[i].removeAttribute('aria-invalid')
  }
  function update(){
    const done = inputs.filter(x=>normal(x.value)).length
    el('count').textContent = done + ' / 10 filled'
    score.textContent = ''
    score.hidden = true
  }
  function check(){
    let good=0, left=0
    inputs.forEach((field,i)=>{
      const state = get(field,i)
      if (state === 'right') good++
      if (state === 'empty') left++
      draw(i,state)
    })
    score.textContent = good+' / 10 correct. '+(good===10?'Try the message to your host below.':
      (left ? left+' unanswered. ' : '')+'Use “Hear it again” for any item you want to review.')
    score.hidden = false
    score.focus()
  }
  inputs.forEach((field,i)=>{
    field.addEventListener('input',()=>{draw(i,'');update()})
    field.addEventListener('keydown',e=>{
      if (e.key !== 'Enter' || e.isComposing) return
      e.preventDefault()
      if (i<inputs.length-1) inputs[i+1].focus()
      else check()
    })
  })
  el('check').addEventListener('click',check)
  el('clear').addEventListener('click',()=>{
    inputs.forEach((field,i)=>{field.value='';draw(i,'')})
    update()
    el('key').open=false
    el('script').open=false
    stop()
    try{player.currentTime=0}catch{}
    inputs[0].focus()
  })

  function expand(fragment){
    if (fragment === 'key' || /^why-(?:[1-9]|10)$/.test(fragment)) el('key').open=true
    if (fragment === 'script') el('script').open=true
  }
  all('[data-solution],[data-open]').forEach(link=>
    link.addEventListener('click',()=>expand(link.getAttribute('href').slice(1))))
  window.addEventListener('hashchange',()=>expand(location.hash.slice(1)))
  expand(location.hash.slice(1))
  function explain(){
    for (const element of all('[data-explain]')) element.hidden=element.lang!==el('lang').value
  }
  el('lang').addEventListener('change',explain)
  explain()

  // Wait for metadata before persisting a seek. An older playback promise must
  // never cancel a more recent request. No playback starts when navigating.
  let token=0, segment=null, timer=0
  function clear(){
    token++
    clearTimeout(timer)
    if (segment) segment.button.setAttribute('aria-pressed','false')
    segment=null
  }
  function stop(){
    clear()
    player.pause()
  }
  function failed(n){
    if (n!==token) return
    clear()
    el('notice').hidden=false
    el('notice').textContent='Playback is unavailable. Try the audio controls or download the MP3.'
  }
  function seek(){
    if (!segment) return
    try {player.currentTime=segment.a}catch{}
  }
  function paint(){
    const now=player.currentTime
    for (const line of lines){
      line.classList.toggle('now',!player.paused && +line.dataset.time <= now*1000 && now*1000 < +line.dataset.until)
    }
  }
  function limit(){
    clearTimeout(timer)
    if(!segment || player.paused || player.seeking || player.readyState<1) return
    const left = segment.b - player.currentTime
    if (left < .022) {stop();return}
    timer=setTimeout(limit,Math.max(35,Math.min(350,left*1000/Math.max(.25,player.playbackRate))))
  }
  function replay(button){
    if (segment?.button === button){stop();return}
    clear()
    const n=token
    segment={button,a:+button.dataset.begin/1000,b:+button.dataset.end/1000}
    button.setAttribute('aria-pressed','true')
    el('notice').hidden=true
    try{
      seek()
      const request=player.play()
      if(request?.then)request.then(()=>{if(n===token)limit()},()=>failed(n))
      else limit()
    }catch{failed(n)}
  }
  player.addEventListener('loadedmetadata',seek)
  player.addEventListener('error',()=>failed(token))
  for (const event of ['timeupdate','playing','ratechange','seeked']) player.addEventListener(event,()=>{paint();limit()})
  player.addEventListener('pause',()=>{
    if (player.paused) clear()
    paint()
  })
  player.addEventListener('ended',()=>{clear();paint()})
  // Touching the main controls hands playback back to the listener.
  for (const key of ['pointerdown','keydown']) player.addEventListener(key,clear)
  for(const control of controls){
    control.setAttribute('aria-pressed','false')
    control.addEventListener('click',()=>replay(control))
    control.hidden=false
  }

  let remembered
  function before(){
    if (remembered) return
    remembered=[el('key').open,el('script').open]
    const enabled=el('include').checked
    document.body.classList.toggle('paper-key',enabled)
    el('key').open=el('script').open=enabled
  }
  function after(){
    if (!remembered) return
    const [a,b]=remembered
    el('key').open=a
    el('script').open=b
    document.body.classList.remove('paper-key')
    remembered=undefined
  }
  window.addEventListener('beforeprint',before)
  window.addEventListener('afterprint',after)
  el('print').addEventListener('click',()=>{
    before()
    try{window.print()}finally{after()}
  })
  for (const field of all('#actions,#count,#langbox,.print')) field.hidden=false
  update()
})()
