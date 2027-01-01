// Install jsdom 26 and axe-core 4 outside docs. All checks use local files.
const assert=require('node:assert/strict')
const {readFileSync}=require('node:fs')
const {join}=require('node:path')
const {JSDOM,VirtualConsole}=require('jsdom')
const axe=require('axe-core')
const here=join(__dirname,'docs')
const read=path=>readFileSync(join(here,path),'utf8')
const site='https://jason-shen2.github.io/catcasa-rental-data/'
const faults=[]
const stats={editions:0,events:0,changes:0,files:0,axe:0,labels:0,oldLinks:0,copy:0}
const setup=(file,hash)=>{
  const log=new VirtualConsole()
  log.on('jsdomError',e=>faults.push(e.message))
  const w=new JSDOM(read(file),{url:site+file+hash,virtualConsole:log,runScripts:'outside-only'}).window
  const d=w.document
  const text=el=>el.textContent.trim()
  const sections=[...d.querySelectorAll('.qw')]
  const raw=sections.map(s=>text(s.querySelector('[data-totals]')))
  assert(sections.every(s=>!s.hidden))
  assert(sections.every(s=>[...s.querySelectorAll('input')].every(x=>x.disabled)))
  for(const link of d.querySelectorAll('link[rel=stylesheet]')){
    const tag=d.createElement('style')
    tag.textContent=read(link.getAttribute('href'))
    d.head.append(tag)
  }
  const output=[]
  w.URL.createObjectURL=blob=>{output.push(blob);return 'blob:test'}
  w.URL.revokeObjectURL=()=>{}
  w.HTMLAnchorElement.prototype.click=function(){
    assert.match(this.download,/^catcasa-(annual|moving)-[a-z]{2}\.csv$/)
  }
  w.fetch=()=>{throw Error('Unexpected network access')}
  assert.equal(w.localStorage.length,0)
  for(const script of d.querySelectorAll('script[src]'))w.eval(read(script.getAttribute('src')))
  assert.deepEqual(sections.map(s=>text(s.querySelector('[data-totals]'))),raw)
  const active=()=>{
    const shown=sections.filter(s=>!s.hidden)
    assert.equal(shown.length,1)
    return shown[0]
  }
  const get=sel=>active().querySelector(sel)
  const change=(k,value)=>{
    const input=get('[data-field="'+k+'"]')
    assert(!input.disabled)
    input.value=value
    input.dispatchEvent(new w.Event('input',{bubbles:true}))
    stats.changes++
  }
  const go=k=>{
    w.history.replaceState(null,'','#'+k)
    w.dispatchEvent(new w.HashChangeEvent('hashchange'))
    stats.events++
  }
  const csv=async()=>{
    get('[data-export]').click()
    const b=output.at(-1)
    const content=await new Promise(resolve=>{
      const reader=new w.FileReader()
      reader.onload=()=>resolve(reader.result)
      reader.readAsText(b)
    })
    const [header,...body]=content.trim().split('\r\n')
    assert.equal(header,'basis,group,field,value,unit')
    const out={}
    for(const line of body){
      const [basis,group,k,v,unit]=line.split(',')
      assert(['user_scenario_v2','fictional_example_v2'].includes(basis))
      assert(['input','calculated'].includes(group))
      assert(['EUR','nights','iso_date'].includes(unit))
      assert(!/^[=+@]/.test(v))
      out[group+'.'+k]=v
      out.basis=basis
    }
    stats.files++
    return out
  }
  return {w,d,text,get,active,change,go,csv}
}
async function verify(file,key){
  const seasonal=file.startsWith('ostuni')
  const {w,d,text,get,active,change,go,csv}=setup(file,'#'+key)
  assert.equal(active().id,key)
  assert.equal(get('h1').textContent+' · CatCasa Rental Data',d.title)
  assert.equal(get('.qw-old').hidden,true)
  assert(!get('[data-totals]').hidden)
  for(const field of active().querySelectorAll('input')){
    assert.equal(field.labels.length,1)
    assert.equal(field.labels[0].htmlFor,field.id)
    stats.labels++
  }
  const copy=get('[data-copy]')
  let copied=''
  Object.defineProperty(w.navigator,'clipboard',{value:{writeText:async str=>{copied=str}}})
  copy.click()
  await Promise.resolve()
  assert.equal(copied,text(get('[data-question]')))
  assert.equal(get('[data-question]').lang,seasonal?'it':'es')
  stats.copy++
  let out=await csv()
  assert.equal(out.basis,'fictional_example_v2')
  assert.equal(out['calculated.gap'],seasonal?'174.00':'22.00')
  assert.equal(out['calculated.cap'],seasonal?'944.50':'38.75')
  const source=seasonal?'m1':'nightly'
  for(const bad of ['-1','+5','=3','0x23','1e4','1,000.00','1.002','1.50.3','', '1000000']){
    change(source,bad)
    assert(get('[data-totals]').hidden&&get('[data-export]').disabled&&get('[data-print]').disabled)
    const invalid=get('[aria-invalid]')
    assert.equal(invalid.dataset.field,source)
    const msg=invalid.nextElementSibling
    assert(!msg.hidden && msg.textContent===get('[data-saving]').textContent)
    assert(invalid.getAttribute('aria-describedby').split(' ').includes(msg.id))
  }
  for(const good of ['0','1.2','8,07','999999.99','17,01']){
    change(source,good)
    assert(!get('[data-totals]').hidden)
    assert(!active().querySelector('[aria-invalid],.qw-error:not([hidden])'))
  }
  assert.equal(w.location.hash,'#'+key)
  go(key==='en'?'it':'en')
  assert.equal(get('[data-field="'+source+'"]').value,'17,01')
  go('fields-'+key)
  assert.equal(active().id,key)
  assert.equal(get('[data-field="'+source+'"]').value,'17,01')
  get('[data-reset]').click()
  const messages=JSON.parse(active().dataset.ui)
  if(seasonal){
    for(const n of [-1,4.5,32,100]){
      change('extra',String(n))
      assert(get('[data-totals]').hidden)
    }
    assert.equal(get('[data-saving]').textContent,messages.nightError)
    change('extra','2')
    change('fixed','944,50')
    assert.equal(text(get('[data-saving]')),messages.equal)
    change('fixed','944.51')
    out=await csv()
    assert.equal(out['calculated.gap'],'-0.12')
    assert.equal(out['calculated.dayA'],'1320.00')
    change('extra','31')
    change('nightB','999999.99')
    assert.equal(text(get('[data-out=cap]')),messages.impossible)
    change('nightB','0')
    change('extra','0')
    out=await csv()
    assert.equal(out['calculated.cap'],'941.66')
    assert.equal(out['calculated.paidA'],'11900.00')
    for(let i=1;i<=12;i++)change('m'+i,'0')
    change('fixed','0')
    assert.equal(text(get('[data-saving]')),messages.equal)
    assert.equal(get('.qw-annual i').style.bottom,'0%')
  }else{
    change('nightly','38,75')
    assert.equal(text(get('[data-saving]')),messages.equal)
    change('nightly','38.76')
    out=await csv()
    assert.equal(out['calculated.gap'],'-0.08')
    change('once','341')
    assert.equal(text(get('[data-out=cap]')),messages.impossible)
    assert.equal((await csv())['calculated.cap'],'not_feasible')
    for(const day of ['2027-05-04','2027-05-03','2027-07-01','2027-02-29','']){
      change('startB',day)
      assert(get('[data-totals]').hidden)
    }
    for(const [a,b,exit,n]of [
      ['2027-03-27','2027-03-29','2027-04-01',2],
      ['2027-10-30','2027-11-01','2027-12-09',2],
      ['2028-02-28','2028-03-01','2028-03-03',2],
      ['2027-12-31','2028-01-01','2028-02-01',1]]){
      change('startA',a);change('startB',b);change('end',exit)
      assert(!get('[data-totals]').hidden)
      assert(!get('.qw-dates').hidden)
      assert.equal(text(get('[data-out=nights]')),String(n))
      assert.equal(get('[data-field=rentB]').value,'1170')
    }
    go(key+'/15-16-80')
    assert(!get('.qw-old').hidden)
    assert.equal(get('[data-field=startB]').value,'2028-01-01')
    stats.oldLinks++
  }
  assert.equal((await csv()).basis,'user_scenario_v2')
  go(key)
  get('[data-reset]').click()
  assert.equal((await csv()).basis,'fictional_example_v2')
  assert.equal(w.localStorage.length+w.sessionStorage.length,0)
  assert.equal(w.location.hash,'#'+key)
  w.eval(axe.source)
  const report=await w.axe.run(d,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa']},
    rules:{'color-contrast':{enabled:false}}})
  if(report.violations.length)throw Error(JSON.stringify(report.violations.map(x=>[x.id,x.nodes.slice(0,1).map(y=>y.target)])))
  stats.axe++
  stats.editions++
  w.close()
}
;(async()=>{
  for(const [f,langs]of [['ostuni-affitto-annuale.html',['it','en','zh']],['valencia-affitto-maggio.html',['it','es','en','zh']]]){
    for(const l of langs)await verify(f,l)
  }
  assert.deepEqual(faults,[])
  console.log(JSON.stringify(stats))
})().catch(e=>{console.error(e.stack);process.exitCode=1})
