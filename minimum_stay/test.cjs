// Uses jsdom from the test environment. Reads the published CSV and first HTML without a server.
'use strict'
const assert = require('node:assert/strict')
const {readFileSync:read} = require('node:fs')
const {join:join} = require('node:path')
const {JSDOM,VirtualConsole} = require('jsdom')
const base = 'https://jason-shen2.github.io/catcasa-rental-data/minimum-stay/'
const docs = join(__dirname,'../docs/minimum-stay')
const script = read(join(docs,'minimum.js'),'utf8')
const raw = read(join(docs,'minimum-stay-2026-12-30.csv'),'utf8')
assert.ok(!raw.includes('"'))
const table = new Map(),places = new Set()
for (const line of raw.trim().split('\n').slice(1)){
  const [at,cc,id,place,type,limit,...cells]=line.split(',')
  assert.match(at,/^2026-12-30T06/)
  const k=id+'.'+type
  if(!table.has(k))table.set(k,{id,cc,type,values:new Map()})
  const data=table.get(k)
  assert.ok(!data.values.has(limit) && cells.length===14 && cells[13]==='0')
  data.values.set(limit,cells.map(Number))
  places.add(id)
}
assert.equal(places.size,90)
assert.equal(table.size,119)
const keys=[...table.keys()]
const limits=[...table.get(keys[0]).values.keys()]
const reports=['en','zh','zh-hant','fr','it','es','de','pt','ja','nl','ko','id']
const marker=process.argv.includes('--fast')
const tests=marker ? ['en','zh','nl'] : reports
const stats={languages:tests.length,firstHTML:0,pairs:0,totals:0,bars:0,empty:0,validNoMatch:0,maps:0,examples:0,localExamples:0,shared:0,rejected:0}
const errors=[]
const num=node=>{
  const s=node.textContent.replace(/[,\. +\u00a0\u202f]/g,'')
  assert.match(s,/^\d+$/)
  return Number(s)
}
async function check(tag,index) {
  const site=base+(tag==='en'?'':tag+'/')
  const doc=read(join(docs,tag==='en'?'':tag,'index.html'),'utf8')
  const channel=new VirtualConsole()
  channel.on('jsdomError',x=>errors.push([tag,x.message.slice(0,170)]))
  const w=new JSDOM(doc,{url:site,runScripts:'outside-only',pretendToBeVisual:true,virtualConsole:channel}).window
  try {
    const d=w.document,el=id=>d.getElementById(id)
    const input=JSON.parse(el('state').textContent)
    const reset=parts=>{
      w.history.replaceState(null,'',site+'#compare/'+parts.join('/'))
      w.dispatchEvent(new w.HashChangeEvent('hashchange'))
    }
    const controls=['first','second','months','limit'].map(el)
    const selected=()=>controls.map(el=>el.value)
    assert.deepEqual(selected(),input.initial)
    assert.equal(el('controls').hidden,true)
    assert.equal(new Set([...d.querySelectorAll('[id]')].map(x=>x.id)).size,d.querySelectorAll('[id]').length)
    assert.equal(d.querySelectorAll('tbody tr').length,119)
    assert.equal(d.querySelectorAll('h1').length,1)
    assert.equal(d.querySelector('[rel="canonical"]').href,site)
    assert.equal(d.querySelectorAll('link[hreflang]').length,13)
    assert.equal(d.querySelectorAll('.use[hidden]').length,120)
    assert.equal(d.querySelectorAll('form,iframe,img,script[src^="http"]').length,0)
    assert.equal(d.querySelectorAll('link[rel=stylesheet]').length,1)
    for (const item of d.querySelectorAll('tbody tr')){
      const k=item.querySelector('button').dataset.key
      const v=table.get(k).values.get('all')
      assert.deepEqual([...item.children].slice(2,8).map(num),[0,3,5,6,9,12].map(i=>v[i]))
      stats.firstHTML++
    }
    const verify=parts=>{
      assert.deepEqual(selected(),parts)
      const [a,b,length,cap]=parts
      const month=+length
      const scale=Math.max(1,...[a,b].map(k=>table.get(k).values.get(cap)[0]))
      for (const [i,k] of [a,b].entries()){
        const p=el(i?'set-b':'set-a')
        const q=s=>p.querySelector(s)
        const item=table.get(k)
        const v=item.values.get(cap)
        const masked=v[0]-v[month]-v[13]
        const expected={sample:item.values.get('all')[0],within:v[0],passed:v[month],longer:masked}
        if (!v[0])stats.empty++
        if (v[0]&&!v[month])stats.validNoMatch++
        assert.equal(q('.place').textContent,input.countries[item.cc])
        assert.equal(q('.type').textContent,input.rows[k].unit)
        assert.equal(q('h3').textContent,input.rows[k].n)
        for(const [field,value] of Object.entries(expected)){
          assert.equal(num(q('[data-field="'+field+'"]')),value,tag+' '+k+' '+field)
        }
        assert.deepEqual([...p.querySelectorAll('.exact dd')].map(num),v.slice(1,13))
        for(const [j,li]of [...p.querySelectorAll('.bars li')].entries()){
          assert.equal(li.classList.contains('current'),j+1===month)
          assert.ok(Math.abs(parseFloat(li.querySelector('i').style.height)-v[j+1]*100/scale)<=.05000001)
          stats.bars++
        }
        assert.equal(q('.empty').hidden,v[month]>0)
        const ceiling=limits.find(x=>item.values.get(x)[month]>0)
        const duration=v.slice(1,13).findIndex(n=>n>0)
        assert.equal(q('.first-cap').textContent,ceiling?input.caps[ceiling]:input.noHit)
        assert.equal(q('.first-month').textContent,duration<0?input.noHit:String(duration+1))
        const next=limits[limits.indexOf(cap)+1]
        assert.equal(q('.extra').hidden,month===12)
        if(month<12)assert.equal(num(q('.extra dd')),v[month+1]-v[month])
        assert.equal(q('.next').hidden,!next)
        if(next)assert.equal(num(q('.next dd')),item.values.get(next)[month]-v[month])
        assert.equal(q('.options').hidden,month===12&&!next)
        const href=new URL(q('a.map').href)
        assert.equal(href.origin,'https://catcasa.io')
        assert.equal(href.pathname,({milan:'/explore',paris:'/paris'}[item.id]||'/cities/'+item.id))
        const params={term:'long',types:item.type==='apartment'?'one-bedroom,multi-bedroom':item.type,
          lang:({fr:'fr',it:'it',zh:'zh','zh-hant':'zh'})[tag]||'en'}
        if(cap!=='all')params.max=cap
        assert.deepEqual(Object.fromEntries(href.searchParams),params)
        assert.equal([...href.searchParams].length,Object.keys(params).length)
        const example=q('a.examples-link')
        const link=new URL(example.href)
        const native={de:['munich','berlin','vienna','frankfurt-am-main','dusseldorf','hamburg','paris'],
          es:['madrid','barcelona','valencia','bilbao','seville'],pt:['lisbon','porto']}
        const edition=native[tag]?.includes(item.id)?tag:params.lang
        assert.equal(link.origin,'https://catcasa.io')
        assert.equal(link.pathname,'/'+edition+'/'+item.id)
        assert.equal(link.hash,'#rent-budget')
        assert.equal(example.hreflang,({pt:'pt-PT',zh:'zh-Hans'})[edition]||edition)
        assert.equal(example.querySelector('span').textContent,({de:'Deutsch',es:'Español',pt:'Português',en:'English',zh:'简体中文',fr:'Français',it:'Italiano'})[edition])
        const targetParams={term:'long',types:params.types,rentMonths:String(month)}
        if(cap!=='all')targetParams.max=cap
        assert.deepEqual(Object.fromEntries(link.searchParams),targetParams)
        assert.equal([...link.searchParams].length,Object.keys(targetParams).length)
        stats.examples++
        if(edition===tag && native[tag])stats.localExamples++
        const translated=({DE:'de',AT:'de',IT:'it',FR:'fr',BE:'fr',PT:'pt-PT',ES:'es'})[item.cc]
        assert.equal(q('blockquote').lang,translated)
        assert.equal(q('blockquote').textContent,input.questions[translated.split('-')[0]])
        stats.totals++;stats.maps++
      }
      stats.pairs++
    }
    verify(input.initial)
    w.fetch=()=>{throw Error('No network expected')}
    w.HTMLElement.prototype.scrollIntoView=()=>{}
    w.eval(script)
    assert.equal(el('controls').hidden,false)
    verify(input.initial)
    const normal=marker?8:keys.length
    const pick=(id,term)=>{
      const control=el(id)
      control.value=term
      control.dispatchEvent(new w.Event('change'))
    }
    for(let j=0;j<normal;j++){
      const k=keys[j]
      const v=[k,keys[(j+37)%keys.length],String((index+j)%12+1),limits[(index+3*j)%14]]
      reset(v)
      verify(v)
      const opt=el('languages').querySelector('[hreflang="en"]')
      assert.equal(opt.hash,'#compare/'+v.join('/'))
      const swap=keys[(j+61)%keys.length]
      d.querySelector('button[data-key="'+swap+'"]').click()
      assert.equal(controls[0].value,swap)
      assert.deepEqual(selected().slice(1),v.slice(1))
      assert.equal(w.location.hash,'#compare/'+selected().join('/'))
    }
    if(!marker){
      for(const m of Array.from({length:12},(_,i)=>String(i+1))){
        pick('months',m)
        for(const cap of limits){
          pick('limit',cap)
          assert.equal(controls[3].value,cap)
          assert.equal(controls[2].value,m)
          verify(selected())
        }
      }
    }
    reset(['bruxelles.studio','padua.room','5','1600'])
    verify(['bruxelles.studio','padua.room','5','1600'])
    reset(['vienna.apartment','paris.studio','12','all'])
    verify(['vienna.apartment','paris.studio','12','all'])
    for(const k of keys.slice(0,marker?5:keys.length)){
      reset([k])
      const peer=input.rows[k].peer
      assert.deepEqual(selected(),[k,peer,'5','all'])
      assert.equal(table.get(k).type,table.get(peer).type)
      assert.notEqual(k,peer)
      assert.ok(num(el('set-a').querySelector('[data-field="within"]'))>=30)
      stats.presetLinks=(stats.presetLinks||0)+1
    }
    for (const tail of ['x','__proto__','constructor','bologna.room/padua.room/0/800','bologna.room/padua.room/13/700','bologna.room/padua.room/5/605','a%3Csvg%3E','bologna.room/padua.room/1/400/injected','a'.repeat(190)]){
      reset(tail.split('/'))
      assert.deepEqual(selected(),input.initial)
      stats.rejected++
    }
    pick('first','barcellona.room')
    pick('second','barcelona.room')
    verify(selected())
    assert.notEqual(d.querySelector('#set-a .map').href,d.querySelector('#set-b .map').href)
    el('share').click()
    await new Promise(resolve=>setImmediate(resolve))
    assert.equal(el('manual').hidden,false)
    assert.equal(el('paste').value,site+'#compare/'+selected().join('/'))
    el('close').click()
    let written
    Object.defineProperty(w.navigator,'clipboard',{value:{writeText:async text=>{written=text}}})
    el('share').click()
    await new Promise(resolve=>setImmediate(resolve))
    assert.equal(written,site+'#compare/'+selected().join('/'))
    for(const button of d.querySelectorAll('.copy-ask')){
      button.click()
      await new Promise(resolve=>setImmediate(resolve))
      assert.equal(el('status').hidden,false)
      assert.equal(written,button.parentElement.querySelector('blockquote').textContent)
    }
    stats.shared+=4
    assert.doesNotMatch(d.body.textContent,/\b(?:NaN|undefined|Infinity)\b/)
    assert.equal(w.localStorage.length+w.sessionStorage.length,0)
  }finally{w.close()}
}
;(async()=>{
 for(const [i,tag] of tests.entries())await check(tag,i)
 assert.deepEqual(errors,[])
 assert.equal(stats.examples,stats.maps)
 if(!marker)assert(stats.localExamples>=20)
 console.log(JSON.stringify(stats,null,2))
})().catch(error=>{console.error(error);process.exitCode=1})
