// Run in the repository's JavaScript QA environment, with jsdom and axe-core available.
const fs = require('node:fs')
const path = require('node:path')
const assert = require('node:assert/strict')
const {JSDOM, VirtualConsole} = require('jsdom')
const axe = require('axe-core')
const reader = p => fs.readFileSync(path.join(__dirname, p), 'utf8')
const data = JSON.parse(reader('calendars.json'))
const script = reader('exam.js')
const root = 'https://jason-shen2.github.io/catcasa-rental-data/exam-rent/'
const languages = ['en','zh','zh-hant','it','fr','ja','de','es','pt','nl','ko','id']
const checklist = ['label','button-name','link-name','select-name','summary-name','aria-valid-attr',
  'aria-valid-attr-value','aria-allowed-attr','aria-allowed-role','duplicate-id-aria','list',
  'listitem','aria-hidden-focus','image-alt','html-has-lang','document-title','valid-lang','tabindex',
  'heading-order','aria-required-attr','html-lang-valid','th-has-data-cells','td-headers-attr','table-duplicate-name']
const result = {editions:0, rows:0, activation:0, links:0, calendars:0, requests:0, comparisons:0, zero:0, private:0, access:0}
const errors = []
const next = value => new Date(Date.parse(value) + 86400000).toISOString().slice(0,10)
const count = (start, stop) => (Date.parse(stop)-Date.parse(start))/86400000
async function check(tag) {
  const suffix = tag === 'en' ? '' : tag+'/'
  const address = root+suffix
  const html = reader('../docs/exam-rent/'+suffix+'index.html')
  const text = JSON.parse(reader('locales/'+tag+'.json'))
  const vc = new VirtualConsole()
  vc.on('jsdomError',e=>errors.push(e.message))
  const w = new JSDOM(html,{virtualConsole:vc,url:address+'#row-leuven',runScripts:'outside-only',pretendToBeVisual:true}).window
  const d = w.document, get = id=>d.getElementById(id)
  const trigger = (k,v) => { get(k).value=v;get(k).dispatchEvent(new w.Event('input',{bubbles:true})) }
  const audit = async () => {
    const v = await w.axe.run(d,{runOnly:{type:'rule', values:checklist}})
    assert.deepEqual([...v.violations].map(q=>q.id+' '+q.nodes[0].target.join(' ')),[],tag)
    result.access++
  }
  w.eval(axe.source)
  assert.equal(d.querySelectorAll('tbody tr').length,24)
  assert.equal(d.querySelectorAll('select#school option').length,24)
  const before = x => x.replaceAll('-','')
  for (const c of data) {
    const r = get('row-'+c.id)
    assert.equal(r.querySelector('a.permalink').href,address+'#row-'+c.id)
    assert.ok(r.querySelector('th').textContent.includes(c.programme))
    assert.equal(r.querySelector('a.source').href,c.source)
    assert.equal(r.querySelector('th time').dateTime,c.checked||'2026-12-29')
    assert.ok(r.querySelector('.choices').textContent.includes(text.notes[c.id]))
    assert.deepEqual([...r.querySelectorAll('p.checkout time')].map(t=>t.dateTime),[next(c.teaching_end),next(c.exam_end)])
    assert.equal(count(c.teaching_end,c.exam_end),c.nights)
    result.rows++
  }
  if(tag==='en'||tag==='zh'||tag==='nl')await audit()
  let blob, copy, downloads=0
  w.Blob = class {constructor(parts,props){this.content=parts.join('');this.type=props.type}}
  w.URL.createObjectURL = b => {blob=b;return 'blob:https://example.org/checkout'}
  w.URL.revokeObjectURL=()=>{}
  w.HTMLAnchorElement.prototype.click = function(){assert.equal(this.download,'catcasa-checkout.ics');downloads++}
  Object.defineProperty(w.navigator,'clipboard',{value:{async writeText(text){copy=text}}})
  w.eval(script)
  assert.equal(get('school').value,'leuven')
  await audit()
  let i=0
  for (const c of data) {
    const r = get('row-'+c.id)
    if (i++ % 2)r.querySelector('button').click()
    else { get('school').value=c.id;get('school').dispatchEvent(new w.Event('change')) }
    const ask = c.id==='leuven'?'nl':{BE:'fr',FR:'fr',DE:'de',AT:'de',PT:'pt',ES:'es',IT:'it',JP:'ja'}[c.country]
    assert.equal(get('school').value,c.id)
    assert.equal(get('out').value,next(c.teaching_end))
    assert.equal(get('exam').value,c.exam_end)
    assert.equal(Number(get('answer').dataset.nights),c.nights)
    assert.equal(get('official').href,c.source)
    assert.equal(get('programme').textContent,c.programme)
    assert.equal(get('exception').textContent,text.notes[c.id])
    assert.equal(get('note').lang,ask)
    assert.ok(get('note').textContent.length>25)
    assert.ok(!get('note').textContent.match(/undefined|\{(out|need)\}/))
    assert.equal(get('currency').value,c.country==='JP'?'JPY':'EUR')
    assert.equal(get('homes').href,r.querySelector('.choices a').href)
    assert.equal(get('homes').hreflang,r.querySelector('.choices a').hreflang)
    assert.ok(get('homes').href.endsWith('/'+c.city_filter))
    assert.ok(get('homes').textContent.includes(get('homes').hreflang.split('-')[0].toUpperCase()))
    assert.equal(w.location.href,address+'#'+c.id)
    assert.ok([...d.querySelectorAll('[data-edition]')].every(a=>a.hash==='#'+c.id))
    result.links++
    get('copy').click();await new Promise(resolve=>setImmediate(resolve));assert.equal(copy,get('note').textContent);result.requests++
    assert.equal(get('night').value,'')
    trigger('night','35')
    trigger('once','15')
    trigger('extension',String(35*c.nights+15))
    assert.equal(get('difference').textContent,text.tie)
    result.comparisons++
    blob=null
    get('save-dates').click()
    assert.ok(blob && blob.type.startsWith('text/calendar'))
    assert.ok(blob.content.split('\r\n').every(x=>Buffer.byteLength(x)<=75))
    assert.deepEqual([...blob.content.matchAll(/^DTSTART;VALUE=DATE:(\d{8})/gm)].map(x=>x[1]),[before(next(c.teaching_end)),before(next(c.exam_end))])
    assert.doesNotMatch(blob.content,/ATTENDEE|VALARM|MAILTO:|METHOD:REQUEST/i)
    assert.deepEqual(blob.content.replace(/\r\n /g,'').split('\r\n').filter(x=>/https?:/i.test(x)),
      Array(2).fill('URL:'+address+'#'+c.id))
    result.calendars++
    trigger('out',next(c.exam_end))
    assert.equal(get('answer').dataset.nights,'0')
    assert.equal(get('ask-block').hidden,true)
    result.zero++
    trigger('out','2027-03-24');trigger('exam','2027-03-28')
    assert.equal(get('answer').dataset.nights,'5')
    get('share').click();await new Promise(resolve=>setImmediate(resolve))
    assert.equal(copy,address+'#'+c.id)
    assert.equal(w.location.href,copy)
    assert.ok([...d.querySelectorAll('a[href]')].every(a=>!/(2027-03-24|2027-03-28|extension=|once=)/.test(a.href)))
    result.private++
    get('reset').click()
    assert.equal(+get('answer').dataset.nights,c.nights)
    result.activation++
  }
  assert.equal(downloads,24)
  assert.equal(w.localStorage.length+w.sessionStorage.length,0)
  trigger('out','');assert.equal(get('save-dates').disabled,true)
  assert.equal(get('answer').dataset.nights,'')
  assert.equal(get('ask-block').hidden,true)
  assert.doesNotMatch(d.body.textContent,/undefined|NaN/)
  w.close();result.editions++
}
async function main(){
  for(const k of languages)await check(k)
  assert.deepEqual(errors,[])
  assert.equal(result.rows,288)
  console.log(JSON.stringify(result,null,2))
}
main().catch(e=>{console.error(e);process.exit(1)})
