// Small fictional inputs exercise eligibility, choice order, bills and ties.
// Run with node --test lower_rent/replay.test.mjs
import test from 'node:test'
import assert from 'node:assert/strict'
import {countArea} from './replay.mjs'

const ad=(rent,deposit,minimum=3,kind='room',eligible=true)=>({rent,deposit,minimum,kind,eligible})
const tally=(...ads)=>countArea(ads).groups.room

test('less per month, more to set aside',()=>{
 const e=countArea([ad(77000,110000),ad(82000,65000)])
 const r=e.groups.room
 assert.equal(r.paired,1)
 assert.equal(r.higher,1)
 assert.equal(r.extra100,1)
 assert(!r.extra500)
 assert.equal(r.completeAll,1)
 assert.equal(r.expandedAll,1)
 assert.deepEqual(e.bands,{2:{paired:1,higher:1,extra100:1}})
})
test('ties and cent rounding',()=>{
 const r=tally(ad(70001,22002),ad(71002,21001))
 assert.equal(r.equal,1)
 assert(!r.higher)
 assert.equal(tally(ad(70001,22003),ad(71002,21001)).higher,1)
 assert.equal(tally(ad(70001,22001),ad(71002,21001)).lower,1)
})
test('require same type, known minimum and no longer stay',()=>{
 assert(!tally(ad(10000,1000,4),ad(10200,1000)))
 assert(!tally(ad(10000,1000,2,'studio'),ad(10200,1000)))
 assert(!tally(ad(10000,1000,3,'room',false),ad(10200,1000)))
 assert.throws(()=>tally(ad(10000,1000,0),ad(10200,1000)))
})
test('twenty percent included, one more cent excluded',()=>{
 assert.equal(tally(ad(80000,10000),ad(100000,10000)).paired,1)
 assert(!tally(ad(79999,10000),ad(100000,10000)))
})
test('an unknown deposit consumes a slot and bars complete counts',()=>{
 const r=tally(ad(82000,60000),ad(83000,null),ad(84000,15000))
 assert.equal(r.paired,1)
 assert.equal(r.higher,1)
 assert(!r.complete)
 assert(!r.multiple)
})
test('different prices and never more than three suggestions per starting ad',()=>{
 const r=tally(...Array.from({length:6},(_,k)=>ad(70000+k*1000,90000-2000*k)))
 assert.equal(r.starts,5)
 assert.equal(r.multiple,4)
 assert.equal(r.multipleAll,4)
 assert.equal(r.completeAll,5)
 assert.equal(r.expanded,15)
 assert.equal(r.paired,12)
})
test('same-price ads can add pairs in the expanded comparison',()=>{
 const r=tally(ad(80000,2000),ad(80000,69000),ad(82000,5000))
 assert.equal(r.paired,1)
 assert.equal(r.expanded,2)
 assert.equal(r.expandedHigher,1)
 assert.equal(r.higher,1)
})
test('alternative slot can be taken by a later matching ad at the same price',()=>{
 const r=tally(ad(80000,2000),ad(80000,69000,9),ad(82000,5000))
 assert.equal(r.paired,1)
 assert.equal(r.expanded,1)
 assert.equal(r.lower,1)
})
test('read ceiling applies even when a cheaper match exists',()=>{
 const hidden=Array.from({length:8},(_,k)=>ad(80001+k,3000,9,'studio',false))
 assert(!tally(ad(80000,5000),...hidden,ad(85000,2500)))
 assert.equal(tally(ad(80000,5000),...hidden.slice(1),ad(85000,2500)).paired,1)
})
test('reject invalid order and amounts',()=>{
 assert.throws(()=>tally(ad(78000,2000),ad(77000,1000)))
 assert.throws(()=>tally(ad(70000,2000.9)))
 assert.throws(()=>tally(ad(70000,-10)))
})
