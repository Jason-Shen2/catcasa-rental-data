// Offline DOM tests for both editions. Load no assets or third-party scripts.
const {readFileSync} = require('node:fs')
const {resolve,join} = require('node:path')
const assert = require('node:assert/strict')
const {JSDOM,VirtualConsole} = require('jsdom')
const root=resolve(__dirname,'../docs/rent-fit')
const code=readFileSync(join(root,'app.js'),'utf8')
const results=[]
const scenarios=[
 ['room',600,154,97,7],['room',700,154,115,5],['room',900,154,140,5],
 ['studio',1200,34,16,9],['apartment',1600,77,35,18]
]
for (const zh of [false,true]){
 const path=zh?'zh/':''
 const url='https://jason-shen2.github.io/catcasa-rental-data/rent-fit/'+path
 const messages=[], vc=new VirtualConsole()
 vc.on('jsdomError',ex=>messages.push(ex.message))
 const {window:w}=new JSDOM(readFileSync(join(root,path,'index.html'),'utf8'),{url,runScripts:'outside-only',virtualConsole:vc})
 const doc=w.document, id=key=>doc.getElementById(key)
 const nodes=(q,parent=doc)=>[...parent.querySelectorAll(q)]
 const visible=()=>nodes('#data tbody tr:not([hidden])')
 const change=(key,x)=>{
   const el=id(key)
   if(typeof x==='boolean')el.checked=x
   else el.value=String(x)
   const evt=(key==='search'||el.closest('#costs'))?'input':'change'
   el.dispatchEvent(new w.Event(evt,{bubbles:true}))
   assert.deepEqual(messages,[])
 }
 const field=(name,key='a')=>id('place-'+key).querySelector('[data-'+name+']')
 const readMoney=s=>+s.replace(/[^\d.]+/g,'')
 const rows=nodes('#data tbody tr'), site='https://catcasa.io'
 assert.equal(rows.length,265)
 assert.equal(new Set(nodes('[id]').map(n=>n.id)).size,nodes('[id]').length)
 assert.equal(nodes('h1').length,1)
 assert.equal(nodes('link[rel=canonical]')[0].href,url)
 assert.equal(nodes('link[hreflang]').length,3)
 assert.equal(new Set(rows.map(r=>r.dataset.area)).size,193)
 assert.equal(nodes('form,iframe,[name=robots],meta[http-equiv=refresh]').length,0)
 assert.equal(nodes('script[src]').length,1)
 assert.equal(JSON.parse(nodes('script[type="application/ld+json"]')[0].textContent)['@graph'][0].url,url)
 for(const el of nodes('a[href^="#"]')) assert.ok(id(el.hash.slice(1)),el.href)
 assert.equal(visible().length,265)
 assert.equal(readMoney(id('limit').textContent),700)
 for(const x of rows) {
   const r=x.dataset, cols=x.cells
   assert.equal(cols.length,6)
   assert.equal(cols[0].querySelector('a').href,site+(zh?'/zh/':'/en/')+r.area+'#area-rents')
   assert.equal(readMoney(cols[2].textContent),+r.total)
   for(const [index,key] of ['low','mid','high'].entries()){
      assert.equal(Math.round(readMoney(cols[index+3].textContent)*100),+r[key])
   }
 }
 w.fetch=()=>{throw Error('unexpected fetch')}
 const initial=nodes('#comparison a').map(a=>a.href)
 w.eval(code)
 assert.ok(doc.documentElement.classList.contains('ready'))
 assert.deepEqual(nodes('#comparison a').map(a=>a.href),initial)
 assert.equal(visible().length,12)
 id('next').click()
 assert.ok(id('paging').textContent.includes('2'))
 id('prev').click()
 assert.ok(id('prev').disabled)
 change('all-rows',true)
 change('bills',0)
 change('oneoff',0)
 for(const [type,cap,all,mid,low] of scenarios){
    change('type',type)
    change('budget',cap)
    assert.equal(id('table-type').value,type)
    for(const [filter,count] of [['all',all],['median',mid],['lower',low],['out',all-mid-low]]){
      change('coverage',filter)
      assert.equal(visible().length,count)
    }
    change('coverage','all')
 }
 change('table-type','room')
 change('search','巴塞罗那')
 assert.equal(visible().length,2)
 change('search','Barcellona')
 assert.equal(visible().length,2)
 change('search','alacant')
 assert.equal(visible().length,3)
 change('search','KÖLN')
 assert.equal(visible().length,1)
 change('search','')
 for(const [sample,n] of [[30,80],[100,30],[10,154]]){
   change('sample',sample)
   assert.equal(visible().length,n)
 }
 change('country','AT')
 assert.equal(visible().length,0)
 assert.equal(id('empty').hidden,false)
 change('type','studio')
 assert.equal(visible().length,1)
 change('country','')
 for(const [sort,key,sign] of [['cheap','mid',1],['sample','total',-1]]){
   change('sort',sort)
   const series=visible().map(r=>sign*Number(r.dataset[key]))
   assert.deepEqual(series,[...series].sort((a,b)=>a-b))
 }
 id('clear').click()
 id('reset').click()
 assert.equal(id('a').value,'milan')
 assert.equal(id('b').value,'madrid')
 assert.ok(id('gap').textContent.includes('200'))
 for(const button of nodes('[data-preset]')){
   button.click()
   assert.equal([id('type').value,id('a').value,id('b').value].join('/'),button.dataset.preset)
   if(id('b').value==='rome')assert.ok(id('gap').textContent.includes('695'))
 }
 change('months',3)
 change('budget','800,01')
 change('oneoff','1')
 assert.equal(id('limit').textContent,'€719.67')
 for(const [k,x] of [['budget',''],['budget','179.9.9'],['budget','-1'],['bills',801],
            ['oneoff','1,000'],['budget','1e3'],['months',121],['months',1.5],['months',0],['bills','NaN']]){
   id('reset').click()
   change(k,x)
   assert.ok(id('comparison').hidden,k+x)
   assert.equal(id('error').hidden,false)
   assert.equal(id('coverage').disabled,true)
 }
 id('reset').click()
 let checked=0
 for(const key of ['room','apartment','studio']){
   change('table-type',key)
   change('budget',800)
   for(const row of rows.filter(r=>r.dataset.unit===key)){
      const r=row.dataset
      const side=(r.area===id('b').value)?'b':'a'
      change(side,r.area)
      const dest=new URL(field('listings',side).href)
      assert.equal(dest.origin,site)
      assert.equal(dest.pathname,({milan:'/explore',paris:'/paris'})[r.area]||'/cities/'+r.area)
      assert.deepEqual(Object.fromEntries(dest.searchParams),{
        term:'long',types:key==='apartment'?'one-bedroom,multi-bedroom':key,lang:zh?'zh':'en',max:'700'})
      assert.equal(field('place',side).href,row.querySelector('a').href)
      assert.equal(readMoney(field('median',side).textContent)*100,+r.mid)
      assert.equal(readMoney(field('sample',side).textContent),+r.total)
      for(const kind of ['band','pin','tick']){
        const style=field(kind,side).style
        assert.ok(parseFloat(style.left)>=0&&parseFloat(style.left)<=100)
      }
      checked++
   }
 }
 assert.equal(checked,265)
 change('bills',0)
 change('oneoff',0)
 for(const [cap,count] of [['1199.99',15],['1200',16]]){
   change('budget',cap)
   change('coverage','median')
   change('all-rows',true)
   assert.equal(visible().length,count)
 }
 w.location.hash='apartment-graz'
 w.dispatchEvent(new w.Event('hashchange'))
 assert.ok(!id('apartment-graz').hidden)
 assert.equal(id('table-type').value,'apartment')
 assert.equal(w.localStorage.length,0)
 assert.equal(w.sessionStorage.length,0)
 assert.equal(doc.cookie,'')
 assert.ok(!w.location.search)
 assert.deepEqual(messages,[])
 results.push({edition:doc.documentElement.lang,rows:rows.length,no_js:265,handoffs:checked,thresholds:scenarios.length,
               invalid_inputs:10,presets:3,errors:messages})
 w.close()
}
console.log(JSON.stringify(results,null,2))
