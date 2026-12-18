"use strict";
const fs = require("node:fs");
const path = require("node:path");
const assert = require("node:assert/strict");
const folder=path.join(__dirname,"docs","ostuni-famiglie");
const {calculate,parse}=require(path.join(folder,"calcolo.js"));
const base={a:704,b:774,days:5,extra:5,fuel:4,park:4,tripA:48,tripB:18};
const result=calculate(base);
assert.deepEqual(result.cases.map(x=>x.gap),[-3000,-1000,1000]);
assert.deepEqual([2,3,4].map(n=>calculate({...base,extra:n}).cases[2].gap),[-1400,-600,200]);
assert.equal(result.cases[2].ma-result.cases[2].mb,300);
assert.equal(parse("a","48,09"),4809);
assert.equal(parse("park","0.1"),10);
assert.deepEqual(calculate({...base,days:4}).invalid,["extra"]);
let invalid=1;
for(const [f,values]of Object.entries({a:[-1,"1.234","1e4","€1","0,0,3","","0.","=1+1"],fuel:[100000],days:[-1,32,"1.5"],extra:[6,-1,"0.5"],tripA:[721,"3.5"]})){
 for(const v of values){
   assert(calculate({...base,[f]:v}).invalid.includes(f));
   invalid++;
 }
}
const modes=["once","reentry","per_entry"];
const rows=fs.readFileSync(path.join(folder,"scenari.csv"),"utf8").trim().split("\n").slice(1);
assert.equal(rows.length,1584);
const unique=new Set();
for(const line of rows){
 const split=line.split(","), n=Number(split[0]), returns=Number(split[1]), code=modes.indexOf(split[2]);
 assert(n>=0&&n<=31&&returns>=0&&returns<=n&&code>=0);
 const p=calculate({...base,days:n,extra:returns}).cases[code];
 unique.add([n,returns,code].join("/"));
 assert.deepEqual(split.slice(3).map(Number),[p.trips,p.passes,704,774,4*p.trips,4*p.passes,p.total/100,p.gap/100,p.ma,p.mb]);
}
assert.equal(unique.size,1584);
let comparisons=0,ties=0;
function money(v){return (v/100).toFixed(2);}
for(let n=0;n<=31;n++)for(let returns=0;returns<=n;returns++){
 for(const d of [0,1,400,9999999])for(const fee of [0,1,399,400,9999999])for(const quote of [0,70400,9999999]){
  const raw={...base,a:money(quote),b:(quote===70400?774:0),days:n,extra:returns,park:money(fee),fuel:money(d)};
  const c=calculate(raw);
  assert.deepEqual(c.invalid,[]);
  const B=raw.b*100;
  assert.equal(c.available,B-quote);
  for(const [i,opt] of c.cases.entries()){
   let total=quote,ma=0,mb=0;
   for(let day=0;day<n;day++){
    total+=d+fee;ma+=48;mb+=18;
    if(i!==0&&day<returns){total+=d;ma+=48;mb+=18;if(i===2)total+=fee;}
   }
   assert.equal(opt.total,total);
   assert.equal(opt.gap,total-B);
   assert.equal(opt.ma,ma);assert.equal(opt.mb,mb);
   comparisons++;if(!opt.gap)ties++;
  }
 }
}
console.log(JSON.stringify({comparisons,ties,invalid,rows:unique.size}));
