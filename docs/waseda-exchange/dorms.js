(() => {
  'use strict'
  const get = id => document.getElementById(id)
  const {prices,labels,diff}=JSON.parse(get('scenario').textContent)
  const cap=get('cap'), power=get('power')
  const lang=document.documentElement.lang
  const yen=n=>{
    const value=String(n).replace(/\B(?=(\d{3})+(?!\d))/g,lang==='fr'?'\u202f':lang==='it'?'.':',')
    return lang==='it'||lang==='fr'?value+'\u00a0¥':'¥'+value
  }
  const span=([a,b])=>a===b?yen(a):yen(a)+' – '+yen(b)
  const read=(node,min,max)=>{
    let token=node.value.normalize('NFKC').trim()
    // Accept pasted thousands separators only in the page's own notation.
    if(lang==='fr' && /^[1-9]\d{0,2}( \d{3})+$/.test(token))token=token.replace(/ /g,'')
    if(lang==='it' && /^[1-9]\d{0,2}(\.\d{3})+$/.test(token))token=token.replace(/\./g,'')
    if(lang!=='it' && lang!=='fr' && /^[1-9]\d{0,2}(,\d{3})+$/.test(token))token=token.replace(/,/g,'')
    const n=Number(token)
    const ok=/^[0-9]+$/.test(token)&&Number.isSafeInteger(n)&&n>=min&&n<=max
    node.setAttribute('aria-invalid', String(!ok))
    return ok?n:null
  }
  const show=(scope,key,value)=>{
    for(const part of scope.querySelectorAll('[data-value="'+key+'"]')){
      if(part.textContent!==value)part.textContent=value
    }
  }
  function refresh(){
    const limit=read(cap,1,999999)
    const electric=read(power,0,99999)
    const invalid=limit===null || electric===null
    get('invalid').hidden=!invalid
    for(const id of ['results','fees'])get(id).hidden=invalid
    if(invalid)return
    show(document,'cap',yen(limit))
    show(document,'electricity',yen(electric))
    const counts={under:0,partial:0,over:0}
    const rows=[]
    for(const hall of document.querySelectorAll('.hall')){
      let max=0
      for(const row of hall.querySelectorAll('.price')){
        const k=row.dataset.code
        const p=prices[k]
        const other=p.linen+p.fire+(p.registration||0)+(p.cleaning||0)
        const charge=p.utilities+(p.service||0)+(p.power?electric:0)
        const m=p.rent.map(x=>x+charge)
        const [lo,hi]=m
        max=Math.max(max,hi)
        const cat=hi<=limit?'under':lo<=limit?'partial':'over'
        counts[cat]++
        row.dataset.state=cat
        row.querySelector('.state').textContent=labels[cat==='under'?2:cat==='partial'?3:4]
        for(const section of document.querySelectorAll('[data-code="'+k+'"]')){
          show(section,'monthly',span(m))
          show(section,'four',span(m.map(x=>4*x+other)))
        }
        rows.push({lo,hi,band:row.querySelector('.meter i')})
      }
      hall.querySelector('.maximum b').textContent=yen(max)
      hall.querySelector('.margin').textContent=max===limit?diff[3]:
         diff[max<limit?1:2]+' '+yen(Math.abs(limit-max))
    }
    const scale=Math.max(120000,limit,...rows.map(r=>r.hi))
    const pct=n=>(n/scale*100).toFixed(6)+'%'
    get('results').style.setProperty('--limit',pct(limit))
    for (const {band,lo,hi} of rows){
      band.style.left=pct(lo)
      band.style.width=pct(hi-lo)
    }
    for(const [category,count] of Object.entries(counts))show(get('results'),category,String(count))
  }
  for(const input of [cap,power])input.addEventListener('input',refresh)
  get('reset').addEventListener('click',()=>{
    cap.value=cap.defaultValue
    power.value=power.defaultValue
    refresh()
  })
  window.addEventListener('pageshow',refresh)
  refresh()
  document.querySelector('.inputs').hidden=false
})()
