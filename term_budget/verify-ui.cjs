// Offline DOM checks. No network, local storage, simulated form submissions, or browser account.
const assert = require('node:assert/strict')
const fs = require('node:fs')
const path = require('node:path')
const {JSDOM,VirtualConsole}=require('jsdom')
const root=path.resolve(__dirname,'../docs/term-budget')
const examples=JSON.parse(fs.readFileSync(path.join(__dirname,'examples.json')))
const source=fs.readFileSync(path.join(root,'term.js'),'utf8')
const report={static:0,financial:0,hash:0,invalid:0,missing:0,links:0,locales:0,download:0,copied:0,prints:0,charts:0}
const toRatio = amount => {
  const raw=String(amount).split('.')
  return [BigInt(raw.join('')), 10n**BigInt((raw[1]||'').length)]
}
async function page(c) {
  const html=fs.readFileSync(path.join(root,c.slug,'index.html'),'utf8')
  const origin='https://jason-shen2.github.io/catcasa-rental-data/term-budget/'+(c.slug ? c.slug+'/' : '')
  const vc=new VirtualConsole(),errors=[]
  vc.on('jsdomError',e=>errors.push(e.message))
  const {window:w}=new JSDOM(html,{url:origin,runScripts:'outside-only',virtualConsole:vc})
  const d=w.document,id=k=>d.getElementById(k),get=(side,name)=>d.querySelector('#panel-'+side+' [data-'+name+']')
  const all=s=>[...d.querySelectorAll(s)]
  const model=JSON.parse(id('data').textContent), t=JSON.parse(fs.readFileSync(path.join(__dirname,'copy.json')))[c.lang]
  const actions=()=>['gap','winner'].map(k=>id(k).textContent).concat(['a','b'].flatMap(s=>['code','n','mid','range','total','week','homes','city'].map(k=>[get(s,k).textContent,get(s,k).href])))
  const before=actions()
  assert.equal(id('fields').disabled,true)
  assert.equal(d.querySelector('h1').textContent,t.h1)
  assert.equal(all('link[hreflang]').length,13)
  assert.equal(all('nav a').length,12)
  assert.equal(id('fx').options.length,30)
  assert.equal(model.rows.length,266)
  assert.equal(model.canonical,origin)
  assert.equal(model.rows.reduce((x,row)=>x+row.n,0),32506)
  for (const v of model.rows) {
    const u = new URL(v.listings),g = new URL(v.guide)
    assert.equal(g.hostname,'catcasa.io')
    assert.equal(g.pathname.split('/').pop(),v.id)
    assert.equal(u.origin,'https://catcasa.io')
    assert.equal(u.searchParams.get('term'),'long')
    assert.equal(u.searchParams.get('lang'),c.site)
    assert.equal(u.searchParams.get('types'),v.id==='tokyo' ? null : (v.type==='apartment' ? 'one-bedroom,multi-bedroom' : v.type))
    assert.equal(u.pathname,({milan:'/explore',paris:'/paris'})[v.id]||'/cities/'+v.id)
    report.links+=2
  }
  const img=fs.readFileSync(path.join(root,c.slug,'comparison.png'))
  assert.equal(img.readUInt32BE(16),1200);assert.equal(img.readUInt32BE(20),630);report.charts++
  const set=(k,v)=>{
    const el=id(k)
    el.value=String(v)
    el.dispatchEvent(new w.Event(el.tagName==='SELECT'?'change':'input',{bubbles:true}))
    assert.deepEqual(errors,[])
  }
  function hash(fragment){
    w.history.replaceState(null,'',origin+'#'+fragment)
    w.dispatchEvent(new w.Event('hashchange'))
    assert.deepEqual(errors,[])
  }
  let downloaded,link
  w.URL.createObjectURL = b=>{downloaded=b;return 'blob:local'}
  w.URL.revokeObjectURL = ()=>{}
  w.HTMLAnchorElement.prototype.click=function(){link=this.download}
  w.print=()=>report.prints++
  w.eval(source)
  assert.deepEqual(errors,[])
  assert.equal(id('fields').disabled,false)
  assert.deepEqual(actions(),before,c.lang+' hydration mismatch')
  report.static++
  function fmt(n,den,code) {
    const factor=['ISK','JPY','KRW','IDR'].includes(code)?1n:100n
    const cents=n*factor/den+((n*factor%den)*2n>=den ? 1n : 0n)
    const body=(cents/factor).toString().replace(/\B(?=(\d{3})+(?!\d))/g,model.numbers[0])
    return code+'\u00a0'+body+(factor===1n?'':model.numbers[1]+(cents%100n).toString().padStart(2,'0'))
  }
  function validate(){
    const code=id('fx').value, [qt,qb]=toRatio(model.rates[code]), amounts=[]
    for(const s of ['a','b']){
      const r=model.rows.find(v=>v.type===id('unit').value&&v.id===id(s).value)
      const [p,q]=toRatio(model.rates[r.currency])
      const n=BigInt(r.mid)*BigInt(id('m'+s).value)*qt*q, den=100n*qb*p
      assert.equal(get(s,'total').textContent,fmt(n,den,code))
      assert.equal(get(s,'week').textContent,fmt(n,den*BigInt(id('w').value),code))
      assert.equal(get(s,'homes').href,r.listings)
      assert.equal(get(s,'city').href,r.guide)
      assert.equal(get(s,'n').textContent,String(r.n))
      assert.equal(get(s,'code').textContent,r.id)
      assert.ok(parseFloat(get(s,'bar').style.width)>0)
      amounts.push([n,den])
    }
    const [[a,b],[x,y]]=amounts
    const gap=a*y-x*b
    assert.equal(id('gap').textContent,fmt(gap>0n?gap:-gap,b*y,code))
    if (gap===0n) assert.equal(id('winner').textContent,t.equal)
    else assert.ok(id('winner').textContent.includes(gap<0n?' · A · ':' · B · '))
    assert.equal(id('summary').hidden,false)
    assert.equal(id('warning').textContent,'')
    report.financial++
  }
  validate()
  for(const unit of ['room','studio','apartment']){
    const pool=model.rows.filter(v=>v.type===unit)
    set('unit',unit);set('a',pool[0].id);set('b',pool.at(-1).id)
    assert.equal(id('a').options.length,pool.length)
    assert.equal(new Set([...id('a').options].map(o=>o.text)).size,pool.length)
    let seq=0
    for(const row of pool){
      set('a',row.id);set('ma',1+seq%24);set('w',1+seq%104);set('fx',Object.keys(model.rates)[seq%30]);seq++
      validate()
    }
  }
  set('unit','room');set('a','tokyo');set('b','milan')
  for(const currency of Object.keys(model.rates)){
    for(const times of [1,5,24]){
      set('ma',times);set('mb',25-times);set('w',times===1?1:104);set('fx',currency);validate()
    }
  }
  const previous=actions()
  set('unit','studio')
  assert.equal(id('a').value,'tokyo')
  assert.ok(id('warning').textContent.includes(t.warning))
  assert.ok(id('summary').hidden && id('actions').hidden && d.querySelector('.links').hidden)
  assert.equal(id('b').value,'milan')
  set('unit','room');assert.deepEqual(actions(),previous);validate()
  set('unit','apartment');assert.ok(id('summary').hidden)
  set('a','milan');set('b','milan');set('ma',4);set('mb',4)
  validate();report.missing+=2
  for(const key of ['ma','mb','w']){
    const old=id(key).value
    for(const bad of ['',-1,0,0.1,1.5,key==='w'?105:25,1e5]){
      set(key,bad)
      assert.ok(id('summary').hidden && id('actions').hidden)
      assert.equal(id('error').textContent,t.error)
      assert.equal(id(key).getAttribute('aria-invalid'),'true')
      report.invalid++
    }
    set(key,old); validate()
  }
  const custom='unit=room&a=milan&ma=5&b=madrid&mb=6&w=18&fx=GBP'
  hash(custom);validate()
  assert.ok(get('a','total').textContent.includes('GBP'))
  for(const a of all('nav a')){
    assert.equal(new URL(a.href).hash,'#'+custom)
    report.locales++
  }
  for(const bad of [custom+'&ma=7',custom+'&x=1',custom.replace('GBP','__proto__'),custom.replace('milan','%3Cscript%3E'),custom.replace('madrid','barcelona/'),custom.replace('ma=5','ma=500'),custom.replace('room','invalid'),custom.slice(7),custom.repeat(30)]){
    hash(bad)
    assert.deepEqual(actions(),before);report.hash++
  }
  hash(custom)
  id('share').click()
  await Promise.resolve()
  assert.equal(id('manual').hidden,false)
  assert.equal(id('manual').querySelector('input').value,origin+'#'+custom)
  let copied=''
  Object.defineProperty(w.navigator,'clipboard',{value:{writeText:async v=>{copied=v}}})
  set('fx','USD')
  id('share').click()
  await new Promise(r=>setImmediate(r))
  assert.equal(copied,origin+'#'+custom.replace('GBP','USD'))
  assert.equal(id('message').textContent,t.copied)
  report.copied++
  id('download').click()
  const body=await new Promise((resolve,reject)=>{
    const reader=new w.FileReader()
    reader.onload=()=>resolve(reader.result);reader.onerror=reject
    reader.readAsText(downloaded)
  })
  assert.equal(link,'catcasa-milan-madrid-USD.csv')
  assert.equal(body.trim().split('\r\n').length,3)
  assert.ok(body.includes('"3930.41","218.36","529.40"')&&body.includes('"4459.82","247.77","529.40"'))
  assert.ok(!body.includes('__proto__'));report.download++
  id('print').click();id('reset').click()
  assert.deepEqual(actions(),before)
  assert.equal(w.location.hash,'#compare')
  assert.deepEqual(errors,[])
  assert.equal(w.localStorage.length+w.sessionStorage.length,0)
  w.close()
}
;(async()=>{
  for(const c of examples)await page(c)
  console.log(JSON.stringify(report,null,2))
})().catch(e=>{console.error(e);process.exitCode=1})
