// Run node japan_rent/test.cjs with jsdom. No remote resources, cookies or live requests.
const assert = require('node:assert/strict')
const fs = require('node:fs'), path = require('node:path')
const {JSDOM} = require('jsdom')
const base = 'https://jason-shen2.github.io/catcasa-rental-data/japan-rent/'
const host = 'https://catcasa.io'
const src = path.resolve(__dirname,'../docs/japan-rent')
const read = f => fs.readFileSync(path.join(src,f),'utf8')
const code=read('japan.js')
const js=JSON.parse(read('starting-rents.json'))
const tags=fs.readdirSync(path.join(__dirname,'lang')).filter(k=>k.endsWith('.json')).map(k=>k.slice(0,-5))
const loc=t=>({zh:'zh-Hans','zh-hant':'zh-Hant',pt:'pt-PT'}[t]||t)
const part=t=>t==='en'?'':t+'/'
const key=r=>r.type==='apt'?r.city:r.city+'-'+r.type
const q={apt:'furnished apartment',private:'private room',shared:'shared room'}
const onlyDigits=s=>Number(s.replace(/\D/g,''))
const stats={editions:0,groups:0,staticCells:0,exact:0,range:0,hidden:0,links:0,bad:0,hash:0,manual:0,copy:0}
function counts(r,limit){
  if(!limit)return '0'
  const pairs=js.thresholds.map((c,i)=>[c,r.atMost[i]])
  const a=Math.max(0,...pairs.filter(p=>p[0]<=limit).map(p=>p[1]))
  const b=Math.min(r.n,...pairs.filter(p=>p[0]>=limit).map(p=>p[1]))
  return a===b?String(a):a+'–'+b
}
async function edition(tag){
  const lang=['it','fr','zh'].includes(tag)?tag:tag==='zh-hant'?'zh':'en'
  const guide=tag==='ja'?'ja':lang
  const url=base+part(tag)
  const html=read(part(tag)+'index.html')
  assert(!/undefined|NaN|\[object Object\]|null\/|\uFFFD|\{(?:gross|net|loss|units|after|before)\}/.test(html.replace(/<script id="study"[^>]*>.*?<\/script>/g,'')))
  const dom=new JSDOM(html,{runScripts:'outside-only',url})
  const w=dom.window,d=w.document,$=s=>d.querySelector(s),all=s=>Array.from(d.querySelectorAll(s))
  const at=id=>d.getElementById(id)
  try {
    const cfg=JSON.parse(at('study').textContent)
    assert.equal(cfg.language,tag)
    assert.equal(d.documentElement.lang,loc(tag))
    assert.equal($('link[rel="canonical"]').href,url)
    assert.equal($('meta[property="og:url"]').content,url)
    assert.equal($('meta[name="description"]').content,$('.lede').textContent)
    assert.equal($('meta[property="og:title"]').content,$('h1').textContent)
    assert.equal($('link[rel="alternate"][hreflang="x-default"]').href,base)
    assert.equal(all('link[hreflang]').length,19)
    for(const t of tags){
      assert.equal($('link[hreflang="'+loc(t)+'"]').href,base+part(t))
      if(t!==tag)assert.equal($('.editions a[hreflang="'+loc(t)+'"]').href,base+part(t))
    }
    assert.equal(all('[id]').length,new Set(all('[id]').map(x=>x.id)).size)
    for(const el of all('[aria-labelledby]'))assert(at(el.getAttribute('aria-labelledby')))
    for(const a of all('a'))assert(a.href.startsWith('https://')&&(!a.href.startsWith(url+'#')||at(a.hash.slice(1))))
    assert.equal(all('script[src]').length,1)
    assert.equal($('script[src]').src,base+'japan.js')
    assert.equal(all('iframe,img,form,script[async]').length,0)
    const [page,data]=JSON.parse($('script[type="application/ld+json"]').textContent)['@graph']
    assert.equal(page.inLanguage,loc(tag))
    assert.equal(page.url,url)
    assert.equal(page.image,base+tag+'.png')
    assert.equal($('meta[property="og:image"]').content,page.image)
    assert.equal($('meta[name="twitter:image"]').content,page.image)
    assert.equal($('meta[property="og:image:alt"]').content,$('.lede').textContent)
    assert.equal($('meta[name="twitter:image:alt"]').content,$('.lede').textContent)
    const png=fs.readFileSync(path.join(src,tag+'.png'))
    assert.deepEqual([png.readUInt32BE(16),png.readUInt32BE(20)],[1200,630])
    assert.equal(page.mainEntity['@id'],base+'#dataset')
    assert.equal(data['@id'],page.mainEntity['@id'])
    assert.equal(data.spatialCoverage.length,7)
    assert(at('dataset').textContent.includes(data.description))
    assert.deepEqual(data.distribution.map(a=>a.contentUrl),all('a[download]').map(a=>a.href))
    for(const src of page.citation)assert(all('a').some(a=>a.href===src))
    assert.deepEqual(all('thead th').slice(3).map(t=>onlyDigits(t.textContent)),js.thresholds)
    assert.equal(all('tbody tr').length,9)
    assert.equal(all('#market option').length,9)
    assert(at('inputs').hidden&&at('copy').hidden)
    assert.equal(all('#inputs label').length,3)
    for (const [i,r] of js.rows.entries()){
      const tr=at('row-'+key(r))
      const expected=[r.n,r.medianJPY,...r.atMost]
      assert.deepEqual(Array.from(tr.querySelectorAll('td'),e=>onlyDigits(e.textContent)),expected)
      stats.staticCells+=expected.length
      const a=tr.querySelector('th a')
      assert.equal(a.href,host+'/'+guide+'/'+r.city)
      assert.equal(a.hreflang,guide)
      assert.equal(at('market').options[i].value,key(r))
      assert(at('market').options[i].textContent.includes(a.textContent))
    }
    function check(r,gross,reserve){
      const cap=gross-reserve
      assert(!at('result').hidden&&at('invalid').hidden)
      assert.equal(onlyDigits(at('cap').textContent),cap)
      assert.equal(at('selected').textContent,at('market').selectedOptions[0].textContent)
      assert.equal(at('guide').href,host+'/'+guide+'/'+r.city)
      const before=counts(r,gross),after=counts(r,cap)
      assert.equal(at('gross').textContent,before)
      assert.equal(at('after').textContent,after)
      for(const [id,amount] of [['g',before],['a',after]]){
        assert.equal(at(id).hidden,amount.includes('–'))
        assert.equal(at(id).max,r.n)
        if(!at(id).hidden)assert.equal(at(id).value,Number(amount))
      }
      assert.equal(at('interval').hidden,!(before+after).includes('–'))
      if(at('interval').hidden)stats.exact++
      else stats.range++
      const link=at('search')
      if(after==='0'){
        assert(link.hidden&&!link.hasAttribute('href'))
        stats.hidden++
      }else{
        const u=new URL(link.href)
        assert(!link.hidden)
        assert.equal(onlyDigits(link.querySelector('span').textContent),cap)
        assert.equal(u.origin,host)
        assert.equal(u.pathname,'/cities/'+r.city)
        assert.equal(u.hash,'')
        assert.deepEqual([...u.searchParams],[['term','long'],['query',q[r.type]],['max',String(cap)],['lang',lang]])
        assert.equal(link.hreflang,lang)
        stats.links++
      }
    }
    const [index,budget,extras]=cfg.preset
    const def=js.rows[index]
    check(def,budget,extras)
    const first=['cap','gross','after','selected','search','guide'].map(k=>at(k).textContent)
    let outbound=0
    w.fetch=w.XMLHttpRequest=w.WebSocket=w.navigator.sendBeacon=()=>{outbound++}
    w.eval(code)
    assert(!at('inputs').hidden&&!at('copy').hidden)
    const emit=(id,event)=>at(id).dispatchEvent(new w.Event(event,{bubbles:true}))
    const put=(g,a)=>{at('budget').value=String(g);at('extra').value=String(a);emit('extra','input')}
    check(def,budget,extras)
    assert.deepEqual(['cap','gross','after','selected','search','guide'].map(k=>at(k).textContent),first)
    for(const r of js.rows){
      at('market').value=key(r);emit('market','change')
      assert.equal(w.location.href,url+'#area='+key(r))
      assert.equal(all('.pinned').length,1)
      assert.equal($('.pinned').id,'row-'+key(r))
      assert(all('.editions a').every(a=>a.hash==='#area='+key(r)&&!a.search))
      for(const g of [0,1,42000,49999,...js.thresholds,50100,57000,65000,75321,80001,92001,100001,250000,1000000]){
        for(const a of [0,Math.min(g,11500),g]){
          put(g,a)
          check(r,g,a)
          assert.equal(w.location.href,url+'#area='+key(r))
        }
      }
      stats.groups++
    }
    for(const r of js.rows){
      w.history.replaceState(null,'','#area='+key(r))
      w.dispatchEvent(new w.Event('hashchange'))
      assert.equal(at('market').value,key(r))
      put(90000,20000)
      check(r,90000,20000)
      stats.hash++
    }
    for(const hash of ['#area=nope','#area=tokyo&amount=1','#counts','#area=tokyo%3Ffoo']){
      w.history.replaceState(null,'',hash)
      w.dispatchEvent(new w.Event('pageshow'))
      assert.equal(at('market').value,'tokyo-shared')
    }
    const sep=['it','vi','es','de','nl','id'].includes(tag)
    for(const [g,a] of [['','0'],['0',''],['-1',0],['0x11',0],['11+1',0],['+1',0],['1e4',0],['0.4',0],['1,50',0],['00,123',0],['5 00 000',0],['¥50,000',0],['60,000.00',0],[1000001,1000000],[40000,40001],[10000,-1],['９９９ー',0],...(!sep?[['52.000',0]]:[])]){
      put(g,a)
      assert(at('result').hidden&&!at('invalid').hidden&&!at('search').hasAttribute('href'))
      assert(['budget','extra'].some(id=>at(id).getAttribute('aria-invalid')==='true'))
      stats.bad++
    }
    at('reset').click()
    assert.equal(d.activeElement,at('market'))
    check(def,budget,extras)
    for(const s of [' 80,000 ','８０，０００','८००००','၈၀၀၀၀','௮௦௦௦௦','80 000','80\u202f000','80\u00a0000',...(sep?['80.000']:[])]){
      put(s,'１００００')
      check(def,80000,10000)
    }
    if(['ta','hi','ne'].includes(tag)){
      put('1,00,000','३०,०००');check(def,100000,30000)
    }
    at('budget').value='';emit('budget','input')
    assert(at('result').hidden)
    at('market').value='fukuoka';emit('market','change')
    assert(all('.editions a').every(a=>a.hash==='#area=fukuoka'))
    at('reset').click()
    at('copy').click()
    await Promise.resolve()
    assert.equal(w.getSelection().toString(),at('jp').textContent)
    assert.equal(at('receipt').textContent,cfg.manual);stats.manual++
    let copied
    w.navigator.clipboard={async writeText(text){copied=text}}
    at('copy').click()
    await new Promise(r=>setImmediate(r))
    assert.equal(copied,at('jp').textContent.trim())
    assert.equal(at('receipt').textContent,cfg.done)
    stats.copy++
    assert.equal(w.localStorage.length+w.sessionStorage.length+d.cookie.length+outbound,0)
    stats.editions++
  } finally { w.close() }
}
;(async()=>{for(const t of tags)await edition(t);console.log(JSON.stringify(stats))})()
  .catch(e=>{console.error(e);process.exitCode=1})
