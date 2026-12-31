'use strict'
const assert=require('node:assert/strict')
const fs=require('node:fs')
const {join}=require('node:path')
const {JSDOM,VirtualConsole}=require('jsdom')
const input=file=>fs.readFileSync(join(__dirname,file),'utf8')
const dictionary=JSON.parse(input('local.json'))
const run=input('counter.js')
const site='https://jason-shen2.github.io/catcasa-rental-data/lower-rent/'
const counts={editions:0,entries:0,literal:0,shared:0,clipboard:0,denied:0,stale:0}
async function edition([lang,text]) {
  const sub=lang==='en'?'':lang+'/'
  const file=input('../docs/lower-rent/'+sub+'index.html')
  const errors=[]
  const monitor=new VirtualConsole().on('jsdomError',e=>errors.push(e.message))
  const win=new JSDOM(file,{runScripts:'outside-only',url:site+sub+'#getafe-room',virtualConsole:monitor}).window
  const doc=win.document, el=key=>doc.getElementById(key)
  const all=s=>Array.from(doc.querySelectorAll(s))
  const tick=()=>new Promise(resolve=>win.setTimeout(resolve,0))
  const card=el('local-card'),original=card.previousElementSibling
  const firstText=el('area-text').textContent
  const source=el('area-source'),rows=all('tr.area-row')
  const language=all('.languages a').map(a=>[a,a.href])
  const read=(row,key)=>text[key].replace(/\{([a-z]+)\}/g,(_,id)=>row.dataset[id])
  assert.equal(rows.length,85)
  assert.equal(language.length,9)
  assert.equal(el('area-help').textContent,text.literal)
  assert.equal(el('area-copy').hidden,true)
  const css=doc.createElement('style')
  css.textContent=input('rent.css')
  doc.head.append(css)
  assert.equal(el('getafe-room').nextElementSibling.className,'fixed-figures')
  assert.equal(win.getComputedStyle(el('getafe-room').nextElementSibling).display,'table-row')
  for (const row of rows) {
    assert.equal(row.querySelector('.read-anchor').hash,'#'+row.id)
    const other=row.nextElementSibling
    const snap=other.textContent
    assert(snap.includes(read(row,'quote')))
    assert(snap.includes(read(row,'subset')))
    assert(snap.includes(text.over100+' — '+row.dataset.hundred))
    assert(snap.includes(text.over500+' — '+row.dataset.five))
    assert(snap.includes(text.limit))
    counts.literal++
  }
  const picker=el('select-area')
  let clip
  const mock={}
  Object.defineProperty(win.navigator,'clipboard',{value:mock})
  mock.writeText=async t=>{clip=t}
  win.eval(run)
  assert.equal(el('area-help').textContent,text.how)
  assert.equal(all('.fixed-figures,.read-anchor').length,0)
  assert.equal(el('area-title').textContent,el('getafe-room').dataset.heading)
  const check=row=>{
    assert.equal(card.previousElementSibling,row)
    assert.equal(picker.value,row.id)
    assert.equal(all('.read-figure[aria-current=true]').length,1)
    assert.equal(row.querySelector('.read-figure').getAttribute('aria-current'),'true')
    assert.equal(source.href,site+sub+'#'+row.id)
    const search=row.querySelector('a.direct-search')
    assert.equal(el('area-search').href,search.href)
    assert.equal(el('area-search').hreflang,search.hreflang)
    const expected=[row.dataset.heading,read(row,'quote'),
      text.over100+' — '+row.dataset.hundred+' · '+text.over500+' — '+row.dataset.five,
      read(row,'subset'),el('evidence').dataset.scope,text.limit,el('area-stamp').textContent,source.href].join('\n')
    assert.equal(el('area-text').textContent,expected)
    if (row===original) assert.equal(firstText,expected)
    for (const [link,url] of language) {
      assert.equal(link.href,url+'#'+row.id)
      counts.shared++
    }
  }
  check(el('getafe-room'))
  for(const row of rows) {
    row.querySelector('button').click()
    check(row)
    const before=win.location.href
    assert.equal(before,source.href)
    el('area-copy').click()
    await tick()
    assert.equal(clip,el('area-text').textContent)
    assert.equal(el('copy-state').textContent,text.copied)
    assert.equal(win.location.href,before)
    counts.clipboard++
    counts.entries++
  }
  await tick()
  picker.value=rows[3].id
  rows.at(-1).querySelector('button').click()
  check(rows.at(-1))
  let done
  mock.writeText=async()=>{await new Promise(resolve=>{done=resolve})}
  el('area-copy').click()
  picker.value=rows[3].id
  el('go').click()
  done()
  await tick()
  check(rows[3])
  assert.equal(el('copy-state').textContent,'')
  counts.stale++
  mock.writeText=async()=>{throw new Error('Clipboard disabled')}
  el('area-copy').click()
  await tick()
  assert(el('area-citation').open)
  assert.equal(win.getSelection().toString(),el('area-text').textContent)
  assert.equal(el('copy-state').textContent,text.fallback)
  counts.denied++
  win.location.hash=rows[2].id
  await tick()
  check(rows[2])
  assert(!el('area-citation').open)
  win.location.hash='method'
  await tick()
  assert.equal(el('area-text').textContent,firstText)
  for (const [link,url] of language) assert.equal(link.href,url)
  assert.equal(win.localStorage.length+win.sessionStorage.length,0)
  assert.deepEqual(errors,[])
  win.close()
  counts.editions++
}
;(async()=>{for(const entry of Object.entries(dictionary))await edition(entry)
console.log(JSON.stringify(counts,null,2))})().catch(e=>{console.error(e);process.exitCode=1})
