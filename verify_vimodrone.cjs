// Run with Node.js 18 or later. All costs are integer euro cents.
const fs = require("node:fs");
const path = require("node:path");
const assert = require("node:assert/strict");
const {compare,options,example,price,months} = require("./docs/vimodrone/tickets.js");
const input = fs.readFileSync(path.join(__dirname,"docs/vimodrone/monthly-passes.csv"),"utf8");
const rows = input.trim().split("\n").slice(1);
assert.equal(rows.length,454);
const seen = new Set();
const costs=[[3900,5000],[2200,3750],[2200,5000]];
const asPrice = cents => String(Math.floor(cents/100))+"."+String(cents%100).padStart(2,"0");
let checks=0;
for (const row of rows) {
  const cells=row.split(",").map(Number);
  const combination=cells.slice(0,3);
  const key=combination.join("-");
  assert(!seen.has(key));
  seen.add(key);
  const bills=[];
  for(let p=0;p<3;p++)for(let i=0;i<combination[p];i++)bills.push(costs[p]);
  const n=bills.length;
  assert(n>=1 && n<=12 && combination.every(v=>Number.isInteger(v)&&v>=0));
  const m=bills.reduce((acc,v)=>acc+v[0],0), v=bills.reduce((acc,v)=>acc+v[1],0);
  const extra=v-m;
  const required=Math.floor((extra+n-1)/n);
  const fixed=compare(["820","800",...combination]);
  assert.deepEqual(cells,[...combination,82000,80000,n,m,v,extra,required,82000*n+m,80000*n+v,
    80000*n+v-82000*n-m,82000-required]);
  assert.equal(fixed.required,required);
  for (const a of [0,1,required-1,required,required+1,12345,82000,9999999]){
    for (const b of [0,Math.max(0,a-required),Math.max(0,a-required+1),80000,9999999]) {
      const r=compare([asPrice(a),asPrice(b),...combination]);
      const left=bills.reduce((sum,pair)=>sum+pair[0]+a,0);
      const right=bills.reduce((sum,pair)=>sum+pair[1]+b,0);
      assert.deepEqual(r.rows,[[n*a,n*b],[m,v],[left,right]]);
      assert.equal(r.n,n);
      assert.equal(r.difference,right-left);
      assert.equal(r.premium,extra);
      assert.equal(r.rounded,required*n!==extra);
      if (r.ceiling===null) assert(v>left);
      else {
        assert(r.ceiling>=0 && Number.isInteger(r.ceiling));
        assert(r.ceiling*n+v<=left);
        assert((r.ceiling+1)*n+v>left);
        assert.equal(b<=r.ceiling,right<=left);
      }
      checks++;
    }
  }
}
assert.equal(seen.size,454);
assert.deepEqual(options.map(p=>compare([...example.slice(0,2),...p]).difference),[-4500,-2250,4000,1500]);
assert.deepEqual(options.map(p=>compare([...example.slice(0,2),...p]).ceiling),[80900,80450,79200,79700]);
assert.equal(price("123,45"),12345);
assert.equal(price("123.4"),12340);
assert.equal(price("0"),0);
for(const x of [""," ","1,222","1.00.00","2.","-1","1e3","∞","a","100000","１２"])assert.equal(price(x),null);
for(const x of ["","-1","2.0","13","1e4","null"])assert.equal(months(x),null);
assert.equal(compare([820,800,0,0,0]).error,"badMonths");
assert.equal(compare([820,800,10,2,1]).error,"badMonths");
assert.equal(compare(["",800,0,3,1]).error,"badRent");
console.log(rows.length,"allocations,",checks,"budget tests, 4 presets, single-cent thresholds and invalid inputs checked.");
