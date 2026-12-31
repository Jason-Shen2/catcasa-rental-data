// Local jsdom interaction checks. Native video rendering and clipboard permissions are not simulated as evidence.
const {JSDOM,VirtualConsole}=require('jsdom'),assert=require('node:assert/strict')
const fs=require('node:fs'),path=require('node:path')
const root=path.resolve(__dirname,'../docs/semester-lab')
const file=k=>fs.readFileSync(path.resolve(root,k),'utf8')
const cases=require('./cases.json'),program=require('./program.json')
const langs=['en','zh','it','fr','de','es','pt','ja']
const site='https://jason-shen2.github.io/catcasa-rental-data/semester-lab/'
const axe=process.env.LAB_AXE ? require('axe-core') : null
const rules=['aria-allowed-attr','aria-allowed-role','aria-hidden-focus','aria-valid-attr-value','aria-valid-attr','button-name','summary-name','select-name','html-has-lang','label','document-title','link-name','list','listitem','image-alt','duplicate-id-aria','region','video-caption','heading-order']
const run=async()=>{
 const failures=[]
 const totals={pages:0,exercises:0,radio:0,variations:0,jumps:0,clips:0,citations:0,print:0,links:0,axeRules:axe?rules.length:0}
 const src=file('lab.js')
 assert(!/\b(?:fetch|sendBeacon|XMLHttpRequest|WebSocket|localStorage|indexedDB|sessionStorage|eval)\b|document\.cookie|innerHTML/.test(src))
 for(const [idx,l] of langs.entries()){
   const folder=l==='en'?'':l+'/'
   const url=site+folder,content=file(folder+'index.html'),v=new VirtualConsole()
   v.on('jsdomError',e=>failures.push(e.message))
   assert(!/\b(?:NaN|null|undefined)\b|\uFFFD|<iframe|<form|<base |onload=/.test(content))
   const dom=new JSDOM(content,{url:url+'#tokyo',runScripts:'outside-only',virtualConsole:v})
   const w=dom.window,d=w.document
   const $=(s,t=d)=>t.querySelector(s),all=(s,t=d)=>[...t.querySelectorAll(s)]
   const tag=({zh:'zh-Hans',pt:'pt-PT'})[l]||l
   assert.equal(d.documentElement.lang,tag)
   assert.equal($('[rel="canonical"]').href,url)
   assert.equal($('[property="og:url"]').content,url)
   assert.equal(all('link[hreflang]').length,9)
   assert.equal(all('h1').length,1)
   assert.equal(all('nav a').length,8)
   assert.equal(all('nav [aria-current]').length,1)
   const ids=all('[id]').map(n=>n.id)
   assert.equal(new Set(ids).size,ids.length)
   for(const link of all('a[href^="#"]')){
     assert(d.getElementById(link.hash.slice(1)))
   }
   const metadata=JSON.parse($('[type="application/ld+json"]').textContent)
   const fx=metadata.video
   assert.equal(metadata.inLanguage,tag)
   assert.equal(metadata.url,url)
   assert.equal(metadata.hasPart.length,8)
   assert.equal(metadata.associatedMedia.contentUrl,site+'semester-rent.pdf')
   assert.equal($('.teacher a').href,site+'semester-rent.pdf#page='+(1+idx*2))
   assert.equal(fx.duration,'PT5M13S')
   const film=$('video')
   assert.equal(film.src,fx.contentUrl)
   assert.equal(film.poster,fx.thumbnailUrl[0])
   assert(!film.autoplay&&film.controls&&film.playsInline&&film.preload==='none')
   assert.equal(all('track').length,8)
   assert.equal(all('track[default]').length,1)
   assert.equal($('track[default]').srclang,tag)
   assert.equal($('a[download]').href,$('track[default]').src)
   for(const [i,n]of all('track').entries()){
     assert.equal(n.src,fx.caption[i].contentUrl)
     assert.equal(n.srclang,fx.caption[i].inLanguage)
     assert.equal(n.kind,i===0?'captions':'subtitles')
     assert(file(path.basename(n.src)).startsWith('WEBVTT'))
     totals.clips++
   }
   const rows=require('./'+l+'.json')
   assert.equal(all('.text li').length,8)
   assert.equal(all('details.worked').length,8)
   assert.equal(all('.change[hidden]').length,8)
   for(const [i,ex]of all('.exercise').entries()){
     const f=program.chapters[i],s=rows.rows[i]
     assert.equal(ex.id,f.slug)
     assert.equal(metadata.hasPart[i].url,url+'#'+f.slug)
     assert.equal($('h2',ex).textContent,s[0])
     assert($('legend',ex).textContent.includes(s[1]))
     assert.equal($('.worked p:nth-of-type(2)',ex).textContent,s[2])
     assert.equal($('blockquote',ex).textContent,require('./'+f.native+'.json').rows[i][4])
     if(l!==f.native)assert.equal($('.translation',ex).textContent,s[4])
     assert.equal($('.below a',ex).href,f.sources[l]||f.sources.en)
     totals.links++
   }
   const clickChange=el=>el.dispatchEvent(new w.Event('change',{bubbles:true}))
   let played=0,ready=false,copied=''
   let current=0
   const calls=[]
   Object.defineProperties(film,{duration:{get:()=>ready?313:NaN},readyState:{get:()=>ready?1:0},
    currentTime:{get:()=>current,set:q=>{if(!ready)throw Error('No metadata');current=q}}})
   film.play=async()=>{played++}
   w.HTMLElement.prototype.scrollIntoView=function(){calls.push(this.id)}
   Object.defineProperty(w.navigator,'clipboard',{value:{writeText:async s=>{copied=s}}})
   w.eval(src)
   assert.equal(played,0)
   assert.equal(all('nav a').filter(n=>n.hash==='#tokyo').length,8)
   w.history.replaceState(null,'','#bogus')
   w.dispatchEvent(new w.Event('hashchange'))
   assert(all('nav a').every(a=>!a.hash))
   const first=$('#madrid .play')
   first.click()
   assert.equal(current,0)
   ready=true;film.dispatchEvent(new w.Event('loadedmetadata'))
   assert.equal(current,116.5)
   for(const [i,ex] of all('.exercise').entries()){
      const f=cases[i]
      const num=s=>Number(s.replace(/\D/g,''))
      const choice=all('input[type=radio]',ex)
      assert.equal(choice.length,3)
      for(let j=0;j<3;j++){
        const x=choice[(f.ok+1+j)%3]
        assert.equal(num(x.parentNode.textContent),f.choices[+x.value])
        x.click()
        assert.equal($('.check',ex).textContent,+x.value===f.ok?rows.correct:rows.tryAgain)
        assert.equal($('#done').value,i+1)
        totals.radio++
      }
      const details=$('.worked',ex)
      $('summary',details).click()
      assert(details.open)
      assert.equal(num($('strong',details).textContent),f.choices[f.ok])
      const select=$('select',details)
      assert(!$('.change',details).hidden)
      for(const [j,value]of f.alt.entries()){
        select.value=String(value)
        clickChange(select)
        assert.equal(num(select.selectedOptions[0].textContent),value)
        const options=all('[data-price]:not([hidden])',details)
        assert.equal(options.length,1)
        assert.equal(num(options[0].textContent),f.altanswers[j])
        assert(!$('[data-out]',details).hidden)
        totals.variations++
      }
      $('.play',ex).click()
      assert.equal(current,program.chapters[i].start/1000)
      assert.equal($('#return').hash,'#'+f.slug)
      assert.equal($('.chapters a[aria-current]').dataset.go,ex.id)
      current+=1.2;film.dispatchEvent(new w.Event('timeupdate'))
      assert.equal($('#return span').textContent,rows.labels[i])
      totals.jumps++
      totals.exercises++
   }
   assert.equal(played,9);assert.equal(calls.length,9)
   assert.equal($('#done').value,8)
   assert(all('fieldset').every(x=>x.classList.contains('ok')))
   $('.worked').open=false
   for(const answer of [false,true]){
     $('#key').checked=answer
     w.print=()=>{
       assert.equal(d.documentElement.classList.contains('with-key'),answer)
       assert.equal(all('details.worked[open]').length,answer?8:0)
       w.dispatchEvent(new w.Event('beforeprint'))
       w.dispatchEvent(new w.Event('afterprint'))
       totals.print++
     }
     $('#print-sheet').click()
     assert(!d.documentElement.classList.contains('with-key'))
     assert.equal(all('details.worked[open]').length,7)
   }
   $('#copy').click()
   await new Promise(resolve=>setImmediate(resolve))
   assert(copied.includes(url)&&copied.includes(rows.title))
   assert.equal($('#copied').textContent,rows.copied)
   w.navigator.clipboard.writeText=async()=>{throw new Error('test')}
   $('#copy').click()
   await new Promise(resolve=>setImmediate(resolve))
   assert.equal($('#copied').textContent,rows.copyManual)
   assert.equal(w.getSelection().toString(),copied)
   totals.citations+=2
   $('.reset').click()
   assert.equal(all('input[type=radio]:checked').length,0)
   assert.equal($('#done').value,0)
   assert(all('select').every(el=>el.selectedIndex===0))
   if(axe){
     w.eval(axe.source)
     for(const state of [true,false]){
       for(const det of all('details'))det.open=state
       const r=await w.axe.run(d,{runOnly:{type:'rule',values:rules}})
       const summary=values=>values.map(x=>[l,x.id,x.nodes[0].target])
       failures.push(...summary(r.violations))
       failures.push(...summary(r.incomplete.filter(x=>x.id!=='video-caption')))
     }
   }
   w.close()
   totals.pages++
 }
 assert.deepEqual(failures.slice(0,3),[])
 console.log(JSON.stringify(totals,null,2))
}
run().catch(e=>{console.error(e);process.exitCode=1})
