/* Offline check of the worked examples, cents and first-payment constraints. */
"use strict";
const {deepStrictEqual:eq,strictEqual:is,ok}=require("node:assert");
const fs=require("node:fs");
const path=require("node:path");
const {read,calculate,defaults}=require("./docs/paris-budget/plan.js");
const csv=fs.readFileSync(path.join(__dirname,"docs/paris-budget/scenarios.csv"),"utf8").trimEnd().split("\n");
const header=csv.shift().split(",");
is(header.length,21);
is(new Set(header).size,21);
is(csv.length,1540);
const seen=new Set();
for (const line of csv) {
  const t=line.split(",");
  is(t.length,21);
  const inputs=t.slice(0,10);
  seen.add(inputs.join(","));
  const a=calculate(inputs);
  ok(!a.error);
  const output=[...a.first,...a.rows[1],...a.rows[2],...a.net,a.maxDeposit,...a.first.map(v=>Math.max(0,v-a.limit))];
  eq(output,t.slice(10).map(v=>v===""?null:Number(v)*100));
}
is(seen.size,csv.length);
const start=calculate(defaults);
eq(start.first,[130000,242000]);
eq(start.net,[665000,655000]);
is(start.maxDeposit,76000);
const test=(i,x)=>calculate(defaults.map((val,j)=>i===j?x:val));
eq(test(8,"120").net,[665000,667000]);
eq(test(5,"90").net,[665000,665000]);
eq(test(6,"0").first,[130000,124000]);
is(test(9,"1239,99").maxDeposit,null);
is(test(9,"1240").maxDeposit,0);
is(test(9,"99999.99").maxDeposit,236000);
is(test(6,"2360.01").error,"capErr");
is(test(6,"2360").deposit,236000);
is(test(0,"0").error,"invalid");
is(test(1,"0,00").error,"invalid");
is(read(" 000.01 "),1);is(read("7,7"),770);is(read("5.09"),509);is(read("99999,99"),9999999);
for(const v of ["","-1","-0",null,".1","1e2","1,000","1.999","8,2.2","12 000","NaN","100000","∞","×"," "]) {
  for(let i=0;i<10;i++) is(test(i,v).error,"invalid");
}
function exact(c) {return String(Math.floor(c/100))+","+String(c%100).padStart(2,"0");}
let count=0, seed=322;
function number(m) {seed=(1664525*seed+1013904223)>>>0;return seed%m;}
for(let i=0;i<25000;i++) {
  const cents=Array.from({length:10},()=>number(400000));
  cents[0]++;cents[1]++;cents[6]=number(cents[1]*2+1);
  const r=calculate(cents.map(exact));
  ok(!r.error);
  for(let j=0;j<2;j++) {
    const first=cents[j]+cents[j+2],dep=j?cents[6]:0;
    const monthly=first+cents[j+4];
    let paid=dep+cents[j+7];
    for(let t=0;t<5;t++) paid+=monthly;
    is(r.first[j],first+dep);
    is(r.rows[1][j],monthly);is(r.rows[2][j],paid);
    is(r.rows[3][j],dep);is(r.rows[4][j],paid-dep);
    is(r.net[j],paid-dep);
  }
  if(r.maxDeposit===null)ok(r.limit<r.bases[1]);
  else {
    ok(r.bases[1]+r.maxDeposit<=r.limit&&r.maxDeposit<=2*cents[1]);
    ok(r.bases[1]+r.maxDeposit===r.limit||r.maxDeposit===2*cents[1]);
  }
  count++;
}
console.log("Passed",seen.size,"unique CSV rows,",count,"additional cent-level cases, plus payment and input boundaries.");
