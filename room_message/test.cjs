/* Offline only. Requires a current Node.js and jsdom. Run from the project root. */
const {JSDOM, VirtualConsole} = require("jsdom");
const fs = require("node:fs");
const path = require("node:path");
const assert = require("node:assert/strict");
const read = (p) => fs.readFileSync(p,"utf8");
const docs = process.env.ROOM_PUBLIC_ROOT || path.join(__dirname,"../docs/room-message");
const source = read(path.join(docs, "room.js"));
const css = read(path.join(docs,"room.css"));
const site = "https://jason-shen2.github.io/catcasa-rental-data/room-message/";
const editions = Object.fromEntries(fs.readdirSync(path.join(__dirname,"editions"))
  .filter(f=>f.endsWith(".json")).map(f=>[path.basename(f,".json"), JSON.parse(read(path.join(__dirname,"editions",f)))]));
const keys = Object.keys(editions);
const languages = {IT:"it",DE:"de",AT:"de",JP:"ja",FR:"fr",BE:"fr",ES:"es",PT:"pt"};
const areas = JSON.parse(new JSDOM(read(path.join(docs,"../index.html"))).window.document.getElementById("rd-meta").textContent).areas;
assert.equal(Object.keys(areas).length,208);
assert.equal(keys.length,12);
assert.equal(read(path.join(__dirname,"room.css")),css);
assert.equal(read(path.join(__dirname,"room.js")),source);
assert.doesNotMatch(source,/fetch\(|XMLHttpRequest|localStorage|sessionStorage|navigator\.sendBeacon|document\.cookie|innerHTML|postMessage/);
assert.doesNotMatch(css,/url\s*\(|@import/i);
const stats = {editions:0,languagePairs:0,presetMessages:0,validDatePairs:0,
  positions:0,guideURLs:new Set(),questions:new Set(),fallback:0,blocked:0,handoffLinks:0,manual:0,print:0};
const presets = [["area","share","visit"],["bills","cap","first","return"],["minimum","partial","handover","cleaning"],["first","visit","contract"]];
function expect(key,questions,dates) {
  const e = editions[key];
  const glue = ["zh","zh-hant","ja"].includes(key)?"":" ";
  let when = e.free;
  if (dates) {
    const parts = dates.map(v=> new Date(v+"T00:00:00Z").toLocaleDateString(e.id[0],
      {year:"numeric",month:"long",day:"numeric",timeZone:"UTC",calendar:"gregory"}));
    when = e.span.replace("{from}",parts[0]).replace("{to}",parts[1]);
  }
  return [e.hello+glue+when,questions.map((id,j)=>(j+1)+". "+e.questions[id][1]).join("\n"),e.thanks]
    .filter(Boolean).join("\n\n");
}
async function test(tag) {
  const t = editions[tag], folder = tag==="en"?"":tag+"/";
  const v = new VirtualConsole();
  const errors=[];
  v.on("jsdomError",err=>errors.push(err.message));
  const w = new JSDOM(read(path.join(docs,folder,"index.html")),
    {url:site+folder,runScripts:"outside-only",virtualConsole:v}).window;
  const d=w.document;
  const $=id=>d.getElementById(id);
  const all=q=>Array.from(d.querySelectorAll(q));
  const change=(id,value,what="change")=>{$(id).value=value;$(id).dispatchEvent(new w.Event(what));};
  const hash=value=>{w.history.replaceState(null,"",value);w.dispatchEvent(new w.HashChangeEvent("hashchange"));};
  const paste=async()=>{$("copy").click();await new Promise(resolve=>setImmediate(resolve));};
  const tags=all("[data-ui]"), patterns=all("[data-pick]"), boxes=all("#list input");
  assert.equal(tags.length,11);
  assert.equal(all('form,input:not([type="date"]):not([type="checkbox"])').length,0);
  assert.equal($("options").hidden,true);
  assert.equal($("actions").hidden,true);
  assert.equal($("out").textContent,expect(t.links.target,presets[0]));
  assert.equal($("original").textContent,expect(tag,presets[0]));
  assert.equal($("out").lang,editions[t.links.target].id[0]);
  assert.equal(d.querySelector("h1").textContent,t.heading);
  assert.equal(d.documentElement.lang,t.id[0]);
  assert.equal(all("dd").length,12);
  const ids=all("[id]").map(n=>n.id);
  assert.equal(ids.length,new Set(ids).size);
  const linkData = JSON.parse(d.querySelector("script[type='application/ld+json']").textContent);
  assert.equal(linkData.citation,t.links.ref);
  assert.equal(linkData.mainEntity.url,site+folder);
  assert.equal(linkData.name,t.title);
  let clip="", printed=0, expectedPrint=0;
  w.print=()=>printed++;
  w.navigator.clipboard={writeText:async text=>{clip=text;}};
  w.eval(source);
  await Promise.resolve();
  assert.equal($("out").textContent,expect(t.links.target,presets[0]));
  assert.equal($("options").hidden,false);
  assert.equal($("actions").hidden,false);
  const dates=["2028-02-29","2028-03-09"];
  for (const target of keys) {
    const recv=editions[target];
    change("to",target);
    assert.equal($("language").textContent,recv.id[1]);
    assert.equal($("out").lang,recv.id[0]);
    assert.equal($("meaning").hidden,tag===target);
    for(const q of all("dd")){
      const id=q.dataset.key;
      assert.equal(q.lang,recv.id[0]);
      assert.equal(q.textContent,recv.questions[id][1]);
      assert.equal(q.hidden,target===tag);
      stats.questions.add(target+"/"+id);
    }
    for (const [i,keys] of presets.entries()){
      patterns[i].click();
      assert.deepEqual(boxes.filter(x=>x.checked).map(x=>x.value),keys);
      assert.equal(patterns[i].getAttribute("aria-pressed"),"true");
      assert.equal(boxes.filter(x=>x.disabled).length,keys.length===4?8:0);
      const selected=expect(target,keys);
      assert.equal($("out").textContent,selected);
      assert.equal($("original").textContent,tag===target?"":expect(tag,keys));
      clip="";
      await paste();
      assert.equal(clip,selected);
      assert.equal($("result").textContent,t.copied);
      stats.presetMessages++;
    }
    change("from",dates[0],"input");
    assert.equal($("copy").disabled,true);
    assert.equal($("print").disabled,true);
    change("until",dates[1],"input");
    assert.equal($("problem").hidden,true);
    assert.equal($("copy").disabled,false);
    assert.equal($("print").disabled,false);
    const selected=expect(target,presets[3],dates);
    await paste();
    assert.equal(clip,selected);
    assert.equal($("out").textContent,selected);
    assert.equal($("original").textContent,tag===target?"":expect(tag,presets[3],dates));
    for(const a of tags){
      assert.doesNotMatch(a.href,/2028|from=|until=/);
      assert.equal(a.hash,"#to="+target+"&ask=first%2Cvisit%2Ccontract");
      stats.handoffLinks++;
    }
    assert.doesNotMatch(w.location.href,/2028/);
    assert.equal(w.localStorage.length+w.sessionStorage.length,0);
    $("print").click();
    assert.equal(printed,++expectedPrint);
    stats.print++;
    $("clear").click();
    assert.equal($("out").textContent,expect(target,presets[3]));
    stats.languagePairs++;
    stats.validDatePairs++;
  }
  for(const [a,b]of [["2030-04-01",""],["","2030-04-01"],["2030-04-03","2030-04-02"],["2030-04-02","2030-04-02"],["2030-02-29","2030-04-01"]]){
    change("from",a);
    change("until",b);
    assert.equal($("copy").disabled,true);
    assert.equal($("problem").hidden,false);
    assert.equal($("out").textContent,t.dateError);
    clip="";
    await paste();
    assert.equal(clip,"");
    stats.blocked++;
  }
  $("restart").click();
  assert.equal($("from").value+$("until").value,"");
  boxes[2].click();
  assert.equal(boxes.filter(b=>b.checked).length,4);
  boxes[3].click();
  assert.equal(boxes.filter(b=>b.checked).length,4);
  for (const b of boxes) if(b.checked) b.click();
  assert.equal($("out").textContent,expect(t.links.target,[]));
  w.navigator.clipboard.writeText=async()=>{throw new Error("denied");};
  await paste();
  assert.equal($("result").textContent,t.fallback);
  assert.equal(w.getSelection().toString(),$("out").textContent);
  stats.manual++;
  let finish;
  const pending=new w.Promise(resolve=>finish=resolve);
  w.navigator.clipboard.writeText=()=>pending;
  $("copy").click();
  patterns[2].click();
  finish();
  await new Promise(resolve=>setImmediate(resolve));
  assert.equal($("result").textContent,"");
  for(const [area,m] of Object.entries(areas)){
    hash("#area="+area);
    const target=area==="leuven"?"nl":languages[m.c];
    const route=m.versions.includes(tag)?tag:tag==="zh-hant"&&m.versions.includes("zh")?"zh":"en";
    assert.equal($("to").value,target);
    assert.equal($("out").textContent,expect(target,presets[0]));
    const link=$("area");
    assert.equal(link.hidden,false);
    assert.equal(link.href,"https://catcasa.io/"+route+"/"+area);
    assert.equal(link.hreflang,editions[route].id[0]);
    assert.equal($("next-area").href,link.href);
    assert.equal($("next-area").textContent,link.textContent);
    assert.equal(tags[0].hash,"#area="+area+"&to="+target+"&ask=area%2Cshare%2Cvisit");
    stats.guideURLs.add(link.href);
    stats.positions++;
  }
  hash("#area=tokyo&to=it&ask=first,contract");
  assert.equal($("out").textContent,expect("it",["first","contract"]));
  $("restart").click();
  assert.equal($("to").value,"ja");
  hash("#to=__proto__&area=constructor&ask=contract,area,visit,share,first");
  assert.equal($("area").hidden,true);
  assert.equal($("area").getAttribute("href"),null);
  assert.equal($("next-area").href,t.links.guide);
  assert.equal($("out").textContent,expect(t.links.target,presets[0]));
  hash("#to=toString&area=%3Cimg%3E&ask=%3Cimg%3E");
  assert.equal($("out").textContent,expect(t.links.target,presets[0]));
  assert.equal($("area").hidden,true);
  assert.equal(all("a").some(a=>/constructor|%3Cimg|toString/.test(a.hash)),false);
  stats.fallback++;
  assert.deepEqual(errors,[]);
  stats.editions++;
  w.close();
}
(async()=>{
  for (const key of keys) await test(key);
  stats.guideURLs=stats.guideURLs.size;
  stats.questions=stats.questions.size;
  assert.equal(stats.positions,12*208);
  assert.equal(stats.presetMessages,4*144);
  assert.equal(stats.guideURLs,854);
  assert.equal(stats.questions,144);
  console.log(JSON.stringify(stats,null,2));
})().catch(err=>{console.error(err);process.exitCode=1;});
