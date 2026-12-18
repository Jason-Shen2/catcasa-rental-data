// Compare the browser's arithmetic and fragment encoding with the independent CSV model.
"use strict";
const path=require("node:path"), fs=require("node:fs"), assert=require("node:assert/strict");
const dir=path.join(__dirname,"docs","montesilvano");
const {clock,details,last,decode,cents,integer,valid,start}=require(path.join(dir,"compare.js"));
const rows=fs.readFileSync(path.join(dir,"dec24-26.csv"),"utf8").trim().split(/\r?\n/).slice(1);
const minutes=(s,next)=>Number(s.slice(0,2))*60+Number(s.slice(3))+Number(next)*1440;
assert.deepEqual(last,[20*60+45,24*60+30,24*60+30,22*60,19*60+30]);
let links=0, grid=0;
for (const row of rows) {
  const [leave,ln,walk,finish,fn,x,y,z,n,initial,fee,extra,net]=row.split(",");
  const a=[minutes(leave,ln),+walk,+initial*100,+fee*100,1,0,0,1,1];
  const r=details(a);
  assert.equal(clock(r.at),finish); assert.equal(r.at,minutes(finish,fn));
  assert.deepEqual([r.gaps[0],r.gaps[4],r.gaps[3]],[+x,+y,+z]);
  assert.deepEqual([r.sum,r.late,r.extra,r.net],[3,+n,+extra*100,+net*100]);
  for(const k of ["it","en","zh"]){
    assert.deepEqual(decode("#"+k+"/"+a.join("-")),[k,a]);links++;
  }
}
assert.equal(rows.length,3640);
for(let t=1080;t<1560;t++){
  for(let access=0;access<=180;access++){
    const times=[1,2,3,4,5];
    const r=details([t,access,4512,1525,...times]);
    const at=t+access;
    const late=+(at>1245) + 5*+(at>1470) + 4*+(at>1320) + 5*+(at>1170);
    assert.equal(r.late,late);assert.equal(r.sum,15);assert.equal(r.extra,late*1525);
    assert.equal(r.net,4512-late*1525);assert.equal(r.at,at);
    grid++;
  }
}
assert.equal(grid,86880);
assert.equal(details([1200,45,0,1200,1,0,0,0,0]).late,0);
assert.equal(details([1200,46,0,1200,1,0,0,0,0]).late,1);
assert.equal(details([1559,180,9999999,9999999,31,31,31,31,31]).net,-1539999846);
assert.equal(details([1240,10,4200,2100,1,0,0,1,1]).net,0);
assert.equal(details([1400,10,0,2424,0,0,0,0,0]).sum,0);
for (const [idx,bad] of [[0,1079],[0,1560],[1,181],[1,-1],[2,10000000],[3,NaN],[6,32],[5,1.2],[7,-1],[8,Infinity]]){
  const vals=start.slice();vals[idx]=bad;
  assert.equal(valid(vals),false);
  assert.equal(details(vals),null);
  assert.deepEqual(decode("#zh/"+vals.join("-")),["zh",start]);
}
assert.deepEqual(decode("#fr/"+start.join("-")),["it",start]);
for(const s of ["","-1","1e3","1,004.00","1,000","1.","0xFF","99999.999","100000","1 000","∞","NaN","€20","12x","2,3,4","3\n1"])assert(Number.isNaN(cents(s)),s);
for(const s of ["","1.2","-1","1e2","181","00:30","9999"])assert(Number.isNaN(integer(s,180)),s);
for(let m=0;m<10000000;m+=31){
 const s=(m/100).toFixed(2);
 assert.equal(cents(s),m);assert.equal(cents(s.replace(".",",")),m);
}
assert.equal(cents("99999,99"),9999999);
console.log("Checked",rows.length,"case rows,",links,"language links,",grid,"clock/allowance pairs, boundary amounts and invalid input.");
