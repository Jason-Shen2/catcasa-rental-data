"use strict";
// Run locally with node verify_cash.cjs. Only the built-in assertion library is used.
const assert = require("node:assert/strict");
const {fields, calculate, read, csv} = require("./docs/milan-cash/model.js");
const example = {months:5,days:16,cap:2400};
const sample = [[650,75,30,200,1300,1,35,40],[700,40,20,50,700,3,20,25]];
sample.forEach((r,i)=>r.forEach((v,j)=>example[fields[j]+(i?"B":"A")]=v));
let base = calculate(example);
assert.deepEqual(base.bad,[]);
assert.deepEqual(base.A.flows,[225500,75500,75500,75500,75500,-130000]);
assert.deepEqual(base.B.flows,[291000,6000,6000,76000,76000,-70000]);
assert.equal(base.A.cost - base.B.cost,12500);
assert.equal(base.B.start - base.A.start,65500);
assert.equal(base.A.minutes - base.B.minutes,2400);
assert.equal(base.B.limit,2);
assert.equal(base.A.limit,1);
assert.equal(calculate({...example,advanceB:2}).B.gap,19000);
assert.equal(calculate({...example,advanceB:1}).B.start,151000);
assert.equal(read("rent","05,03"),503);
assert.equal(read("bills","2.1"),210);
const invalid = {months:[0,25,1.6],days:[-1,32],cap:["-1","",100000],outA:[721,"1.2"],backB:[-2,999],advanceB:[6,0,"2.0"],rentA:[0,"1.234","2,00.4","=1+1","1e3"," €2","3%","1.1.1","-","2e4"],billsA:[".2", "00.", "0,001"]};
let nbad=0;
for (const [k,values] of Object.entries(invalid)) for(const v of values) {
  const result=calculate({...example,[k]:v});
  assert(result.bad.includes(k),k+" "+v);
  assert.throws(()=>csv(result),TypeError);
  nbad++;
}
let seed=384456, offers=0, rows=0;
function next(n) {
  seed=(Math.imul(seed,1664525)+1013904223)>>>0;
  return Math.floor((seed/4294967296)*n);
}
const money=n=>String(Math.floor(n/100))+(next(2)?",":".")+String(n%100).padStart(2,"0");
function test(raw, inputs, monthCount, days, cap, exportCSV) {
  const result=calculate(raw);
  assert.deepEqual(result.bad,[]);
  let table;
  if(exportCSV) {
    table=csv(result).trim().split("\r\n").map(r=>r.split(","));
    assert(table.every(r=>r.length===5));
    assert.equal(table.length,20+monthCount);
    rows+=table.length-1;
  }
  for(const [r,idx] of [["A",3],["B",4]]) {
    const p=inputs[r], x=result[r];
    // Build a distinct ledger one rent instalment at a time.
    let ledger=Array(monthCount).fill(0);
    ledger[0]+=p.fees+p.deposit;
    for(let i=0;i<monthCount;i++){
      ledger[i]+=p.bills+p.travel;
      ledger[i<p.advance?0:i]+=p.rent;
    }
    assert.equal(x.gross, ledger.reduce((a,b)=>a+b,0));
    assert.equal(x.start,ledger[0]);
    assert.equal(x.gap,cap-ledger[0]);
    ledger.push(-p.deposit);
    assert.deepEqual(ledger,x.flows);
    assert.equal(x.cost,ledger.reduce((a,b)=>a+b,0));
    assert.equal(x.minutes,p.out*monthCount*days+p.back*days*monthCount);
    let max=0;
    for(let i=1;i<=monthCount;i++){
      if(p.deposit+p.fees+p.travel+p.bills+i*p.rent<=cap)max=i;
    }
    assert.equal(x.limit,max);
    assert.equal(x.limit>=p.advance,x.gap>=0);
    const altered=calculate({...raw,["advance"+r]:1})[r];
    assert.equal(altered.cost,x.cost);
    assert.equal(x.start-altered.start,(p.advance-1)*p.rent);
    if(table) {
      const lines=table.filter(l=>l[0]==="cash_flow");
      assert.equal(lines.length,monthCount+1);
      const sum=lines.reduce((s,l)=>s+Math.round(Number(l[idx])*100),0);
      assert.equal(sum,x.cost);
      assert.equal(Number(table.find(l=>l[1]==="commute")[idx]),x.minutes);
    }
    offers++;
  }
}
let cases=0, exported=0;
for(let n=1;n<=24;n++)for(let advance=1;advance<=n;advance++){
  for(let i=0;i<100;i++){
    const cap=i===0?0:i===1?9999999:next(10000000),days=i<2?i*31:next(32);
    const raw={months:n,days,cap:money(cap)}, params={};
    for(const r of ["A","B"]){
      const rand=()=>i===0?0:i===1?9999999:next(250000);
      const p={rent:i===0?1:i===1?9999999:1+next(350000),bills:rand(),travel:rand(),
        fees:rand(),deposit:rand(),advance:r==="A"?advance:n+1-advance,
        out:i===1?720:next(721),back:i===1?720:next(721)};
      params[r]=p;
      for(const [k,v] of Object.entries(p)) raw[k+r]=["out","back","advance"].includes(k)?v:money(v);
    }
    test(raw,params,n,days,cap,i<4);
    if(i<4)exported++;
    cases++;
  }
}
console.log(JSON.stringify({cases,offers,invalid:nbad,exports:exported,exportedRows:rows}));
