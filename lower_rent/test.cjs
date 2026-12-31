// NODE_PATH points at jsdom and axe-core installed outside the public tree.
const {JSDOM,VirtualConsole}=require('jsdom'),axe=require('axe-core')
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict')
const input=k=>fs.readFileSync(path.join(__dirname,k),'utf8')
const words=JSON.parse(input('words.json'))
const script=input('counter.js')
const base='https://jason-shen2.github.io/catcasa-rental-data/lower-rent/'
const checks=['label','button-name','link-name','select-name','summary-name','aria-valid-attr',
  'aria-valid-attr-value','aria-allowed-attr','aria-allowed-role','duplicate-id-aria','list',
  'listitem','aria-hidden-focus','image-alt','html-has-lang','document-title','valid-lang','tabindex','heading-order','aria-required-attr',
  'html-lang-valid','th-has-data-cells','td-headers-attr','table-duplicate-name']
let tests=0,lookups=0,panels=0,calculations=0
async function test(code){
  const sub=code==='en'?'':code+'/'
  const source=input('../docs/lower-rent/'+sub+'index.html')
  const copy=words[code],errors=[]
  const vc=new VirtualConsole()
  vc.on('jsdomError',x=>errors.push(x.message))
  const win=new JSDOM(source,{url:base+sub,pretendToBeVisual:true,runScripts:'outside-only',virtualConsole:vc}).window
  win.fetch=()=>{throw Error('Network disabled')}
  const all=q=>[...win.document.querySelectorAll(q)]
  const el=id=>win.document.getElementById(id)
  const m=new Intl.NumberFormat(win.document.documentElement.lang,{style:'currency',currency:'EUR',minimumFractionDigits:0,maximumFractionDigits:2})
  assert.equal(all('h1').length,1)
  assert.equal(all('h1')[0].textContent,copy.title)
  assert.equal(all('.area-row').length,85)
  assert.equal(all('.languages a').length,9)
  assert.equal(all('table').length,9)
  assert.equal(all('[id]').length,new Set(all('[id]').map(n=>n.id)).size)
  for(const a of all('a[href^="#"]'))assert.ok(el(a.hash.slice(1)))
  for(const a of all('.area-row th a'))assert.match(a.href,/^https:\/\/catcasa\.io\/(zh|fr|it|en)\/[a-z0-9-]+\/by-price\/1$/)
  assert.equal(all('fieldset')[0].disabled,true)
  assert.equal(el('select-area').parentElement.hidden,true)
  assert.equal(el('answers').hidden,false)
  const stages=['first-a','first-b','whole-a','whole-b','turn','first-difference','whole-difference']
  const normalize=s=>s.replace(/[\s.,]/gu,'')
  const values=()=>stages.map(k=>normalize(el(k).textContent))
  const initial=values()
  assert.ok(initial[0].includes('1470')&&initial[1].includes('1870')&&initial[2].includes('4750')&&initial[3].includes('4950'))
  async function access(){
    const audit=await win.axe.run(win.document,{runOnly:{type:'rule',values:checks}})
    const problems=[...audit.violations,...audit.incomplete]
    assert.equal(problems.length,0,JSON.stringify(problems.map(x=>[code,x.id,x.nodes[0]?.target])))
    panels++
  }
  win.eval(axe.source)
  await access()
  win.eval(script)
  assert.deepEqual(values(),initial)
  assert.equal(all('fieldset')[0].disabled,false)
  await access()
  const form=el('quotes')
  function enter(...numbers){
    numbers.forEach((n,i)=>{el(['rent-a','deposit-a','rent-b','deposit-b','months'][i]).value=n})
    const accepted=form.dispatchEvent(new win.Event('submit',{bubbles:true,cancelable:true}))
    assert(!accepted)
    tests++
  }
  function verify(ra,da,rb,db,months,style='.'){
    enter(...[ra,da,rb,db].map(x=>(x/100).toFixed(2).replace('.',style)),months)
    assert(!el('answers').hidden)
    assert(el('invalid').hidden)
    for(const [label,n]of [['first',1],['whole',months]]){
      const a=ra*n+da,b=rb*n+db
      const d=a===b?copy.even:copy[b>a?'bank':'lower'].replace('{d}',m.format(Math.abs(b-a)/100))
      assert.equal(el(label+'-a').textContent,m.format(a/100))
      assert.equal(el(label+'-b').textContent,m.format(b/100))
      assert.equal(el(label+'-difference').textContent,d)
    }
    const first=rb<ra && rb+db>ra+da ?Array.from({length:120},(_,i)=>i+1).find(x=>rb*x+db<=ra*x+da):null
    assert.equal(el('turn').hidden,!first)
    assert.equal(el('turn').textContent,first?copy.parity.replace('{n}',first):'')
    calculations++
  }
  verify(82000,65000,77000,110000,5)
  verify(82000,65000,77000,110000,9)
  verify(82000,65000,77000,110000,10)
  verify(99999,1,99998,3,2,',')
  verify(80000,0,80000,0,1)
  verify(70000,1,70100,0,12)
  verify(50000,0,49999,20000,120)
  verify(98765432109,70000,12401,2345006,120)
  for(let n=1;n<=50;n++)verify(2000+n*7209,33*n,13+n*6810,597*n+2,n,n%2?',':'.')
  for(const bad of [['',5,8,2,4],[7,'',8,2,4],[0,5,8,2,4],[-1,2,8,2,3],[9,4,0,2,2],[1,-1,2,2,3],[1,'6.777',8,2,3],['1.2.3',1,2,2,3],['1e3',3,8,2,4],[8,3,8,2,0],[8,3,8,2,121],[8,3,8,2,'2.0'],[8,3,8,2,'']]){
    enter(...bad)
    assert(!el('invalid').hidden)
    assert(el('answers').hidden)
    assert.equal(win.document.activeElement.getAttribute('aria-invalid'),'true')
  }
  form.reset()
  await new Promise(done=>setTimeout(done,8))
  assert.deepEqual(values(),initial)
  assert.equal(all('[aria-invalid]').length,0)
  const select=el('select-area')
  const buttons=all('#go')
  assert.equal(buttons.length,1)
  assert.equal(select.options.length,85)
  assert.equal(new Set([...select.options].map(t=>t.value)).size,85)
  for(const option of select.options){
    select.value=option.value
    el('go').click()
    assert.equal(win.location.hash,'#'+option.value)
    assert.equal(win.document.activeElement,el(option.value))
    assert(el(option.value).classList.contains('area-row'))
    lookups++
  }
  assert.equal(win.localStorage.length+win.sessionStorage.length,0)
  assert.equal(win.document.cookie,'')
  assert.deepEqual(errors,[])
  win.close()
}
async function run(){
  for(const code of Object.keys(words))await test(code)
  console.log(JSON.stringify({tests,calculations,lookups,panels,checks},null,2))
}
run().catch(e=>{console.error(e.stack.slice(0,830));process.exitCode=1})
