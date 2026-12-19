"use strict";
const {readFileSync} = require("node:fs");
const path = require("node:path");
const assert = require("node:assert/strict");
const decide = require("./model.js");
const spec = require("./fields.json");
const csv = readFileSync(path.join(__dirname,"../docs/data/budget-counts.csv"),"utf-8").trim().split(/\r?\n/).slice(1);
const entries = new Map();
for(const line of csv){
  const [date,scope,name,kind,currency,cap,n,max] = line.split(",");
  if(scope!=="city"||kind!=="room"||currency!=="EUR"||Number(max)<8) continue;
  assert.equal(date,"2026-12-17");
  if(!entries.has(name))entries.set(name,{n:+max,counts:[]});
  entries.get(name).counts.push([+cap,+n]);
}
const cities=Array.from(entries.values());
assert.equal(cities.length,8);
let cases={alghero:0,lisboa:0,bills:0,tokyo:0};
for(const night of [0,30,49,50,60,61,75,89,120,99999]) for (const n of Array.from({length:31},(_,i)=>1+i)) {
  for (const monthly of [0,375,416,599,600,99999]){
    const alt = Math.min(2080+80+n*night,monthly*5);
    const check = v => decide("alghero",[520,monthly,80,night,n,v]);
    const k=check(850).limit;
    assert.equal(k+2080,alt);
    if(k>=0){
      assert.ok(check(k).totals[2]<=alt);
      assert.ok(check(k+1).totals[2]>alt);
    }else assert.ok(check(0).totals[2]>alt);
    cases.alghero++;
  }
}
for (const a of [0,1,2,650,690,745,750,800,810,99999]) for(const b of [0,1,2,650,690,745,750,800,810,99999]){
  for(const total of [0,1,3,650,690,800,1000,1300,1390,1489,1490,1491,1500,1501,2000,99999,199998]){
    const r=decide("lisboa",[a,b,Math.min(total,99999),Math.max(0,total-99999),2]);
    const allowed=v=>v>=0&&v<=a&&total-v>=0&&total-v<=b;
    assert.equal(r.fits,allowed(total/2));
    assert.equal(r.margin>=0,r.high>=r.low);
    if (r.margin>=0){
      assert.ok(allowed(r.low)&&allowed(r.high));
      assert.ok(!allowed(r.low-1)&&!allowed(r.high+1));
    }
    cases.lisboa++;
  }
}
for(let cap=-20;cap<1201;cap++){
  const r=decide("bills",[cap+20,20],cities);
  let low=0,high=0;
  cities.forEach(({counts,n},i)=>{
    const c=[[0,0],...counts,[Infinity,n]];
    const left=c.filter(([x])=>x<=cap).pop();
    const right=c.find(([x])=>x>=cap);
    const lo=left?left[1]:0;
    assert.deepEqual(r.rows[i],[lo,right[1],n]);
    low+=lo;high+=right[1];
  });
  assert.deepEqual(r.total,[low,high,181]);
  cases.bills++;
}
assert.deepEqual(decide("bills",[800,75],cities).total,[113,128,181]);
for(const a of [0,30000,50000,50001,9999999])for(const b of [0,30000,50000,9999999])
for(const ea of [0,55000,67000])for(const eb of [0,55000,67000])
for(const ma of [0,79000,83000,83001,9999999])for(const mb of [0,79000,83000,83001,9999999]){
  const r=decide("tokyo",[a,ma,ea,b,mb,eb,5]);
  const ids=[];
  for(const [start,end,sign]of r.runs) for(let m=start;m<=end;m++){
    const x=a+ma*m+ea,y=b+mb*m+eb;
    assert.deepEqual(r.schedule[m-1],[m,x,y,x-y]);
    assert.equal(sign,Math.sign(x-y));
    ids.push(m);cases.tokyo++;
  }
  assert.deepEqual(ids,Array.from({length:36},(_,i)=>i+1));
}
assert.equal(decide("alghero",spec.alghero.defs).limit,920);
assert.equal(decide("lisboa",spec.lisboa.defs).low,680);
assert.deepEqual(decide("tokyo",spec.tokyo.defs).month,[5,500000,500000,0]);
console.log(JSON.stringify(cases));
