// Local-only DOM tests. Run with jsdom and axe-core on NODE_PATH.
const {JSDOM,VirtualConsole}=require('jsdom')
const {readFileSync}=require('node:fs')
const {resolve}=require('node:path')
const assert=require('node:assert/strict')
const root=resolve(__dirname,'../docs/waseda-exchange')
const asset=f=>readFileSync(resolve(root,f),'utf8')
const groups=['sodai-n','sodai-s','hoshien-3','hoshien-5','nishi-r','nishi-l']
const extras=[6500,6500,16800,16800,23143,28643]
const fixed=[[62000,70000],[71000,71000],[88800,91800],[75100,89100],[83000,83000],[98000,98000]]
const scenarios=[[80000,3000],[1,0],[999999,99999],[61800,0],[70000,12199],[73500,0],[62000,1000],
 [89100,0],[75099,0],[75100,7000],[89101,99999],[89999,500],[100000,8200],[100000,8201],[189000,99999],[71000,3000]]
const report={editions:0,checks:0,comparisons:0,bad:0,axePasses:0,violations:[],errors:[]}
async function exercise(tag){
  const path=tag==='en'?'':tag+'/'
  const virtualConsole=new VirtualConsole()
  virtualConsole.on('jsdomError',e=>report.errors.push(String(e)))
  const dom=new JSDOM(asset(path+'index.html'),{virtualConsole,runScripts:'outside-only',url:'https://example.invalid/waseda-exchange/'+path+'#budget'})
  const w=dom.window
  const $=s=>w.document.querySelector(s),t=s=>$(s).textContent,all=s=>[...w.document.querySelectorAll(s)]
  const yen=n=>tag==='it'?n.toLocaleString('it-IT',{useGrouping:'always'})+'\u00a0¥':tag==='fr'?n.toLocaleString('fr-FR')+'\u00a0¥':'¥'+n.toLocaleString('en-US')
  const range=([x,y])=>x===y?yen(x):[yen(x),yen(y)].join(' – ')
  function check(cap,kwh){
    const count={under:0,over:0,partial:0}
    const maxima=[]
    assert.equal($('#results').hidden,false)
    assert.equal($('#fees').hidden,false)
    assert.equal($('#invalid').hidden,true)
    assert.equal(t('[data-value=cap]'),yen(cap))
    assert.equal(t('[data-value=electricity]'),yen(kwh))
    for(const [i,g]of groups.entries()){
      const row='.price[data-code="'+g+'"]',body='details[data-code="'+g+'"]'
      const m=fixed[i].map(n=>n+(i===2?kwh:0))
      const cat=m[1]<=cap?'under':m[0]>cap?'over':'partial'
      maxima.push(m[1])
      count[cat]++
      assert.equal($(row).dataset.state,cat)
      assert.equal(t(row+' [data-value=monthly]'),range(m))
      assert.equal(t(body+' [data-value=monthly]'),range(m))
      assert.equal(t(body+' [data-value=four]'),range(m.map(n=>n*4+extras[i])))
      assert.equal(t(body+' summary span:nth-child(2)').endsWith(yen(extras[i])),true)
      assert.equal(t(row+' .state'),$('dd[data-value='+cat+']').previousElementSibling.textContent)
      const el=$(row+' .meter i')
      const l=parseFloat(el.style.left),u=parseFloat(el.style.width)
      assert.ok(l>0 && u>=0 && l+u<100.00001 && (m[0]===m[1])===(u===0))
      report.comparisons++
    }
    for(let i=0;i<3;i++){
      const m=Math.max(...maxima.slice(2*i,2*i+2))
      const sel='[data-hall="'+i+'"]'
      assert.equal(t(sel+' .maximum b'),yen(m))
      if(m!==cap)assert.ok(t(sel+' .margin').endsWith(yen(Math.abs(m-cap))))
      else assert.doesNotMatch(t(sel+' .margin'),/¥/)
    }
    for(const [k,n] of Object.entries(count))assert.equal(t('dd[data-value='+k+']'),String(n))
    report.checks++
  }
  function enter(id,value){
    $(id).value=String(value)
    $(id).dispatchEvent(new w.Event('input',{bubbles:true}))
  }
  assert.equal($('.inputs').hidden,true)
  check(80000,3000)
  const snapshot=all('[data-value],.state,.margin,.maximum').map(x=>x.textContent)
  assert.equal(all('details').length,6)
  for (const item of all('details')){
    item.querySelector('summary').click()
    assert.equal(item.open,true)
  }
  w.eval(asset('dorms.js'))
  assert.equal($('.inputs').hidden,false)
  check(80000,3000)
  for(const [cap,extra] of scenarios){
    enter('#cap',cap);enter('#power',extra)
    check(cap,extra)
  }
  enter('#cap','８００００')
  enter('#power','３０００')
  check(80000,3000)
  enter('#cap',tag==='fr'?'80 000':tag==='it'?'80.000':'80,000')
  check(80000,3000)
  for(const [id,values]of [['#cap',['','  ','1e5','0','-1','1.5','1000000','0.007','8,00','100foo','95000+1']],['#power',['','-1','100000','1.6','Infinity','0,005']]]){
    for(const input of values){
      enter(id,input)
      assert.equal($(id).getAttribute('aria-invalid'),'true')
      assert.equal($('#invalid').hidden,false)
      assert.equal($('#results').hidden,true)
      assert.equal($('#fees').hidden,true)
      report.bad++
    }
    $('#reset').click()
    check(80000,3000)
  }
  assert.deepEqual(snapshot,all('[data-value],.state,.margin,.maximum').map(x=>x.textContent))
  assert.equal(all('details[open]').length,6)
  assert.equal(all('form,iframe,script[src^="http"]').length,0)
  w.eval(require('axe-core').source)
  const scan=await w.axe.run(w.document,{rules:{'color-contrast':{enabled:false}}})
  report.axePasses+=scan.passes.length
  for(const issue of scan.violations)report.violations.push([tag,issue.id,issue.nodes.map(n=>n.target)])
  assert.equal(w.location.hash,'#budget')
  assert.equal(w.localStorage.length+w.sessionStorage.length,0)
  report.editions++
  w.close()
}
;(async()=>{
  for(const tag of ['en','ja','zh','zh-hant','ko','fr','it'])await exercise(tag)
  console.log(JSON.stringify(report,null,2))
  assert.deepEqual(report.errors,[])
  assert.deepEqual(report.violations,[])
})().catch(error=>{console.error(error);process.exitCode=1})
