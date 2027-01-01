/* All date and price calculations stay in the current document. */
(() => {
  'use strict'
  const el = key => document.getElementById(key)
  const config = JSON.parse(el('config').textContent)
  const texts = config.labels
  const stamps = ['start','end','key','check']
  const ids = [...stamps,'night','fee']
  const region = ({en:'en-GB',fr:'fr-BE',de:'de-DE','zh-Hans':'zh-CN',nl:'nl-BE'})[document.documentElement.lang]
  const localDate = new Intl.DateTimeFormat(region,{year:'numeric',month:'short',day:'numeric',timeZone:'UTC'})
  const euro = new Intl.NumberFormat(region,{style:'currency',currency:'EUR',minimumFractionDigits:0,maximumFractionDigits:2})
  const money = cents => euro.format(cents/100)
  const ms = 86400000
  const day = input => {
    if (!/^20\d\d-\d\d-\d\d$/.test(input)) return NaN
    const d = Date.parse(input+'T00:00:00Z')
    return Number.isFinite(d) && new Date(d).toISOString().slice(0,10)===input ? d/ms : NaN
  }
  const cost = input => {
    const value = input.trim().replace(',','.')
    if (!/^\d{1,4}(?:\.\d{1,2})?$/.test(value)) return NaN
    const [whole,decimal=''] = value.split('.')
    return Number(whole)*100 + Number(decimal.padEnd(2,'0'))
  }
  const stamp = n => localDate.format(new Date(n*ms))
  const range = (a,b) => stamp(a)+' → '+stamp(b)
  const current = () => config.cases.find(s=>s.id===el('school').value)
  const defaults = s => [...s.dates,String(config.night),String(config.fee)]
  function render() {
    const study = current()
    const base = defaults(study)
    const data = ids.map(key=>el(key).value)
    const values = data.map((v,i)=>i<4 ? day(v) : cost(v))
    const [a,b,c,d,rate,fee]=values
    el('caption').textContent = base.every((v,i)=>v===data[i]) ? texts.sample : texts.changed
    el('chosen').textContent=study.title
    el('notice').textContent=study.label
    el('data-link').href='#'+study.id
    const errors=values.map(v=>!Number.isFinite(v))
    if (a>=b) errors[0]=errors[1]=true
    if (c>=d) errors[2]=errors[3]=true
    ids.forEach((key,i)=>el(key).setAttribute('aria-invalid',String(errors[i])))
    el('outcome').hidden=errors.some(Boolean)
    el('error').hidden=!el('outcome').hidden
    el('print').disabled=el('outcome').hidden
    if (el('outcome').hidden) return
    const early=Math.max(0,Math.min(b,c)-a)
    const late=Math.max(0,b-Math.max(a,d))
    const all=b-a, covered=all-early-late
    const gaps=early+late, bookings=Number(early>0)+Number(late>0)
    const total=gaps*rate+bookings*fee
    for (const [key,v] of Object.entries({all,early,covered,late,gaps})) el(key).textContent=v
    el('price').textContent=money(total)
    el('bill').textContent=gaps+' × '+money(rate)+' + '+bookings+' × '+money(fee)
    document.querySelectorAll('.bar i').forEach((bar,i)=>{bar.style.width=[early,covered,late][i]/all*100+'%'})
    el('ranges').hidden=gaps===0
    el('early-gap').textContent=early?range(a,Math.min(b,c)):''
    el('late-gap').textContent=late?range(Math.max(a,d),b):''
    el('early-gap').hidden=!early
    el('late-gap').hidden=!late
    el('warning').textContent=!gaps ? texts.clear : (!covered ? texts.outside : '')
    el('warning').hidden=!!gaps&&!!covered
  }
  function select(study) {
    el('school').value=study.id
    const vals=defaults(study)
    ids.forEach((key,i)=>{el(key).value=vals[i]})
    render()
    document.querySelectorAll('nav a[hreflang]').forEach(a=>{a.hash=study.id})
  }
  function use(study) {
    select(study)
    try { history.replaceState(null,'','#'+study.id) } catch (_) {}
  }
  const initial = () => config.cases.find(s=>s.id===location.hash.slice(1))
  select(initial()||config.cases[0])
  ids.forEach(key=>el(key).addEventListener('input',render))
  el('reset').addEventListener('click',()=>select(current()))
  el('school').addEventListener('change',()=>use(current()))
  el('print').addEventListener('click',()=>window.print())
  for(const button of document.querySelectorAll('button[data-example]')){
    button.addEventListener('click',()=>{
      use(config.cases.find(x=>x.id===button.dataset.example))
      el('plan').focus({preventScroll:true})
      el('plan').scrollIntoView({block:'start'})
    })
    button.hidden=false
  }
  el('nojs').hidden=true
  document.querySelector('.fields').hidden=false
  window.addEventListener('hashchange',()=>{
    const s=initial()
    if (s && current()!==s) select(s)
  })
})()
