// Node 22+ and jsdom 26.1. No remote assets, real browser or OS clipboard.
'use strict'
const assert = require('node:assert/strict')
const {JSDOM,VirtualConsole} = require('jsdom')
const fs = require('node:fs')
const path = require('node:path')
const routing = require('./examples.json')
const profiles = require('./profiles.json')
const {readFileSync:read} = fs
const folder=path.join(__dirname,'../docs/rent-deposit')
const script=read(path.join(folder,'cash.js'),'utf8')
assert(!/XMLHttpRequest|document\.cookie|fetch\(|new Image|sendBeacon|localStorage|sessionStorage|innerHTML|\.submit\(/.test(script))
const n={examplesByGroup:0,withoutScript:0,languages:0,groups:0,thresholds:0,matchedLinks:0,examples:0,invalid:0,copy:0,hash:0,manual:0,preloaded:0}
function euros(v,lang) {
  const nf = new Intl.NumberFormat('en-US',{minimumFractionDigits:v%100?2:0,maximumFractionDigits:2})
  const str = nf.format(v/100)
  if (['zh-Hans','en','ja'].includes(lang)) return '€'+str
  const converted=str.replaceAll('.',':').replaceAll(',',({'pt-PT':'\xa0',fr:'\u202f'})[lang]||'.').replaceAll(':',',')
  if(lang==='nl')return '€\xa0'+converted
  return converted+'\xa0€'
}
async function test(p) {
  const html=read(path.join(folder,p.slug,'index.html'),'utf8')
  const errors=[]
  const base='https://jason-shen2.github.io/catcasa-rental-data/rent-deposit/'+(p.slug?p.slug+'/':'')
  const opts={runScripts:'outside-only',pretendToBeVisual:true,virtualConsole:new VirtualConsole().on('jsdomError',e=>errors.push(e.message))}
  const main=new JSDOM(html,{...opts,url:base})
  const win=main.window,doc=win.document
  const target=id=>doc.getElementById(id)
  const txt=id=>target(id).textContent
  const {rows,ui,types,sources,ask}=JSON.parse(txt('frozen'))
  const snapshot=()=>['sample','sum','place','range','rent_mid-val','deposit_mid-val','groupName','active0','active1','over',
      'gap','limit','localNote','ref','total-val','later-val','now-val','balance','balance-label'].map(txt)
  const before=snapshot()
  assert.equal(doc.documentElement.lang,p.lang)
  const ids=[...doc.querySelectorAll('[id]')].map(e=>e.id)
  assert.equal(new Set(ids).size,ids.length)
  assert.equal(doc.querySelectorAll('#data tbody tr').length,101)
  assert.equal(doc.querySelectorAll('#two tbody tr').length,31)
  assert.equal(doc.querySelectorAll('h1').length,1)
  assert.equal(doc.querySelectorAll('link[hreflang]').length,10)
  assert.equal(target('area').options.length,78)
  assert.equal(Object.keys(rows).length,101)
  const data=Object.values(rows)
  assert.equal(new Set(data.map(v=>v.display)).size,78)
  for(const a of doc.querySelectorAll('a[href^="#"]'))assert(target(a.hash.slice(1)),a.hash)
  const targetRoute = (row,view=doc) => {
    const target = view.getElementById('example')
    const group = routing.pages[row.id+'/'+row.type]
    const requested = p.lang.split('-')[0]
    const locale = group.languages.includes(requested)?requested:'en'
    const path = 'https://catcasa.io/'+locale+'/'+row.id+'/by-price/'+group.page+'#move-in'
    assert.equal(target.href,path)
    assert.equal(target.hreflang,locale)
    assert.equal(target.search,'')
    assert.equal(target.textContent,routing.text[p.lang].compareLimit+' · '+locale.toUpperCase()+' ↗')
    assert.equal(view.getElementById(target.getAttribute('aria-describedby')).textContent,routing.text[p.lang].scopeLimit)
    return target.href
  }
  const startURL = targetRoute(rows[p.id+'/room'])
  n.withoutScript++
  const copied=[]
  win.navigator.clipboard={writeText:async v=>copied.push(v)}
  win.eval(script)
  assert.deepEqual(snapshot(),before,p.lang+' initial content differs')
  const money=amt=>euros(amt,p.lang)
  const fill=(id,v,type='change')=>{
    target(id).value=String(v)
    target(id).dispatchEvent(new win.Event(type,{bubbles:true}))
  }
  const hash=(hash)=>{
    win.history.replaceState(null,'',base+hash)
    win.dispatchEvent(new win.HashChangeEvent('hashchange'))
  }
  n.languages++
  for(const row of data) {
    fill('area',row.id)
    assert.deepEqual([...target('unit').options].map(a=>a.value),types.filter(t=>rows[row.id+'/'+t]))
    fill('unit',row.type)
    assert.equal(txt('place'),row.display)
    assert.equal(txt('sum'),money(row.pair_mid))
    assert.equal(txt('range'),money(row.pair_q1)+' – '+money(row.pair_q3))
    assert.equal(txt('rent_mid-val'),money(row.rent_mid))
    assert.equal(txt('deposit_mid-val'),money(row.deposit_mid))
    assert.equal(target('sensitivity').hidden,row.all_pairs_mid===row.pair_mid)
    assert.equal(target('frequent').hidden,!row.concentrated)
    if(row.all_pairs_mid!==row.pair_mid)assert(txt('sensitivity').includes(money(row.all_pairs_mid)))
    if(row.above_one===null)assert.equal(txt('over'),ui.masked)
    else assert(txt('over').includes(String(row.above_one)))
    assert.equal(txt('ask'),ask[row.country])
    assert.equal(target('ref').href,sources[row.country].url)
    assert.equal(target('guide').href,row.guide)
    assert.equal(target('guide').hreflang,new URL(row.guide).pathname.split('/')[1])
    assert.equal(target('listings').href,row.listings)
    targetRoute(row)
    n.examplesByGroup++
    const query=new URL(row.listings).searchParams
    assert.equal(query.get('lang'),p.site)
    assert.equal(query.get('types'),row.type==='apartment'?'one-bedroom,multi-bedroom':row.type)
    assert.equal(query.get('term'),'long')
    n.matchedLinks+=2
    const filtered='#area='+row.id+'&unit='+row.type
    assert.equal(win.location.href,base+filtered)
    for(const a of doc.querySelectorAll('nav a'))assert.equal(a.hash,filtered)
    assert.equal(target('caps').hidden,row.cap===null)
    assert.equal(target('withheld').hidden,row.cap!==null)
    if(row.cap!==null) {
      assert(txt('limit').includes(money(row.cap*2)))
      assert.equal(Number(txt('active0')),row.within_rent)
      assert.equal(Number(txt('active1')),row.within_both)
      assert(txt('gap').includes(String(row.within_rent-row.within_both)))
      const tr=target('limits-'+row.id+'-'+row.type)
      assert.deepEqual([...tr.cells].slice(-3).map(z=>Number(z.textContent)),[row.within_rent,row.within_both,row.within_rent-row.within_both])
      for (const [i,q] of [row.within_rent,row.within_both].entries()) {
        const width=parseFloat(target('activebar'+i).style.width)
        assert(Math.abs(width/100-q/row.matched)<0.000001)
      }
      n.thresholds++
    } else {
      assert.equal(txt('gap')+txt('limit')+txt('active0')+txt('active1'),'')
    }
    hash(filtered)
    assert.equal(target('area').value,row.id)
    assert.equal(target('unit').value,row.type)
    n.groups++
  }
  const invalid=['#area=oops&unit=room','#area=rome&unit=room&unit=studio','#area=constructor&unit=__proto__','#area=__proto__&unit=room','#area=%3C&unit=room','#area=rome&unit=room&cash=3800']
  for(const h of invalid){
    const prev=snapshot()
    const saved=target('example').href
    hash(h)
    assert.deepEqual(snapshot(),prev)
    assert.equal(target('example').href,saved)
    n.hash++
  }
  hash('')
  assert.deepEqual(snapshot(),before)
  const fields=['rent','deposit','due','fees','cash'].map(k=>'v-'+k)
  function assign(vec){vec.forEach((v,i)=>fill(fields[i],v,'input'))}
  const checkUser=(v,expected)=>{
    assign(v)
    assert(!target('outputs').hidden&&target('err').hidden)
    let [r,d,u,f,amount]=expected
    const remaining=amount-r-u-f
    assert.equal(txt('total-val'),money(r+d))
    assert.equal(txt('now-val'),money(r+u+f))
    assert.equal(txt('later-val'),money(d-u))
    assert.equal(txt('balance'),money(Math.abs(remaining)))
    assert.equal(txt('balance-label'),remaining>0?ui.left:remaining===0?ui.exact:ui.short)
    assert.equal(win.location.href,base)
    assert.equal(target('example').href,startURL)
    n.manual++
  }
  checkUser(p.sample,p.sample.map(a=>a*100))
  n.examples++
  checkUser(['７００','８００','１２３．４５','30,05','1111.12'],[70000,80000,12345,3005,111112])
  checkUser(['2,01','0','0','0','0'],[201,0,0,0,0])
  checkUser(['0.01','0','0','0.02','0.03'],[1,0,0,2,3])
  checkUser(Array(5).fill('999999.99'),Array(5).fill(99999999))
  for(const bad of ['1.002','2,100','1,000.00','-10','1e2','Infinity','NaN','', ' ', '0','1000000','123abc']){
    assign([bad,0,0,0,0])
    assert(target('outputs').hidden&&!target('err').hidden)
    assert.equal(txt('now-val')+txt('balance'),'')
    n.invalid++
  }
  assign([1000,500,501,0,900])
  assert(target('outputs').hidden&&target('v-due').getAttribute('aria-invalid')==='true')
  target('clear').click()
  assert(fields.every(k=>target(k).value==='') && target('outputs').hidden)
  target('restore').click()
  assert.deepEqual(snapshot(),before)
  const custom=['12345.67','5432.10','0','23','400']
  assign(custom)
  fill('area','lisbon')
  fill('unit','studio')
  target('share').click()
  target('mail').click()
  await new Promise(resolve=>setImmediate(resolve))
  assert.equal(txt('perma'),ui.ready)
  assert.equal(txt('askFeedback'),ui.ready)
  assert.deepEqual(copied,[base+'#area=lisbon&unit=studio',ask.PT])
  win.navigator.clipboard=undefined
  targetRoute(rows['lisbon/studio'])
  target('share').click()
  await new Promise(resolve=>setImmediate(resolve))
  assert(txt('perma').includes(copied[0]))
  assert(!txt('perma').includes(custom[0]))
  assert.deepEqual(fields.map(k=>target(k).value),custom)
  n.copy+=3
  assert.equal(win.localStorage.length+win.sessionStorage.length,0)
  win.close()
  const preview=new JSDOM(html,{...opts,url:base+'#area=milan&unit=apartment'})
  preview.window.eval(script)
  await new Promise(r=>preview.window.requestAnimationFrame(r))
  const get=id=>preview.window.document.getElementById(id)
  assert.equal(get('area').value,'milan')
  assert.equal(get('unit').value,'apartment')
  assert.equal(get('sum').textContent,money(405000))
  assert.equal(get('v-rent').value,String(p.sample[0]))
  targetRoute(rows['milan/apartment'],preview.window.document)
  n.preloaded++
  preview.window.close()
  assert.deepEqual(errors,[])
}
;(async()=>{
  for(const p of profiles)await test(p)
  assert.equal(n.groups,909)
  assert.equal(n.thresholds,279)
  assert.equal(n.examplesByGroup,909)
  assert.equal(n.withoutScript,9)
  console.log(JSON.stringify(n,null,2))
})().catch(e=>{console.error(e);process.exitCode=1})
