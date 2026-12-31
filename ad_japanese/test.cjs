// Run after python3 -B render.py with jsdom and axe-core on NODE_PATH.
const {JSDOM,VirtualConsole}=require('jsdom')
const fs=require('node:fs')
const path=require('node:path')
const assert=require('node:assert/strict')
const axe=require('axe-core')
const root=path.resolve(__dirname,'../docs')
const read=f=>fs.readFileSync(path.join(root,f),'utf8')
const site='https://jason-shen2.github.io/catcasa-rental-data/'
const base=site+'read-rent/'
const iso={en:'en',zh:'zh-Hans','zh-hant':'zh-Hant',ja:'ja',ko:'ko',id:'id'}
const dest=k=>base+(k==='en'?'':k+'/')
const stats={editions:[],links:0,questions:0,bills:0,invalid:0,copies:0,ruby:0,audits:[]}
const script=read('read-rent/read.js')
const style=read('read-rent/read.css')
assert(!/(localStorage|sessionStorage|document\.cookie|XMLHttpRequest|fetch|sendBeacon|innerHTML|postMessage|indexedDB|navigator\.|\.open\()/.test(script))
assert(!/(?:@import|url\s*\()/.test(style))
const amounts=s=>Number(s.replace(/\D/g,''))
const clean=n=>{const z=n.cloneNode(true);for(const rt of z.querySelectorAll('rt'))rt.remove();return z.textContent}
async function audit(w,k,stage){
  if(!w.axe)w.eval(axe.source)
  const a=await w.axe.run(w.document,{rules:{'color-contrast':{enabled:false}},
    runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa','best-practice']}})
  const failures=a.violations.map(x=>[x.id,x.nodes.map(n=>n.target)])
  stats.audits.push({k,stage,passed:a.passes.length,incomplete:a.incomplete.map(x=>x.id)})
  assert.equal(failures.length,0,k+'/'+stage+' '+JSON.stringify(failures))
}
async function one(k){
  const url=dest(k)
  const html=read(url.slice(site.length)+'index.html')
  const issues=[]
  const vc=new VirtualConsole()
  vc.on('jsdomError',e=>issues.push(e.message))
  const dom=new JSDOM(html,{url,runScripts:'outside-only',virtualConsole:vc})
  const w=dom.window,d=w.document,sel=x=>d.querySelector(x),all=x=>[...d.querySelectorAll(x)]
  const id=s=>d.getElementById(s)
  const s=d.createElement('style');s.textContent=style;d.head.append(s)
  const copy=JSON.parse(d.body.dataset.copy)
  assert.equal(copy.edition,k)
  assert.equal(d.documentElement.lang,iso[k])
  assert.equal(all('h1').length,1)
  assert.equal(all('main').length,1)
  assert.equal(all('form').length,2)
  assert.equal(all('[id]').length,new Set(all('[id]').map(n=>n.id)).size)
  assert.equal(all('input').length,11)
  assert(all('input').every(t=>t.labels.length===1))
  assert.equal(all('.answer').length,3)
  assert.equal(all('.translation').length,3)
  assert.equal(all('.tip').length,3)
  assert.equal(all('.ad').length,3)
  assert.match(clean(sel('.t0')),/5\.8万円〜.*4,000円.*家賃とは別.*実費/)
  assert.match(clean(sel('.t1')),/305号室.*61,000円.*広告どおり/)
  assert.match(clean(sel('.t2')),/203号室.*71,000円.*共益費込み.*8,000円まで.*超過分は別途/)
  const reading=all('ruby')
  assert(reading.length>=40)
  assert(reading.every(n=>n.querySelectorAll('rt').length===1&&n.querySelector('rt').textContent.length))
  stats.ruby+=reading.length
  assert.deepEqual(all('tbody tr').map(n=>[...n.children].map(x=>amounts(x.textContent))),
    [[4000,69000,71000],[6000,71000,71000],[8000,73000,71000],[10500,75500,73500]])
  assert.equal(sel('link[rel=canonical]').href,url)
  assert.equal(sel('meta[property="og:url"]').content,url)
  assert.equal(sel('link[rel=stylesheet]').href,base+'read.css')
  assert.equal(sel('script[src]').src,base+'read.js')
  assert.equal(all('script').length,2)
  assert.equal(all('link[hreflang]').length,7)
  assert.equal(all('nav a').length,6)
  assert.equal(sel('nav a[aria-current]').href,url)
  assert.equal(sel('link[hreflang=x-default]').href,base)
  const meta=JSON.parse(sel('script[type="application/ld+json"]').textContent)
  assert.equal(meta['@type'],'LearningResource')
  assert.equal(meta.url,url)
  assert.equal(meta.name+' | CatCasa',d.title)
  assert.equal(meta.description,sel('meta[name=description]').content)
  assert.equal(meta.author.name,'CatCasa')
  assert.equal(meta.timeRequired,'PT10M')
  assert.equal(meta.image,base+k+'.png')
  assert.equal(sel('img').src,meta.image)
  assert.equal(sel('meta[property="og:image"]').content,meta.image)
  for(const p of meta.citation)assert(all('#sources a').some(x=>x.href===p))
  for(const tag in iso){
    assert.equal(sel('link[hreflang="'+iso[tag]+'"]').href,dest(tag))
    assert.equal(sel('nav a[hreflang="'+iso[tag]+'"]').href,dest(tag))
  }
  for(const a of all('a,link')){
    assert.ok(a.href.startsWith('https://'))
    const u=new URL(a.href)
    if(a.href.startsWith(site)){
      const f=u.pathname.slice(new URL(site).pathname.length)
      assert(fs.existsSync(path.join(root,f,!f||f.endsWith('/')?'index.html':'')),a.href)
      if(a.href.startsWith(url+'#'))assert(id(u.hash.slice(1)))
    } else assert(meta.citation.includes(a.href)||a.href==='https://catcasa.io/ja/tokyo')
    stats.links++
  }
  assert.equal(sel('.follow').href,site+'room-message/'+(k==='en'?'':k+'/')+'#area=tokyo')
  for(const f of ['studies.xml','feeds/'+k+'.xml','sitemap.xml'])assert.equal(read(f).split('>'+url+'<').length,2)
  assert(sel('.actions').hidden&&id('change').hidden)
  assert.equal(amounts(id('winner').textContent),2000)
  await audit(w,k,'noscript')
  w.eval(script)
  assert(!sel('.actions').hidden&&!id('change').hidden)
  id('ruby').click()
  assert(d.body.classList.contains('plain'))
  id('ruby').click()
  assert(!d.body.classList.contains('plain'))
  await audit(w,k,'active')
  const choose=all('fieldset')
  for(let mask=0;mask<64;mask++){
    id('lesson').reset()
    assert.equal(id('score').textContent,'')
    assert.equal(all('.mark:not([hidden])').length,0)
    let score=0,answered=0
    for(let i=0;i<3;i++){
      const n=mask>>(2*i)&3
      if(!n)continue
      const t=choose[i].querySelectorAll('input')[n-1]
      t.click()
      answered++
      if(Number(t.value)===[62000,65000,73500][i])score++
    }
    sel('.actions button').click()
    assert.equal(id('score').textContent,score+' / 3 '+copy.correct)
    assert.equal(all('.right').length,score)
    assert.equal(all('.answer[open]').length,answered)
    assert.equal(all('.mark').filter(x=>x.textContent===copy.select).length,3-answered)
    stats.questions++
  }
  sel('.t0').closest('.piece').querySelector('input').click()
  assert.equal(id('score').textContent,'')
  const entry=id('amount')
  const verify=(v,expected)=>{
    const val=''+v
    entry.value=val
    entry.dispatchEvent(new w.Event('input',{bubbles:true}))
    assert(id('result').hidden)
    sel('#change button').click()
    if(expected===null){
      assert(id('result').hidden&&!id('bad').hidden)
      assert.equal(entry.getAttribute('aria-invalid'),'true')
      stats.invalid++;return
    }
    assert.equal(id('result').hidden,false)
    assert.equal(id('bad').hidden,true)
    assert.equal(amounts(id('used').textContent),expected)
    assert.equal(amounts(id('a').textContent),expected+65000)
    assert.equal(amounts(id('b').textContent),Math.max(71000,63000+expected))
    const winner=id('winner').textContent
    if(expected===6000)assert.equal(winner,copy.same)
    else {
      assert.equal(winner[0],expected<6000?'A':'B')
      assert.equal(amounts(winner),Math.abs(Math.min(8000,expected)-6000))
    }
    stats.bills++
  }
  for(const v of [0,1,4000,5999,6000,6001,7999,8000,8001,9999,10500,100000])verify(v,v)
  for(let n=91;n<=100000;n+=199)verify(n,n)
  verify('　１０５００　',10500)
  verify('006000',6000)
  for(const value of ['',' ','a','-10','0.6','+1','1e3','2,500','2.500','١١','１０万円','⑧','100001','99999999'])verify(value,null)
  await audit(w,k,'invalid')
  verify(7999,7999)
  all('details').forEach(t=>t.open=true)
  for(const [i,panel] of all('.use').entries()){
    const field=panel.querySelector('textarea')
    assert.equal(clean(all('.speech')[i]),field.value)
    panel.querySelector('button').click()
    assert.equal(d.activeElement,field)
    assert.equal(field.selectionStart,0)
    assert.equal(field.selectionEnd,field.value.length)
    stats.copies++
  }
  await audit(w,k,'answers')
  assert.deepEqual(issues,[])
  assert.equal(w.location.href,url)
  stats.editions.push(k)
  w.close()
}
;(async()=>{for(const k in iso)await one(k);console.log(JSON.stringify(stats,null,2))})()
.catch(e=>{console.error(e);process.exitCode=1})
