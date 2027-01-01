// No network, storage or URL serialization of quotes. The fragment selects a translation.
(() => {
  'use strict'
  const root=document.querySelector('[data-workbook]')
  if (!root || !root.workbook) return
  const entries=Array.from(root.querySelectorAll('.qw'))
  const byId=new Map(entries.map(s=>[s.id,s]))
  const controls=section=>Array.from(section.querySelectorAll('input[data-field]'))
  const map=new Map()
  const counts=['stayA','stayB','nights','extra']
  const dates=['startA','startB','end']
  const {compute,paint}=root.workbook
  const valueOf=(key,raw)=>{
    const text=raw.trim()
    if(dates.includes(key)){
      if(!/^\d{4}-\d{2}-\d{2}$/.test(text)||text<'1900-01-01'||text>'2100-12-31')return null
      const day=new Date(text+'T00:00:00Z')
      return Number.isFinite(+day)&&day.toISOString().startsWith(text) ? text : null
    }
    if(key==='extra')return /^\d{1,2}$/.test(text)&&Number(text)<=31 ? Number(text) : null
    const m=/^(\d{1,6})(?:[.,](\d{1,2}))?$/.exec(text)
    return m ? 100*Number(m[1])+Number((m[2]||'').padEnd(2,'0')) : null
  }
  function totals(v){
    const out=compute(v)
    if(!out)return null
    const totalA=out.rentA+out.extraA, totalB=out.rentB+out.extraB
    return {...out,depositA:v.depositA,depositB:v.depositB,totalA,totalB,
      paidA:totalA+v.depositA,paidB:totalB+v.depositB,gap:totalA-totalB}
  }
  function money(n,key){
    const eu=key==='it'||key==='es'
    const digits=String(Math.floor(n/100)).replace(/\B(?=(\d{3})+(?!\d))/g,eu?'.':',')
    const fraction=n%100 ? (eu?',':'.')+String(n%100).padStart(2,'0') : ''
    return eu ? digits+fraction+'\u00a0€' : '€'+digits+fraction
  }
  function collect(section){
    const fields=controls(section)
    const v={}
    let changed=false, moved=false
    fields.forEach(f=>{
      const k=f.dataset.field
      changed ||= f.value!==f.defaultValue
      moved ||= dates.includes(k)&&f.value!==f.defaultValue
      v[k]=valueOf(k,f.value)
      if(!f.hasAttribute('data-note'))f.dataset.note=f.getAttribute('aria-describedby')||''
    })
    const malformed=Object.values(v).includes(null)
    const out=malformed?null:totals(v)
    const words=map.get(section)
    let warning=''
    for(const f of fields){
      const k=f.dataset.field
      const error=f.nextElementSibling
      const reason=v[k]===null?(dates.includes(k)?words.dateError:k==='extra'?words.nightError:words.invalid):
          (!malformed&&!out&&dates.includes(k)?words.order:'')
      if(reason){
        warning ||= reason
        f.setAttribute('aria-invalid','true')
        f.setAttribute('aria-describedby',[f.dataset.note,error.id].filter(Boolean).join(' '))
      }else{
        f.removeAttribute('aria-invalid')
        if(f.dataset.note)f.setAttribute('aria-describedby',f.dataset.note)
        else f.removeAttribute('aria-describedby')
      }
      if(error.textContent!==reason)error.textContent=reason
      error.hidden=!reason
    }
    return {v,out,warning,changed,moved}
  }
  function refresh(s){
    const {v,out,warning,changed,moved}=collect(s)
    const words=map.get(s)
    const saving=s.querySelector('[data-saving]')
    s.querySelector('[data-kind]').textContent=changed?words.edits:words.model
    const warn=s.querySelector('.qw-dates')
    if(warn)warn.hidden=!moved
    s.querySelectorAll('[data-totals],.qw-cap,[data-chart],[data-range],.qw-badge').forEach(el=>el.hidden=!out)
    s.querySelectorAll('[data-print],[data-export]').forEach(el=>el.disabled=!out)
    s.classList.toggle('qw-invalid',!out)
    if(!out){
      saving.textContent=warning
      return
    }
    saving.textContent=out.gap===0?words.equal:words.save.replace('{plan}',out.gap>0?'B':'A').replace('{sum}',money(Math.abs(out.gap),s.id))
    for(const el of s.querySelectorAll('[data-out]')){
      const key=el.dataset.out, n=out[key]
      el.textContent=counts.includes(key)?String(n):n<0?words.impossible:money(n,s.id)
      el.classList.toggle('qw-no-rate',n<0)
    }
    paint(s,v,out)
  }
  function download(s){
    const {v,out,changed}=collect(s)
    if(!out)return
    const mode=changed?'user_scenario_v2':'fictional_example_v2'
    const rows=['basis,group,field,value,unit']
    for(const [group,values]of [['input',v],['calculated',out]]){
      for(const [key,n]of Object.entries(values)){
        const unit=dates.includes(key)?'iso_date':counts.includes(key)?'nights':'EUR'
        const amount=key==='cap'&&n<0?'not_feasible':unit==='EUR'?(n/100).toFixed(2):String(n)
        rows.push([mode,group,key,amount,unit].join(','))
      }
    }
    const file=new Blob([rows.join('\r\n')+'\r\n'],{type:'text/csv;charset=utf-8'})
    const url=URL.createObjectURL(file)
    const a=document.createElement('a')
    a.href=url
    a.download='catcasa-'+root.id+'-'+s.id+'.csv'
    document.body.append(a)
    a.click()
    a.remove()
    setTimeout(()=>URL.revokeObjectURL(url),2000)
  }
  for(const s of entries){
    const words=JSON.parse(s.dataset.ui)
    map.set(s,words)
    const fields=controls(s)
    fields.forEach(f=>{
      f.disabled=false
      f.addEventListener('input',()=>refresh(s))
      f.addEventListener('change',()=>refresh(s))
    })
    s.querySelectorAll('[data-active]').forEach(el=>el.hidden=false)
    s.querySelector('[data-reset]').addEventListener('click',()=>{
      for(const field of fields)field.value=field.defaultValue
      refresh(s)
      fields[0].focus()
    })
    s.querySelector('[data-print]').addEventListener('click',()=>window.print())
    s.querySelector('[data-export]').addEventListener('click',()=>download(s))
    s.querySelector('[data-copy]').addEventListener('click',async()=>{
      const note=s.querySelector('[data-confirm]')
      try {
        await navigator.clipboard.writeText(s.querySelector('[data-question]').textContent)
        note.textContent=words.copied
      }catch{note.textContent=words.copyError}
    })
  }
  let active
  function switchLanguage(){
    const [hash,older]=location.hash.slice(1).split('/')
    const id=hash.startsWith('fields-')?hash.slice(7):hash
    const target=byId.get(id)||entries[0]
    if(active&&active!==target){
      const values=new Map(controls(active).map(f=>[f.dataset.field,f.value]))
      controls(target).forEach(f=>f.value=values.get(f.dataset.field))
    }
    entries.forEach(s=>{s.hidden=s!==target})
    const h=target.querySelector('.qw-heading')
    if(h.tagName!=='H1') {
      const title=document.createElement('h1')
      title.id=h.id
      title.className=h.className
      title.textContent=h.textContent
      h.replaceWith(title)
    }
    root.lang=target.lang
    document.title=h.textContent+' · CatCasa Rental Data'
    target.querySelector('.qw-old').hidden=!older
    refresh(target)
    if(active&&target!==active){
      const focus=target.querySelector('[aria-current]')
      focus.focus({preventScroll:true})
      target.scrollIntoView?.({block:'start'})
    }
    active=target
  }
  switchLanguage()
  window.addEventListener('hashchange',switchLanguage)
})()
