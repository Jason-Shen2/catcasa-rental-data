(() => {
  'use strict'
  const $ = s => document.querySelector(s)
  const all = s => Array.from(document.querySelectorAll(s))
  const store=JSON.parse($('#sample').textContent)
  const {words,start,limit,archive,active}=store
  const supportsEdition=!!(archive && active && $('#searches') && $('#sample-day'))
  let prices=store.prices, groups=store.groups, edition=supportsEdition?'30':'17'
  function useEdition(value){
    if(!supportsEdition)return
    edition=value==='17'?'17':'30'
    const old=edition==='17'
    prices=old?archive.prices:store.prices
    groups=old?archive.groups:store.groups
    all('[data-edition]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.edition===edition)))
    for(const time of [$('#sample-day'),$('#foot-date')]){
      time.textContent=old?active.oldDate:active.date
      time.dateTime='2026-12-'+edition
    }
    $('#scope-note').textContent=old?active.historical:active.summary
    $('#groups .scenario').textContent=old?archive.scenario:active.tip
  }
  function searches(){
    if(!supportsEdition)return
    const price=cost==='all'?$('#max option[value=all]').textContent:'€'+cost
    $('#map-cap').textContent=price
    const sets=[[line],...lines.filter(x=>x!==line).map(k=>[line,k]),[]]
    all('#searches a').forEach((a,i)=>{
      const selected=sets[i]
      const label=selected.length?fill(selected.length===1?active.single:active.pair,{f:line,s:selected[1]}):active.city
      const params=new URLSearchParams({term:'long',types:'room'})
      if(selected.length)params.set('lines',selected.join(','))
      if(cost!=='all')params.set('max',cost)
      params.set('lang',words.lang.split('-')[0])
      a.href='https://catcasa.io/explore?'+params
      a.textContent=label
      a.setAttribute('aria-label',fill(active.mapTitle,{a:label,r:price}))
    })
  }
  const lines = all('[data-line]').map(button => button.dataset.line)
  const fill = (phrase, values) => phrase.replace(/{([a-z])}/g, (_, k) => String(values[k]))
  const sortRows = (first, rent) => lines.filter(k => k !== first).map(second => {
    const key = [first, second].sort().join('')
    let [x,y,i] = prices[rent][key]
    if (first > second) [x,y] = [y,x]
    return {f:first, s:second, x, y, i, a:y-i, t:x+y-i}
  }).sort((a,b) => b.a-a.a || a.s.localeCompare(b.s))
  let line, cost, clearTimer
  const fragment = () => '#line=' + line + '&rent=' + cost + ($('#keep').checked ? '&keep=1' : '') + (supportsEdition?'&sample='+edition:'')
  function coverage() {
    $('#other-budget').value = cost
    $('#fixed').textContent = line
    const candidates = groups[cost].filter(([s]) => !$('#keep').checked || s.split('+').includes(line))
    all('.choices tbody tr').forEach((tr,index) => {
      const possible = candidates.filter(([s]) => s.split('+').length === index + 1)
      const count = Math.max(...possible.map(row => row[1]))
      const total = possible[0][2]
      const options = possible.filter(row => row[1] === count).map(([s]) => s.split('+').join(' + '))
      tr.cells[1].textContent = options.join('\n/ ')
      tr.cells[2].textContent = count + ' / ' + total
      tr.cells[3].textContent = String(total - count)
    })
  }
  const share = $('#copy')
  const reset = () => {
    $('#plain').hidden = true
    $('#plain').value = ''
    $('#status').textContent = ''
    share.querySelector('span').textContent = words.piece
  }
  function render(initial, cap, updateAddress) {
    line = lines.includes(initial) ? initial : start
    cost = Object.hasOwn(prices, String(cap)) ? String(cap) : String(limit)
    const rows = sortRows(line,cost)
    const best = rows[0]
    const top = rows.filter(k => k.a > 0 && k.a === best.a).map(k => k.s)
    const mode = !top.length ? 'same' : top.length > 1
      ? (best.a === 1 ? 'add1' : 'tie')
      : (best.a === 1 ? 'headline1' : 'headline')
    coverage()
    searches()
    $('#max').value = cost
    all('[data-line]').forEach(b => b.setAttribute('aria-pressed', String(line === b.dataset.line)))
    all('[data-route]').forEach(g => {
      g.classList.toggle('on',g.dataset.route === line || top.includes(g.dataset.route))
    })
    $('#answer').textContent = fill(words[mode],{...best,b:top.join(words.lang==='zh-Hans'?'、':' + ')})
    $('#math').textContent = fill(words.math,best)
    $('#delta').textContent = best.x ? words.less : fill(words.emptyLine,best)
    const scale = Math.max(1,...rows.map(r => r.y))
    all('tr[data-row]').forEach((tr,index) => {
      const r = rows[index]
      tr.dataset.row = r.s
      tr.classList.toggle('best',top.includes(r.s))
      const badge = tr.querySelector('.tag')
      badge.className = 'tag ' + r.s
      badge.textContent = r.s
      tr.querySelector('b').textContent = '+' + r.a
      tr.querySelector('i').style.width = (100*r.a/scale)+'%'
      tr.querySelector('em').style.width = (100*r.i/scale)+'%'
      tr.querySelector('.shared').textContent = r.i
      tr.querySelector('.sum').textContent = r.t
    })
    all('[data-locale]').forEach(a => {
      a.href = a.dataset.locale + fragment()
    })
    if (updateAddress && location.hash !== fragment()) {
      try { history.replaceState(null, '',fragment()) } catch {}
    }
    clearTimeout(clearTimer)
    reset()
  }
  const fromAddress = () => {
    const p = new URLSearchParams(location.hash.slice(1))
    const requested=p.get('sample')
    const relevant=p.has('line')||p.has('rent')||p.has('sample')
    if (!relevant && line && location.hash) return
    // Shared links made by the earlier calculator always supplied both fields.
    // Plain routes and malformed requests open the latest catalogue.
    const shared=lines.includes(p.get('line'))&&Object.hasOwn(store.prices,p.get('rent'))
    const legacy=requested==='17'||(requested===null&&shared)
    useEdition(legacy?'17':'30')
    $('#keep').checked = p.get('keep') === '1'
    render(p.get('line'),p.get('rent'),false)
  }
  if (supportsEdition) {
    all('[data-edition]').forEach(b=>{
      b.hidden=false
      b.addEventListener('click',()=>{
        useEdition(b.dataset.edition)
        render(line,cost,true)
      })
    })
    all('.rent-compare [data-limit]').forEach(a=>{
      const button=document.createElement('button')
      button.textContent=a.textContent
      button.type='button'
      button.dataset.limit=a.dataset.limit
      button.setAttribute('aria-controls','compare')
      button.addEventListener('click',()=>{
        useEdition('30')
        $('#keep').checked=false
        render('M1',button.dataset.limit,true)
        $('#compare').focus({preventScroll:true})
        $('#compare').scrollIntoView({block:'start'})
      })
      a.replaceWith(button)
    })
    $('#show-comparison').hidden=false
  }
  all('[data-line]').forEach(b => b.addEventListener('click', () => render(b.dataset.line,cost,true)))
  $('#max').addEventListener('change',e => render(line,e.target.value,true))
  $('#other-budget').addEventListener('change',e => render(line,e.target.value,true))
  $('#keep').addEventListener('change',() => render(line,cost,true))
  window.addEventListener('hashchange',fromAddress)
  fromAddress()
  // Anchor navigation can replace the current hash, so always reconstruct the query from the controls.
  share.hidden = false
  share.addEventListener('click',async () => {
    clearTimeout(clearTimer)
    const value = location.origin + location.pathname + fragment()
    try {
      await navigator.clipboard.writeText(value)
      share.querySelector('span').textContent = words.done
      $('#status').textContent = words.done
      clearTimer = setTimeout(reset,3000)
    } catch {
      $('#plain').value = value
      $('#plain').hidden = false
      $('#plain').focus()
      $('#plain').select()
      $('#status').textContent = words.failure
    }
  })
})()
