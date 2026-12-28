// No external network requests or browser sessions. Requires jsdom 26.
const {JSDOM,VirtualConsole}=require('jsdom')
const assert=require('node:assert/strict')
const fs=require('node:fs'),path=require('node:path')
const dir=path.resolve(__dirname,'../docs/italy-stays')
const load=file=>fs.readFileSync(path.join(dir,file),'utf8')
const terms=JSON.parse(fs.readFileSync(path.join(__dirname,'copy.json')))
const code=load('reader.js'), data=load('towns.js')
const origin='https://jason-shen2.github.io/catcasa-rental-data/italy-stays/'
const summary={locale:0,static:0,municipal_shares:0,missing:0,aliases:0,invalid:0,comparisons:0,clipboard:0,parties:0,accessibility:0,print:0,offline:0}
function format(v,lang) {
  const raw=(v*100).toFixed(1)
  return raw.replace('.', ['en','ja','zh-Hans'].includes(lang) ? '.' : ',')+(['fr','de','es'].includes(lang)?'\u00a0':'')+'%'
}
function mount(t,missing) {
  const html=load(path.join(t.path,'index.html'))
  const errors=[],vc=new VirtualConsole()
  vc.on('jsdomError',v=>errors.push(v.message))
  const url=origin+(t.path?t.path+'/':'')
  const {window:w}=new JSDOM(html,{url:url+'?utm_source=local',runScripts:'outside-only',virtualConsole:vc})
  const d=w.document,id=k=>d.getElementById(k),sel=q=>d.querySelector(q),all=q=>[...d.querySelectorAll(q)]
  const initial=id('draft').textContent
  const before=all('#choices .measure dd').map(x=>x.textContent)
  assert.equal(all('h1').length,1)
  assert.equal(sel('link[rel=canonical]').href,url)
  assert.equal(all('link[hreflang]').length,10)
  assert.equal(all('nav a').length,9)
  assert.ok(all('table tbody tr').length>=12)
  assert.ok(all('table tbody tr').every(r=>r.children.length===3))
  assert.equal(initial.includes('4 persone e 7 notti'),true)
  assert.ok(id('actions').hidden&&id('finder').hidden)
  assert.equal(sel('figure .est strong').textContent,format(625369/738751,t.lang))
  assert.equal(sel('figure .bed strong').textContent,format(3275706/7687036,t.lang))
  assert.equal(sel('meta[property="og:image"]').content,url+'shares.png')
  assert.equal(all('form').length,0)
  assert.equal(all('[id]').length,new Set(all('[id]').map(x=>x.id)).size)
  assert(!html.match(/(?:undefined|NaN|\\u0000|\[object Object\])/))
  assert(!code.match(/fetch\(|sendBeacon|localStorage|sessionStorage|innerHTML|XMLHttpRequest|\.cookie/))
  if(!missing)w.eval(data)
  w.eval(code)
  assert.equal(initial,id('draft').textContent)
  assert.deepEqual(before,all('#choices .measure dd').map(x=>x.textContent))
  assert.deepEqual(errors,[])
  return {w,d,id,all,sel,errors,url}
}
async function verify(t) {
  const {w,d,id,sel,all,errors,url}=mount(t,false)
  summary.static++
  const {towns}=w.CatCasaStays
  assert.equal(Object.keys(towns).length,7896)
  const alias = (term,expected,side='a')=>{
    const sw=sel('[data-switch="'+side+'"]')
    if(id('finder').hidden)sw.click()
    assert(!id('finder').hidden)
    assert.equal(sw.getAttribute('aria-expanded'),'true')
    assert.equal(d.activeElement,id('search'))
    id('search').value=term;id('search').dispatchEvent(new w.Event('input',{bubbles:true}))
    const found=all('#suggestions button').map(n=>n.dataset.code)
    assert.equal(found.length<=12,true)
    for(const key of expected)assert.ok(found.includes(key),term+' '+found.join('/'))
    if(!expected.length){assert.equal(found.length,0);assert.equal(id('count').textContent,t.none)}
    summary.aliases++
  }
  const key=(target,k)=>target.dispatchEvent(new w.KeyboardEvent('keydown',{key:k,bubbles:true,cancelable:true}))
  for(const [q,ids] of [
    ['Villanova di Ostuni',['074012']],['Scauri',['059014']],['ヴィッラ',[]],['Roma',['058091']],
    ['Florence',['048017']],['米兰',['015146']],['ローマ',['058091']],['Venedig',['027042']],
    ['Treviso',['026086']],['castro',['016065','075096']],['san teodoro',['083090','090092']],
    ['samone',['022165','001235']],['Livo',['013130','022106']],['Peglio',['013178','041041']],
    ['Castro Lecce',['075096']],['Agliè',['001001']],['aglie',['001001']],['<img onerror=alert(1)>',[]],
  ])alias(q,ids)
  alias('074012',['074012'])
  key(id('search'),'ArrowDown')
  assert.equal(d.activeElement.dataset.code,'074012')
  key(d.activeElement,'ArrowUp')
  key(id('search'),'Escape')
  assert(id('finder').hidden)
  assert.equal(d.activeElement,sel('[data-switch=a]'))
  summary.accessibility++
  alias('074012',['074012']);key(id('search'),'Enter')
  assert.equal(sel('#place-a h3').textContent,'Ostuni')
  alias('074012',['074012'],'b')
  sel('#suggestions button').click()
  assert.equal(id('count').textContent,t.missingPair)
  alias('059009',['059009'],'b')
  sel('#suggestions button').click()
  assert.equal(w.location.hash,'#a=074012&b=059009')
  assert(all('nav a').every(x=>x.href.endsWith(w.location.hash)))
  const pair=sel('[data-copy=pair]'), draft=sel('[data-copy=draft]')
  pair.click()
  assert.equal(sel('.feedback textarea').value,url+'#a=074012&b=059009')
  draft.click()
  assert.equal(sel('.feedback textarea').value,id('draft').textContent)
  const gathered=[]
  w.navigator.clipboard={writeText:async value=>gathered.push(value)}
  const select=(field,option)=>{
    if(option!=null)id(field).value=String(option)
    id(field).dispatchEvent(new w.Event('change',{bubbles:true}))
  }
  const checked=['late','access','agent']
  for (const guests of [1,2,4,10])for(const nights of [1,7,31])for(let mask=0;mask<8;mask++){
    select('guests',guests);select('nights',nights);select('rooms',6)
    checked.forEach((flag,j)=>{id(flag).checked=!!(mask&(1<<j));select(flag)})
    const message=id('draft').textContent
    assert(message.includes(guests+' '+(guests===1?'persona':'persone')))
    assert(message.includes(nights+' '+(nights===1?'notte':'notti')))
    assert(message.includes(Math.min(guests,6)+' '+(guests===1?'camera':'camere')))
    assert.equal(message.includes('avrò'),guests===1)
    assert.equal(message.includes('supplementi'),!!(mask&1))
    assert.equal(message.includes('gradini'),!!(mask&2))
    assert.equal(message.includes('commissioni'),!!(mask&4))
    assert.equal(w.location.hash,'#a=074012&b=059009')
    summary.parties++
  }
  pair.click();await Promise.resolve()
  draft.click();await Promise.resolve()
  assert.deepEqual(gathered,[url+'#a=074012&b=059009',id('draft').textContent])
  summary.clipboard+=4
  function hash(s){
    w.history.replaceState(null,'',s)
    w.dispatchEvent(new w.HashChangeEvent('hashchange'))
  }
  for(const h of ['#a=074012','#a=074012&b=074012','#a=000000&b=059009','#a=074012&b=059009&source=test',
    '#a=074012&b=toString','#a=074012&b=059009&a=074012','#a=074012&b=059009%00','#b=059009&a=074012']){
    hash(h)
    assert.equal(id('info').textContent,t.invalid)
    assert.equal(sel('#place-a h3').textContent,towns[t.left][0])
    assert.equal(sel('#place-b h3').textContent,towns[t.right][0])
    summary.invalid++
  }
  for(const [a,b] of [['001015','001079'],['001002','090092'],['015146','063049'],['059014','059009'],['001235','022165']]){
    hash('#a='+a+'&b='+b)
    for(const [idx,k]of[a,b].entries()){
      const box=id(idx?'place-b':'place-a')
      const row=towns[k]
      assert.equal(box.querySelector('.loc span:last-child').textContent,k)
      assert.equal(box.querySelector('h3').textContent,row[0])
      assert.equal(box.querySelector('.caution').hidden,row[1]!==null&&row[1]>=10)
      for(const [n,f] of [['est',1],['bed',3]]) {
        const chart=box.querySelector('.'+n)
        const expected=row[f]===null?'—':format(row[f]/row[f+1],t.lang)
        assert.equal(chart.querySelector('strong').textContent,expected)
        assert.equal(chart.querySelector('i').hidden,expected==='—')
        if(expected==='—')summary.missing++
        summary.municipal_shares++
      }
    }
    summary.comparisons++
  }
  id('reset').click()
  assert.equal(sel('#place-a h3').textContent,towns[t.left][0])
  assert(all('nav a').every(a=>!a.hash))
  w.print=()=>{summary.print++}
  id('print').click()
  assert.deepEqual(errors,[])
  w.close()
  const fallback=mount(t,true)
  assert.equal(fallback.id('info').textContent,t.error)
  assert.equal(fallback.id('actions').hidden,true)
  assert.equal(fallback.id('fields').hidden,false)
  fallback.w.close()
  summary.offline++
  summary.locale++
}
;(async()=>{
 for(const t of terms)await verify(t)
 console.log(JSON.stringify(summary,null,2))
})().catch(err=>{console.error(err);process.exitCode=1})
