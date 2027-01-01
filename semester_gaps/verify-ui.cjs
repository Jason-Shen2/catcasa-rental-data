const assert=require('node:assert/strict')
const {readFileSync:read}=require('node:fs')
const {resolve,join}=require('node:path')
const {JSDOM,VirtualConsole}=require('jsdom')
const cases=JSON.parse(read(join(__dirname,'cases.json')))
const root=resolve(__dirname,'../docs/semester-gaps')
const code=read(join(root,'plan.js'),'utf8')
const home='https://jason-shen2.github.io/catcasa-rental-data/semester-gaps/'
const editions=['','fr/','de/','zh/','nl/']
const keys=['start','end','key','check','night','fee']
const fmt=['en-GB','fr-BE','de-DE','zh-CN','nl-BE']
const checks={pages:0,examples:0,custom:0,rejected:0,prints:0,offers:0,quoteErrors:0}
for (const [k,slug] of editions.entries()){
  const url=home+slug
  const errors=[]
  const console=new VirtualConsole()
  console.on('jsdomError',e=>errors.push(e.message))
  const {window:w}=new JSDOM(read(join(root,slug,'index.html'),'utf8'),{url,runScripts:'outside-only',virtualConsole:console})
  const doc=w.document,el=id=>doc.getElementById(id),all=q=>[...doc.querySelectorAll(q)]
  const number=id=>Number(el(id).textContent)
  const num=new Intl.NumberFormat(fmt[k],{style:'currency',currency:'EUR',minimumFractionDigits:0,maximumFractionDigits:2})
  const values=()=>keys.map(key=>el(key).value)
  const fire=(key,raw)=>{
    const input=el(key)
    input.value=String(raw)
    input.dispatchEvent(new w.Event(key==='school'?'change':'input',{bubbles:true}))
    assert.deepEqual(errors,[])
  }
  const valid=(early,covered,late,euros)=>{
    assert.equal(el('outcome').hidden,false)
    assert.equal(el('error').hidden,true)
    assert.deepEqual([number('early'),number('covered'),number('late'),number('all'),number('gaps')],[early,covered,late,early+covered+late,early+late])
    assert.equal(el('price').textContent.replace(/\s/g,''),num.format(euros).replace(/\s/g,''))
    assert.equal(el('ranges').hidden,early+late===0)
    assert.equal(el('late-gap').hidden,!late)
    assert.equal(el('early-gap').hidden,!early)
    assert.equal(el('print').disabled,false)
    assert.equal(el('warning').hidden,!!covered&&!!(early+late))
    assert.ok(Math.abs(all('.bar i').reduce((n,p)=>n+parseFloat(p.style.width),0)-100)<.0002)
  }
  const test=(input,expected)=>{
    input.forEach((v,i)=>fire(keys[i],v))
    valid(...expected)
    assert.ok(w.location.href===url||cases.some(x=>w.location.hash==='#'+x.id))
    assert.ok(!w.location.search)
    assert.ok(all('nav a').every(a=>!a.search&&cases.some(x=>a.hash==='#'+x.id)))
    checks.custom++
  }
  assert.equal(new Set(all('[id]').map(e=>e.id)).size,all('[id]').length)
  assert.equal(all('h1').length,1)
  assert.equal(all('article').length,14)
  assert.equal(all('article blockquote').length,14)
  assert.equal(all('form,iframe,script[src^=http]').length,0)
  assert.deepEqual(all('link[hreflang]').map(l=>l.href),[...editions,''].map(part=>home+part))
  assert.equal(all('link[rel=canonical]')[0].href,url)
  assert.ok(all('label[for]').every(l=>el(l.htmlFor)))
  assert.equal(all('a[href^="#"]').every(a=>el(a.hash.slice(1))),true)
  assert.equal(all('.fields')[0].hidden,true)
  assert.equal(number('gaps'),1)
  assert.equal(number('covered'),152)
  assert.equal(el('nojs').hidden,false)
  w.Element.prototype.scrollIntoView=function(){}
  w.print=()=>checks.prints++
  w.eval(code)
  assert.deepEqual(errors,[])
  checks.pages++
  assert.equal(el('nojs').hidden,true)
  assert.equal(all('.fields')[0].hidden,false)
  valid(0,152,1,70)
  const expected=[[0,152,1,70],[0,138,1,70],[0,125,2,130],[3,124,0,190],[4,142,0,250],[7,139,0,430],[0,111,35,2110],[7,111,21,1700],
    [8,141,0,490],[8,119,0,490],[26,119,0,1570],[5,123,0,310],[4,126,6,620],[8,122,0,490]]
  for(const [j,c] of cases.entries()){
    fire('school',c.id)
    assert.deepEqual(values(),[...c.dates,'60','10'])
    assert.equal(el('data-link').hash,'#'+c.id)
    valid(...expected[j])
    fire('night',99)
    el('reset').click()
    valid(...expected[j])
    const b=all('[data-example]')[j]
    assert.equal(b.hidden,false)
    b.click()
    valid(...expected[j])
    el('print').click()
    checks.examples++
  }
  const campusCode=(c)=>k===4 || k===2&&!['vienna','munich','dresden'].includes(c.market) ? 'en' : ['en','fr','de','zh'][k]
  for(const [i,c] of cases.entries()) {
    fire('school',c.id)
    const city='https://catcasa.io/'+campusCode(c)+'/'+c.market
    assert.equal(el('city-line').hidden,false)
    assert.equal(el('city-href').href,city)
    assert.equal(el(c.id).querySelector('.pick a').href,city)
    assert.ok(el('city-name').textContent)
    const [early,covered,late]=expected[i]
    assert.equal(el('early-offer').hidden,!(early&&covered))
    if(!early||!covered)continue
    assert.equal(el('premium').value,'0')
    assert.equal(el('proposed').value,c.earlier||c.dates[0])
    // Independent calculation. Count positive-length stays at each end and round in cents.
    for(const [rate,fee] of [[6000,1000],[1379,541],[0,499],[0,0]]) {
      fire('night',rate/100)
      fire('fee',fee/100)
      const cents=n=>n ? rate*n+fee : 0
      for (const n of new Set([0,1,Math.floor(early/2),early-1].filter(v=>v<early))) {
        const date=new Date(Date.parse(c.dates[0])+86400000*n).toISOString().slice(0,10)
        fire('proposed',date)
        const remain=cents(n)+cents(late)
        const cutoff=cents(early)+cents(late)-remain
        for (const pay of [0,cutoff,cutoff+1]) {
          fire('premium',String((pay/100).toFixed(2)).replace('.',','))
          assert.equal(el('quote-error').hidden,true)
          assert.equal(el('quote-result').hidden,false)
          const result={remaining:remain,'break-even':cutoff,'final-cost':remain+pay,difference:Math.abs(cutoff-pay)}
          for(const [id,amount] of Object.entries(result)) {
            assert.equal(el(id).textContent.replace(/\s/g,''),num.format(amount/100).replace(/\s/g,''))
          }
          const key=pay<cutoff?'less':pay>cutoff?'more':'equal'
          assert.equal(el('difference-label').textContent,JSON.parse(el('config').textContent).labels[key])
          assert.equal(w.location.href,url+'#'+c.id)
          checks.offers++
        }
      }
    }
    for(const [id,input]of [['proposed',''],['proposed',c.dates[2]],['proposed','2000-01-01'],['premium','-42'],['premium','10000'],['premium','1,000'],['premium','Infinity']]){
      el('reset').click()
      fire(id,input)
      assert.equal(el('quote-error').hidden,false)
      assert.equal(el('quote-result').hidden,true)
      assert.equal(el(id).getAttribute('aria-invalid'),'true')
      valid(...expected[i])
      checks.quoteErrors++
    }
    el('reset').click()
  }
  fire('school','lille-welcome')
  fire('premium','200,50')
  assert.equal(el('break-even').textContent,num.format(420))
  assert.equal(el('difference').textContent,num.format(219.5))
  fire('proposed','2027-01-03')
  assert.equal(el('break-even').textContent,num.format(490))
  fire('key','2027-01-03')
  assert.equal(el('early-offer').hidden,true)
  fire('key','2027-01-02')
  assert.equal(el('early-offer').hidden,true)
  fire('key','2027-01-11')
  fire('start','2027-01-05')
  assert.equal(el('proposed').value,'2027-01-05')
  assert.equal(el('premium').value,'200,50')
  assert.ok(all('[href]').every(a=>!a.href.includes('200,50')&&!a.href.includes('2027-01-05')))
  fire('school','madrid-spring')
  test(['2027-01-21','2027-05-29','2027-01-26','2027-05-08','60','10'],[5,102,21,1580])
  fire('school',cases[0].id)
  test(['2027-01-24','2027-06-25','2027-01-22','2027-06-25'],[0,152,0,0])
  test(['2027-03-29','2027-08-03','2027-03-01','2027-07-31'],[0,124,3,190])
  test(['2027-03-27','2027-03-31','2027-03-28','2027-03-30','56,29','9,08'],[1,2,1,130.74])
  test(['2027-10-30','2027-11-03','2027-10-30','2027-11-03'],[0,4,0,0])
  test(['2028-02-27','2028-03-01','2028-02-28','2028-02-29',0,0],[1,1,1,0])
  test(['2027-09-01','2027-09-03','2027-09-03','2027-09-10','10.01','0.99'],[2,0,0,21.01])
  test(['2027-09-01','2027-09-03','2027-01-01','2027-02-28','10','1'],[0,0,2,21])
  test(['2027-09-01','2027-09-02','2027-08-31','2027-09-01','60','10'],[0,0,1,70])
  test(['2027-09-01','2027-09-11','2027-09-02','2027-09-07','3,50','7'],[1,5,4,31.5])
  for(const [key,raw] of [['start','2000-02-30'],['start','2200-01-01'],['end',''],['end','2027-01-24'],['check','2027-01-01'],
      ['key','2027-06-25'],['fee','-10'],['night','1e2'],['fee','1,234'],['night',''],['night','10000'],['fee','NaN']]){
    el('reset').click()
    fire(key,raw)
    assert.equal(el('outcome').hidden,true)
    assert.equal(el('error').hidden,false)
    assert.equal(el('print').disabled,true)
    assert.equal(el(key).getAttribute('aria-invalid'),'true')
    checks.rejected++
  }
  el('reset').click()
  for(const s of cases) {
    w.history.replaceState(null,'','#'+s.id)
    w.dispatchEvent(new w.Event('hashchange'))
    assert.equal(el('school').value,s.id)
  }
  w.history.replaceState(null,'','#start=2028-10-29')
  w.dispatchEvent(new w.Event('hashchange'))
  assert.equal(el('school').value,'padua-welcome')
  assert.deepEqual(values(),[...cases.at(-1).dates,'60','10'])
  assert.deepEqual(errors,[])
  assert.equal(w.localStorage.length+w.sessionStorage.length+w.document.cookie.length,0)
  w.close()
}
console.log(JSON.stringify(checks))
