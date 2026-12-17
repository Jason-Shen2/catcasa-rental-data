(() => {
  'use strict'
  const $ = s => document.querySelector(s)
  const all = s => Array.from(document.querySelectorAll(s))
  const {prices, groups, words, start, limit} = JSON.parse($('#sample').textContent)
  const lines = all('[data-line]').map(button => button.dataset.line)
  const fill = (phrase, values) => phrase.replace(/{([a-z])}/g, (_, k) => String(values[k]))
  const sortRows = (first, rent) => lines.filter(k => k !== first).map(second => {
    const key = [first, second].sort().join('')
    let [x,y,i] = prices[rent][key]
    if (first > second) [x,y] = [y,x]
    return {f:first, s:second, x, y, i, a:y-i, t:x+y-i}
  }).sort((a,b) => b.a-a.a || a.s.localeCompare(b.s))
  let line, cost, clearTimer
  const fragment = () => '#line=' + line + '&rent=' + cost + ($('#keep').checked ? '&keep=1' : '')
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
    if (!p.has('line') && !p.has('rent') && line) return
    $('#keep').checked = p.get('keep') === '1'
    render(p.get('line'),p.get('rent'),false)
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
