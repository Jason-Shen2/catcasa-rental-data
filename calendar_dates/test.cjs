// Run offline with jsdom installed outside this repository.
const {JSDOM,VirtualConsole}=require('jsdom')
const assert=require('node:assert/strict')
const fs=require('node:fs'),path=require('node:path')
const root=path.resolve(__dirname,'../docs/lease-dates')
const read=f=>fs.readFileSync(path.join(root,f),'utf8')
const csv=f=>read(f).trim().split(/\r?\n/).slice(1).map(line=>line.split(','))
const periods=csv('calendar-links.csv'),units=csv('five-or-six.csv')
const pair=new Map(units.map(u=>[[u[3]||u[2]||'all',u[4]].join('/'),u.slice(6).map(Number)]))
const ref=new Map(periods.map(u=>[[u[3]||u[2]||'all',+u[4].slice(5,7),u[6]].join('/'),u]))
const words=JSON.parse(fs.readFileSync(path.join(__dirname,'words.json'),'utf8'))
const code=read('dates.js')
const base='https://jason-shen2.github.io/catcasa-rental-data/lease-dates/'
const url=t=>base+(t==='en'?'':t+'/')
const num=n=>Number(n.textContent.replace(/[.,\s]/g,''))
const count={languages:0,static:0,rows:0,periods:0,empty:0,sparse:0,presets:0,switches:0,shared:0,restored:0,asked:0,invalid:0}
async function verify(t) {
 const events=[], errors=[], logger=new VirtualConsole()
 logger.on('jsdomError',e=>errors.push(e.message))
 const filename=t==='en'?'index.html':t+'/index.html'
 const w=new JSDOM(read(filename),{url:url(t)+'#paris/2/3',runScripts:'outside-only',virtualConsole:logger}).window
 const d=w.document,$=id=>d.getElementById(id),all=q=>Array.from(d.querySelectorAll(q))
 w.HTMLElement.prototype.scrollIntoView=function(){w.scrolled=this.id}
 w.fetch=(...a)=>{events.push(1);throw Error('unexpected request')}
 const picks=['where','start','months'].map($)
 const rows=all('tr[data-key]')
 const ranges=all('[data-range]')
 const checkRows=(m,n)=>{
   assert.equal(rows.length,77)
   for(const tr of rows){
     const v=ref.get([tr.dataset.key,m,n].join('/'))
     assert.deepEqual(Array.from(tr.querySelectorAll('td')).map(num),[7,11,13,14,15,16].map(i=>+v[i]))
     count.rows++
   }
 }
 assert.ok(picks.every(x=>x.disabled))
 assert.deepEqual(picks.map(x=>x.value),['all','3','5'])
 assert.deepEqual(all('b[data-field="p"]').map(num),[15477,75,902,18623])
 assert.equal(all('tr[data-key] button').filter(el=>!el.hidden).length,0)
 checkRows(3,5)
 count.static++
 w.eval(code)
 assert.deepEqual(picks.map(x=>x.value),['paris','2','3'])
 assert.ok(picks.every(x=>!x.disabled))
 const fields=all('b[data-field]'),bars=all('i[data-bar]')
 const active=(id,value)=>{$(id).value=value;$(id).dispatchEvent(new w.Event('change'))}
 const update=(fragment)=>{
   w.history.replaceState(null,'',fragment)
   w.dispatchEvent(new w.HashChangeEvent('hashchange'))
 }
 const links=all('[data-i18n]')
 const expectedCounts=new Map()
 for (const [id,u] of ref) {
    const [key,m,n]=id.split('/')
    picks[0].value=key
    picks[1].value=m
    active('months',n)
    assert.deepEqual(picks.map(x=>x.value),[key,m,n])
    assert.equal($('scope').textContent,picks[0].selectedOptions[0].textContent)
    assert.equal(w.location.hash,'#'+id)
    assert.equal($('end').textContent,u[5])
    const v=u.slice(7,17).map(Number),p=pair.get([key,u[4]].join('/'))
    for(const el of fields)assert.equal(num(el),(el.dataset.field==='p'?p:v)[el.dataset.n])
    for(const el of bars)assert.equal(+el.style.flexGrow,v[el.dataset.bar])
    assert.ok(ranges.every(s=>s.textContent===u[4]+' → '+u[5]))
    assert.equal($('ask').textContent,words[t].ask.replace('{from}',u[4]).replace('{to}',u[5]))
    assert.equal($('few').hidden,!(v[6]>0&&v[6]<30))
    assert.equal($('empty').hidden,!!v[6])
    assert.equal(d.querySelector('.cheaper').hidden,!v[6])
    if(v[6]===0)count.empty++
    if(v[6]>0&&v[6]<30)count.sparse++
    if(u[3]) {
      assert.ok(!$('guide').hidden)
      assert.ok($('guide').href.endsWith('/'+key))
      assert.equal($('guide').href,d.querySelector('[data-guide="'+key+'"]').href)
    }else assert.ok($('guide').hidden&&!$('guide').hasAttribute('href'))
    if(key==='all') {
      checkRows(m,n)
      for (const a of links) {
        assert.equal(a.href,url(a.dataset.i18n)+'#'+id)
        count.switches++
      }
    }
    count.periods++
 }
 for(const tr of rows){
    tr.querySelector('button').click()
    assert.equal($('where').value,tr.dataset.key)
    assert.equal(w.scrolled,'pick')
    assert.equal(d.activeElement,$('where'))
    assert(tr.classList.contains('active'))
    count.asked++
 }
 $('preset').click()
 assert.deepEqual(picks.map(x=>x.value),[$('preset').dataset.city,'3','5'])
 count.presets++
 update('#milan')
 assert.deepEqual(picks.map(x=>x.value),['milan','3','5'])
 for (const hash of ['#unknown/3/5','#constructor/3/5','#all/3/9','#%3Ca%3E','#all/03/5','#foo/bar']) {
   update(hash)
   assert.deepEqual(picks.map(x=>x.value),['milan','3','5'])
   assert.ok($('link').value.endsWith('#milan/3/5'))
   count.invalid++
 }
 update('#bruxelles/3/5')
 assert.ok(!$('empty').hidden)
 update('#AT/4/6')
 assert.deepEqual(picks.map(x=>x.value),['AT','4','6'])
 count.restored++
 $('share').click()
 await Promise.resolve()
 assert.equal($('manual').hidden,false)
 assert.equal($('link').value,url(t)+'#AT/4/6')
 const copied=[]
 Object.defineProperty(w.navigator,'clipboard',{value:{writeText:async value=>{copied.push(value)}}})
 $('share').click()
 await Promise.resolve();await Promise.resolve();await new Promise(r=>setImmediate(r))
 assert.deepEqual(copied,[url(t)+'#AT/4/6'])
 assert.equal($('message').textContent,words[t].copied)
 assert.equal($('manual').hidden,true)
 count.shared++
 active('where','barcellona')
 assert.equal($('message').textContent,'')
 assert.equal($('guide').href.split('/').pop(),'barcellona')
 active('where','barcelona')
 assert.equal($('guide').href.split('/').pop(),'barcelona')
 assert.deepEqual(events,[])
 assert.equal(d.cookie,'')
 assert.equal(w.sessionStorage.length+w.localStorage.length,0)
 assert.deepEqual(errors,[])
 count.languages++
 w.close()
}
;(async()=>{
  const languages=process.argv.slice(2)
  for(const t of (languages.length?languages:Object.keys(words)))await verify(t)
  if(!languages.length)assert.equal(count.periods,8424)
  console.log(JSON.stringify(count,null,2))
})().catch(e=>{console.error(e);process.exitCode=1})
