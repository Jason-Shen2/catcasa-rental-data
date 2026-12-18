/* Run with node verify_bus.cjs. Test the published CSV against the browser calculation. */
"use strict";
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const folder = path.join(__dirname,"docs","ostuni-linea-1");
const {compute, order, defaults} = require(path.join(folder,"budget.js"));
const header = "paying_riders,days,second_outing_days,tickets,fare_cents,lodging_a_cents,lodging_b_cents,bus_cents,total_a_cents,a_minus_b_cents,cap_cents";
const vals = Object.fromEntries(order.map((key,i)=>[key,defaults[i]]));
const cases = fs.readFileSync(path.join(folder,"esempi.csv"),"utf-8").trimEnd().split(/\r?\n/);
assert.equal(cases.shift(),header);
const seen = new Set();
for (const line of cases) {
  const row = line.split(",");
  assert.equal(row.length,11);
  const [riders,days,extra,tickets,fare,base,walk,travel,total,delta,cap] = row.map(Number);
  assert.ok([110,130,200].includes(fare));
  const idx = [riders,days,extra,fare].join("/");
  assert.ok(!seen.has(idx));
  seen.add(idx);
  const r=compute({...vals,riders,days,extra,fare:(fare/100).toFixed(2).replace(".",",")});
  assert.deepEqual(r.invalid, []);
  assert.equal(tickets, (days-extra)*2*riders + extra*4*riders);
  assert.equal(tickets,r.tickets);
  assert.equal(69000,base);
  assert.equal(71600,walk);
  assert.equal(travel,tickets*fare);
  assert.equal(total,base+travel);
  assert.equal(delta,total-walk);
  assert.equal(r.cap,tickets ? cap : null);
  if (tickets) {
    assert.ok(tickets*cap<=walk-base);
    assert.ok(tickets*(cap+1)>walk-base);
  } else assert.equal(row.at(-1),"");
  assert.deepEqual(r.rows.at(-1),{fare,travel,total,delta});
  assert.deepEqual(r.rows.at(-1),r.rows.find(o=>o.fare===fare));
}
assert.equal(seen.size,2160);
for (let walk=0;walk<=180;walk++) for (let margin=0;margin<=180;margin++) {
  const r=compute({...vals,walk,margin});
  assert.deepEqual(r.leave.map(i=>i+walk+margin),[19*60+20,18*60+45,19*60+20]);
}
for (const [key,value] of [["walk","-1"],["margin","181"],["riders","1.0"],["riders",0],
  ["riders",7],["extra",5],["days",15],["fare","1.625"],["fare","1,1.0"],["town",""],["coast","2e3"],
  ["coast","-0.2"],["days","2.5"],["town","100000"],["extra",""],["fare","NaN"]]) {
  assert.ok(compute({...vals,[key]:value}).invalid.includes(key));
}
for(const [fare,delta]of [["1,62",-8],["1.63",8],["0",-2600],["1.10",-840],["2",600]]) {
  assert.equal(compute({...vals,fare}).rows.at(-1).delta,delta);
}
assert.equal(compute({...vals,days:0}).tickets,0);
assert.equal(compute({...vals,extra:4}).tickets,32);
assert.equal(compute({...vals,town:717}).cap,null);
assert.equal(compute({...vals,town:716}).cap,0);
assert.equal(compute({...vals,town:700,fare:1}).rows.at(-1).delta,0);
assert.equal(compute({...vals,town:"99999.99",riders:6,days:14,extra:14,fare:"99999.99"}).rows.at(-1).total,337*9999999);
console.log("2,160 CSV comparisons, 32,761 walking and boarding combinations, 16 invalid inputs, 12 boundary cases passed.");
