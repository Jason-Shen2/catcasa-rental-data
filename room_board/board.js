// No form submission or persistence. Only the named examples have deep links.
(() => {
  'use strict'
  const get = id => document.getElementById(id)
  const {w, cases, money, csv} = JSON.parse(get('data').textContent)
  const dot = /^(en|ja|zh)/.test(document.documentElement.lang)
  const unit = c => c === 'JPY' ? 1 : 100
  const decimal = (n, c) => unit(c) === 1 ? String(n) : (n/100).toFixed(2)
  const local = (n, c) => decimal(n,c).replace('.', dot ? '.' : ',')
  const amount = (n,c) => c+'\u00a0'+local(n,c)
  const set = (id,v) => {get(id).textContent = v}
  const fields = ['weeks','months',...money]
  const preset = key => Object.prototype.hasOwnProperty.call(cases,key)
  function read (id,c) {
    const val = get(id).value.trim()
    if (id === 'weeks' || id === 'months') {
      const max = id === 'weeks' ? 104 : 24
      return /^[0-9]{1,3}$/.test(val) && Number(val) >= 1 && Number(val) <= max ? Number(val) : null
    }
    if (unit(c) === 1) return /^[0-9]{1,7}$/.test(val) ? Number(val) : null
    if (!/^[0-9]{1,7}([.,][0-9]{1,2})?$/.test(val)) return null
    const [a,b=''] = val.split(/[.,]/)
    const n = Number(a)*100+Number(b.padEnd(2,'0'))
    return n <= 999999900 ? n : null
  }
  let source = 'generic'
  function compute () {
    const c = get('currency').value
    const x = {currency:c}
    let ok = true
    for (const id of fields) {
      x[id] = read(id,c)
      if (id==='kept' && x.package!==null && x.kept>x.package) x.kept=null
      if (x[id]===null) {
        ok=false
        get(id).setAttribute('aria-invalid','true')
        get(id).setAttribute('aria-errormessage','error')
      } else {
        get(id).removeAttribute('aria-invalid')
        get(id).removeAttribute('aria-errormessage')
      }
    }
    const scenario = source
    const edited = Object.keys(x).some(k => x[k] !== cases[scenario][k])
    get('scenario').value = edited ? 'custom' : source
    get('example-note').hidden = edited
    get('error').hidden = ok
    get('result').hidden = !ok
    get('save').disabled = !ok
    get('retain').disabled = x.package === null
    set('units',w[unit(c)===1 ? 'yen' : 'decimal'])
    for (const id of money) get(id).inputMode=unit(c)===1 ? 'numeric' : 'decimal'
    if (!ok) return null
    const a = [x.package,x.weeks*x.afood,x.aextra]
    const b = [x.kept+x.months*x.monthly,x.weeks*x.bfood,x.bextra]
    const sum = arr => arr.reduce((u,v)=>u+v,0)
    const A=sum(a), B=sum(b), delta=A-B
    const before=x.kept+b[1]+b[2]
    const limit=A<before ? null : Math.floor((A-before)/x.months)
    const fmt = n => amount(n,c)
    ;[...a,A].forEach((n,i)=>set('a'+i,fmt(n)))
    ;[...b,B].forEach((n,i)=>set('b'+i,fmt(n)))
    set('before',fmt(before))
    set('ceiling',limit===null ? w.impossible : fmt(limit))
    get('ceiling').classList.toggle('long',limit===null || String(limit).length>8)
    set('reason',limit===null ? w.impossibleWhy : w.threshold)
    get('floor').hidden=limit===null
    set('verdict',delta===0 ? w.even : (delta>0 ? w.left : w.right)+' '+fmt(Math.abs(delta)))
    return [edited ? 'custom' : scenario,c,x.weeks,x.months,
      ...money.map(id=>decimal(x[id],c)),decimal(A,c),decimal(B,c),decimal(delta,c),
      limit===null?'':decimal(limit,c)]
  }
  function setup (id) {
    if (!preset(id)) return
    source=id
    const e = cases[id]
    get('scenario').value=id
    get('currency').value=e.currency
    for (const field of fields) {
      get(field).value = money.includes(field) ? local(e[field],e.currency) : String(e[field])
    }
    set('example-note',w[id+'Note'])
    compute()
  }
  function show () {
    const compare = get('compare')
    compare.focus({preventScroll:true})
    compare.scrollIntoView({block:'start'})
  }
  get('scenario').addEventListener('change',()=>setup(get('scenario').value))
  get('currency').addEventListener('change',()=>{
    for (const field of money) get(field).value=''
    compute()
  })
  get('retain').addEventListener('click',()=>{
    get('kept').value=get('package').value
    compute()
  })
  for (const field of fields) get(field).addEventListener('input',compute)
  for (const b of document.querySelectorAll('[data-apply]')) {
    b.hidden=false
    b.addEventListener('click',()=>{setup(b.dataset.apply);show()})
  }
  get('reset').addEventListener('click',()=>{setup('generic');show()})
  get('print').addEventListener('click',()=>{if(compute()) window.print()})
  get('save').addEventListener('click',()=>{
    const row=compute()
    if (!row) return
    const blob = new Blob([csv+'\r\n'+row.join(',')+'\r\n'],{type:'text/csv;charset=utf-8'})
    const a=document.createElement('a')
    const href=URL.createObjectURL(blob)
    a.href=href
    a.download='catcasa-room-board.csv'
    document.body.append(a)
    a.click()
    a.remove()
    setTimeout(()=>URL.revokeObjectURL(href),2000)
  })
  setup(preset(location.hash.slice(1)) ? location.hash.slice(1) : 'generic')
  get('fields').disabled=false
  for (const element of document.querySelectorAll('.actions')) element.hidden=false
})()
