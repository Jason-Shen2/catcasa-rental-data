// Execute only the checked-in script. No network or user data.
const assert=require('node:assert/strict')
const {JSDOM,VirtualConsole}=require('jsdom')
const path=require('node:path'),fs=require('node:fs')
const root=path.resolve(__dirname,'../docs/campus-rooms')
const origin='https://jason-shen2.github.io/catcasa-rental-data/campus-rooms/'
const read=f=>fs.readFileSync(path.join(root,f),'utf8')
const data=JSON.parse(fs.readFileSync(path.join(__dirname,'sample.json'),'utf8'))
const caps=data.thresholds
const rendered=read('rooms.js')
const errors=[]
const cache=new Set()
const info={editions:0,recordGroups:0,presetStates:0,ringAmounts:0,staticCells:0,buttons:0,uncapped:0,clipboard:0,manual:0,langs:0,invalid:0,prints:0}
const fold=k=>k==='en'?'':k+'/'
const text=(v,k)=>v.textContent.replace(/[\u202f\u00a0\s]/g,'')
function value(v,k){
  let z=text(v).replace('€','')
  if(!['en','zh'].includes(k))z=z.replace(',','.')
  return Number(z)
}
function view(k,hash){
  const channel=new VirtualConsole()
  channel.on('jsdomError',e=>errors.push([k,e.message]))
  const w=new JSDOM(read(fold(k)+'index.html'),{url:origin+fold(k)+hash,runScripts:'outside-only',pretendToBeVisual:true,virtualConsole:channel}).window
  return w
}
function verifyLinks(k,node,reference,amount,free){
 const links=[...node.querySelectorAll('.exits a')]
 assert.equal(links.length,reference.search.length)
 for(const [n,[area,min]] of reference.search.entries()){
   const a=links[n],l=new URL(a.href),active=min&&amount>=min
   assert.equal(l.origin,'https://catcasa.io')
   assert.equal(l.pathname,area==='milan'?'/explore':'/cities/'+area)
   assert.equal(l.searchParams.get('term'),'long')
   assert.equal(l.searchParams.get('types'),'room')
   const expected=['fr','it','zh'].includes(k)?k:'en'
   assert.equal(l.searchParams.get('lang'),expected)
   assert.equal(l.searchParams.get('max'),active?String(amount):null)
   assert.equal(l.searchParams.size,active?4:3)
   assert.equal(a.hreflang,expected)
   if(!active){
      assert.equal(a.querySelector('span').textContent,free)
      info.uncapped++
   }else assert.equal(value(a.querySelector('span'),k),amount)
   cache.add(a.href)
   info.buttons++
 }
}
async function verify(k){
 const w=view(k,''),d=w.document
 const config=JSON.parse(d.body.dataset.ui)
 const q=s=>d.querySelector(s),all=s=>[...d.querySelectorAll(s)]
 const ids=all('[id]').map(x=>x.id)
 assert.equal(ids.length,new Set(ids).size)
 assert(q('#controls').hidden)
 assert.equal(all('[data-band]').length,33)
 assert.equal(all('details.location').length,19)
 assert.equal(all('table').length,19)
 assert.equal(all('thead').length,19)
 assert.equal(all('tr.set').length,19)
 assert.equal(all('tr[data-cap]').length,114)
 assert.equal(all('h1').length,1)
 assert.equal(q('link[rel=canonical]').href,origin+fold(k))
 const schema=JSON.parse(q('script[type="application/ld+json"]').textContent)['@graph'][1]
 assert.equal(schema.spatialCoverage.length,19)
 assert.equal(schema.identifier,origin+'campus-rooms.json')
 assert.equal(schema.distribution.length,2)
 assert.equal(schema.inLanguage,d.documentElement.lang)
 const nm=x=>Number(x.replace(/\D/g,''))
 for(const c of data.centres){
   const area=d.getElementById(c.id)
   const table=area.querySelector('table'),cols=Object.entries(c.rings)
   assert(area.querySelector('h3').textContent===c.site)
   assert(area.querySelector('.geo').textContent.includes(c.lat.toFixed(6)+', '+c.lng.toFixed(6)))
   assert.equal(area.querySelector('.geo a').href,c.source)
   if(c.coordinate)assert.equal(area.querySelector('.geo a:last-child').href,c.coordinate)
   assert(area.querySelector('.phrase').textContent.length>=60)
   assert.equal(area.querySelectorAll('.line').length,cols.length)
   for(const [n,[band,row]] of cols.entries()){
     const line=area.querySelector('[data-band="'+band+'"]')
     assert.deepEqual(JSON.parse(line.dataset.pairs),row.available)
     assert.equal(nm(line.querySelector('[data-qty]').textContent),row.available[2][0])
     assert.equal(nm(line.querySelector('[data-pins]').textContent),row.available[2][1])
     const f=i=>table.tBodies[0].rows[i].cells[n+1]
     assert.equal(nm(f(0).textContent),row.ads)
     assert.equal(nm(f(1).textContent),row.points)
     assert.equal(nm(f(2).textContent),row.maxAtPoint)
     assert.equal(value(f(3),k),row.median)
     assert.equal(value(f(4),k),row.pointMedian)
     for(const [j,limit] of caps.entries()){
       const td=table.querySelector('tr[data-cap="'+limit+'"]').cells[n+1]
       assert.deepEqual(td.textContent.split('/').map(nm),row.available[j])
       info.staticCells++
     }
     info.recordGroups++
   }
   verifyLinks(k,area,c,700,config.uncapped)
 }
 let printed=0
 w.print=()=>{printed++}
 w.eval(rendered)
 assert(!q('#controls').hidden)
 q('#print').click()
 assert.equal(printed,1)
 info.prints++
 let target=''
 Object.defineProperty(w.navigator,'clipboard',{value:{writeText:async x=>{target=x}},configurable:true})
 for(const [i,limit]of caps.entries()){
   const option=q('input[value="'+limit+'"]')
   option.click()
   assert.equal(option.checked,true)
   assert.equal(value(q('[data-budget]'),k),limit)
   for (const c of data.centres){
     q('#place').value=c.id;q('#open').click()
     const area=d.getElementById(c.id)
     assert.equal(area.open,true)
     assert.equal(d.activeElement,area.querySelector('summary'))
     assert.equal(w.location.hash,'#'+c.id+'-'+limit)
     assert(all('nav a').every(a=>a.hash===w.location.hash))
     for(const [band,row] of Object.entries(c.rings)){
       const line=area.querySelector('[data-band="'+band+'"]')
       assert.equal(nm(line.querySelector('[data-qty]').textContent),row.available[i][0])
       assert.equal(nm(line.querySelector('[data-pins]').textContent),row.available[i][1])
       assert.equal(line.querySelector('.spark i').style.width.replace('%','')*1,+((100*row.available[i][0]/row.ads).toFixed(2)))
       info.ringAmounts++
     }
     assert.equal(area.querySelector('tr.set').dataset.cap,String(limit))
     assert.equal(area.querySelectorAll('.set').length,1)
     verifyLinks(k,area,c,limit,config.uncapped)
     info.presetStates++
   }
   q('#vera .copy').click()
   await new Promise(resolve=>setImmediate(resolve))
   assert.equal(target,origin+fold(k)+'#vera-'+limit)
   assert.equal(q('#vera .notice').textContent,config.copied)
   info.clipboard++
 }
 delete w.navigator.clipboard
 q('#lmu .copy').click()
 await new Promise(resolve=>setImmediate(resolve))
 assert(!q('#lmu .fallback').hidden)
 assert.equal(q('#lmu .fallback').value,origin+fold(k)+'#lmu-1000')
 info.manual++
 q('input[value="600"]').click()
 assert(q('#lmu .fallback').hidden)
 q('.example-name a').click()
 assert.equal(w.location.hash,'#lyon-600')
 q('.weight-example a').click()
 assert.equal(w.location.hash,'#science-600')
 assert(q('#science').open)
 assert.equal(q('#place').value,'science')
 w.close()
 const deep=view(k,'#madrid-500')
 deep.eval(rendered)
 assert(deep.document.getElementById('madrid').open)
 assert.equal(deep.document.getElementById('place').value,'madrid')
 assert.equal(deep.document.querySelector('input:checked').value,'500')
 assert(deep.document.querySelector('#solbosch .exits a').href.indexOf('max=')===-1)
 deep.close()
 info.langs++
 for(const bad of ['#lyon-5000','#unknown-600','#madrid--500','#madrid-700%22%3E','#%']){
   const v=view(k,bad)
   v.eval(rendered)
   assert.equal(v.document.querySelector('input:checked').value,'700')
   assert(!v.document.querySelector('details[open]'))
   v.close()
   info.invalid++
 }
 info.editions++
}
;(async()=>{
  for(let k of ['en','es','pt','de','fr','it','zh'])await verify(k)
  assert.deepEqual(errors,[])
  assert.equal(info.presetStates,798)
  assert.equal(info.ringAmounts,1386)
  assert.equal(info.uncapped>0,true)
  console.log(JSON.stringify({...info,uniqueLinks:cache.size,errorCount:errors.length},null,2))
})().catch(e=>{console.error(e);process.exitCode=1})
