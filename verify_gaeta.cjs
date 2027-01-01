// jsdom 26 and axe-core 4. All example inputs and output files stay in memory.
const fs=require('node:fs')
const assert=require('node:assert/strict')
const path=require('node:path')
const {JSDOM,VirtualConsole}=require('jsdom')
const axe=require('axe-core')
const read=k=>fs.readFileSync(path.join(__dirname,'docs/gaeta',k),'utf8')
const site='https://jason-shen2.github.io/catcasa-rental-data/gaeta/'
const original=[690,690,740,790,950,1250,1680,1900,1070,820,730,740].map(v=>v*100)
const days=[31,28,31,30,31,30,31,31,30,31,30,31]
const sum=arr=>arr.reduce((a,b)=>a+b,0)
const day=i=>new Date(Date.UTC(2027,0,1+i)).toISOString().slice(0,10)
const edge=m=>day(sum(days.slice(0,m)))
const number=v=>Math.round(parseFloat(v)*100)
const report={languages:0,intervals:0,rows:0,downloads:0,invalid:0,limits:0,axe:0,edited:0}
async function run(file,lang){
 const console=new VirtualConsole()
 const errors=[]
 console.on('jsdomError',e=>errors.push(e.message))
 const w=new JSDOM(read(file||'index.html'),{url:site+file,runScripts:'outside-only',virtualConsole:console}).window
 const doc=w.document
 const one=(s,root=doc)=>root.querySelector(s)
 const many=(s,root=doc)=>Array.from(root.querySelectorAll(s))
 const id=k=>doc.getElementById(k)
 const trigger=(el,type='change')=>el.dispatchEvent(new w.Event(type,{bubbles:true}))
 const assign=(name,v,type)=>{id(name).value=String(v);trigger(id(name),type)}
 const words=JSON.parse(id('labels').textContent)
 const rows=()=>many('#periods tr')
 const matches=()=>rows().filter(tr=>tr.classList.contains('fits'))
 const visible=()=>rows().filter(tr=>!tr.hidden)
 const fitText=id('result').textContent
 assert.equal(lang,doc.documentElement.lang)
 assert.equal(site+file,one('[rel=canonical]').href)
 assert.equal(many('h1').length,1)
 assert.equal(many('link[hreflang]').length,4)
 assert.equal(new Set(many('[id]').map(x=>x.id)).size,many('[id]').length)
 assert.equal(many('input,select').filter(x=>!x.labels?.length).length,0)
 assert.equal(id('need').disabled,true)
 assert.equal(rows().length,10)
 assert.equal(matches().length,2)
 assert.equal(one('tr[aria-current]').rowIndex,6)
 assert.ok(visible().every((row,i)=>row.querySelector('small').textContent.startsWith(String(sum(days.slice(i,i+3))))))
 assert.ok(!/spacest|189928/i.test(doc.documentElement.outerHTML))
 const schema=JSON.parse(one('script[type="application/ld+json"]').textContent)
 assert.equal(schema.datePublished,'2026-12-18')
 assert.equal(schema.dateModified,'2027-01-01')
 assert.equal(schema.url,site+file)
 assert.equal(schema.mainEntity.url,schema.url)
 const initialCSV=read('periods.csv').trim().split('\n').slice(1).map(row=>row.split(','))
 let latest='',clicked=0
 w.URL.createObjectURL=blob=>{latest=blob.input;return 'blob:demo'}
 w.URL.revokeObjectURL=()=>{}
 w.Blob=class {constructor(parts){this.input=parts.join('')}}
 w.HTMLAnchorElement.prototype.click=function(){assert.match(this.download,/^rent-2027-\d\d-to-2027-\d\d\.csv$/);clicked++}
 w.fetch=()=>{throw new Error('Unexpected network activity')}
 function csv(){
   const old=clicked
   id('save').click()
   assert.equal(clicked,old+1)
   report.downloads++
   const [header,...body]=latest.trim().split('\r\n')
   const cols=header.split(',')
   assert.equal(cols.length,14)
   return body.map(row=>Object.fromEntries(row.split(',').map((v,i)=>[cols[i],v])))
 }
 w.eval(read('calendar.js'))
 assert(!id('need').disabled && !id('strict').parentElement.hidden)
 assert.equal(id('result').textContent,fitText)
 w.eval(axe.source)
 const assessment=await w.axe.run({runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa']},rules:{'color-contrast':{enabled:false}}})
 assert.deepEqual(Array.from(assessment.violations,x=>x.id+' '+x.nodes[0].target),[])
 report.axe++
 for(let i=0;i<12;i++){
   assign('start',i)
   for(let j=i;j<12;j++){
      assign('end',j)
      const list=csv()
      const reference=sum(original.slice(i,j+1))
      assert.equal(rows().length,12-j+i)
      assert.equal(rows().length,list.length)
      assert.equal(list[i].selected,'1')
      assert.equal(one('tr[aria-current]').rowIndex,i+1)
      assert.ok(!id('comparison').hidden)
      list.forEach((r,k)=>{
        const exit=k+j-i+1
        const cost=sum(original.slice(k,exit))
        const ok=k<=5 && exit>=7
        assert.equal(number(r.rent_eur),cost)
        assert.equal(number(r.flat_eur),(j-i+1)*100000)
        assert.equal(number(r.rent_minus_selected_eur),cost-reference)
        assert.equal(r.fits,ok?'1':'0')
        assert.equal(r.basis,'fictional_example_v2')
        assert.equal(+r.nights,sum(days.slice(k,exit)))
        assert.equal(r.checkout_exclusive,edge(exit))
        assert.equal(r.need_from,'2027-06-20')
        assert.equal(r.need_until_exclusive,'2027-08-01')
        assert.equal(rows()[k].className,ok?'fits':'misses')
        const record=initialCSV.find(([,a,b])=>a===r.first_month&&b===r.last_month)
        assert.equal(+record[5],cost/100)
        assert.equal(record[11],r.fits)
        report.rows++
      })
      report.intervals++
   }
 }
 id('reset').click()
 id('strict').checked=true
 trigger(id('strict'))
 assert.equal(visible().length,2)
 assert.equal(csv().length,10)
 assign('leave','2027-08-02','input')
 assert.equal(visible().length,1)
 assert.equal(visible()[0].rowIndex,6)
 assign('start',4)
 assign('end',6)
 assert(id('result').textContent.includes(words.chosenNo))
 assert.equal(one('tr[aria-current]').hidden,true)
 assign('end',4)
 assert(id('comparison').hidden && id('result').textContent===words.none)
 assert.equal(csv().filter(x=>+x.fits).length,0)
 assign('start',11)
 assert.equal(id('end').value,'11')
 assign('arrive','2027-12-31')
 assign('leave','2028-01-01')
 assert.equal(visible()[0].rowIndex,12)
 assert.equal(csv()[11].fits,'1')
 for(const [name,v] of [['leave','2028-01-02'],['arrive','2027-02-29'],['arrive','2026-12-31'],['leave','2027-06-20'],['leave','2027-04-21'],['leave','']]){
   id('reset').click()
   assign(name,v)
   assert(id('comparison').hidden && id('save').disabled && id('print').disabled)
   assert.equal(id(name).getAttribute('aria-invalid'),'true')
   assert.equal(id('result').textContent,words.rangeError)
   report.invalid++
 }
 for(const v of ['1e5','+1','-1','1.123','1000000','3,123.99','=SUM(X2)','']){
    id('reset').click()
    assign('r3',v,'input')
    assert(id('comparison').hidden && id('save').disabled && id('totals').hidden)
    assert.equal(id('r3').getAttribute('aria-invalid'),'true')
    report.invalid++
 }
 id('reset').click()
 for(const [v,cents] of [['0',0],['999999.99',99999999],['7,09',709],['0.1',10],['10.00',1000]]){
   for(let k=0;k<12;k++)assign('r'+k,v,'input')
   assert.equal(csv().filter(x=>x.basis==='user_scenario_v2' && number(x.rent_eur)===cents*3).length,10)
   report.edited++
 }
 id('reset').click()
 for(let month=0;month<12;month++){
    assign('start',month)
    assign('end',month)
    assign('arrive',edge(month))
    assign('leave',edge(month+1))
    assert.equal(matches().length,1)
    if(month<11){
       assign('leave',day(sum(days.slice(0,month+1))+1))
       assert.equal(matches().length,0)
    }
    report.limits++
 }
 id('reset').click()
 assert.equal(id('result').textContent,fitText)
 assert.equal(w.location.href,site+file)
 assert(!w.localStorage.length && !w.sessionStorage.length && !doc.cookie)
 assert.deepEqual(errors,[])
 report.languages++
 w.close()
}
;(async()=>{
 for(const [f,l]of [['','it'],['en.html','en'],['zh.html','zh-Hans']])await run(f,l)
 console.log(JSON.stringify(report))
})().catch(e=>{console.error(e);process.exitCode=1})
