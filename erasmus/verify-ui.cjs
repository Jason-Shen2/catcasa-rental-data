// Offline tests. Install jsdom 26 separately. No browser, clipboard, analytics or listing requests.
'use strict'
const assert = require('node:assert/strict')
const fs = require('node:fs')
const path = require('node:path')
const {JSDOM, VirtualConsole} = require('jsdom')
const profiles = require('./profiles.json')
const copy = require('./copy.json')
const base = 'https://jason-shen2.github.io/catcasa-rental-data/erasmus-rent/'
const root = path.resolve(__dirname,'../docs/erasmus-rent')
const main = fs.readFileSync(path.join(root,'study.js'),'utf8')
const counts={editions:0,combinations:0,counts:0,types:0,links:0,manual:0,invalid:0,malformed:0,priceTests:0,privacyTests:0,reset:0,print:0,deep:0,staticExamples:0}
function money(n,lang) {
  const c = Math.trunc(n+0.5000000001)
  const [t,d] = {'fr':['\u202f',','],'pt-PT':['\xa0',','],'en':[',','.'],'zh-Hans':[',','.']}[lang]||['.',',']
  let num = String(Math.trunc(c/100)).replace(/(\d)(?=(\d{3})+$)/g,'$1'+t)+(c%100?d+String(c%100).padStart(2,'0'):'')
  return lang==='nl'?'€\xa0'+num:['en','zh-Hans'].includes(lang)?'€'+num:num+'\xa0€'
}
async function test(p){
  const l=p.lang,u=copy[l],canonical=base+(p.slug?p.slug+'/':'')
  const html=fs.readFileSync(path.join(root,p.slug,'index.html'),'utf8')
  const errors=[], vc=new VirtualConsole().on('jsdomError',e=>errors.push(e.message))
  const {window:w}=new JSDOM(html,{url:canonical,runScripts:'outside-only',virtualConsole:vc})
  const d=w.document,$=s=>d.getElementById(s),txt=s=>$(s).textContent
  const [initial,payload]=[JSON.parse(d.querySelector('[type="application/ld+json"]').textContent),JSON.parse(txt('dataset'))]
  const options=id=>Array.from($(id).options).map(o=>o.value)
  const snapshot=()=>['gap-label','balance','grant','cost','per','days','rate','ratio','group','spread','median','sample-ref','rule','result-name'].map(txt).concat(['homes','guide','evidence'].map(id=>$(id).href))
  const original=snapshot()
  assert.equal($('fields').disabled,true)
  assert.equal(d.documentElement.lang,l)
  assert.equal(d.querySelector('h1').textContent,u.h1)
  assert.equal(initial['@graph'].length,3)
  assert.equal(payload.items.length,265)
  assert.equal(d.querySelectorAll('link[hreflang]').length,9)
  assert.equal(d.querySelectorAll('nav a').length,8)
  assert.equal(d.querySelectorAll('#examples tbody tr').length,8)
  assert.equal(d.querySelectorAll('#findings tbody tr').length,8)
  assert.equal(d.querySelectorAll('[id^="rule-"]').length,8)
  assert.equal(d.querySelectorAll('form').length,0)
  const originalLinks=[...d.querySelectorAll('a')].map(a=>a.href)
  const change=(id,value)=>{ $(id).value=value;$(id).dispatchEvent(new w.Event(['rent','price','award'].includes(id)?'input':'change',{bubbles:true})) }
  const hash=fragment=>{w.history.replaceState(null,'',fragment);w.dispatchEvent(new w.HashChangeEvent('hashchange'))}
  const micro=()=>new Promise(res=>setImmediate(res))
  let copies=[],printed=0
  w.print=()=>{printed++}
  for(const id of ['fetch','XMLHttpRequest','WebSocket'])w[id]=()=>{throw new Error('No network')}
  w.eval(main)
  assert.equal($('fields').disabled,false)
  assert.equal(d.styleSheets.length,0)
  assert.deepEqual(snapshot(),original)
  assert.deepEqual([...d.querySelectorAll('a')].map(a=>a.href),originalLinks)
  $('share').click();await micro()
  assert.equal($('fallback').hidden,false)
  const current=canonical+'#from='+p.id+'&area='+p.area+'&unit='+p.unit+'&rent=5'
  assert.equal($('copy-link').value,current)
  counts.manual++
  Object.defineProperty(w.navigator,'clipboard',{value:{writeText:async s=>{copies.push(s)}}})
  for(const a of d.querySelectorAll('a[data-example]')){
    a.click()
    assert.equal(d.activeElement,$('tool-title'))
    const params=new URLSearchParams(a.hash.slice(1))
    for(const f of ['unit','from','area','rent'])assert.equal($(f).value,params.get(f))
    assert.equal(txt('balance'),a.closest('tr').querySelector('strong').textContent)
    assert.equal(txt('grant'),a.closest('tr').children[2].querySelector('small').textContent)
    counts.staticExamples++
  }
  const ids=new Set(payload.items.map(x=>x.id))
  for(const s of profiles) {
    change('from',s.id)
    const candidates=payload.items.filter(x=>x.country!==s.from)
    assert.deepEqual(new Set(options('area')),new Set(candidates.map(x=>x.id)))
    for(const zone of ids) {
      const choices=candidates.filter(x=>x.id===zone)
      if(!choices.length)continue
      change('area',zone)
      assert.deepEqual(new Set(options('unit')),new Set(choices.map(r=>r.type)))
      counts.types++
      for(const x of choices) {
        change('unit',x.type)
        const rate = (['AT','IT','DE','BE','FR'].includes(x.country) ? s.group1 : s.group2)*100
        const grant=rate*s.days/30
        assert.equal(txt('days'),String(s.days))
        assert.equal(txt('rule'),u.rules[s.id])
        assert.equal($('extra').hidden,!s.extra)
        assert.equal($('evidence').href,s.source)
        assert.equal(txt('median'),money(x.mid,l))
        assert.equal(txt('cost'),money(x.mid*5,l))
        assert.equal(txt('grant'),money(grant,l))
        assert.equal(txt('per'),money(grant/5,l))
        assert.equal(txt('balance'),money(Math.abs(x.mid*5-grant),l))
        assert.equal(txt('gap-label'),x.mid*5===grant?u.covered:(x.mid*5>grant?u.gap:u.above))
        assert.equal($('answer').hidden,false)
        assert.equal($('time-line').hidden,false)
        const live=new URL($('homes').href)
        assert.equal(live.origin,'https://catcasa.io')
        assert.equal(live.searchParams.get('term'),'long')
        assert.equal(live.searchParams.get('lang'),p.site)
        assert.equal(live.searchParams.get('types'),x.type==='apartment'?'one-bedroom,multi-bedroom':x.type)
        assert.equal(live.pathname,({milan:'/explore',paris:'/paris'})[x.id]||'/cities/'+x.id)
        assert.ok($('guide').href.endsWith('/'+x.id))
        counts.links+=2
        $('share').click()
        assert.equal(copies.at(-1),canonical+'#from='+s.id+'&area='+x.id+'&unit='+x.type+'&rent=5')
        counts.combinations++
      }
    }
  }
  for(const x of ['https://no.test','-4','0','13','1.5',' ','12a','03']) {
    change('rent',x)
    assert.equal($('answer').hidden,true);assert.equal(txt('balance'),'')
    assert.equal($('share').disabled,true)
    counts.invalid++
  }
  $('reset').click()
  assert.deepEqual(snapshot(),original)
  const x=payload.items.find(y=>y.id===p.area && y.type===p.unit)
  for(let i=1;i<=12;i++) {
    change('rent',String(i))
    assert.equal(txt('cost'),money(x.mid*i,l))
    counts.counts++
  }
  for(const field of ['price','award'])for(const v of ['–','-1','12 500','12,50.30','3.800','1e6','NaN','9999999','€50','1,299.95']){
    change(field,v);assert.equal($('answer').hidden,true);assert.equal(txt('error'),u.validation)
    assert.equal($('print').disabled,true)
    change(field,'');assert.equal($('answer').hidden,false)
    counts.invalid++
  }
  const sensitive='783.47',secret='1470,29'
  const n=copies.length
  hash('#from=utrecht&area=milan&unit=room&rent=6')
  change('price',sensitive);change('award',secret)
  assert.equal(txt('cost'),money(78347*6,l))
  assert.equal(txt('balance'),money(78347*6-147029,l))
  assert.equal(txt('per'),money(147029/6,l))
  assert.ok($('share').disabled && $('time-line').hidden && $('grant-line').hidden)
  assert.equal($('fallback').hidden,true)
  assert.equal($('copy-link').value,'')
  $('share').click();await micro()
  assert.equal(copies.length,n)
  assert.equal(txt('copied'),u.personal)
  assert.ok(![w.location.href,...d.querySelectorAll('a')].map(String).some(s=>s.includes(sensitive)||s.includes('1470')))
  assert.ok(!w.localStorage.length && !w.sessionStorage.length && !d.cookie)
  counts.privacyTests++
  $('print').click();assert.equal(printed,1);counts.print++
  for (const [r,a,lab] of [['100','600',u.covered],['0','100',u.above],['0','0',u.covered],['99999,99','0',u.gap],['0.01','0.05',u.gap]]){
    change('price',r);change('award',a)
    assert.equal(txt('gap-label'),lab)
    if(r==='0')assert.equal(txt('ratio'),'—')
    counts.priceTests++
  }
  for (const [f,v] of [['area','rome'],['unit','apartment'],['from','bologna']]){
    change('price','34');change('award','211');change(f,v)
    assert.equal($('price').value+$('award').value,'')
    assert.equal($('share').disabled,false)
    assert.equal($('time-line').hidden,false)
    if(f==='from')assert.equal($('area').value,'lisbon')
    counts.reset++
  }
  for(const invalid of ['#from=utrecht&area=milan&unit=room&rent=5&price=233','#from=bologna&area=rome&unit=room&rent=5','#from=leuven&area=vienna&unit=room&rent=5','#from=wien&area=liege&unit=room&rent=13','#area=tokyo','#from=__proto__&area=two&unit=room&rent=1','#from=utrecht&from=ehu&area=lille&unit=room&rent=5','#from=fu&area=porto&unit=room&rent=2.1']){
    hash(invalid);assert.equal(txt('warning'),u.stale);assert.deepEqual(snapshot(),original)
    counts.malformed++
  }
  hash('#from=wien&area=bologna&unit=room&rent=5')
  assert.equal(txt('balance'),money(130667,l))
  assert.equal(txt('grant'),money(199333,l))
  assert.equal(txt('warning'),'')
  counts.deep++
  hash('#from=utrecht&area=jerez-de-la-frontera&unit=room&rent=5')
  assert.equal(txt('balance'),money(700,l))
  assert.equal(txt('gap-label'),u.above)
  counts.deep++
  $('reset').click()
  assert.deepEqual(snapshot(),original)
  assert.deepEqual(errors,[])
  counts.editions++
  w.close()
}
;(async()=>{
  for(const p of profiles)await test(p)
  assert.equal(counts.combinations,14840)
  console.log(JSON.stringify(counts,null,2))
})().catch(e=>{console.error(e);process.exitCode=1})
