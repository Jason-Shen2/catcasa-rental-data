// Read the proposed library exactly as published. No external requests.
'use strict'
const fs=require('node:fs'),path=require('node:path')
const assert=require('node:assert/strict')
const {JSDOM,VirtualConsole}=require('jsdom'),axe=require('axe-core')
const root=path.resolve(__dirname,'../docs/rent-library')
const site='https://jason-shen2.github.io/catcasa-rental-data/rent-library/'
const read=k=>fs.readFileSync(path.join(root,k),'utf8')
const stats={editions:0,variants:0,menus:0,filters:0,local:0,fallback:0,clear:0,contexts:[],flags:[],errors:[]}
const keys=['japan','distance']
const js=read('library.js')
assert.ok(!/\b(?:fetch|XMLHttpRequest|sendBeacon|localStorage|sessionStorage|document\.cookie)\b/.test(js))
async function go(code) {
  const dir=code==='en'?'':code+'/'
  const url=site+dir
  const errors=new VirtualConsole().on('jsdomError',e=>stats.errors.push(e.message))
  const {window:w}=new JSDOM(read(dir+'index.html'),{url:url+'#japan',runScripts:'outside-only',virtualConsole:errors,pretendToBeVisual:true})
  const d=w.document
  const get=id=>d.getElementById(id)
  const list=query=>Array.from(d.querySelectorAll(query))
  const style=d.createElement('style')
  style.textContent=read('library.css')
  d.head.append(style)
  const target=(section)=>{
    const a=list('#languages [data-base]')
    assert.equal(a.length,12)
    assert.equal(new Set(a.map(link=>link.href)).size,12)
    for(const link of a){
      assert.equal(link.href,link.dataset.base+section)
      assert.ok(link.href.startsWith(site))
      stats.variants++
    }
    stats.menus++
  }
  const hash=v=>{
    w.history.replaceState(null,'',v)
    w.dispatchEvent(new w.HashChangeEvent('hashchange'))
  }
  const change=(id,v)=>{
    get(id).value=v
    assert.equal(get(id).value,v)
    get(id).dispatchEvent(new w.Event('change',{bubbles:true}))
  }
  const scan=async mode=>{
    if(!w.axe)w.eval(axe.source)
    const r=await w.axe.run(d,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']},rules:{'color-contrast':{enabled:false}}})
    stats.contexts.push({code,mode,passed:r.passes.length,incomplete:r.incomplete.map(x=>x.id)})
    for(const v of r.violations)stats.flags.push([code,mode,v.id,v.nodes[0].target])
  }
  const cards=list('article[data-topic]')
  assert.equal(cards.length,14)
  assert.ok(cards.every(el=>!el.hidden))
  assert.equal(list('article cite').length,14)
  assert.equal(list('article a[type="text/csv"]').length,29)
  for(const study of keys){
    const a=get(study).querySelector('h3 a')
    const c=study==='japan'?code:['de','en','it','fr','pt','es','zh'].includes(code)?code:code==='zh-hant'?'zh':'en'
    assert.equal(a.href,site.replace('/rent-library/','/'+(study==='japan'?'japan-rent':'campus-rooms')+'/')+(c==='en'?'':c+'/'))
    if(c===code)stats.local++
    else {
      assert.equal(a.querySelector('span[lang]').lang,c==='zh'?'zh-Hans':'en')
      assert.equal(a.querySelector('span[lang]').textContent,c==='zh'?'简体中文':'English')
      stats.fallback++
    }
    assert.ok(fs.existsSync(path.resolve(root,'..',a.href.split('/catcasa-rental-data/')[1],'index.html')))
  }
  await scan('static')
  w.eval(js)
  target('#japan')
  const places=list('#places option').map(o=>o.value)
  const topics=list('#topics option').map(o=>o.value)
  assert.deepEqual([places.length,topics.length],[9,4])
  for(const place of places)for(const topic of topics) {
    change('places',place);change('topics',topic)
    let n=0
    for(const card of cards){
      const accepted=(!place||card.dataset.countries.split(' ').includes(place))&&(!topic||card.dataset.topic===topic)
      assert.equal(card.hidden,!accepted);n+=Number(accepted)
    }
    assert.equal(get('none').hidden,n!==0)
    stats.filters++
  }
  change('places','JP');change('topics','price')
  assert.equal(get('distance').hidden,true)
  hash('#distance')
  assert.equal(get('distance').hidden,false)
  assert.equal(get('places').value,'')
  for(const card of cards){hash('#'+card.id);target('#'+card.id)}
  for(const v of ['publisher','tables','references','reader']){hash('#'+v);target('#'+v)}
  hash('#unhandled=demo')
  target('#rent='+get('key').textContent)
  assert.ok(!list('a').some(a=>a.href.includes('unhandled')))
  hash('#japan')
  change('country','JP')
  const key=get('key').textContent
  assert.ok(key.startsWith('JP/tokyo/'))
  target('#rent='+key)
  hash('#publisher')
  target('#publisher')
  get('distance').querySelector('details').open=true
  get('japan').querySelector('.files').open=true
  await scan('expanded')
  assert.equal(w.localStorage.length+w.sessionStorage.length,0)
  stats.clear++;stats.editions++
  w.close()
}
;(async()=>{
 for (const tag of 'en zh zh-hant de fr ja pt it ko es id nl'.split(' ')) await go(tag)
 console.log(JSON.stringify(stats,null,2))
 assert.equal(stats.editions,12)
 assert.deepEqual(stats.errors,[])
 assert.deepEqual(stats.flags,[])
})().catch(e=>{console.error(e);process.exitCode=1})
