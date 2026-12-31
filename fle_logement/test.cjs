// Usage with jsdom and axe-core installed outside the public directory
// node fle_logement/test.cjs
const {JSDOM,VirtualConsole} = require('jsdom')
const axe = require('axe-core')
const fs = require('node:fs')
const path = require('node:path')
const assert = require('node:assert/strict')
const root=path.resolve(__dirname,'../docs')
const prefix='https://jason-shen2.github.io/catcasa-rental-data/'
const url=prefix+'fle-logement/'
const text=k=>fs.readFileSync(path.join(root,k),'utf8')
const html=text('fle-logement/index.html')
const script=text('fle-logement/atelier.js')
const styles=text('fle-logement/atelier.css')
const evidence={language:'fr',linkCount:0,quizCases:0,numericCases:0,roleChecks:0,accessibility:[]}
assert(!/(?:localStorage|sessionStorage|document\.cookie|XMLHttpRequest|\bfetch\b|sendBeacon|\.innerHTML\s*=|open\(|postMessage|indexedDB)/.test(script))
assert(!/(?:@import|url\s*\()/.test(styles))
function load(hash=''){
  const issues=[]
  const vs=new VirtualConsole()
  vs.on('jsdomError',err=>issues.push(err.message))
  const dom=new JSDOM(html,{url:url+hash,runScripts:'outside-only',virtualConsole:vs})
  const w=dom.window
  const d=w.document
  const id=s=>d.getElementById(s)
  const all=s=>Array.from(d.querySelectorAll(s))
  const style=d.createElement('style')
  style.textContent=styles
  d.head.appendChild(style)
  assert.equal(d.documentElement.lang,'fr')
  assert.equal(all('style').length,1)
  assert.equal(all('link[rel=canonical]').length,1)
  assert.equal(d.querySelector('link[rel=canonical]').href,url)
  assert.equal(d.querySelector('script[src]').src,url+'atelier.js')
  assert.equal(d.querySelector('link[rel=stylesheet]').href,url+'atelier.css')
  assert.equal(all('form').length,0)
  assert.equal(all('main').length,1)
  assert.equal(all('h1').length,1)
  assert.equal(all('input').length,17)
  assert(all('input,textarea').every(a=>a.labels.length===1))
  assert.equal(new Set(all('[id]').map(el=>el.id)).size,all('[id]').length)
  const meta=JSON.parse(d.querySelector('script[type="application/ld+json"]').textContent)
  assert.equal(meta['@type'],'LearningResource')
  assert.equal(meta.name,d.querySelector('h1').textContent.trim())
  assert.equal(meta.hasPart.url,url+'chambre-a-lyon.pdf')
  assert.equal(meta.url,url)
  assert.equal(meta.inLanguage,'fr')
  assert.equal(meta.timeRequired,'PT30M')
  assert.equal(d.querySelector('meta[property="og:url"]').content,url)
  for(const a of all('a[href],link[rel=alternate],link[rel=stylesheet]')){
    const u=new URL(a.href)
    if(!u.href.startsWith(prefix)){
      assert.equal(u.href,meta.citation)
      continue
    }
    const file=u.pathname.slice(new URL(prefix).pathname.length)
    assert(fs.existsSync(path.join(root,file,file.endsWith('/')||!file?'index.html':'')),file)
    if(u.hash && u.pathname===new URL(url).pathname)assert(id(u.hash.slice(1)))
  }
  evidence.linkCount=all('a[href],link[rel=alternate],link[rel=stylesheet]').length
  assert.equal(all('details').length,6)
  assert.equal(all('.actions:not([hidden])').length,0)
  assert.equal(all('ol li').length,4)
  for(const n of ['520','930','40','2 010','1 560','528'])assert(id('corrige').textContent.includes(n+' €'))
  const emit=el=>el.dispatchEvent(new w.Event('input',{bubbles:true}))
  const click=s=>id(s).click()
  return {w,d,id,all,click,emit,issues}
}
async function audit(ctx,mode){
  const {w,d,issues}=ctx
  assert.deepEqual(issues,[])
  w.eval(axe.source)
  const result=await w.axe.run(d,{rules:{'color-contrast':{enabled:false}},
    runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa','best-practice']}})
  const report={mode,rules:result.passes.length,incomplete:result.incomplete.map(q=>q.id),
    failed:result.violations.map(x=>[x.id,x.nodes.map(y=>y.target)])}
  evidence.accessibility.push(report)
  assert.equal(report.failed.length,0,mode+JSON.stringify(report.failed))
}
async function verify(){
  const ctx=load()
  const {w,d,id,all,click,emit}=ctx
  await audit(ctx,'plain')
  w.eval(script)
  assert.equal(all('.actions:not([hidden])').length,3)
  await audit(ctx,'start')
  // All 4^4 choices including unanswered questions.
  for(let n=0;n<256;n++){
    click('reset')
    let count=0,unknown=0
    for(let k=0;k<4;k++){
      const x=(n>>(k*2))&3
      if(x===3)unknown++
      else{
        all('[name="q'+k+'"]')[x].click()
        if(x===[1,0,2,2][k])count++
      }
    }
    click('check')
    assert(id('score').textContent.includes(count+' sur 4'))
    assert.equal(all('#quiz [data-result="missing"]').length,unknown)
    assert.equal(all('#quiz [data-result="ok"]').length,count)
    assert.equal(all('#quiz [data-result="wrong"]').length,4-count-unknown)
    evidence.quizCases++
  }
  click('reset')
  assert.equal(all('#quiz input:checked').length,0)
  assert.equal(d.activeElement.name,'q0')
  click('check')
  all('[name="q2"]')[2].click()
  assert.equal(id('hint2').textContent,'')
  assert.equal(id('score').textContent,'')
  id('draft').value='   Bonjour,  <b>Jo</b>\nÇa va ?  '
  emit(id('draft'))
  assert.equal(id('words').textContent,'5 mots')
  assert(!d.body.innerHTML.includes('<b>Jo</b>'))
  assert.equal(w.location.href,url)
  const vals=[520,930,40,2010,1560]
  for(let k=0;k<5;k++){
    const el=id('cash'+k)
    const value=String(vals[k])
    const tests=[value,' '+value+' ','0','-1','1,2','4.2','2e3','12345678','3 0','5/2','20 €','',String(vals[k]+1)]
    if(vals[k]>=1000)for(const sep of [' ','\u00a0','\u202f'])tests.push(value[0]+sep+value.slice(1))
    for(const test of tests){
      el.value=test;emit(el)
      assert.equal(id('cashscore').textContent,'')
      assert.equal(id('amount'+k).textContent,'')
      click('calculate')
      const ok=value===test.replace(/\s/g,'')
      assert.equal(id('amount'+k).dataset.result,test===''?'missing':ok?'ok':'wrong')
      evidence.numericCases++
    }
    el.value=value
  }
  click('calculate')
  assert(id('cashscore').textContent.includes('5 sur 5'))
  assert(id('draft').value.includes('Bonjour'))
  assert.deepEqual([w.localStorage.length,w.sessionStorage.length],[0,0])
  assert.equal(d.cookie,'')
  click('erase')
  assert.equal(id('draft').value,'')
  assert.equal(d.activeElement.id,'draft')
  assert.equal(id('cash0').value,'520')
  click('retry')
  assert(all('#prices input').every(x=>!x.value))
  assert.equal(d.activeElement.id,'cash0')
  for(const el of all('details'))el.open=true
  click('calculate'); click('check')
  await audit(ctx,'review')
  assert.deepEqual(ctx.issues,[])
  w.close()
  for(const fragment of ['#camille','#jo','#annonce','#corrige','#not-a-section','#constructor','#%3Cbad%3E']){
    const app=load(fragment)
    app.w.eval(script)
    for(const k of ['camille','jo']){
      assert.equal(app.id(k).open,fragment==='#'+k)
      evidence.roleChecks++
    }
    assert.deepEqual(app.issues,[])
    app.w.close()
  }
  const phrase=text('room-message/fr/index.html')
  assert(phrase.includes('href="../../fle-logement/"'))
  const rooms=JSON.parse(phrase.match(/id="phrases-data">(.*?)<\/script>/)[1]).areas
  assert.deepEqual(rooms.lyon,['Lyon','fr','fr'])
  for(const file of ['feeds/fr.xml','studies.xml','sitemap.xml']){
    const body=text(file)
    assert.equal(body.split('>'+url+'<').length,2,file)
  }
  console.log(JSON.stringify(evidence,null,2))
}
verify().catch(e=>{console.error(e);process.exitCode=1})
