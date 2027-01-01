(() => {
  'use strict'
  const $ = id => document.getElementById(id)
  const all = q => [...document.querySelectorAll(q)]
  const opt = id => $(id).selectedOptions[0]
  const config = JSON.parse($('counts').textContent)
  const {data, sep, ask} = config
  const fields = ['where','start','months'].map($)
  const months = [3,5,6]
  const when = m => '2027-' + String(m).padStart(2,'0') + '-01'
  const fmt = n => String(n).replace(/\B(?=(\d{3})+(?!\d))/g,sep)
  const cells = all('b[data-field]')
  const bars = all('[data-bar]')
  const guides = new Map(all('[data-guide]').map(a=>[a.dataset.guide,a]))
  const languageLinks = all('[data-i18n]')
  const rows = all('tr[data-key]').map(tr => ({
    tr, key:tr.dataset.key, controls:[...tr.querySelectorAll('td[data-col]')]
  }))
  const titles = all('[data-range]')
  const change = a => {
    a.textContent = ''
    a.hidden = true
  }
  let token = 0
  let shown = ''
  function render(push) {
    const k = fields[0].value, m = +fields[1].value, n = +fields[2].value
    const ix = months.indexOf(n)
    if (!Object.prototype.hasOwnProperty.call(data,k) || ![2,3,4].includes(m) || ix<0) return
    const hash = '#'+[k,m,n].join('/')
    const selected = data[k][m-2]
    const v = selected[ix], paired = selected[3]
    const title = opt('where').textContent
    const a = when(m), b = when(m+n)
    $('end').textContent = b
    $('five-date').textContent = a
    $('scope').textContent = title
    document.querySelector('[data-scope]').textContent = title
    titles.forEach(t => { t.textContent = a+' → '+b })
    cells.forEach(el => {
      const pos = +el.dataset.n
      el.textContent = fmt((el.dataset.field === 'g' ? v : paired)[pos])
    })
    bars.forEach(el => { el.style.flexGrow = String(v[el.dataset.bar]) })
    $('few').hidden = !v[6] || v[6]>=30
    $('empty').hidden = v[6]!==0
    document.querySelector('.cheaper').hidden = v[6]===0
    $('ask').textContent = ask.replace('{from}',a).replace('{to}',b)
    const target = $('guide'), local = guides.get(k)
    if (local) {
      target.href = local.href
      target.hreflang = local.hreflang
      target.textContent = local.textContent
      target.hidden = false
    } else {
      target.hidden = true
      target.removeAttribute('href')
      target.removeAttribute('hreflang')
    }
    rows.forEach(({tr,key,controls}) => {
      const values = data[key][m-2][ix]
      tr.classList.toggle('active',k===key)
      controls.forEach(cell => {
        const value = fmt(values[+cell.dataset.col])
        if (value!==cell.textContent) cell.textContent=value
      })
    })
    for (const link of languageLinks) link.hash = hash
    const uri = new URL(document.querySelector('link[rel=canonical]').href)
    uri.hash = hash
    shown = uri.href
    $('manual').hidden=true
    $('link').value=shown
    change($('message'))
    ++token
    // Include only a public scope and two small integers in a shared link.
    if (push && location.hash!==hash) {
      try { history.replaceState(null,'',hash) } catch {}
    }
  }
  function load() {
    const parts = /^#([a-z-]+|[A-Z]{2})(?:\/([234])\/([356]))?$/.exec(location.hash)
    const match = parts && Object.prototype.hasOwnProperty.call(data,parts[1])
    if (match || !location.hash || !shown) {
      fields[0].value=match ? parts[1] : 'all'
      fields[1].value=match && parts[2] ? parts[2] : '3'
      fields[2].value=match && parts[3] ? parts[3] : '5'
      render(false)
    }
  }
  const inspect = key => {
    fields[0].value=key
    render(true)
    fields[0].focus({preventScroll:true})
    $('pick').scrollIntoView({block:'start'})
  }
  $('preset').addEventListener('click',()=>{
    fields[1].value='3'
    fields[2].value='5'
    inspect($('preset').dataset.city)
  })
  $('preset').hidden=false
  for (const {tr,key} of rows) {
    const button=tr.querySelector('button')
    button.addEventListener('click',()=>inspect(key))
    tr.querySelector('span').hidden=true
    button.hidden=false
  }
  fields.forEach(control=>{
    control.addEventListener('change',()=>render(true))
    control.disabled=false
  })
  $('share').addEventListener('click',async()=>{
    const snapshot=++token
    try {
      await navigator.clipboard.writeText(shown)
      if (snapshot===token) {
        $('manual').hidden=true
        $('message').hidden=false
        $('message').textContent=config.copied
      }
    } catch {
      if (snapshot===token) {
        change($('message'))
        $('manual').hidden=false
        $('link').focus()
        $('link').select()
      }
    }
  })
  $('share').hidden=false
  window.addEventListener('hashchange',load)
  window.addEventListener('pageshow',e=>{if(e.persisted) load()})
  load()
})()
