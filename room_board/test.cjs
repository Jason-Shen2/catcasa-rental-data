// Current jsdom and axe-core on NODE_PATH. No external resources or web analytics.
const {JSDOM,VirtualConsole}=require('jsdom'),axe=require('axe-core')
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict')
const read=f=>fs.readFileSync(path.join(__dirname,f),'utf8')
const words=JSON.parse(read('words.json')),script=read('board.js')
const file=read('../docs/room-board/examples.csv').trimEnd().split('\n')
const base='https://jason-shen2.github.io/catcasa-rental-data/room-board/'
const rules=['label','button-name','link-name','select-name','summary-name','aria-valid-attr',
  'aria-valid-attr-value','aria-allowed-attr','aria-allowed-role','duplicate-id-aria','list',
  'listitem','aria-hidden-focus','image-alt','html-has-lang','document-title','valid-lang','tabindex','heading-order','aria-required-attr',
  'html-lang-valid','th-has-data-cells','td-headers-attr','table-duplicate-name']
const stats={languages:0,cases:0,accessibilityStates:0,invalid:0,files:0,deepLinks:0,calculations:0}
const err=[]
const vc=new VirtualConsole()
vc.on('jsdomError',x=>err.push(x.message))
function make(html,url){
  const w=new JSDOM(html,{url,pretendToBeVisual:true,runScripts:'outside-only',virtualConsole:vc}).window
  w.HTMLElement.prototype.scrollIntoView=function(){w.lastId=this.id}
  w.fetch=()=>{throw Error('Offline')}
  return w
}
async function verify(k) {
  const prefix=k==='en'?'':k+'/',s=words[k],html=read('../docs/room-board/'+prefix+'index.html')
  const win=make(html,base+prefix),doc=win.document
  const get=id=>doc.getElementById(id),value=id=>get(id).textContent,select=q=>doc.querySelector(q)
  const fmt=id=>value(id).split('\u00a0').pop().replace(',','.')
  const set=(id,v)=>{const el=get(id);el.value=String(v);el.dispatchEvent(new win.Event(el.tagName==='SELECT'?'change':'input',{bubbles:true}))}
  const stages=()=>['a3','b3','ceiling'].map(fmt)
  win.eval(axe.source)
  async function audit(){
    const a=await win.axe.run(doc,{runOnly:{type:'rule',values:rules}})
    const findings=[...a.violations,...a.incomplete]
    assert.deepEqual(findings.map(i=>[i.id,i.nodes[0]?.target]),[],JSON.stringify(findings.map(i=>[i.id,i.nodes[0]?.target])))
    stats.accessibilityStates++
  }
  let csv,downloads=0,prints=0
  win.URL.createObjectURL=b=>{csv=b;return 'blob:local'}
  win.URL.revokeObjectURL=()=>{}
  win.HTMLAnchorElement.prototype.click=function(){assert.equal(this.download,'catcasa-room-board.csv');downloads++}
  win.print=()=>{prints++}
  async function save(){
    get('save').click()
    stats.files++
    assert.ok(csv)
    const body=await new Promise((res,rej)=>{
      const r=new win.FileReader()
      r.onload=()=>res(r.result);r.onerror=rej;r.readAsText(csv)
    })
    csv=null
    const [head,row,end]=body.split('\r\n')
    assert.equal(head,file[0])
    assert.equal(end,'')
    assert.equal(row.split(',').length,head.split(',').length)
    return row
  }
  assert.equal(get('fields').disabled,true)
  assert.deepEqual(stages(),['4580.00','4520.00','662.00'])
  await audit()
  win.eval(script)
  await audit()
  assert.equal(get('fields').disabled,false)
  for(const line of file.slice(1)){
    const c=line.split(','),id=c[0],first=+c[13]>0
    select('[data-apply="'+id+'"]').click()
    assert.equal(win.lastId,'compare')
    assert.equal(get('scenario').value,id)
    assert.equal(get('example-note').hidden,false)
    assert.equal(get('error').hidden,true)
    assert.deepEqual(stages(),[c[11],c[12],c[14]])
    assert.ok(value('verdict').startsWith(first?s.left:s.right))
    assert.equal(await save(),line)
    const deep=make(html,base+prefix+'#'+id)
    deep.eval(script)
    assert.equal(deep.document.getElementById('scenario').value,id)
    assert.equal(deep.document.getElementById('a3').textContent,value('a3'))
    deep.close()
    stats.deepLinks++;stats.cases++
  }
  assert.equal(get('monthly').inputMode,'numeric')
  function wrong(id,v){
    set(id,v)
    assert.equal(get(id).getAttribute('aria-invalid'),'true',id+' '+v)
    assert.ok(get('save').disabled && get('result').hidden && !get('error').hidden)
    stats.invalid++
  }
  wrong('monthly','8.50')
  await audit()
  get('reset').click()
  assert.equal(get('scenario').value,'generic')
  set('kept',350)
  assert.equal(get('scenario').value,'custom')
  assert.deepEqual(stages(),['4580.00','4870.00','592.00'])
  get('retain').click()
  assert.equal(fmt('ceiling'),s.impossible)
  assert.equal(value('reason'),s.impossibleWhy)
  assert.ok((await save()).endsWith(','))
  assert.ok(get('floor').hidden)
  set('scenario','generic')
  set('months',6)
  assert.deepEqual(stages(),['4580.00','5170.00','551.66'])
  assert.ok((await save()).endsWith(',-590.00,551.66'))
  set('monthly','551,66');assert.equal(fmt('b3'),'4579.96')
  set('monthly','551.67');assert.equal(fmt('b3'),'4580.02')
  set('months',5);set('monthly','662')
  assert.equal(value('verdict'),s.even)
  set('kept',3310)
  assert.equal(fmt('ceiling'),'0.00')
  set('kept','3310,01')
  assert.equal(value('ceiling'),s.impossible)
  for(const bad of ['4100.01','1.222','','-0.01','1e2','2+1','=5+4','<svg>', '9999999.01','10,000.00','99999999'])wrong('kept',bad)
  set('kept','0')
  for(const bad of [0,105,1.5])wrong('weeks',bad)
  set('weeks',104)
  for(const bad of [0,25,'2-3'])wrong('months',bad)
  set('months',24)
  set('afood','9999999')
  assert.equal(fmt('a3'),'1040004116.00')
  assert.ok(get('error').hidden)
  set('currency','GBP')
  const data=JSON.parse(value('data'))
  for(const field of data.money)assert.equal(get(field).value,'')
  assert.equal(get('months').value,'24')
  assert.equal(get('result').hidden,true)
  assert.equal(get('retain').disabled,true)
  for(const code of ['JPY','USD','CAD','CHF','GBP','EUR']){
    set('currency',code)
    for(const field of data.money)set(field,'0')
    assert.equal(get('result').hidden,false)
    assert.equal(value('verdict'),s.even)
    assert.ok(value('ceiling').startsWith(code))
    set('package',code==='JPY'?'25':'0.25')
    assert.equal(fmt('ceiling'),code==='JPY'?'1':'0.01')
    stats.calculations++
  }
  let seed=13
  function next(size){seed=seed*48271%2147483647;return seed%size}
  for(const code of ['EUR','JPY']){
    set('currency',code)
    const d=code==='JPY'?1:100,format=n=>d===1?String(n):(n/100).toFixed(2)
    for(let i=0;i<42;i++){
      const weeks=next(104)+1,months=next(24)+1
      const pkg=next(9100000),kept=next(pkg+1)
      const f=next(20100),e=next(53000),q=next(220000),g=next(46000),h=next(35000)
      const a=pkg+f*weeks+e,without=kept+g*weeks+h,b=q*months+without
      set('months',months);set('weeks',weeks)
      data.money.forEach((id,j)=>set(id,format([pkg,f,e,q,g,h,kept][j])))
      assert.equal(fmt('a3'),format(a));assert.equal(fmt('b3'),format(b))
      if (without>a)assert.equal(value('ceiling'),s.impossible)
      else {
        const n=Math.round(parseFloat(fmt('ceiling'))*d)
        assert.ok(n*months+without<=a && (n+1)*months+without>a)
      }
      stats.calculations++
    }
  }
  get('print').click();assert.equal(prints,1);assert.equal(downloads,6)
  assert.equal(win.location.href,base+prefix)
  assert.equal(win.localStorage.length+win.sessionStorage.length,0)
  win.close();stats.languages++
}
;(async()=>{
  for(const k of Object.keys(words))await verify(k)
  assert.deepEqual(err,[])
  console.log(JSON.stringify(stats))
})().catch(e=>{console.error(e);process.exitCode=1})
