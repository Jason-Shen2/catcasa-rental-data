// Independent checks. Use jsdom locally, without loading any network resources.
'use strict'
const assert = require('node:assert/strict')
const {readFileSync: read} = require('node:fs')
const {join} = require('node:path')
const {JSDOM, VirtualConsole} = require('jsdom')
const file = join(__dirname,'../docs/first-pay')
const {parseAmount, dateOK, calculate} = require(join(file,'calendar.js'))
const raw = read(join(file,'calendar.js'),'utf8')
const root = 'https://jason-shen2.github.io/catcasa-rental-data/first-pay/'
const cases = {
  en:[2280,'03-03',2280,2530,130],zh:[2100,'03-17',2100,2440,100],
  'zh-hant':[55500,'04-01',55500,60000,4500],de:[3100,'03-03',3100,3380,0],
  es:[2050,'04-01',1770,2050,300],fr:[2180,'04-01',2160,2480,80],
  ja:[205000,'03-01',205000,234000,0],id:[2270,'03-03',2270,2540,20],
  it:[2450,'03-03',2450,2650,0],ko:[5980000,'03-03',5980000,6220000,180000],
  nl:[3070,'03-03',3070,3070,170],pt:[2150,'04-01',2150,2400,500],
  fa:[2300,'04-01',2300,2660,100],ar:[925,'10-01',920,1050,25],
  tr:[1375,'02-05',1375,1575,75],vi:[233600,'03-25',233600,251600,8600]
}
const labels = ['deposit','bridge','rent','move','next','extra','pay','employer','old','credit']
for (const n of ['1.000','-1','1,000','1e2','1 000','0.001','0x10','+1','0.','1200000000000','Infinity','a','二']) {
  assert.equal(parseAmount(n,'EUR'), null)
}
for (const [v,q] of [['',0],['0',0],['12.01',1201],['12,2',1220],[' 999999999999.99 ',99999999999999]]) {
  assert.equal(parseAmount(v,'EUR'),q)
}
for (const unit of ['JPY','IDR','KRW']) {
  assert.equal(parseAmount('1,25',unit),null)
  assert.equal(parseAmount('2500',unit),2500)
}
for (const v of ['2024-02-29','2000-02-29','2999-12-31']) assert.ok(dateOK(v))
for (const v of ['2027-02-29','2027-2-03','2027-00-01','2027-04-31','2027-13-01','3000-01-01','not-a-day']) assert.ok(!dateOK(v))
assert.throws(()=>calculate([{key:'bridge',date:'2027-02-30',amount:1}],0))
assert.throws(()=>calculate([{key:'deposit',date:'2027-02-23',amount:-100}],0))
assert.throws(()=>calculate([{key:'fees',date:'2027-01-01',amount:44}],0))
let state=19821
const random = n => (state=(state*1664525+1013904223)>>>0)%n

// For each candidate date compute the cuts directly. Do not use a running sum.
function oracle(entries, cash) {
  const payments=entries.filter(x=>x.amount>0)
  const dates=[...new Set(payments.map(x=>x.date))].sort()
  const pay=payments.find(x=>x.key==='pay')?.date
  const need=(d,late=false)=>Math.max(0,payments.reduce((n,{amount,date,key})=>
    n+(labels.indexOf(key)<6 ? (date<=d ? amount : 0) :
       (date<d && (!late||key!=='employer') ? -amount : 0)),0))
  const trace=dates.map(d=>need(d)),peak=Math.max(0,...trace)
  const when=peak ? dates[trace.indexOf(peak)] : null
  return {peak,when,late:Math.max(0,...dates.map(d=>need(d,true))),
    gap:Math.max(0,peak-cash),before:pay ? Math.max(0,...dates.filter(d=>d<=pay).map(d=>need(d))) : null,trace}
}
const scenarios=50000
for (let k=0;k<scenarios;k++) {
  const entries=labels.map(key=>({key,date:'2027-03-0'+(1+random(6)),
     amount:random(5)===0 ? 0 : random(2000000)}))
  if(k%2)entries.reverse()
  const cash=random(1000000)
  const {days,...got}=calculate(entries,cash)
  assert.deepEqual({...got,trace:days.map(x=>x.need)},oracle(entries,cash))
  assert.ok(got.peak<=got.late && (got.before===null||got.before<=got.peak))
}
async function main(){
  let units=0, rows=0, views=0
  const scripts=[]
  for (const k of Object.keys(cases)){
    const ed=JSON.parse(read(join(__dirname,'editions',k+'.json'),'utf8'))
    const path=k==='en'?'':k+'/'
    const html=read(join(file,path,'index.html'),'utf8')
    const faults=[]
    const consoleLog=new VirtualConsole().on('jsdomError',err=>faults.push(err.message))
    const {window:w}=new JSDOM(html,{url:root+path,runScripts:'outside-only',virtualConsole:consoleLog})
    const d=w.document
    const el=id=>d.getElementById(id)
    const all=q=>Array.from(d.querySelectorAll(q))
    const trigger=(id,v,kind='input')=>{
      const input=el(id)
      input.value=v
      input.dispatchEvent(new w.Event(kind,{bubbles:true}))
    }
    const peak=()=>el('result-peak').textContent
    const printed=()=>['peak','before','late','gap'].map(id=>el('result-'+id).textContent)
    const integer=(s)=>Number(s.replace(/[٠-٩]/g,c=>String('٠١٢٣٤٥٦٧٨٩'.indexOf(c)))
      .replace(/[۰-۹]/g,c=>String('۰۱۲۳۴۵۶۷۸۹'.indexOf(c))).replaceAll(/[^0-9]/g,''))
    assert.ok(el('schedule').hidden && !el('daily').hidden && !el('results').hidden)
    const [p,when,b,l,g]=cases[k]
    const unit=ed.identity[3]
    assert.deepEqual(printed().map(integer),[p,b,l,g])
    assert.equal(el('when').textContent,'2027-'+when)
    const first=all('tbody tr').map(e=>e.textContent.replace(/\s/g,''))
    const firstSummary=printed().map(e=>e.replace(/\s/g,''))
    const displayed=()=>all('tbody tr').map(e=>e.textContent.replace(/\s/g,''))
    const entries=labels.map((key,i)=>({key,date:ed.dates[i],amount:ed.amounts[i+1]}))
    const expected=oracle(entries,ed.amounts[0])
    assert.deepEqual(all('tbody tr td:last-child').map(e=>integer(e.textContent)),expected.trace)
    assert.equal(all('input').length,21)
    assert.ok(all('input').every(e=>e.labels.length===1 && e.autocomplete==='off'))
    assert.equal(d.forms.length,0)
    let allowed=true,copied='',confirms=0,printCount=0
    w.confirm=()=>{confirms++;return allowed}
    w.print=()=>{printCount++}
    Object.defineProperty(w.navigator,'clipboard',{value:{writeText:async value=>{copied=value}}})
    w.fetch=()=>scripts.push('fetch')
    w.navigator.sendBeacon=()=>scripts.push('sendBeacon')
    w.eval(raw)
    assert.equal(el('schedule').hidden,false)
    assert.deepEqual(displayed(),first,k)
    assert.deepEqual(printed().map(e=>e.replace(/\s/g,'')),firstSummary,k)
    assert.equal(el('mode').textContent,ed.sample)
    assert.equal(el('compact-peak').textContent,peak())
    rows+=first.length
    el('blank').click()
    assert.equal(el('mode').textContent,ed.manual)
    assert.ok(el('daily').hidden)
    assert.equal(el('result-before').textContent,ed.withheld)
    assert.equal(integer(peak()),0)
    trigger('rent-value','910')
    assert.ok(el('results').hidden && !el('error').hidden && el('recap').hidden)
    assert.ok(el('print').disabled)
    assert.equal(el('rent-date').getAttribute('aria-invalid'),'true')
    trigger('rent-date','2028-02-29')
    assert.equal(integer(peak()),910)
    trigger('cash','404')
    assert.equal(integer(el('compact-gap').textContent),506)
    trigger('employer-value','431')
    trigger('employer-date','2028-02-29')
    assert.equal(integer(peak()),910)
    trigger('employer-date','2028-02-28')
    assert.equal(integer(peak()),479)
    assert.equal(integer(el('result-late').textContent),910)
    trigger('rent-value','-1')
    assert.ok(el('daily').hidden&&el('results').hidden&&el('recap').hidden)
    trigger('rent-value','916')
    assert.equal(integer(peak()),485)
    trigger('cash','1,000')
    assert.ok(el('results').hidden)
    trigger('cash','1000')
    assert.equal(integer(el('result-gap').textContent),0)
    const alt=unit==='JPY'?'EUR':'JPY'
    allowed=false
    trigger('currency',alt,'change')
    assert.equal(el('currency').value,unit)
    assert.equal(integer(peak()),485)
    el('restore').click()
    assert.equal(integer(peak()),485)
    allowed=true
    trigger('currency',alt,'change')
    assert.equal(el('currency').value,alt)
    assert.ok(all('input[inputmode=decimal]').every(x=>!x.value))
    assert.equal(el('rent-date').value,'2028-02-29')
    for(const option of all('#currency option')){
      const code=option.value
      trigger('currency',code,'change')
      trigger('rent-value','20,09')
      const nonDecimal=['JPY','IDR','KRW'].includes(code)
      assert.equal(el('results').hidden,nonDecimal)
      if(nonDecimal) trigger('rent-value','2009')
      assert.ok(!el('results').hidden && peak().startsWith(code+' '))
      assert.equal(integer(peak()),2009)
      units++
    }
    el('print').click()
    assert.equal(printCount,1)
    el('copy').click()
    await new Promise(done=>setImmediate(done))
    assert.equal(copied,ed.ask)
    assert.equal(el('copied').hidden,false)
    w.navigator.clipboard.writeText=async()=>{throw new Error('blocked')}
    el('copy').click()
    await new Promise(done=>setImmediate(done))
    assert.equal(el('copied').hidden,true)
    assert.equal(w.getSelection().toString(),ed.ask)
    assert.equal(w.localStorage.length+w.sessionStorage.length,0)
    assert.equal(w.location.href,root+path)
    assert.equal(d.cookie,'')
    assert.deepEqual(faults,[])
    el('restore').click()
    assert.equal(el('currency').value,unit)
    assert.deepEqual(displayed(),first)
    assert.ok(confirms>5)
    assert.equal(el('cash').value,String(ed.amounts[0]))
    views++
    w.close()
  }
  assert.deepEqual(scripts,[])
  console.log(JSON.stringify({views,scenarios,units,rows}))
}
main().catch(e=>{console.error(e);process.exitCode=1})
