// Semantic checks with axe-core and jsdom. Run separately from the interaction tests.
const { JSDOM, VirtualConsole } = require('jsdom')
const fs=require('node:fs'), path=require('node:path')
const assert=require('node:assert/strict')
const root=path.resolve(__dirname,'../docs/japan-rent')
const read=f=>fs.readFileSync(path.join(root,f),'utf8')
const options={rules:{'color-contrast':{enabled:false}},runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa','best-practice']}}
const origin='https://jason-shen2.github.io/catcasa-rental-data/japan-rent/'
const axe=require('axe-core')
const errors=[],report=[]
async function run(folder,mode){
  const channel=new VirtualConsole()
  channel.on('jsdomError',e=>errors.push(e.message))
  const w=new JSDOM(read(folder+'index.html'),{url:origin+folder,virtualConsole:channel,runScripts:'outside-only',pretendToBeVisual:true}).window
  try{
    const d=w.document
    if(mode!=='static')w.eval(read('japan.js'))
    if(mode==='invalid'){
      const entry=d.getElementById('extra')
      entry.value='999999'
      entry.dispatchEvent(new w.Event('input'))
    }
    if(mode==='languages')d.querySelector('details').open=true
    w.eval(axe.source)
    const r=await w.axe.run(d,options)
    const entry={tag:d.documentElement.lang,mode,passes:r.passes.length,incomplete:r.incomplete.map(x=>x.id),violations:r.violations.map(x=>[x.id,x.nodes.map(n=>n.target)])}
    report.push(entry)
    if(entry.violations.length)console.error(JSON.stringify(entry))
  }finally{w.close()}
}
;(async()=>{
  for(const name of fs.readdirSync(path.join(__dirname,'lang')).sort()){
    if(!name.endsWith('.json'))continue
    const tag=name.slice(0,-5),key=tag==='en'?'':tag+'/'
    for(const mode of ['static','active','languages','invalid'])await run(key,mode)
  }
  console.log(JSON.stringify({report,errors}))
  assert.equal(report.length,72)
  assert.deepEqual(errors,[])
  assert(report.every(r=>r.violations.length===0))
})().catch(error=>{console.error(error);process.exitCode=1})
