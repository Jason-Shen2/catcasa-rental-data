'use strict';
const check=require('node:assert/strict');
const read=f=>require('node:fs').readFileSync(require('node:path').join(__dirname,f),'utf8');
const src=read('model.cjs').split('module.exports')[0].trim();
const {civilDay,cents,totals}=require('./model.cjs');
const money=[['',false,null],['',true,0],['1,2',false,120],['1.29',false,129],['+4',false,null],['0',false,0],['2.000',false,null],['7.1e9',false,null],['-1',false,null],['1,250.00',false,null],['1 250',false,null],['1,23,4',false,null],['1.2.3',false,null],['9'.repeat(19),false,null],['NaN',false,null],['.01',false,null],['0,09',false,9],['132.5',false,13250],['  3 ',false,300],['0.0',false,0]];
for(const [input,optional,value]of money)check.equal(cents(input,optional),value);
for(const x of ['2027-02-29','2024-11-31','2027-00-01','2026-04-00','-1','0000-01-01','2028-2-29','0100-13-01','10/03/2022','2010-02-29',''])check.equal(civilDay(x),null);
for(const x of ['2028-02-29','2023-01-01','2026-12-31','0001-01-01','9999-12-31'])check.equal(typeof civilDay(x),'number');
const base={flat:9400,feeA:3500,before:8400,after:10300,feeB:0};
let rows=0;
for(const line of read('esempi.csv').trim().split(/\r?\n/).slice(1)){
  const [a,b,count,june,july,totalA,totalB,diff]=line.split(',');
  const g=totals({...base,arrive:civilDay(a),leave:civilDay(b),switchDay:civilDay('2027-07-01')},0);
  check.deepEqual([g.n,g.early,g.late,g.a,g.b,g.diff],[+count,+june,+july,100*totalA,100*totalB,100*diff]);rows++;
}
check.equal(rows,42);
let runs=0;
for(const a of ['2027-03-26','2027-10-29','2028-02-27','2025-12-31','2027-06-30','2026-09-01']){
 for(const length of [1,2,3,7,8,31,97,365,366]){
  for(let off of [-40,-1,0,1,2,3,7,10,20,length-1,length,length+1]){
   for(const s of [-1,0,1]){
    const anchor=civilDay(a);
    const q={flat:8059,feeA:302,feeB:0,before:7124,after:8830,arrive:anchor,leave:anchor+length,switchDay:anchor+off};
    const actual=totals(q,s);
    const compare=new Date(a+'T00:00:00Z');
    compare.setUTCDate(compare.getUTCDate()+off);
    const date=new Date(a+'T00:00:00Z');
    date.setUTCDate(date.getUTCDate()+s);
    let total=q.feeB, early=0;
    for(let j=0;j<length;j++){
        if(date<compare){total+=q.before;early++}else total+=q.after;
        date.setUTCDate(date.getUTCDate()+1);
    }
    check.deepEqual([actual.a,actual.b,actual.early,actual.late],[q.flat*length+q.feeA,total,early,length-early]);runs++;
   }
  }
 }
}
for(const [d,fee,diff] of [[-1,0,-1000],[-1,1000,0],[0,0,900],[1,0,2800]]){
 const q={...base,arrive:civilDay('2027-06-30'),leave:civilDay('2027-07-07'),switchDay:civilDay('2027-07-01'),feeB:fee};
 check.equal(totals(q,d).diff,diff);
}
check.equal(totals({...base,arrive:1,leave:1,switchDay:5},0),null);
check.equal(totals({...base,arrive:1,leave:2,switchDay:5,flat:Number.MAX_SAFE_INTEGER},0),null);
check.equal(totals({...base,arrive:civilDay('0001-01-01'),leave:2,switchDay:5},-1),null);
check.equal(totals({...base,arrive:1,leave:civilDay('9999-12-31'),switchDay:5},1),null);
for(const f of ['../docs/notti/index.html','../docs/notti/en.html']){
 const h=read(f);check(h.includes(src));check(h.includes(read('ui.js').trim()));check(!/(fetch\s*\(|XMLHttpRequest|localStorage|postMessage|document.cookie|innerHTML|sendBeacon|iframe|eval\(|<script\s+src)/.test(h));
}
console.log(JSON.stringify({calendar_comparisons:runs,sample_rows:rows,money:money.length,other_checks:24,timezone:Intl.DateTimeFormat().resolvedOptions().timeZone,offline:true}));
