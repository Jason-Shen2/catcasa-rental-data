// Cross-check every published date comparison at and around its break-even cost.
const fs = require("node:fs");
const path = require("node:path");
const assert = require("node:assert/strict");
const docs = path.join(__dirname, "docs");
const html = fs.readFileSync(path.join(docs, "valencia-affitto-maggio.html"), "utf8");
const {data,words,days} = JSON.parse(html.match(/<script id="vd-config" type="application\/json">(.+?)<\/script>/)[1]);
const {cents,totals,state} = require("./docs/valencia-dates/compare.js");
assert.deepEqual(Object.keys(words),["it","es","en","zh"]);
const lines = fs.readFileSync(path.join(docs,"valencia-dates","moves.csv"),"utf8").trim().split("\n").slice(1);
assert.equal(lines.length,56);
let checks=0, links=0;
for(const row of lines) {
  const [k,x,y,n,f,t,d,p,a80]=row.split(",");
  const before=Number(f)*100, after=Number(t)*100;
  assert.equal(+d*100,before-after);
  assert.equal(totals(data[k],+x,+y,8000).net,+a80*100);
  assert.equal(+p,Math.floor((before-after)/+n));
  for(const lang of Object.keys(words)){
    const h="#"+lang+"/"+x+"-"+y+"-"+p;
    assert.deepEqual(state(h,days,words),{lang,a:+x,b:+y,cost:+p});
    links++;
  }
  for(const cost of [0,1,49,8000,999999,...[+p-1,+p,+p+1].filter(c=>c>=0)]){
    const actual=totals(data[k],+x,+y,cost);
    assert.deepEqual(actual,{first:before,second:after,extra:+n*cost,limit:+p,net:before-after-cost*+n});
    assert.equal(actual.net>=0,cost<=+p);
    checks++;
  }
}
for (const bad of ["1e5","-1","one","1.234","2,34.5","12 30","10000","",",","9.","€25"]){
  assert.equal(cents(bad),null);
}
for(let i=0;i<=999999;i++){
  const v=(i/100).toFixed(2);
  assert.equal(cents(v),i);
  assert.equal(cents(v.replace(".",",")),i);
}
for(const h of ["#es/14-13-990","#es/15-16-1000000","#es/1-9-5","#es/8-8-0","#es/15-16-1%20", "#es"]){
  assert.deepEqual(state(h,days,words),{lang:"es",a:15,b:16,cost:8000});
}
for(const h of ["#constructor","#toString","#it/30-30-10","#enUS"]){
  assert.deepEqual(state(h,days,words),{lang:"it",a:15,b:16,cost:8000});
}
for (const args of [[8,8,0],[1,8,-1],[1,8,1000000],[2,8,1],[1,2,2],[30,1,3],[1,8,0.1]]){
  assert.equal(totals(data.studio,...args),null);
}
console.log("Checked 56 comparisons,", checks,"price scenarios,", links,"links and 2,000,000 valid amount strings.");
