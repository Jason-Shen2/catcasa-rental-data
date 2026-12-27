/* DOM checks for published markup and the local interaction script. No network access. */
const {JSDOM,VirtualConsole} = require('jsdom')
const assert = require('node:assert/strict')
const {readFileSync:read} = require('node:fs')
const {resolve,join} = require('node:path')
const root=resolve(__dirname,'../docs/tokyo-lines')
const base='https://jason-shen2.github.io/catcasa-rental-data/tokyo-lines/'
const code=read(join(root,'rail.js'),'utf8')
const counts=JSON.parse(read(join(__dirname,'counts.json')))
const locales=['','ja/','zh/']
const defaultState=['Y','F','80000','10']
const keys=['a','b','rent','walk']
const cnt={locales:0,cases:0,table_rows:0,empty:0,errors:0,controls:0,searches:0,invalid:0}
async function edition(path) {
  const url=base+path
  const lang=path==='zh/'?'zh':'en'
  const html=read(join(root,path,'index.html'),'utf8')
  const messages=[]
  const vc=new VirtualConsole()
  vc.on('jsdomError',ex=>messages.push(String(ex)))
  const {window:w}=new JSDOM(html,{url,runScripts:'outside-only',virtualConsole:vc})
  const doc=w.document, el=k=>doc.getElementById(k), list=q=>[...doc.querySelectorAll(q)]
  const state=()=>keys.map(k=>el(k).value)
  const change=(key,value)=>{
    el(key).value=String(value)
    el(key).dispatchEvent(new w.Event('change',{bubbles:true}))
    assert.deepEqual(messages,[])
  }
  const input=(a,b,rent,walk)=>{
    const entries=[a,b,rent??'any',walk??'any'].map(String)
    keys.forEach((key,i)=>{if(el(key).value!==entries[i])change(key,entries[i])})
    assert.deepEqual(state(),entries)
  }
  const checkLink=(id,lines,s)=>{
    const u=new URL(el(id).href)
    assert.equal(u.origin,'https://catcasa.io')
    assert.equal(u.pathname,'/cities/tokyo')
    assert.deepEqual(Object.fromEntries(u.searchParams),{
      term:'long',query:counts.query,...(lines.length?{lines:lines.map(x=>x.name).join(',')}:{}),
      ...(s.max?{max:String(s.max)}:{}),...(s.walk?{stationWalk:String(s.walk)}:{}),lang})
    cnt.searches++
  }
  const names=counts.roster.map(x=>x.code)
  const num=k=>Number(el(k).textContent)
  function checkResult(s,a,b,all=false){
    const i=names.indexOf(a),j=names.indexOf(b)
    const m=s.counts, first=m[i][i],second=m[j][j],both=m[i][j],union=first+second-both
    assert.deepEqual([num('union'),num('new'),num('onlyA'),num('both'),num('onlyB'),num('details'),num('coverage'),num('mentioned')],
        [union,second-both,first-both,both,second-both,s.all,s.accessKnown,s.represented])
    assert.equal(el('empty').hidden,union!==0)
    assert.ok(Math.abs(list('.strip i').reduce((n,x)=>n+parseFloat(x.style.width),0)-(union?100:0))<1e-6)
    if(!union)cnt.empty++
    for(const [id,n,indices] of [['live',union,[i,j]],['liveA',first,[i]],['liveB',second,[j]]]){
      assert.equal(el(id).hidden,!n)
      assert.equal(el(id).hasAttribute('href'),!!n)
      if(n)checkLink(id,indices.map(z=>counts.roster[z]),s)
    }
    checkLink('wide',[],s.all?s:{})
    if(all) {
      const rows=list('tbody tr')
      assert.equal(rows.length,23)
      assert.equal(rows[0].dataset.code,a)
      let prev=Infinity
      for(const [rank,row] of rows.entries()){
        const z=names.indexOf(row.dataset.code)
        const total=m[z][z], common=m[i][z], extra=total-common
        assert.deepEqual([...row.cells].slice(1).map(c=>+c.textContent),[total,common,extra])
        if(rank>0){assert(extra<=prev);prev=extra}
        cnt.table_rows++
      }
    }
    cnt.cases++
  }
  const s0=counts.scenarios.find(s=>s.max===80000&&s.walk===10)
  assert.equal(new Set(list('[id]').map(e=>e.id)).size,list('[id]').length)
  assert.equal(list('h1').length,1)
  assert.equal(list('link[rel=canonical]')[0].href,url)
  assert.deepEqual(list('link[hreflang]').map(x=>x.href),[...locales,''].map(s=>base+s))
  assert.equal(list('iframe,form,script[src^=http],meta[http-equiv]').length,0)
  assert.equal(list('tbody tr[hidden]').length,0)
  assert.equal(list('#campus article').length,3)
  assert.equal(JSON.parse(list('script[type="application/ld+json"]')[0].textContent).url,url)
  for(const e of list('a[href^="#"]'))assert.ok(el(e.hash.slice(1)))
  for(const e of list('[aria-labelledby]'))assert.ok(el(e.getAttribute('aria-labelledby')))
  checkResult(s0,'Y','F',true)
  w.Element.prototype.scrollIntoView=function(){}
  let printed=0
  w.print=()=>{printed++}
  w.requestAnimationFrame=cb=>cb()
  w.eval(code)
  assert.deepEqual(messages,[])
  assert.deepEqual(state(),defaultState)
  assert.equal(el('fallbackText').hidden,true)
  assert.ok(list('.js-only').every(x=>!x.hidden))
  checkResult(s0,'Y','F',true)
  el('swap').click()
  checkResult(s0,'F','Y')
  change('a','Y')
  assert.deepEqual(state(),defaultState)
  change('b','Y')
  assert.deepEqual(state(),['F','Y','80000','10'])
  el('reset').click()
  el('reveal').click()
  assert.equal(list('tbody tr[hidden]').length,0)
  el('reveal').click()
  assert.ok(list('tbody tr[hidden]').length>0)
  list('tbody tr:not([hidden]) button:not([disabled])')[0].click()
  assert.notEqual(state()[1],'F')
  for(const b of list('[data-pair]')){
    b.click()
    checkResult(s0,...b.dataset.pair.split(','))
    assert.equal(el('walk').value,'10')
  }
  for(const [max,walk,a,b,total] of counts.controls) {
    input(a,b,max,walk)
    assert.equal(num('union'),total)
    const s=counts.scenarios.find(x=>x.max===max && x.walk===walk)
    checkResult(s,a,b,true)
    el('swap').click()
    assert.equal(num('union'),total)
    checkResult(s,b,a)
    assert.equal(list('tbody tr.chosen:not([hidden])').length,1)
    assert.equal(list('tbody tr.base:not([hidden])').length,1)
    cnt.controls++
  }
  for(const c of names){
    const b=c==='SS'?'F':'SS'
    input(c,b,80000,10)
    checkResult(s0,c,b,true)
  }
  input('IN','OH',null,15)
  const hash='#a=IN&b=OH&rent=any&walk=15'
  assert.equal(w.location.hash,hash)
  assert.deepEqual(list('nav .lang').map(e=>e.href),locales.map(p=>base+p+hash))
  el('share').click()
  await new Promise(r=>setImmediate(r))
  assert.equal(el('fallback').value,url+hash)
  let stored=''
  w.navigator.clipboard={writeText:async u=>{stored=u}}
  el('reset').click()
  el('share').click()
  await new Promise(r=>setImmediate(r))
  assert.equal(stored,url+'#a=Y&b=F&rent=80000&walk=10')
  assert.ok(el('status').textContent)
  el('print').click()
  assert.equal(printed,1)
  for(const bad of ['#a=Y&b=F&walk=10&rent=60001','#a=Y&b=Y&rent=70000&walk=5','#a=SS&b=M&rent=any&walk=7',
          '#a=F&a=T&b=SS&walk=5&rent=60000','#a=__proto__&b=F&walk=10&rent=70000','#method']){
    w.history.replaceState(null,'',bad)
    w.dispatchEvent(new w.Event('hashchange'))
    assert.deepEqual(state(),defaultState)
    cnt.invalid++
  }
  w.history.replaceState(null,'',hash)
  w.dispatchEvent(new w.Event('hashchange'))
  assert.deepEqual(state(),['IN','OH','any','15'])
  assert.deepEqual(messages,[])
  assert.equal(w.localStorage.length+w.sessionStorage.length,0)
  w.close()
  cnt.locales++
}
;(async()=>{for(const path of locales)await edition(path);console.log(JSON.stringify(cnt))})().catch(e=>{console.error(e);process.exitCode=1})
