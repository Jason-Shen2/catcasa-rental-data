'use strict'
;(() => {
  // No requests, storage, location parameters, cookies or analytics.
  const form = document.querySelector('#quotes')
  if (!form || !window.Intl || !window.Intl.NumberFormat) return
  const jump = document.querySelector('#select-area')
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
  if(jump) {
    const go=document.getElementById('go')
    go.addEventListener('click',()=>{
      const target=document.getElementById(jump.value)
      if (!target||!target.classList.contains('area-row'))return
      location.hash=target.id
      target.focus()
    })
    jump.parentElement.hidden=false
    if(location.hash && [...jump.options].some(s=>'#'+s.value===location.hash))jump.value=location.hash.slice(1)
  }
})()
