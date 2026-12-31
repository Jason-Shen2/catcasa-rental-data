const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict')
const {JSDOM,VirtualConsole}=require('jsdom'),axe=require('axe-core')
const base=path.resolve(__dirname,'../docs/campus-rooms')
const read=file=>fs.readFileSync(path.join(base,file),'utf8')
const errors=[],report=[]
async function run(k,hash) {
 const events=new VirtualConsole();events.on('jsdomError',e=>errors.push(e.message))
 const p=k==='en'?'':k+'/'
 const w=new JSDOM(read(p+'index.html'),{url:'https://jason-shen2.github.io/catcasa-rental-data/campus-rooms/'+p+hash,
      virtualConsole:events,runScripts:'outside-only',pretendToBeVisual:true}).window
 const style=w.document.createElement('style')
 style.textContent=read('rooms.css')
 w.document.head.append(style)
 if(hash)w.eval(read('rooms.js'))
 if(hash==='#solbosch-500'){
   w.document.querySelector('#solbosch .copy').click();await new Promise(resolve=>setImmediate(resolve))
 }
 w.eval(axe.source)
 const result=await w.axe.run(w.document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']},rules:{'color-contrast':{enabled:false}}})
 const flags=result.violations.map(v=>[v.id,v.nodes.length,v.nodes[0].target,v.nodes[0].failureSummary?.slice(0,120)])
 if(flags.length&&report.length===0)console.error(flags)
 report.push({k,hash,passes:result.passes.length,flags})
 w.close()
}
;(async()=>{
 for(const k of 'en de fr it es pt zh'.split(' ')){
   for(const h of ['','#lyon-700','#solbosch-500'])await run(k,h)
   if(report.some(r=>r.flags.length))break
 }
 const flags=report.filter(r=>r.flags.length)
 console.log(JSON.stringify({runs:report.length,errors,flags,passes:report.map(r=>r.passes)},null,2))
 assert.deepEqual(errors,[])
 assert.equal(flags.length,0)
 assert.equal(report.length,21)
})().catch(e=>{console.error(e);process.exitCode=1})
