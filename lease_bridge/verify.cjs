// Run at the repository root with jsdom 26. No browser network requests.
'use strict'
const {JSDOM,VirtualConsole}=require('jsdom')
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict')
const ROOT=path.resolve(__dirname,'..','docs')
const read=(...p)=>fs.readFileSync(path.join(ROOT,...p),'utf8')
const translations=JSON.parse(fs.readFileSync(path.join(__dirname,'labels.json'),'utf8'))
const visible=['en','zh','it','fr']
const extra=new Set('de/berlin de/munich de/frankfurt-am-main de/dusseldorf de/vienna de/hamburg de/paris es/valencia es/madrid es/barcelona es/bilbao es/seville pt/lisbon pt/porto'.split(' '))
const seen=new Set(), areas=new Set(), sources=new Set()
const keys=['a','b']
const tidy={room:'room',studio:'studio',apartment:'one-bedroom,multi-bedroom'}
const opts={pages:0,raw:0,links:0,hide:0,rows:0,dynamic:0,fieldChanges:0,privacy:0,outboundDuringCalculation:0,scripts:0}
function hidden(a){
 assert.ok(a.hidden&&!a.hasAttribute('href'))
 opts.hide++
}
function test(a,id,kind,months,lang,expected,limit=null,raw=false){
 if (id==='tokyo'||months>12||months<1||!Number.isInteger(months)||(limit!==null&&limit>50000))return hidden(a)
 assert(a && !a.hidden && a.hasAttribute('href'),[id,kind,months,lang,limit].join(' '))
 const u=new URL(a.href)
 assert.equal(u.origin,'https://catcasa.io')
 assert.equal(u.protocol,'https:')
 assert.equal(u.pathname,'/'+expected+'/'+id)
 assert.equal(u.hash,'#rent-budget')
 assert.ok(visible.includes(expected)||extra.has(expected+'/'+id))
 const entries=[['term','long'],['types',tidy[kind]],['rentMonths',String(months)]]
 if(limit!==null)entries.push(['max',String(limit)])
 assert.deepEqual([...u.searchParams],entries)
 if(lang){
  const label=translations[lang][months===1?0:1].replace('{n}',months)
  const trail=expected===lang.split('-')[0]?'':' · '+expected.toUpperCase()
  assert.equal(a.textContent,label+trail+' ↗')
  assert.equal(a.hreflang,expected)
 }else assert.equal(a.textContent,(kind==='room'?'Room':'Studio')+' rent for '+months+(months===1?' month':' months')+' ↗')
 if(raw)opts.raw++
 opts.links++
 areas.add(id);seen.add(expected+'/'+id)
}
function page(directory,version,name,exercise){
 const file=read(directory,version,'index.html'),script=read(directory,name)
 const messages=[],out=new VirtualConsole()
 out.on('jsdomError',e=>messages.push(e.message))
 const canonical='https://jason-shen2.github.io/catcasa-rental-data/'+directory+'/'+(version?version+'/':'')
 const dom=new JSDOM(file,{url:canonical,virtualConsole:out,runScripts:'outside-only',pretendToBeVisual:true})
 const w=dom.window,d=w.document,lang=d.documentElement.lang
 const get=k=>d.getElementById(k)
 const one=s=>d.querySelector(s)
 let blocked=0
 const deny=()=>{blocked++; throw new Error('No external requests')}
 w.fetch=deny; w.XMLHttpRequest=deny;w.navigator.sendBeacon=deny
 const change=(key,value)=>{
   const field=get(key)
   field.value=String(value)
   assert.equal(field.value,String(value))
   field.dispatchEvent(new w.Event(field.tagName==='SELECT'?'change':'input',{bubbles:true}))
   assert.deepEqual(messages,[])
   opts.fieldChanges++
 }
 const run=()=>{
   const url=new URL(one('script[src]').src)
   assert.equal(url.pathname,'/catcasa-rental-data/'+directory+'/'+name)
   assert.equal(url.search,'?v=rent1')
   w.eval(script)
   opts.scripts++
 }
 try{
  assert.equal(one('link[rel=canonical]').href,canonical)
  assert.equal(d.querySelectorAll('h1').length,1)
  assert(!/noindex/i.test(file))
  assert.equal(d.querySelectorAll('[id]').length,new Set(Array.from(d.querySelectorAll('[id]'),x=>x.id)).size)
  exercise({w,d,get,one,lang,change,run,script})
  opts.outboundDuringCalculation+=blocked
  assert.equal(blocked,0)
  assert.deepEqual(messages,[])
  assert.equal(w.sessionStorage.length+w.localStorage.length,0)
  assert.equal(d.cookie,'')
  assert(!/NaN|undefined|Infinity/.test(d.body.textContent))
  opts.pages++
 }finally{w.close()}
}
function cases({w,d,one,get,lang,script},rows){
 const start=script.indexOf('  function rentExample(')
 assert(start>=0)
 const source=script.slice(start,script.indexOf('\n  }',start)+4)
 sources.add(source)
 const render=new Function('document',source+'\n return rentExample;')(d)
 const initial=one('[data-stay]')
 const a={href:'',hreflang:'',dataset:initial.dataset,textContent:'',hidden:false,
  hasAttribute(k){return this[k]!==''},removeAttribute(k){this[k]=''}}
 for(const r of rows){
   const l=new URL(r.guide).pathname.split('/')[1]
   for(let n=1;n<=12;n++){
     render(a,r.guide,r.type,n)
     test(a,r.id,r.type,n,lang,l)
     opts.dynamic++
   }
   opts.rows++
 }
 for(const n of [13,120,0,-1,1.5,Infinity,NaN,null,'12']){render(a,'https://catcasa.io/en/milan','room',n);hidden(a)}
 for(const c of [0,5000001,NaN,-1,Infinity,100.5]){render(a,'https://catcasa.io/en/milan','room',3,c);hidden(a)}
 for(const path of ['https://example.com/en/milan','https://catcasa.io/ja/tokyo','https://catcasa.io/en/tokyo','https://catcasa.io/en/ixelles/extra']){
   render(a,path,'room',5)
   hidden(a)
 }
}

function term(o){
 const {d,one,get,lang,run,change}=o
 const model=JSON.parse(get('data').textContent)
 const link=s=>one('#panel-'+s+' [data-stay]')
 const pair=(p,staticPage=false)=>{
    for(const s of keys){
      const r=model.rows.find(x=>x.type===p.unit && x.id===p[s])
      if(p[s]!=='tokyo'&&Number(p['m'+s])<=12) assert(link(s).getAttribute('aria-label').endsWith(r.display))
     test(link(s),p[s],p.unit,Number(p['m'+s]),lang,new URL(r.guide).pathname.split('/')[1],null,staticPage)
    }
 }
 pair(model.defaults,true)
 run();pair(model.defaults)
 let params={...model.defaults}
 for(const [s,n]of [['a',1],['b',12],['b',13],['a',24],['b',2]]){
   change('m'+s,n);params['m'+s]=n;pair(params)
 }
 change('mb','');hidden(link('b'));hidden(link('a'))
 get('reset').click();pair(model.defaults)
 cases(o,model.rows)
}
function exchange(o){
 const {w,d,one,get,lang,run,change}=o
 const model=JSON.parse(get('dataset').textContent)
 const a=one('[data-stay]')
 const inspect=raw=>{
   const r=model.items.find(x=>x.id===get('area').value&&x.type===get('unit').value)
   assert(a.getAttribute('aria-label').endsWith(r.display))
   test(a,r.id,r.type,Number(get('rent').value),lang,new URL(r.guide).pathname.split('/')[1],null,raw)
 }
 inspect(true);run();inspect()
 for(const n of [1,2,6,12]){change('rent',n);inspect()}
 change('rent',13);hidden(a);change('rent',4);inspect()
 const before=a.href
 change('price','1731.92');change('award','1234.56')
 inspect()
 assert.equal(a.href,before)
 assert(get('share').disabled)
 assert(!w.location.href.includes('1731')&&!w.location.href.includes('1234'))
 assert(![...d.querySelectorAll('a')].some(x=>/1731\.92|1234\.56/.test(x.href)))
 opts.privacy+=2
 change('price','oops');hidden(a)
 change('price','');change('award','');inspect()
 for(const p of model.origins){
   change('from',p.id)
   inspect()
 }
 cases(o,model.items)
}
function fit(o){
 const {d,get,one,lang,run,change,w}=o
 const links=keys.map(s=>one('#place-'+s+' [data-stay]'))
 const check=(n,limit,raw=false)=>{
   for(const [i,k] of keys.entries()){
     const city=raw?['milan','madrid'][i]:get(k).value
     const typ=raw?'room':get('type').value
     test(links[i],city,typ,n,lang,lang.split('-')[0],limit,raw)
     const map=one('#place-'+k+' [data-listings]')
     if(limit>50000)hidden(map)
     else{
        const u=new URL(map.href)
        assert.equal(u.searchParams.get('max'),String(limit))
        assert.equal(u.searchParams.get('types'),tidy[typ])
        assert.equal(u.searchParams.get('term'),'long')
        assert(!u.searchParams.has('rentMonths'))
     }
   }
 }
 check(5,700,true);run();check(5,700)
 change('bills','103.16');change('oneoff','47.23');change('budget','893.27')
 for(const n of [1,2,3,6,11,12,13,120,5]){
   change('months',n)
   const limit=Math.floor(((89327-10316)*n-4723)/n)/100
   check(n,limit)
   assert(!w.location.href.includes('893')&&!w.location.href.includes('103.16'))
   assert(![...d.querySelectorAll('a')].some(x=>/893\.27|103\.16|47\.23/.test(x.href)))
   opts.privacy+=3
 }
 change('months','')
 for(const link of links)hidden(link)
 get('reset').click()
 check(5,700)
 for(const typ of ['room','studio','apartment']){
   change('type',typ)
   check(5,700)
   const ids=[...get('a').options].map(x=>x.value)
   for(const id of ids){
     const k=get('a').value===id?'a':get('b').value===id?'b':'a'
     change(k,id)
     check(5,700)
     opts.rows++
   }
 }
 change('budget','900000');check(5,899900);assert(!get('search-limit').hidden)
 get('reset').click();check(5,700);assert(get('search-limit').hidden)
}
function studio(o){
 const {d,get,one,run,change,w}=o
 const inspect=(n,raw=false)=>{
  for(const typ of ['room','studio']){
   const a=one('[data-example="'+typ+'"]')
   test(a,get('area').value,typ,n,null,'en',null,raw)
   const url=new URL(get('find-'+typ).href)
   assert.equal(url.searchParams.get('types'),typ)
   assert(!url.searchParams.has('rentMonths'))
  }
 }
 inspect(5,true);run();inspect(5)
 for(const option of [...get('area').options]){
   change('area',option.value)
   for(const n of [1,2,5,11,12,13,60,3]){change('months',n);inspect(n)}
   opts.rows+=2
 }
 change('months','');inspect(0)
 change('months',7);inspect(7)
 for(const key of ['room-rent','room-extra','studio-rent','studio-extra']){
   change(key,'1324.13')
   inspect(7)
   assert(!w.location.href.includes('1324')&&![...d.querySelectorAll('a')].some(x=>/1324\.13/.test(x.href)))
   opts.privacy++
 }
 get('reset').click();inspect(5)
}
for(const [dir,js,check,n]of [
 ['rent-fit','app.js',fit,2],['studio-or-room','compare.js',studio,1],
 ['erasmus-rent','study.js',exchange,8],['term-budget','term.js',term,12]
]){
 const editions=['',...fs.readdirSync(path.join(ROOT,dir)).filter(x=>fs.existsSync(path.join(ROOT,dir,x,'index.html')))]
 assert.equal(editions.length,n)
 for(const key of editions)page(dir,key,js,check)
}
assert.equal(sources.size,1)
assert.equal(areas.size,193)
assert.equal(seen.size,786)
assert([...extra].every(k=>seen.has(k)))
assert.equal(opts.pages,23)
assert.equal(opts.dynamic,12*(265*8+266*12))
assert.equal(opts.raw,36)
assert.equal(opts.scripts,23)
console.log(JSON.stringify({...opts,areaKeys:areas.size,destinations:seen.size,local:[...seen].filter(k=>extra.has(k)).sort()},null,2))
