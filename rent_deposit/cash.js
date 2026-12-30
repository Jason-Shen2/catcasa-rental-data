(() => {
  'use strict'
  const el = id => document.getElementById(id)
  const {active, types, ui, rows, ask, speech, sources, base} = JSON.parse(el('frozen').textContent)
  const own = (dict, key) => Object.prototype.hasOwnProperty.call(dict, key)
  const lang = document.documentElement.lang
  const [sep, decimal] = {fr:['\u202f',','],'pt-PT':['\xa0',','],de:['.',','],it:['.',','],nl:['.',','],es:['.',',']}[lang] || [',','.']
  const euro = cents => {
    const whole = String(Math.trunc(cents / 100)).replace(/\B(?=(\d{3})+(?!\d))/g,sep)
    const fraction = cents % 100
    const n = whole + (fraction ? decimal+String(fraction).padStart(2,'0') : '')
    if (lang==='en'||lang==='zh-Hans'||lang==='ja') return '€'+n
    if (lang==='nl') return '€\xa0'+n
    return n+'\xa0€'
  }
  const phrase = (key,values) => ui[key].replace(/\{([a-z_]+)\}/g,(_,k) => values[k])
  const text = (key,t) => {el(key).textContent = t}
  const show = (key,t) => {text(key,t); el(key).hidden = !t}
  const area = el('area'), unit = el('unit')
  const jump = () => '#'+new URLSearchParams({area:area.value,unit:unit.value}).toString()
  const href = () => base+jump()
  const choice = (a,u) => {
    if (!own(rows,a+'/'+u)) return
    const r = rows[a+'/'+u]
    area.value = r.id
    unit.replaceChildren(...types.filter(k => own(rows,r.id+'/'+k)).map(k => {
      const opt = document.createElement('option')
      opt.value = k
      opt.textContent = ui[k]
      return opt
    }))
    unit.value = r.type
    text('perma','')
    text('askFeedback','')
    text('groupName',ui[r.type]+' · '+ui.names[r.country])
    text('place',r.display)
    text('sample',phrase('sample',{n:r.matched,all:r.listed}))
    text('sum',euro(r.pair_mid))
    text('range',euro(r.pair_q1)+' – '+euro(r.pair_q3))
    text('rent_mid-val',euro(r.rent_mid))
    text('deposit_mid-val',euro(r.deposit_mid))
    text('over',r.above_one===null?ui.masked:phrase('above',{over:r.above_one,n:r.matched}))
    show('frequent',r.concentrated ? ui.concentrated : '')
    show('sensitivity',r.all_pairs_mid===r.pair_mid?'':phrase('alternate',{alt:euro(r.all_pairs_mid)}))
    el('caps').hidden = r.cap===null
    show('withheld',r.cap===null ? ui.hide : '')
    text('limit',r.cap===null ? '' : phrase('limit',{cap:euro(r.cap),twice:euro(2*r.cap)}))
    const values = [r.within_rent,r.within_both]
    values.forEach((n,i) => {
      text('active'+i,n===null?'':String(n))
      el('activebar'+i).style.width = ((n||0)*100/r.matched).toFixed(4)+'%'
    })
    text('gap',r.cap===null ? '' : phrase('missed',{lost:r.within_rent-r.within_both}))
    const guide = new URL(r.guide)
    const language = guide.pathname.split('/')[1]
    el('guide').href = guide.href
    el('guide').hreflang = language
    text('guide',ui.guide+' · '+language.toUpperCase())
    el('listings').href = r.listings
    const example = el('example')
    if (example && r.example) {
      const view = new URL(r.example)
      const locale = view.pathname.split('/')[1]
      example.href = view.href
      example.hreflang = locale
      text('example',ui.compareLimit+' · '+locale.toUpperCase()+' ↗')
    }
    const ref = sources[r.country]
    el('ref').href = ref.url
    el('ref').hreflang = speech[r.country].split('-')[0]
    text('ref',ref.name)
    text('placeRule',ui.names[r.country])
    text('localNote',ui.notes[r.country])
    text('ask',ask[r.country])
    el('ask').lang = speech[r.country]
    document.querySelectorAll('.top nav [hreflang]').forEach(link => {
      link.hash = jump()
    })
  }
  const fromHash = hash => {
    if (!hash.startsWith('#area=')) return
    const params = new URLSearchParams(hash.slice(1))
    const a = params.get('area'), u = params.get('unit')
    if (Array.from(params).length!==2 || !types.includes(u) || !own(rows,a+'/'+u)) return
    choice(a,u)
    return true
  }
  const reveal = () => {
    el('compare').scrollIntoView?.({block:'start'})
    el('place').focus({preventScroll:true})
  }
  const changed = () => {
    const next = types.find(u => own(rows,area.value+'/'+u) && u===unit.value)
      || types.find(u => own(rows,area.value+'/'+u))
    if (!next) return
    choice(area.value,next)
    history.replaceState(null,'',location.pathname+location.search+jump())
  }
  area.addEventListener('change', changed)
  unit.addEventListener('change', changed)
  const follow = () => {
    if (fromHash(location.hash)) reveal()
    else if (!location.hash) choice(active,'room')
  }
  document.querySelectorAll('[data-pick]').forEach(a => a.addEventListener('click',evt => {
    if (evt.button || evt.altKey || evt.ctrlKey || evt.metaKey || evt.shiftKey) return
    if (a.hash===location.hash) {evt.preventDefault();follow()}
  }))
  window.addEventListener('hashchange',follow)
  if (!fromHash(location.hash)) choice(active,'room')
  else requestAnimationFrame(reveal)

  const buttons = [
    ['share','perma',href],
    ['mail','askFeedback',()=>el('ask').textContent],
  ]
  for (const [id,feedback,get] of buttons) {
    el(id).addEventListener('click',async () => {
      const before = get()
      try {
        await navigator.clipboard.writeText(before)
        if (get()===before) text(feedback,ui.ready)
      } catch {
        if (get()===before) text(feedback,ui.copy_fail+' '+before)
      }
    })
  }

  // A blank field is an unknown amount. Do not collapse it to zero.
  const fields = ['rent','deposit','due','fees','cash'].map(k => el('v-'+k))
  const parse = input => {
    const value = input.value.trim().normalize('NFKC')
    if (!/^\d{1,6}([.,]\d{1,2})?$/.test(value)) return null
    const [euros,part=''] = value.split(/[.,]/)
    return Number(euros)*100 + Number(part.padEnd(2,'0'))
  }
  const update = () => {
    const vals = fields.map(parse)
    const [rent,dep,due,fees,cash] = vals
    const invalid = vals.map(x => x===null)
    if (rent===0) invalid[0] = true
    if (due!==null && dep!==null && due>dep) invalid[2] = true
    fields.forEach((f,i) => {
      f.setAttribute('aria-invalid',String(invalid[i]))
      if (invalid[i]) f.setAttribute('aria-describedby','err')
      else f.removeAttribute('aria-describedby')
    })
    const bad = invalid.some(Boolean)
    show('err',bad ? ui.error : '')
    el('outputs').hidden = bad
    if (bad) {
      for (const key of ['total-val','later-val','now-val','balance-label','balance']) text(key,'')
      return
    }
    const now = rent+due+fees, diff = cash-now
    const kind = diff>0 ? 'left' : diff<0 ? 'short' : 'exact'
    text('total-val',euro(rent+dep))
    text('later-val',euro(dep-due))
    text('now-val',euro(now))
    text('balance-label',ui[kind])
    text('balance',euro(Math.abs(diff)))
    el('balance').parentElement.dataset.kind = kind
  }
  fields.forEach(f => f.addEventListener('input',update))
  el('clear').addEventListener('click',()=>{
    fields.forEach(f => { f.value = '' })
    update()
    fields[0].focus()
  })
  el('restore').addEventListener('click',()=>{
    fields.forEach(f => { f.value = f.defaultValue })
    update()
  })
  update()
})()
