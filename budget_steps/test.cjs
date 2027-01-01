// Local DOM and functional checks. Run against generated files with jsdom and axe-core.
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const {JSDOM,VirtualConsole} = require('jsdom');
const axe = require('axe-core');
const folder = path.resolve(__dirname,'../docs/budget-steps');
const original=JSON.parse(fs.readFileSync(path.join(__dirname,'bins.json'),'utf8'));
const read=f=>fs.readFileSync(path.join(folder,f),'utf8');
const rules=['label','button-name','link-name','select-name','summary-name','aria-valid-attr',
  'aria-valid-attr-value','aria-allowed-attr','aria-allowed-role','duplicate-id-aria','list',
  'listitem','aria-hidden-focus','image-alt','html-has-lang','document-title','valid-lang',
  'tabindex','heading-order','aria-required-attr','html-lang-valid','th-has-data-cells','td-headers-attr',
  'table-duplicate-name','nested-interactive','landmark-one-main'];
const stats={langs:0,areas:0,rows:0,checks:0,keys:0,capChanges:0,share:0,deny:0,next:0,accessibility:0,errors:[],axe:axe.version,rules:rules.length};
const tags=fs.readdirSync(path.join(__dirname,'locales')).sort().map(x=>x.slice(0,-5));
function value(raw){return Number(String(raw).replace(/\D/g,''))}
function total(k,cap,g) {
  const {cc,bins}=original[k],m=cap/(cc==='JP'?10000:100)-3;
  const sum=v=>v.slice(0,m+1).reduce((s,n)=>s+n,0);
  if(g==='all') return Object.values(bins).reduce((s,x)=>s+sum(x),0);
  return sum(bins[g]||[]);
}
async function run(lang){
  const loc=(lang==='en'?'':lang+'/');
  const url='https://jason-shen2.github.io/catcasa-rental-data/budget-steps/'+loc;
  const vc=new VirtualConsole().on('jsdomError',e=>stats.errors.push([lang,e.message]));
  const js=read('compare.js');
  const html=read(loc+'index.html');
  const dom=new JSDOM(html,{runScripts:'outside-only',url,virtualConsole:vc});
  const w=dom.window,d=w.document,el=id=>d.getElementById(id);
  const all=q=>[...d.querySelectorAll(q)];
  const {sample,names,lang:resultLang,labels}=JSON.parse(el('values').textContent);
  assert.equal(el('controls').hidden,true);
  assert.equal(all('#areas [data-key]').length,110);
  assert.equal(all('#areas tbody tr').length,110);
  assert.equal(all('#languages [hreflang]').length,12);
  const snapshot=()=>['before','after','difference','place','answer','added','scope','counts','mix'].map(a=>el(a).textContent);
  const initial=snapshot();
  const originalCTA=[el('find').href,el('any').href];
  w.eval(js);
  assert.equal(el('controls').hidden,false);
  assert.deepEqual(snapshot(),initial);
  assert.deepEqual([el('find').href,el('any').href],originalCTA);
  const change=(id,val)=>{
    const control=el(id);
    control.value=String(val);
    assert.equal(control.value,String(val));
    control.dispatchEvent(new w.Event('change',{bubbles:true}));
  };
  function verify(k,lo,hi,g){
    const cc=original[k].cc;
    assert.equal(el('k').value,k);
    assert.equal(el('place').textContent,names[k]);
    assert.equal(el('type').textContent,labels[g]);
    assert.equal(el('kind').value,g);
    assert.equal(value(el('lo').value),lo);
    assert.equal(value(el('hi').value),hi);
    const n=total(k,hi,g);
    assert.equal(value(el('before').textContent),total(k,lo,g));
    assert.equal(value(el('after').textContent),n);
    assert.equal(value(el('difference').textContent),n-total(k,lo,g));
    assert.equal(value(el('added').textContent),total(k,hi,'all')-total(k,lo,'all'));
    assert.equal(all('#mix b').reduce((sum,b)=>sum+value(b.textContent),0),value(el('added').textContent));
    assert.equal(all('#counts [data-match]').length,2);
    assert.equal(el('find').hidden,n===0);
    if (n) {
      const dest=new URL(el('find').href);
      assert.equal(dest.origin,'https://catcasa.io');
      assert.equal(dest.pathname,({paris:'/paris',milan:'/explore'})[k]||'/cities/'+k);
      const query=dest.searchParams;
      assert.equal(query.get('term'),'long');
      assert.equal(query.get('max'),String(hi));
      assert.equal(query.get('lang'),resultLang);
      if (g!=='all') {
        if(cc==='JP') assert.equal(query.get('query'),{furnished:'furnished apartment','shared-room':'相部屋',room:'個室'}[g]);
        else assert.equal(query.get('types'),g==='apartment'?'one-bedroom,multi-bedroom':g);
      }
    } else assert(!el('find').hasAttribute('href'));
    const next=[...el('hi').options].map(x=>Number(x.value)).find(m=>m>hi&&total(k,m,g)>n);
    assert.equal(el('step').hidden,!next);
    if(next) {
      const num=el('answer').textContent.replace(/[,.\s]/g,'');
      assert.ok(num.includes(String(next)));
    }
    for(const a of all('#languages a')) assert.equal(a.hash,'#'+[k,lo,hi,g].join('/'));
    stats.checks++;
    return next;
  }
  verify(...sample,'room');
  for(const node of all('#areas [data-pick]')){
    const k=node.dataset.pick,jp=original[k].cc==='JP';
    const [lo,hi]=jp?[60000,70000]:[700,800];
    const row=[...node.closest('tr').querySelectorAll('td')].map(n=>value(n.textContent));
    assert.deepEqual(row,[total(k,lo,'all'),total(k,hi,'all'),total(k,hi,'all')-total(k,lo,'all'),total(k,hi,'room')-total(k,lo,'room')]);
    stats.rows++;
    if(lang!=='en'&&!['tokyo','berlin','kawasaki','milan','alacant','porto','barcellona','vienna'].includes(k))continue;
    node.click();
    verify(k,lo,hi,'room');
    assert.equal(w.location.hash,node.hash);
    stats.areas++;
    const tableRows=all('#counts tbody tr');
    assert.equal(tableRows.length,jp?12:19);
    const types=jp?['room','furnished','shared-room','all']:['room','studio','apartment','all'];
    tableRows.forEach((r,i)=>{
      const m=(i+3)*(jp?10000:100);
      const expected=types.map(g=>total(k,m,g));
      assert.deepEqual([...r.querySelectorAll('td')].map(n=>value(n.textContent)),expected);
    });
    for (const t of types){
      change('kind',t);
      const next=verify(k,lo,hi,t);
      if(next){
        el('step').click();
        verify(k,hi,next,t);
        stats.next++;
        node.click();
      }
      stats.keys++;
    }
  }
  change('k','porto');
  change('kind','all');
  change('lo',1900);
  verify('porto',1900,2000,'all');
  change('hi',400);
  verify('porto',300,400,'all');
  change('kind','apartment');
  change('k','tokyo');
  verify('tokyo',60000,70000,'room');
  change('kind','shared-room');
  change('hi',130000);
  verify('tokyo',60000,130000,'shared-room');
  change('k','stuttgart');
  change('lo',800);
  change('hi',900);
  assert.equal(verify('stuttgart',800,900,'room'),1100);
  stats.capChanges+=8;
  const push=hash=>{
     w.history.replaceState(null,'',hash);
     w.dispatchEvent(new w.Event('hashchange'));
  };
  push('#tokyo/70000/80000/room');
  verify('tokyo',70000,80000,'room');
  const stable=snapshot();
  for(const bad of ['#constructor/300/600/all','#milan/300/300/room','#milan/400/700/constructor','#porto/300/1500/furnished','#porto/700/600/room','#tokyo/70000/71000/room','#areas','#%3Cscript%3E']){
    push(bad);
    assert.deepEqual(snapshot(),stable);
  }
  assert.equal(el('manual').hidden,true);
  el('share').click();
  await Promise.resolve();
  assert.equal(el('manual').hidden,false);
  assert.equal(el('manual').value,url+'#tokyo/70000/80000/room');
  stats.deny++;
  let copied,printed=0;
  Object.defineProperty(w.navigator,'clipboard',{value:{writeText:async s=>{copied=s}}});
  el('share').click();
  await Promise.resolve();
  await new Promise(r=>setImmediate(r));
  assert.equal(copied,url+'#tokyo/70000/80000/room');
  assert.equal(el('feedback').textContent,labels.copied);
  w.print=()=>printed++;
  el('print').click();
  assert.equal(printed,1);
  stats.share++;
  el('reset').click();
  assert.deepEqual(snapshot(),initial);
  assert.equal(w.localStorage.length+w.sessionStorage.length,0);
  assert.equal(d.cookie,'');
  assert.equal(new Set(all('[id]').map(n=>n.id)).size,all('[id]').length);
  w.eval(axe.source);
  const result=await w.axe.run(d,{runOnly:{type:'rule',values:rules}});
  assert.deepEqual([...result.violations].map(v=>[v.id,v.nodes[0].target]),[]);
  stats.accessibility++;
  w.close();
  const replay=new JSDOM(html,{runScripts:'outside-only',url:url+'#milan/700/900/studio',virtualConsole:vc});
  replay.window.eval(js);
  const x=replay.window.document.getElementById('after');
  assert.equal(value(x.textContent),total('milan',900,'studio'));
  replay.window.close();
  stats.langs++;
}
(async()=>{
  for(const tag of tags)await run(tag);
  assert.equal(stats.langs,12);
  assert.equal(stats.rows,1320);
  assert.deepEqual(stats.errors,[]);
  console.log(JSON.stringify(stats,null,2));
})().catch(e=>{console.error(e);process.exitCode=1});
