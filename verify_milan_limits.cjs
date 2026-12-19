// Check the public file and browser implementation against synthetic IDs reconstructed
// separately for each pair and rent band. No ad-level data or network required.
const fs = require("node:fs");
const path = require("node:path");
const assert = require("node:assert/strict");
const {compare,parse} = require("./docs/milan-limits/limits.js");
const load = file => fs.readFileSync(path.join(__dirname,"docs",file),"utf8");
const m = JSON.parse(load("milan-campus-budgets.html").match(/<script id="ml-data" type="application\/json">([^<]+)<\/script>/)[1]);
function csv(file) {
  const [header,...rows] = load(file).trim().split("\n");
  assert(!rows.some(line=>line.includes('"')));
  return rows.map(line=>line.split(","));
}
const inputs = csv("data/campus-pairs.csv");
const data = csv("milan-limits/milan-room-limits.csv");
assert.equal(inputs.length,528);
assert.equal(data.length,4500);
const sets = new Map();
const reference = new Map();
for (const [a,b,cap,hitsA,hitsB,both,total] of inputs) {
  if (cap==="all") continue;
  const key=a+"|"+b;
  const [x,y,z,n]=[hitsA,hitsB,both,total].map(Number);
  const t=+cap;
  if (!sets.has(key)) sets.set(key,{A:[],B:[],old:[0,0,0],prev:0});
  const g = sets.get(key);
  assert(t>g.prev);
  g.prev=t;
  // New matches in a price band are shared, exclusive to A or exclusive to B.
  const now=[z,x-z,y-z];
  for(let k=0;k<3;k++) {
    const increment=now[k]-g.old[k];
    assert(increment>=0);
    for(let r=0;r<increment;r++) {
      const id=[t,k,r].join("-");
      if (k!==2) g.A.push([id,t]);
      if (k!==1) g.B.push([id,t]);
    }
  }
  g.old=now;
  assert.equal(g.A.length,x);
  assert.equal(g.B.length,y);
  reference.set(key+"|"+cap,[x,y,z,n]);
}
const seen = new Set();
const limit=(entries,cap)=>new Set(entries.filter(([,p])=>p<=cap).map(([id])=>id));
let matched=0,shared=0;
for (const [a,b,p,q,...rest] of data) {
  const key=[a,b,p,q].join("|");
  assert(!seen.has(key));
  seen.add(key);
  const g=sets.get(a+"|"+b);
  const A=limit(g.A,+p),B=limit(g.B,+q);
  const u=new Set([...A,...B]).size;
  const x=A.size, y=B.size;
  const z=[...A].filter(id=>B.has(id)).length;
  const left=u-y, right=u-x;
  assert.deepEqual(rest.map(Number),[x,y,left,right,z,u]);
  const i=m.limits.indexOf(+p),j=m.limits.indexOf(+q);
  assert.deepEqual(compare(m,a,b,i,j),{x,y,z,left,shared:z,right,u});
  assert.deepEqual(compare(m,b,a,j,i),{x:y,y:x,z,left:right,shared:z,right:left,u});
  if (p===q) {
    matched++;
    assert.deepEqual(reference.get([a,b,p].join("|")),[x,y,z,u]);
  } else if (z>0) shared++;
  for (const l of ["en","it","zh"]) {
    assert.deepEqual(parse(m,["#"+l,a,p,b,q].join("/")),[l,{a,b,i,j}]);
  }
}
for (const lang of Object.keys(m.copy)) {
  assert.deepEqual(parse(m,"#pick-"+lang),[lang,{a:"naba",b:"ied-sciesa",i:8,j:7}]);
}
for (const bad of ["#pick-de","#pick-en/extra","#pick-it?x","#pick-zh-old","#pick-EN"]) {
  assert.deepEqual(parse(m,bad),parse(m,""));
}
assert.equal(sets.size,45);
assert.equal(seen.size,4500);
assert.equal(matched,450);
assert.equal(shared,828);
assert.throws(()=>compare(m,"naba","naba",1,1));
assert.throws(()=>compare(m,"naba","bicocca",8,7));
assert.throws(()=>compare(m,"naba","bocconi",0,10));
for(const h of ["#zh/__proto__/800/naba/750","#it/naba/800/naba/750","#en/ied-sciesa/801/naba/750","#unk","#en/naba/800/bocconi/750/x"]) {
  assert.deepEqual(parse(m,h)[1],{a:"naba",b:"ied-sciesa",i:8,j:7});
}
console.log("4,500 rows checked by set union, 9,000 ordered browser calculations, 13,500 share links, 450 equal-limit checks, 828 unequal-limit rows with overlap.");
