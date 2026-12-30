// Exercise the charts and links without network access, tracking or storage.
'use strict'
const assert=require('node:assert/strict')
const fs=require('node:fs')
const path=require('node:path')
const {JSDOM,VirtualConsole}=require('jsdom')
const site='https://jason-shen2.github.io/catcasa-rental-data/metro/'
const root=path.join(__dirname,'../docs/metro')
const raw=name=>fs.readFileSync(path.join(root,name),'utf8')
const script=raw('metro.js')
const old='line-groups.csv', now='milan-room-lines-2026-12-30.csv'
const ids=['M1','M2','M3','M4','M5']
const caps='500 550 600 650 675 700 750 800 850 900 all'.split(' ')
const errors=[],counts={editions:0,hydrated:0,states:0,archived:0,links:0,jumps:0,prices:0,rank:0,frontier:0,share:0,localeLinks:0,copyFallback:0,fragmentChecks:0}
function sheet(file) {
 const data={}
 for(const l of raw(file).trim().split(/\r?\n/).slice(1)){
   const v=l.split(',')
   const [cap,lines,total,n]=file===old?[v[0],v[1],v[3],v[5]]:[v[2],v[3],null,v[5]]
   const r=data[cap]||={}
   if(total!==null)r.city=Number(total)
   r[lines]=Number(n)
 }
 for(const cost of caps)assert.equal(Object.keys(data[cost]).length,32)
 return data
}
const samples={'17':sheet(old),'30':sheet(now)}
const labels=JSON.parse(fs.readFileSync(path.join(__dirname,'words.json'),'utf8'))
const langFiles={en:'index.html',it:'it.html',zh:'zh.html'}
async function test(tag,initialHash='',lite=false){
 const events=new VirtualConsole()
 events.on('jsdomError',err=>errors.push(String(err)))
 const source=raw(langFiles[tag])
 const canonical=site+(tag==='en'?'':langFiles[tag])
 const dom=new JSDOM(source,{runScripts:'outside-only',url:canonical+initialHash,pretendToBeVisual:true,virtualConsole:events})
 try{
 const w=dom.window,d=w.document
 const one=css=>{const el=d.querySelector(css);assert(el,css);return el}
 const all=css=>[...d.querySelectorAll(css)]
 const set=(el,v)=>{el.value=v;el.dispatchEvent(new w.Event('change',{bubbles:true}))}
 const reset=hash=>{w.history.replaceState(null,'',canonical+hash);w.dispatchEvent(new w.HashChangeEvent('hashchange'))}
 let copied
 w.fetch=()=>{throw Error('unexpected fetch')}
 w.HTMLElement.prototype.scrollIntoView=function(){assert.equal(this.id,'compare')}
 Object.defineProperty(w.navigator,'clipboard',{value:{writeText:async value=>{copied=value}}})
 const words=labels[tag],payload=JSON.parse(one('#sample').textContent)
 const expectedLines=all('[data-line]').map(b=>b.dataset.line)
 assert.deepEqual(expectedLines,ids)
 const order=()=>all('[data-row]').map(n=>n.dataset.row)
 function check(first,cap,edition,keep,hydrated=true){
   const q=samples[edition][cap]
   assert.equal(one('#sample-day').dateTime,'2026-12-'+edition)
   assert.equal(one('#foot-date').dateTime,'2026-12-'+edition)
   assert.equal(one('#max').value,cap)
   assert.equal(one('#other-budget').value,cap)
   assert.equal(one('#keep').checked,keep)
   assert.equal(one('[data-line][aria-pressed=true]').dataset.line,first)
   assert.equal(one('[data-edition][aria-pressed=true]').dataset.edition,edition)
   assert.equal(one('#scope-note').textContent,edition==='17'?words.historical:words.summary)
   const pack=ids.filter(n=>n!==first).map(n=>{
     const combined=q[[first,n].sort().join('+')]
     return {n,total:combined,extra:combined-q[first],both:q[first]+q[n]-combined}
   }).sort((a,b)=>b.extra-a.extra||a.n.localeCompare(b.n))
   assert.deepEqual(order(),pack.map(v=>v.n))
   all('tr[data-row]').forEach((tr,i)=>{
     const v=pack[i]
     assert.equal(tr.querySelector('.tag').textContent,v.n)
     assert.equal(tr.querySelector('b').textContent,'+'+v.extra)
     assert.equal(Number(tr.querySelector('.shared').textContent),v.both)
     assert.equal(Number(tr.querySelector('.sum').textContent),v.total)
     counts.rank++
   })
   const expected=Object.entries(q).filter(([name])=>name!=='city'&&(!keep||name.includes(first)))
   all('.choices tbody tr').forEach((tr,i)=>{
     const matches=expected.filter(([name])=>name.split('+').length===i+1)
     const peak=Math.max(...matches.map(([name,n])=>n))
     assert.equal(tr.cells[2].textContent,peak+' / '+q.city)
     assert.equal(Number(tr.cells[3].textContent),q.city-peak)
     for(const [name,n]of matches)if(n===peak)assert(tr.cells[1].textContent.includes(name.split('+').join(' + ')))
     counts.frontier++
   })
   const links=all('#searches a')
   assert.equal(links.length,6)
   for(const [j,link]of links.entries()){
     const u=new URL(link.href)
     assert.equal(u.origin,'https://catcasa.io')
     assert.equal(u.pathname,'/explore')
     const params={term:'long',types:'room',lang:tag}
     if(j!==5)params.lines=j===0?first:[first,ids.filter(n=>n!==first)[j-1]].join(',')
     if(cap!=='all')params.max=cap
     assert.equal([...u.searchParams].length,Object.keys(params).length)
     assert.deepEqual(Object.fromEntries(u.searchParams),params)
     assert(!u.hash)
     assert(link.getAttribute('aria-label').includes(link.textContent))
     counts.links++
   }
   const chosen='#line='+first+'&rent='+cap+(keep?'&keep=1':'')+'&sample='+edition
   if(hydrated)for(const a of all('[data-locale]')){
     assert.equal(new URL(a.href).hash,chosen)
     counts.localeLinks++
   }
   return chosen
 }
 const first=payload.start,limit=String(payload.limit)
 check(first,limit,'30',false,false)
 assert(!one('#show-comparison').getAttribute('style'))
 assert.equal(all('.rent-compare tbody tr').length,11)
 for(const [i,row]of all('.rent-compare tbody tr').entries()){
    const g=samples['30'][caps[i]]
    const total=g['M1+M2']
    assert.deepEqual([...row.cells].slice(1).map(td=>Number(td.textContent)),[g.M1,g.M2,g.M1+g.M2-total,total-g.M1,total,g.city])
    counts.prices++
 }
 w.eval(script)
 assert.equal(one('#show-comparison').hidden,false)
 if(lite){
   const params=new URLSearchParams(initialHash.slice(1))
   check(params.get('line'),params.get('rent'),params.get('sample')||'17',params.get('keep')==='1')
   counts.fragmentChecks++
   return
 }
 check(first,limit,'30',false)
 counts.hydrated++
 for(const version of ['17','30']){
  one('[data-edition="'+version+'"]').click()
  for(const f of ids){
    one('[data-line="'+f+'"]').click()
    for(const [i,v]of caps.entries()){
     set(one(i%2?'#other-budget':'#max'),v)
     for(const keep of [false,true]){
       if(one('#keep').checked!==keep)one('#keep').click()
       const fragment=check(f,v,version,keep)
       assert.equal(w.location.hash,fragment)
       counts.states++
       if(version==='17')counts.archived++
     }
    }
  }
  const copy=one('#copy')
  copy.click()
  await new Promise(resolve=>setImmediate(resolve))
  assert.equal(copied,canonical+w.location.hash)
  counts.share++
 }
 for(const [i,btn] of all('.rent-compare [data-limit]').entries()){
    btn.click()
    check('M1',caps[i],'30',false)
    assert.equal(d.activeElement.id,'compare')
    counts.jumps++
 }
 reset('#line=M5&rent=800&keep=1')
 check('M5','800','17',true)
 reset('#line=M2&rent=900&sample=30')
 check('M2','900','30',false)
 reset('#method')
 check('M2','900','30',false)
 reset('#line=cat&rent=__proto__&sample=99')
 check(first,limit,'30',false)
 w.navigator.clipboard.writeText=async()=>{throw Error('denied')}
 one('#copy').click();await new Promise(resolve=>setImmediate(resolve))
 assert.equal(one('#plain').hidden,false)
 assert.equal(one('#plain').value,canonical+'#line='+first+'&rent='+limit+'&sample=30')
 counts.copyFallback++
 assert.equal(w.localStorage.length+w.sessionStorage.length,0)
 assert(!/NaN|undefined|Infinity/.test(d.body.textContent))
 assert.equal(all('[id]').length,new Set(all('[id]').map(n=>n.id)).size)
 counts.editions++
 }finally{dom.window.close()}
}
;(async()=>{
 for(const tag of Object.keys(langFiles)){
   await test(tag)
   for(const hash of ['#line=M4&rent=500&keep=1','#line=M4&rent=650&sample=30','#line=M2&rent=all&sample=17']){
      await test(tag,hash,true)
   }
 }
 assert.deepEqual(errors,[])
 assert.equal(counts.states,660)
 console.log(JSON.stringify(counts,null,2))
})().catch(e=>{console.error(e);process.exitCode=1})
