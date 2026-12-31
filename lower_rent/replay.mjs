/**
 * Reference counter. Feed rows in published price-list order, one area at
 * a time, including ineligible rows. All numbers are integer euro cents.
 * This is separate from CatCasa's renderer. It never returns individual ads.
 */
import assert from 'node:assert/strict'

export function countArea(rows) {
  const ladders=[],available=new Map(),tallies=new Map()
  let previous=0
  for(const r of rows){
    assert(Number.isSafeInteger(r.rent)&&r.rent>=previous&&r.rent>0)
    if(r.rent!==previous)ladders.push({rent:r.rent,items:[]})
    previous=r.rent
    ladders.at(-1).items.push(r)
    if(r.eligible){
      assert(Number.isSafeInteger(r.minimum)&&r.minimum>0)
      if(r.deposit!=null){
        assert(Number.isSafeInteger(r.deposit)&&r.deposit>0)
        if(!available.has(r.kind))available.set(r.kind,[])
        available.get(r.kind).push(r)
      }
    }
  }
  const byType=new Map(),bands={}
  function bump(rec,field,n=1){ rec[field]=(rec[field]||0)+n }
  let position=0
  for(let n=0;n<ladders.length;n++) for(const first of ladders[n].items){
    position++
    if(!first.eligible||first.deposit==null)continue
    const choices=ladders.slice(Math.max(0,n-8),n).reverse()
        .filter(q=>q.rent*5>=first.rent*4)
    const queue=[]
    for(let draw=0;draw<8;draw++){
      for(const {items}of choices){
        if(draw>=items.length)continue
        const stride=Math.max(1,items.length/8)
        queue.push(items[(position+Math.floor(stride*draw))%items.length])
      }
    }
    const picked=new Map()
    let left=8
    for(const q of queue){
      if(!left||picked.size===3)break
      if(picked.has(q.rent))continue
      left--
      if(q.eligible&&q.minimum<=first.minimum&&q.kind===first.kind)picked.set(q.rent,q)
    }
    const selected=[...picked.values()].filter(r=>r.deposit!=null)
    if(selected.length===0)continue
    const kind=first.kind
    if(!byType.has(kind))byType.set(kind,{targets:new Set(),totals:{},starts:[]})
    const {targets,totals,starts}=byType.get(kind)
    starts.push({ad:first,pairs:0,over:0})
    bump(totals,'starts')
    let high=0
    for(const q of selected){
      targets.add(q)
      const saved=first.rent-q.rent,extra=q.deposit-first.deposit-saved
      const band=1+[2500,5000,10000].filter(z=>saved>z).length
      const b=bands[band]??={}
      for(const out of [totals,b]){
        bump(out,'paired')
        bump(out,extra===0?'equal':extra>0?'higher':'lower')
        if(extra>=10000)bump(out,'extra100')
        if(extra>=50000)bump(out,'extra500')
      }
      high+=Number(extra>0)
    }
    if(high)bump(totals,'some')
    if(selected.length===picked.size){
      for(const label of (picked.size>1?['complete','multiple']:['complete'])){
        bump(totals,label)
        if(high)bump(totals,label+'Some')
        if(high===picked.size)bump(totals,label+'All')
      }
    }
  }
  // Reverse join for sensitivity. Count all eligible comparisons among
  // the same starting pages, even when several ads share the lower rent.
  for(const [kind,{starts,targets,totals}]of byType){
    let lo=0
    for(const alt of available.get(kind)){
      while(lo<starts.length&&starts[lo].ad.rent<=alt.rent)lo++
      for(let j=lo;j<starts.length;j++){
        const hit=starts[j]
        if(hit.ad.rent*4>alt.rent*5)break
        if(hit.ad.minimum<alt.minimum)continue
        hit.pairs++
        if(hit.ad.rent-alt.rent<alt.deposit-hit.ad.deposit)hit.over++
      }
    }
    totals.differentTargets=targets.size
    for(const x of starts){
      assert(x.pairs>0)
      bump(totals,'expanded',x.pairs)
      bump(totals,'expandedHigher',x.over)
      if(x.over)bump(totals,'expandedSome')
      if(x.over===x.pairs)bump(totals,'expandedAll')
    }
    tallies.set(kind,totals)
  }
  return {groups:Object.fromEntries(tallies),bands}
}
