(() => {
  'use strict'
  const get = id => document.getElementById(id)
  const data = JSON.parse(get('numbers').textContent)
  const {sites, pairs, groups, text, pool} = data
  const defaults = {a: 'nova', b: 'ucp', budget: '650', radius: '650', stops: '8'}
  const fields = Object.keys(defaults)
  const rows = Array.from(document.querySelectorAll('tr[data-site]'))
  const stations = Array.from(document.querySelectorAll('[data-station]'))
  let timer
  function link() {
    return new URLSearchParams(fields.map(k => [k, get(k).value])).toString()
  }

  function draw(origin) {
    if (get('a').value === get('b').value) {
      const swap = origin === 'b' ? 'a' : 'b'
      const chosen = get('a').value
      const prev = get(origin)?.dataset.was
      get(swap).value = prev && chosen !== prev ? prev : sites.find(s => s.key !== chosen).key
    }
    const a = sites.findIndex(s => s.key === get('a').value)
    const b = sites.findIndex(s => s.key === get('b').value)
    const radius = Number(get('radius').value)
    const limits = ['budget', 'radius', 'stops']
    const [counts, cross] = groups[limits.map(k => get(k).value).join('-')]
    const where = pairs.findIndex(([u,v]) => u === Math.min(a,b) && v === Math.max(a,b))
    const [both, either, pins, fresh] = cross[where]
    get('common').textContent = both
    get('pins').textContent = pins
    get('union').textContent = either
    get('fresh').textContent = fresh
    get('sample').textContent = text.denom.replace('{n}', pool[get('budget').value])
    get('scope').textContent = limits.map(k => get(k).selectedOptions[0].textContent).join(' · ')
    const lit = new Set()
    for (const [key,index] of [['a',a],['b',b]]) {
      const item = sites[index]
      get(key).dataset.was = item.key
      const block = get('info-'+key)
      block.querySelector('.site').textContent = item.name
      const address = block.querySelector('.address')
      address.textContent = item.ref + ' ↗'
      address.href = item.url
      block.querySelector('.value').textContent = counts[index][2]
      const list = block.querySelector('.station-list')
      list.replaceChildren()
      for (const [code,name,m,min,lines] of item.near) {
        if (min > radius) continue
        lit.add(code)
        const li = document.createElement('li')
        li.dataset.key = code
        li.textContent = name + ' · ' + m + ' m · ' + lines
        list.append(li)
      }
      if (!list.children.length) {
        const li = document.createElement('li')
        li.textContent = text.noStation
        list.append(li)
      }
      const marker = get('pin-'+key)
      marker.setAttribute('transform','translate('+item.pos.join(' ')+')')
      marker.querySelector('.radius').setAttribute('r',(radius*0.05246).toFixed(2))
    }
    get('map-title').textContent = text.mapTitle + ' · ' + sites[a].name + ' / ' + sites[b].name
    for (const s of stations) s.classList.toggle('active',lit.has(s.dataset.station))
    rows.forEach((row,idx) => {
      row.className = idx === a ? 'a' : idx === b ? 'b' : ''
      const cells = row.querySelectorAll('td')
      counts[idx].forEach((n,j) => { cells[j].textContent = n })
    })
    get('fallback').hidden = true
    get('share').textContent = text.copy
    if (origin) {
      try { history.replaceState(null, '', '#' + link()) }
      catch { location.hash = link() }
    }
    for (const tag of document.querySelectorAll('nav a')) {
      const dest = new URL(tag.href)
      dest.hash = link()
      tag.href = dest.href
    }
  }

  function restore(hash) {
    const params = new URLSearchParams(hash)
    for (const field of fields) {
      const v = params.get(field)
      const el = get(field)
      el.value = [...el.options].some(o => o.value === v) ? v : defaults[field]
    }
    if (get('a').value === get('b').value) {
      get('b').value = get('a').value === defaults.b ? defaults.a : defaults.b
    }
    draw()
  }

  restore(location.hash.slice(1))
  for (const field of fields) get(field).addEventListener('change', () => draw(field))
  window.addEventListener('hashchange', () => {
    if (['#top', '#results'].includes(location.hash)) return
    restore(location.hash.slice(1))
  })
  for (const jump of document.querySelectorAll('a[href="#top"], a[href="#results"]')) {
    jump.addEventListener('click', e => {
      if (e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || e.button) return
      const target = get(jump.hash.slice(1))
      if (!target) return
      e.preventDefault()
      target.focus({preventScroll:true})
      target.scrollIntoView({block:'start'})
    })
  }
  get('reset').addEventListener('click', () => {
    restore('')
    try { history.replaceState(null, '', location.pathname + location.search) }
    catch { location.hash = '' }
  })
  get('share').addEventListener('click', async () => {
    const url = new URL(document.querySelector('[rel="canonical"]').href)
    url.hash = link()
    clearTimeout(timer)
    try {
      await navigator.clipboard.writeText(url.href)
      get('share').textContent = text.copied
      timer = setTimeout(() => { get('share').textContent = text.copy }, 2100)
    } catch {
      const fallback = get('fallback')
      fallback.hidden = false
      fallback.value = url.href
      fallback.focus()
      fallback.select()
    }
  })
  get('controls').hidden = false
  document.querySelector('.actions').hidden = false
})()
