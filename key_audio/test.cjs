// This validates DOM controls and simulated media events, not a browser's audio decoder.
const {JSDOM,VirtualConsole}=require('jsdom')
const assert=require('node:assert/strict')
const items=require('./items.json'), lines=require('./lines.json')
const {readFileSync}=require('node:fs'), {join}=require('node:path')
const dir=join(__dirname,'../docs/keys-at-eight')
const read=k=>readFileSync(join(dir,k),'utf8')
const page='https://jason-shen2.github.io/catcasa-rental-data/keys-at-eight/'
const rules=['aria-allowed-attr','aria-allowed-role','aria-hidden-focus','aria-valid-attr-value','aria-valid-attr','button-name','summary-name','select-name','html-has-lang','label','document-title','link-name','list','listitem','image-alt','duplicate-id-aria','region','heading-order','aria-input-field-name','aria-required-attr','audio-caption'].filter(x=>x!=='audio-caption')

async function verify(){
  const problems=[]
  const virtualConsole=new VirtualConsole()
  virtualConsole.on('jsdomError',x=>problems.push(x.message))
  const {window:w}=new JSDOM(read('index.html'),{runScripts:'outside-only',virtualConsole,url:page})
  const d=w.document, el=id=>d.getElementById(id)
  const all=(q,r=d)=>Array.from(r.querySelectorAll(q))
  const current=async()=>{await Promise.resolve();await Promise.resolve()}
  const fire=(t,k)=>t.dispatchEvent(new w.Event(k))
  const player=el('player')
  let phase='normal', stalled, init=false, pos=0, active=false, plays=0, prints=0
  Object.defineProperties(player,{
    readyState:{get:()=>Number(init)},
    paused:{get:()=>!active},
    currentTime:{get:()=>pos,set:v=>{if(init)pos=v}}
  })
  player.pause=()=>{active=false;fire(player,'pause')}
  player.play=()=>{
    plays++
    if(phase==='error')return Promise.reject(new Error('simulated'))
    active=true
    if(phase==='stall')return new Promise((_,reject)=>{stalled=reject})
    return Promise.resolve()
  }
  assert.equal(el('actions').hidden,true)
  for(const k of ['script','key']){
    assert.equal(el(k).open,false)
    assert.ok(el(k).querySelector('summary'))
  }
  assert.equal(all('input[type=text]').length,10)
  assert.equal(all('[data-explain]:not([hidden])').length,10)
  assert.equal(all('form').length,0)
  assert.equal(player.preload,'none')
  assert.equal(player.autoplay,false)
  assert.equal(new Set(all('[id]').map(t=>t.id)).size,all('[id]').length)
  for(const a of all('a[href^="#"]'))assert.ok(el(a.hash.slice(1)),a.href)
  assert.equal(all('a[href^="http"]').every(a=>a.href.startsWith('https://')),true)
  w.eval(read('listen.js'))
  assert.equal(plays,0)
  assert.equal(el('actions').hidden,false)
  const enter=(i,value)=>{const target=el('q'+i);target.value=value;fire(target,'input')}
  el('check').click()
  assert.match(el('score').textContent,/10 unanswered/)
  for(let i=1;i<=10;i++)enter(i,'wrong')
  el('check').click()
  assert.equal(all('[aria-invalid=true]').length,10)
  for(let i=1;i<=10;i++)enter(i,' '+items[i-1].answers[0].toUpperCase()+' ')
  assert.equal(el('score').hidden,true)
  assert.equal(el('count').textContent,'10 / 10 filled')
  el('check').click()
  assert.match(el('score').textContent,/^10 \/ 10 correct/)
  enter(6,'window')
  enter(8,'eight')
  el('check').click()
  assert.match(el('score').textContent,/^9 \/ 10 correct/)
  assert.equal(el('q6').getAttribute('aria-invalid'),'true')
  enter(6,'windows')
  el('q10').dispatchEvent(new w.KeyboardEvent('keydown',{key:'Enter',bubbles:true}))
  assert.match(el('score').textContent,/^10 \/ 10 correct/)
  enter(8,'8 pm')
  el('check').click()
  assert.equal(el('q8').getAttribute('aria-invalid'),'true')
  assert.equal(el('key').open,false)
  el('item-8').querySelector('a').click()
  assert.equal(el('key').open,true)
  let glosses=0
  for(const option of el('lang').options){
    el('lang').value=option.value
    fire(el('lang'),'change')
    const visible=all('[data-explain]:not([hidden])')
    assert.equal(visible.length,10)
    for(const [i,x] of visible.entries()){
      assert.equal(x.lang,option.value)
      assert.equal(x.textContent,items[i].notes[x.lang.split('-')[0]])
      glosses++
    }
  }
  assert.equal(glosses,80)
  const buttons=all('button.replay')
  assert.equal(buttons.length,14)
  el('key').open=el('script').open=true
  for(const [i,b] of buttons.entries()){
    if(i<10){
      assert.equal(+b.dataset.begin,lines[items[i].first].start)
      assert.equal(+b.dataset.end,lines[items[i].last].end)
    }
    b.click()
    if(!init){init=true;fire(player,'loadedmetadata')}
    await current()
    assert.equal(pos,+b.dataset.begin/1000)
    fire(player,'playing')
    assert.equal(b.getAttribute('aria-pressed'),'true')
    assert.equal(all('.now').length,1)
    pos=+b.dataset.end/1000
    fire(player,'timeupdate')
    assert.equal(active,false)
    assert.equal(b.getAttribute('aria-pressed'),'false')
    assert.equal(all('.now').length,0)
  }
  phase='stall'
  buttons[2].click()
  phase='normal'
  buttons[3].click()
  stalled(new Error('superseded'))
  await current()
  assert.equal(buttons[3].getAttribute('aria-pressed'),'true')
  assert.equal(el('notice').hidden,true)
  buttons[3].click()
  assert.ok(!active)
  phase='error'
  buttons[4].click()
  await current()
  assert.equal(el('notice').hidden,false)
  assert.equal(buttons[4].getAttribute('aria-pressed'),'false')
  phase='normal'
  buttons[9].click()
  fire(player,'pointerdown')
  assert.equal(buttons[9].getAttribute('aria-pressed'),'false')
  assert.equal(el('notice').hidden,true)
  el('key').open=true;el('script').open=false
  w.print=()=>{
    fire(w,'beforeprint')
    const wanted=el('include').checked
    assert.equal(d.body.classList.contains('paper-key'),wanted)
    assert.equal(el('key').open,wanted)
    assert.equal(el('script').open,wanted)
    fire(w,'afterprint')
    prints++
  }
  for(const value of [true,false]){
    el('include').checked=value
    el('print').click()
    assert.equal(el('key').open,true)
    assert.equal(el('script').open,false)
    assert.equal(d.body.classList.contains('paper-key'),false)
  }
  el('clear').click()
  assert.equal(pos,0)
  assert.equal(active,false)
  assert.equal(el('key').open,false)
  assert.equal(el('score').hidden,true)
  assert.equal(el('count').textContent,'0 / 10 filled')
  assert.equal(el('q1'),d.activeElement)
  assert.equal(all('[aria-invalid]').length,0)
  assert.equal(w.localStorage.length+w.sessionStorage.length,0)
  assert.equal(d.cookie,'')
  assert.doesNotMatch(read('listen.js'),/fetch\(|\.sendBeacon|XMLHttpRequest|\.innerHTML|localStorage|sessionStorage/)
  let audits=0
  if(process.env.LISTEN_AXE){
    w.eval(require('axe-core').source)
    for(const show of [false,true]){
      el('key').open=el('script').open=show
      if(show){enter(1,'not correct');el('check').click()}
      const r=await w.axe.run(d,{runOnly:{type:'rule',values:rules}})
      const records=q=>q.map(x=>[x.id,x.nodes.map(y=>y.target)])
      assert.deepEqual([...records(r.violations),...records(r.incomplete)],[])
      audits++
    }
  }
  assert.deepEqual(problems,[])
  w.close()
  console.log(JSON.stringify({questions:10,glosses,replays:buttons.length,prints,plays,privacy:true,audits,rules:audits?rules.length:0}))
}
verify().catch(e=>{console.error(e);process.exitCode=1})
