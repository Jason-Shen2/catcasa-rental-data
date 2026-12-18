(() => {
  'use strict'
  const id = key => document.getElementById(key)
  const {prices, fees, text} = JSON.parse(id('groups').textContent)
  const initial = {kind: 'apartment', budget: '80000', months: '5', walk: 'any', extra: '0'}
  const fields = Object.keys(initial)
  const controls = fields.map(id)
  const steps = Array.from(id('steps').querySelectorAll('b'))
  const lines = Array.from(document.querySelectorAll('[data-focus]'))
  const bars = Array.from(document.querySelectorAll('[data-term]'))
  const links = Array.from(document.querySelectorAll('nav a'))
  const fmt = new Intl.NumberFormat(document.documentElement.lang === 'it' ? 'de-DE' : 'en-US')
  const yen = amount => '¥' + fmt.format(amount)
  const link = () => new URLSearchParams(fields.map(k => [k,id(k).value])).toString()
  const raw = key => Number(id(key).value)
  let timer
  const memo = new Map()

  function group(kind, w) {
    const key = kind + w
    if (memo.has(key)) return memo.get(key)
    const ranges = [[], []]
    for (const [time, lo, hi, count] of prices[kind]) {
      if (w !== 'any' && (!time || time > Number(w))) continue
      ranges[0].push(...Array(count).fill(lo))
      ranges[1].push(...Array(count).fill(hi))
    }
    for (const r of ranges) r.sort((a,b) => a-b)
    memo.set(key,ranges)
    return ranges
  }

  function count(sorted, ceiling) {
    let left = 0, right = sorted.length
    while (left < right) {
      const pivot = (left + right) >>> 1
      if (sorted[pivot] <= ceiling) left = pivot + 1
      else right = pivot
    }
    return left
  }

  function calculate(kind, monthly, months, walk) {
    const [entry,exit] = fees[kind]
    const [lo,hi] = group(kind,walk)
    const size = lo.length
    const charges = [0,entry,entry+exit]
    const caps = charges.map(x => Math.floor((monthly * months - x) / months))
    const totals = caps.flatMap(lim => [count(lo,lim),count(hi,lim)])
    const median = (lo[(size-1)>>1] + lo[size>>1]) * months / 2 + entry + exit
    return {size, totals, entry, exit, median, cap:caps[2]}
  }

  function draw(updateUrl = true) {
    const months = raw('months')
    const walk = id('walk').value
    const kind = id('kind').value
    const monthly = raw('budget') - raw('extra')
    const invalid = !id('budget').validity.valid || !id('extra').validity.valid || monthly<0
    id('warn').hidden = !invalid
    id('copy').disabled = invalid
    id('manual').hidden = true
    id('extra').setAttribute('aria-invalid', String(monthly < 0 || !id('extra').validity.valid))
    id('budget').setAttribute('aria-invalid', String(!id('budget').validity.valid))
    for (const section of [id('results'),document.querySelector('.activity'),document.querySelector('.compare')]) {
      section.hidden = invalid
    }
    if (invalid) return
    const {size,totals,entry,exit,cap} = calculate(kind,monthly,months,walk)
    id('context').textContent = id('kind').selectedOptions[0].textContent+' · '+months+' × '+yen(monthly)
    id('net').textContent = yen(monthly*months)
    id('entry').textContent = '−'+yen(entry)
    id('exit').textContent = '−'+yen(exit)
    const box = id('allowance')
    box.classList.toggle('deficit', cap<0)
    box.firstElementChild.textContent = cap<0 ? text.gap : text.cap
    box.lastElementChild.textContent = yen(cap<0 ? entry+exit-monthly*months : cap)
    id('size').textContent = text.of.replace('{n}',size)
    steps.forEach((s,i) => {s.textContent=totals[i]})
    for (const row of lines) {
      const k = row.dataset.focus
      const match = calculate(k,monthly,months,walk)
      row.classList.toggle('chosen',k===kind)
      const values = [match.size,match.totals[4],match.totals[5],yen(match.median)]
      row.querySelectorAll('td').forEach((cell,i) => {cell.textContent=values[i]})
    }
    const [low] = group(kind,walk)
    const trend = bars.map(b => count(low,Math.floor((monthly*Number(b.dataset.term)-entry-exit)/Number(b.dataset.term))))
    const top = Math.max(...trend,1)
    bars.forEach((b,i) => {
      b.disabled = false
      b.setAttribute('aria-pressed',String(i+1===months))
      b.setAttribute('aria-label',text.countLabel.replace('{m}',i+1).replace('{n}',trend[i]))
      b.firstElementChild.textContent = trend[i]
      b.querySelector('span').style.setProperty('--size', (100*trend[i]/top).toFixed(3)+'%')
    })
    clearTimeout(timer)
    id('copy').textContent = text.button
    const hash = '#' + link()
    if (updateUrl && location.hash !== hash) {
      try {history.replaceState(null,'',hash)} catch { /* Copying and language changes still preserve the selection. */ }
    }
    for (const el of links) el.hash = hash
  }

  function restore(value) {
    const params = new URLSearchParams(value)
    for (const [key,def] of Object.entries(initial)) {
      const v = params.get(key)
      const node = id(key)
      if (node.tagName === 'SELECT') {
        node.value = [...node.options].some(o => o.value===v) ? v : def
      } else {
        node.value = v && /^\d{1,7}$/.test(v) && Number(v)>=Number(node.min) && Number(v)<=Number(node.max) ? String(Number(v)) : def
      }
    }
    if (raw('extra')>raw('budget')) id('extra').value=initial.extra
    draw(false)
  }

  for (const el of controls) {
    el.addEventListener('change',() => draw())
    if (el.tagName==='INPUT') el.addEventListener('input',()=>draw())
  }
  bars.forEach(el=>el.addEventListener('click',()=>{
    id('months').value=el.dataset.term
    draw()
  }))
  id('reset').addEventListener('click',()=>{
    restore('')
    try {history.replaceState(null,'',location.pathname+location.search)} catch {location.hash=''}
  })
  id('copy').addEventListener('click',async()=>{
    const url = new URL(document.querySelector('[rel="canonical"]').href)
    url.hash = link()
    clearTimeout(timer)
    try {
      await navigator.clipboard.writeText(url.href)
      id('copy').textContent = text.ok
      timer=setTimeout(()=>{id('copy').textContent=text.button},2200)
    } catch {
      const field = id('manual')
      field.hidden=false
      field.value=url.href
      field.focus()
      field.select()
    }
  })
  window.addEventListener('hashchange',()=> {
    if (!['#dataset','#results','#top'].includes(location.hash)) restore(location.hash.slice(1))
  })
  for (const a of document.querySelectorAll('a[href^="#"]')) {
    a.addEventListener('click', e => {
      if (e.button || e.shiftKey || e.altKey || e.metaKey || e.ctrlKey) return
      const target = id(a.hash.slice(1))
      if (!target) return
      e.preventDefault()
      target.focus({preventScroll:true})
      target.scrollIntoView({block:'start'})
    })
  }
  restore(location.hash.slice(1))
  id('controls').hidden=false
})()
