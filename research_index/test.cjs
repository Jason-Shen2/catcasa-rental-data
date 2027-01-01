// Offline tests. Run with a current jsdom installed outside the published directory.
const {JSDOM,VirtualConsole}=require('jsdom')
const {readFileSync,existsSync}=require('node:fs')
const {join,resolve}=require('node:path')
const assert=require('node:assert/strict')
const site='https://jason-shen2.github.io/catcasa-rental-data/'
const docs=resolve(__dirname,'../docs')
const text=f=>readFileSync(f,'utf8')
const html=text(join(docs,'index.html'))
const errors=[]
function dom(src,url){
  const channel=new VirtualConsole()
  channel.on('jsdomError',error=>errors.push(error.message))
  const w=new JSDOM(src,{url,runScripts:'outside-only',pretendToBeVisual:true,virtualConsole:channel}).window
  w.HTMLElement.prototype.scrollIntoView=function(){w.last=this}
  w.scrollTo=()=>{}
  w.matchMedia=()=>({matches:false,addEventListener(){}})
  w.requestAnimationFrame=f=>{f();return 0}
  return w
}
const w=dom(html,site)
const el=id=>w.document.getElementById('rd-'+id)
const rows=[...el('list').children]
const show=()=>rows.filter(n=>!n.hidden)
const all=(n,q)=>Array.from(n.querySelectorAll(q))
const option=key=>all(w.document,'#rd-'+key+' option').map(x=>x.value)
const key=n=>n.dataset.topic
const matches=(n,prop,s)=>!s || n.dataset[prop].split(' ').includes(s)
const meta=JSON.parse(el('meta').textContent)
const links=new Set(),examples=new Map()
const stats={areas:option('city').length-1,languages:option('lang').length-1,rows:rows.length}
const canonical=u=>new URL(u,site).href.split(/[?#]/)[0]
assert.deepEqual(stats,{areas:208,languages:12,rows:77})
assert.equal(el('filters').hidden,true)
assert.equal(show().length,77)
assert.equal(all(el('list'),'li[data-kind=film] [data-code]').length,24)
assert.equal(all(el('list'),'li[data-kind=tool] [data-code]').length,213)
const budgetSteps=all(el('list'),'li[data-topic="budget-steps"]')
assert.equal(budgetSteps.length,1)
assert.equal(budgetSteps[0].dataset.cities.split(' ').length,110)
assert.equal(budgetSteps[0].dataset.langs.split(' ').length,12)
const waseda=all(el('list'),'li[data-topic="waseda-exchange"]')
assert.equal(waseda.length,1)
assert.equal(waseda[0].dataset.cities,'tokyo')
assert.deepEqual(waseda[0].dataset.langs.split(' ').sort(),['en','fr','it','ja','ko','zh','zh-hant'])
const plannedGaps=all(el('list'),'li[data-topic="semester-gaps"]')
assert.equal(plannedGaps.length,1)
assert.deepEqual(plannedGaps[0].dataset.cities.split(' ').sort(),['bruxelles','dresden','leuven','lille','lisbon','madrid','munich','padua','vienna'])
assert.deepEqual(plannedGaps[0].dataset.langs.split(' ').sort(),['de','en','fr','nl','zh'])
const residence=rows.filter(n=>key(n)==='room-board')
assert.equal(residence.length,1)
assert.deepEqual(residence[0].dataset.cities.split(' ').sort(),['tokyo','valencia'])
assert.equal(residence[0].dataset.langs.split(' ').length,9)
const leaseDates=rows.filter(n=>key(n)==='lease-dates')
assert.equal(leaseDates.length,1)
assert.equal(leaseDates[0].dataset.cities.split(' ').length,70)
assert.equal(leaseDates[0].dataset.langs.split(' ').length,12)
const pairedRows=rows.filter(n=>key(n)==='lower-rent')
assert.equal(pairedRows.length,1)
assert.equal(pairedRows[0].dataset.cities.split(' ').length,67)
assert.equal(pairedRows[0].dataset.langs.split(' ').length,9)
const worksheet=rows.filter(n=>key(n)==='semester-lab')
assert.equal(worksheet.length,1)
assert.deepEqual(worksheet[0].dataset.langs.split(' ').sort(),['de','en','es','fr','it','ja','pt','zh'])
assert.equal(worksheet[0].dataset.cities.split(' ').length,9)
const distances=rows.filter(n=>key(n)==='campus-rooms')
assert.equal(distances.length,1)
assert.equal(distances[0].dataset.cities.split(' ').length,23)
assert.deepEqual(distances[0].dataset.langs.split(' ').sort(),['de','en','es','fr','it','pt','zh'])
const japan=rows.filter(n=>key(n)==='japan-rent')
assert.equal(japan.length,1)
assert.equal(japan[0].dataset.cities.split(' ').length,7)
assert.equal(japan[0].dataset.langs.split(' ').length,18)
const relocation=rows.filter(n=>key(n)==='first-pay')
assert.equal(relocation.length,1)
const payTags=relocation[0].dataset.langs.split(' ')
assert.equal(payTags.length,16)
for(const code of ['fa','ar','tr','vi']){
  const version=relocation[0].querySelector('[data-code="'+code+'"]')
  assert.ok(payTags.includes(code))
  assert.equal(version.hreflang,code)
  assert.equal(version.getAttribute('href'),'first-pay/'+code+'/')
}
const japanese=rows.filter(n=>key(n)==='read-rent')
assert.equal(japanese.length,1)
assert.equal(japanese[0].dataset.cities,'')
assert.deepEqual(japanese[0].dataset.langs.split(' ').sort(),['en','id','ja','ko','zh','zh-hant'])
const keysLesson=rows.filter(n=>key(n)==='keys-at-eight')
assert.equal(keysLesson.length,1)
assert.equal(keysLesson[0].dataset.cities,'milan')
assert.equal(keysLesson[0].dataset.langs,'en')
const lesson=rows.filter(n=>key(n)==='fle-logement')
assert.equal(lesson.length,1)
assert.equal(lesson[0].dataset.cities,'lyon')
assert.equal(lesson[0].dataset.langs,'fr')
for(const n of rows){
  const urls=all(n,'[data-code]')
  assert.ok(urls.length>0)
  for (const x of urls) {
    const target=canonical(x.href)
    if (!target.startsWith(site)) {
      assert.match(target,/^https:\/\/catcasa\.io\/[a-z]{2}\/rent-videos\/[a-z]+$/)
      continue
    }
    const path=target.slice(site.length)
    assert.ok(existsSync(join(docs,path,path.endsWith('/')?'index.html':'')),path)
  }
}
w.eval(text(join(docs,'reading.js')))
const active=(id,value,event='change')=>{
  el(id).value=value
  el(id).dispatchEvent(new w.Event(event))
}
const restore=hash=>{
  w.history.replaceState(null,'',hash)
  w.dispatchEvent(new w.HashChangeEvent('hashchange'))
}
let empty=0,combos=0,chosen=0,variants=0
let languages=option('lang')
if(process.argv.includes('--fast'))languages=['','zh-hant']
const quick=process.argv.includes('--fast')?['','milan','madrid','osaka','kawasaki','fukuoka','alghero','gaeta','bruxelles','paris','berlin','tokyo','porto','barcelona','munich','sao-joao-da-madeira','barcellona']:option('city')
for(const tag of languages){
  active('lang',tag)
  for(const area of quick){
    active('city',area)
    combos++
    assert.deepEqual(show().map(n=>rows.indexOf(n)),
        rows.map((n,i)=>matches(n,'cities',area)&&matches(n,'langs',tag)?i:-1).filter(i=>i>=0))
    assert.equal(el('empty').hidden,show().length>0)
    assert.equal(el('context').hidden,!area)
    if(!show().length)empty++
    if(!area)continue
    const r=meta.areas[area]
    const raw=tag||'en'
    const version=r.versions.includes(raw)?raw:raw==='zh-hant'&&r.versions.includes('zh')?'zh':'en'
    assert.equal(el('guide').href,'https://catcasa.io/'+version+'/'+area)
    assert.equal(el('guide').hreflang,meta.iso[version])
    assert.ok(el('target').textContent)
    assert.equal(el('url').value,site+'#studies/'+area+'/'+(tag||'all'))
    links.add(el('guide').href)
    for(const n of show()){
      const editions=all(n,'[data-code]')
      const head=n.querySelector('h3 a')
      const active=tag?editions.find(a=>a.dataset.code===tag):editions[0]
      if(tag||key(n))assert.equal(head.href,active.href)
      chosen++
      if(!key(n))continue
      for(const a of (tag ? [active] : editions)){
        const href=a.href,code=a.dataset.code
        assert.doesNotMatch(href,/undefined|null|NaN/)
        variants++
        const u=new URL(href)
        const q=new URLSearchParams(u.hash.slice(1))
        switch(key(n)){
          case 'campus-rooms':assert.equal(u.hash,'#'+r.campusRooms);break
          case 'semester-lab':assert.equal(u.hash, '#'+({barcelona:'madrid',bruxelles:'brussels'}[area]||area));break
          case 'japan-rent':
          case 'room-message':assert.equal(q.get('area'),area);break
          case 'rent-library': assert.equal(q.get('rent'),[r.c,area,r.u].join('/'));break
          case 'term-budget':
            assert.equal(q.get('a'),area)
            assert.notEqual(q.get('b'),area)
            assert.equal(q.get('unit'),r.u)
            assert.equal(q.get('fx'),meta.fx[code])
            break
          case 'minimum-stay':assert.equal(u.hash,'#compare/'+area+'.'+r.minimum);break
          case 'exam-rent': assert.equal(u.hash.slice(1),r.exam);break
          case 'budget-steps':assert.equal(u.hash,'#'+area+(r.c==='JP'?'/60000/70000/room':'/700/800/room'));break
          case 'waseda-exchange':assert.equal(area,'tokyo');assert.equal(u.hash,'#budget');break
          case 'room-board':assert.equal(u.hash,'#'+area);break
          case 'lease-dates':assert.equal(u.hash,'#'+area+'/3/5');break
          case 'lower-rent':assert.equal(u.hash,'#'+area+'-'+r.lowerRent);break
          case 'rent-deposit':assert.equal(q.get('area'),area);assert.equal(q.get('unit'),r.deposit);break
          case 'italy-stays':assert.equal(q.get('a'),r.istat);assert.notEqual(q.get('b'),r.istat);break
          case 'rent-fit':assert.equal(u.hash,'#'+r.u+'-'+area);break
          case 'erasmus-rent':
            assert.equal(q.get('area'),area)
            assert.ok(meta.eligible[r.c].includes(q.get('from')))
            break
          case 'studio-or-room':assert.equal(u.searchParams.get('area'),area);break
          case 'campus-lines':assert.equal(u.hash.slice(1),r.lines);break
          case 'semester-gaps':assert.equal(u.hash.slice(1),r.gap);break
        }
        if(!key(n).startsWith('video-')){
          const group=key(n)+'/'+code
          const current=examples.get(group)
          if(!current || (current.area==='milan' && area!=='milan') ||
               ['porto','gaeta','bruxelles','barcelona'].includes(area))
            examples.set(group,{area,href,kind:key(n)})
        }
      }
    }
  }
}
stats.empty=empty;stats.combos=combos;stats.selected=chosen;stats.scenarios=variants;stats.routes=links.size
if(!process.argv.includes('--fast'))assert.equal(links.size,892)
for(const [hash,area,tag] of [['#studies/sao-joao-da-madeira/zh-hant','sao-joao-da-madeira','zh-hant'],
 ['#studies/bruxelles/fr','bruxelles','fr'],['#studies/all/ja','','ja'],
 ['#studies/tokyo/all','tokyo',''],['#studies/constructor/toString','',''],
 ['#studies/constructor/constructor','',''],['#studies/%3Cother/zh','','']]){
 restore(hash)
 assert.equal(el('city').value,area)
 assert.equal(el('lang').value,tag)
}
for(const [term,area] of [['米兰','milan'],['FUKUOKA','fukuoka'],['東京','tokyo'],['Wien','vienna'],
    ['Brussels','bruxelles'],['São João da Madeira','sao-joao-da-madeira'],['Barcellona','barcellona'],
    ['Barcelona','barcelona'],['만하임','mannheim']]){
 active('keywords',term,'input')
 assert.ok(show().length,term)
 assert.equal(el('context').hidden,false,term)
 assert.ok(el('guide').href.endsWith('/'+area),term)
 assert.equal(el('share').hidden,true)
 assert.equal(w.location.href,site+'#studies')
}
for (const [phrase,k,topic] of [['Milan deposit','milan','rent-deposit'],['fianza madrid','madrid','rent-deposit'],
  ['米兰押金','milan','rent-deposit'],['東京家賃','tokyo','term-budget'],['Kaution Berlin','berlin','rent-deposit']]){
  active('keywords',phrase,'input')
  assert.ok(el('guide').href.endsWith('/'+k),phrase)
  const row=show().find(r=>key(r)===topic)
  assert.ok(row,phrase)
  assert.ok(row.querySelector('h3 a').href.includes('='+k),phrase)
}
active('keywords','Milan Madrid','input')
assert.equal(el('context').hidden,true)
active('keywords','Bocconi','input')
assert.ok(show().length>0)
active('keywords','<unknown>@invalid.example/?private=yes','input')
assert.equal(show().length,0)
assert.equal(el('share').hidden,true)
assert.doesNotMatch(w.location.href+el('url').value,/private|unknown/)
el('clear').click()
assert.equal(show().length,77)
assert.equal(w.document.activeElement,el('city'))
for (const query of ['payroll','首薪','umzug','gaji','월급']) {
  active('keywords',query,'input')
  assert.ok(show().some(n=>key(n)==='first-pay'),query)
  el('clear').click()
}
for (const [query,area] of [['Vienna landlord','vienna'],['米兰房东','milan'],['東京内見','tokyo'],['Berlin Zimmeranfrage','berlin']]) {
  active('keywords',query,'input')
  const row=show().find(n=>key(n)==='room-message')
  assert.ok(row,query)
  assert.ok(row.querySelector('h3 a').href.endsWith('#area='+area))
  el('clear').click()
}
for (const [kind,terms] of [
 ['read-rent',['furigana','共益费','租屋廣告','水道光熱費','후리가나','iklan sewa']],
 ['budget-steps',['monthly rent cap','Mietgrenze','房租预算','huurgrens']],
 ['waseda-exchange',['Sodai-ryo','交換留学生寮','早稻田','와세다대']],
 ['keys-at-eight',['IELTS','student accommodation','英语听力','ingles escucha']],
 ['fle-logement',['loyer corrigé','FLE A2','role play rent','法语租房']]
]) {
  for (const word of terms) {
    active('keywords',word,'input')
    const row=show().find(n=>key(n)===kind)
    assert.ok(row,word)
    assert.ok(all(row,'[data-code]').every(a=>a.href.startsWith(site+kind+'/')))
    el('clear').click()
  }
}
for(const [phrase,k] of [['東京光熱費','tokyo'],['横浜 家具付き','yokohama'],['名古屋水电费','nagoya'],['Fukuoka utilities','fukuoka']]){
  active('keywords',phrase,'input')
  const row=show().find(n=>key(n)==='japan-rent')
  assert.ok(row,phrase)
  assert.ok(all(row,'[data-code]').every(a=>a.href.endsWith('#area='+k)))
  el('clear').click()
}
w.close()
for(const [file,id] of [['milan-campus-after-metro.html',''],['ostuni-affitto-annuale.html','annual']]){
  for (const lang of ['en','it','zh']) {
    const page=dom(text(join(docs,file)),site+file+'#'+lang)
    for (const script of all(page.document,'script[src]')){
      const url=canonical(script.src)
      assert.ok(url.startsWith(site))
      page.eval(text(join(docs,url.slice(site.length))))
    }
    const root=id ? page.document.getElementById(id) : page.document.documentElement
    assert.equal(root.lang.split('-')[0],lang)
    page.close()
  }
}
stats.languageFragments=6
if(!process.argv.includes('--directory-only')) {
 let verified=0
 for(const {kind,href,area} of examples.values()){
   const base=canonical(href).slice(site.length),dir=join(docs,base)
   const doc=dom(text(join(dir,'index.html')),href)
   const get=id=>doc.document.getElementById(id)
   const url=new URL(href),params=new URLSearchParams(url.hash.slice(1))
   try{
     for(const script of all(doc.document,'script[src]')){
       const local=canonical(script.src)
       assert.ok(local.startsWith(site))
       doc.eval(text(join(docs,local.slice(site.length))))
     }
     const check=(id,value)=>assert.equal(get(id).value,value,href+' · '+id)
     if (kind==='semester-lab'){
       assert.ok(get(url.hash.slice(1)).classList.contains('exercise'))
       assert.equal(get('player').querySelectorAll('track').length,8)
       assert.equal(get('done').value,0)
     }
     if (kind==='term-budget')for(const id of ['a','b','fx','unit','ma','mb','w'])check(id,params.get(id))
     if (kind==='campus-rooms'){
       check('place',meta.areas[area].campusRooms)
       assert.equal(get(meta.areas[area].campusRooms).open,true)
     }
     if (kind==='japan-rent'){
       check('market',area)
       assert.equal(get('inputs').hidden,false)
       assert.equal(get('guide').href.split('/').pop(),area)
     }
     if (kind==='room-message'){
       const lang=area==='leuven'?'nl':{IT:'it',DE:'de',AT:'de',PT:'pt',FR:'fr',BE:'fr',JP:'ja',ES:'es'}[meta.areas[area].c]
       check('to',lang)
       assert.equal(get('area').hidden,false)
       assert.ok(get('area').href.endsWith('/'+area))
     }
     if (kind==='keys-at-eight'){
       assert.equal(href,site+'keys-at-eight/')
       assert.equal(area,'milan')
       assert.equal(doc.document.documentElement.lang,'en')
       assert.equal(get('actions').hidden,false)
     }
     if (kind==='fle-logement'){
       assert.equal(href,site+'fle-logement/')
       assert.equal(area,'lyon')
       assert.equal(doc.document.documentElement.lang,'fr')
       assert.equal(get('check').parentElement.hidden,false)
     }
     if(kind==='budget-steps'){
       check('k',area)
       check('kind','room')
       check('lo',url.hash.split('/')[1])
       check('hi',url.hash.split('/')[2])
     }
     if (kind==='waseda-exchange'){
       check('cap','80000');check('power','3000')
       assert.equal(get(url.hash.slice(1)).tagName,'SECTION')
       assert.equal(get('results').querySelectorAll('.hall').length,3)
     }
     if (kind==='room-board'){check('scenario',area);assert.ok(get(area).tagName==='ARTICLE')}
     if (kind==='lease-dates') {
       check('where',area);check('start','3');check('months','5')
       assert.ok(get('guide').href.endsWith('/'+area))
     }
     if (kind==='lower-rent') {check('select-area',url.hash.slice(1));assert.ok(get(url.hash.slice(1)).classList.contains('area-row'))}
     if (kind==='rent-library')check('area-select',area)
     if (kind==='rent-deposit'||kind==='erasmus-rent'){
        check('area',area);check('unit',params.get('unit'))
        if(kind==='erasmus-rent')check('from',params.get('from'))
     }
     if (kind==='minimum-stay')check('first',url.hash.split('/')[1])
     if (kind==='exam-rent'||kind==='semester-gaps')check('school',url.hash.slice(1))
     if (kind==='campus-lines')check('sel-campus',url.hash.split('/')[0].slice(1))
     if (kind==='studio-or-room')check('area',area)
     if (kind==='italy-stays')assert.ok(get('place-a').textContent.includes(params.get('a')),href)
     if (kind==='rent-fit')assert.equal(doc.last?.id,url.hash.slice(1))
     verified++
   } finally {doc.close()}
 }
 stats.activated=verified
 if(!process.argv.includes('--fast'))assert.equal(verified,178 + budgetSteps[0].dataset.langs.split(' ').length)
}
assert.deepEqual(errors,[])
console.log(JSON.stringify(stats,null,2))
