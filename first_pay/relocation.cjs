// Run without a network. No private inputs or clipboard operations.
'use strict'
const {readFileSync}=require('node:fs'),path=require('node:path')
const assert=require('node:assert/strict')
const {JSDOM,VirtualConsole}=require('jsdom'),axe=require('axe-core')
const {parseAmount}=require('./calendar.js')
const folder=path.resolve(__dirname,'../docs/first-pay')
const read=p=>readFileSync(path.join(folder,p),'utf8')
const host='https://jason-shen2.github.io/catcasa-rental-data/'
const examples={
  fa:['de','2027-04-01',2300,2660,100,'pay-date','2027-03-31',1920],
  ar:['fr','2027-10-01',925,1050,25,'rent-value','٤١٠',995],
  tr:['de','2027-02-05',1375,1575,75,'employer-date','2027-03-06',1575],
  vi:['ja','2027-03-25',233600,251600,8600,'employer-date','2027-04-05',251600]
}
const contexts=[],failures=[]
const letters='٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹'
const number=s=>Number(s.replace(/[٠-٩۰-۹]/g,c=>String(letters.indexOf(c)%10)).replace(/[^0-9]/g,''))
const amounts=[['۱۲۳٫۴۵',12345],['٠٫٠١',1],['0,۷',70],['۹۹۹۹۹۹۹۹۹۹۹۹٫۹۹',99999999999999],['۳٥',3500]]
const excluded=['-۳','۱۵٬۰۰۰','١٫٠٠٠','٢،٤٠','۱۲/۵','١..٨','١٬٦','\u202E۱۲','۱۴۵۰٫','四','۱ ۰۰۰','۱۲٫۳.۲','۳٫۲٫۵']
for(const [v,expected] of amounts)assert.equal(parseAmount(v,'EUR'),expected)
for(const x of excluded)assert.equal(parseAmount(x,'EUR'),null)
for(const unit of ['JPY','IDR','KRW']){
  assert.equal(parseAmount('۴۰۰',unit),400)
  assert.equal(parseAmount('٣٤٫٥',unit),null)
}
async function check(k,stage) {
  const errors=new VirtualConsole()
  errors.on('jsdomError',e=>failures.push(e.message))
  const dir=k+'/'
  const url=host+'first-pay/'+dir
  const w=new JSDOM(read(dir+'index.html'),{url,pretendToBeVisual:true,runScripts:'outside-only',virtualConsole:errors}).window
  const d=w.document
  const el=s=>d.getElementById(s)
  const input=(id,value)=>{el(id).value=value;el(id).dispatchEvent(new w.Event('input',{bubbles:true}))}
  const [language,date,initial,late,gap,key,v,after]=examples[k]
  const style=d.createElement('style');style.textContent=read('calendar.css');d.head.append(style)
  const isRTL=k==='ar'||k==='fa'
  assert.equal(d.documentElement.dir,isRTL?'rtl':'')
  assert.equal(el('translation').lang,language)
  assert.equal(el('translation').dir,'ltr')
  assert.equal(d.querySelectorAll('link[hreflang]').length,17)
  assert.equal(d.querySelectorAll('header a[hreflang]').length,16)
  const links=Array.from(d.querySelectorAll('a')).filter(a=>a.href.startsWith(host))
  for(const a of links){
    const p=a.href.slice(host.length).split('#')[0]
    if(!p)continue
    assert.ok(readFileSync(path.join(folder,'..',p,p.endsWith('/')?'index.html':'' )).length>0)
  }
  if(k==='vi')assert.ok(read('../japan-rent/vi/index.html').includes('href="'+url+'"'))
  const picked=()=>number(el('result-peak').textContent)
  assert.equal(el('when').textContent,date)
  assert.deepEqual([picked(),number(el('result-late').textContent),number(el('result-gap').textContent)],[initial,late,gap])
  if(stage!=='static'){
    let copied=[]
    Object.defineProperty(w.navigator,'clipboard',{value:{writeText:async s=>copied.push(s)}})
    w.fetch=()=>{throw Error('Network request')}
    w.eval(read('calendar.js'))
    assert.equal(picked(),initial)
    assert.equal(el('copy-local').hidden,false)
    if(isRTL) {
      for(const selector of ['input','select','#when','td b','.summary strong','tbody th']){
        assert.equal(w.getComputedStyle(d.querySelector(selector)).direction,'ltr')
      }
    }
    input(key,v)
    assert.equal(picked(),after)
    assert.ok(!el('print').disabled)
    input('cash','123456')
    el('copy-local').click()
    await new Promise(ok=>setImmediate(ok))
    assert.deepEqual(copied,[el('translation').textContent])
    assert.ok(!copied[0].includes('123456')&&!copied[0].includes('2027-'))
    assert.equal(el('copied-local').hidden,false)
    assert.equal(el('copied').hidden,true)
    assert.equal(w.location.href,url)
    if(stage==='invalid'){
      input('cash','۱٬۲۰۰')
      assert.equal(el('cash').getAttribute('aria-invalid'),'true')
      assert.ok(el('results').hidden && el('daily').hidden && el('print').disabled)
    }
  }
  w.eval(axe.source)
  const checks=await w.axe.run(d,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']},
                          rules:{'color-contrast':{enabled:false}}})
  for(const r of checks.violations)failures.push([k,stage,r.id,r.nodes[0].target])
  contexts.push({k,stage,passes:checks.passes.length})
  w.close()
}
;(async()=>{
 for(const k of Object.keys(examples))for(const stage of ['static','updated','invalid'])await check(k,stage)
 console.log(JSON.stringify({contexts,failures,valid:amounts.length+3,rejected:excluded.length+3},null,2))
 assert.deepEqual(failures,[])
})().catch(error=>{console.error(error);process.exitCode=1})
