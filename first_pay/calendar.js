// The active plan lives only in the page. No storage, URL parameters or requests.
(() => {
  'use strict'
  const items = ['deposit','bridge','rent','move','next','extra','pay','employer','old','credit']
  const debits = new Set(items.slice(0, 6))
  const whole = new Set(['JPY', 'KRW', 'IDR'])
  const scale = code => whole.has(code) ? 1 : 100

  // Quantities are integers in the smallest accepted unit, up to 12 whole digits.
  function parseAmount(value, code) {
    // Accept the two common Arabic digit sets, but never delete grouping
    // separators, signs or other characters that might disguise an error.
    const entry = value.trim()
      .replace(/[٠-٩۰-۹]/gu, ch => String(ch.charCodeAt(0) % 16))
      .replace(/٫/gu, '.')
    if (!entry) return 0
    if (!/^[0-9]{1,12}(?:[.,][0-9]{1,2})?$/.test(entry)) return null
    const [digits, fraction] = entry.split(/[.,]/)
    if (fraction && whole.has(code)) return null
    return Number(digits) * scale(code) + Number((fraction || '').padEnd(2, '0'))
  }

  function dateOK(value) {
    if (!/^[12]\d{3}-[01]\d-[0-3]\d$/.test(value)) return false
    const d = new Date(value+'T00:00:00.000Z')
    return Number.isFinite(d.getTime()) && d.toISOString().slice(0, 10) === value
  }

  function calculate(input, available) {
    if (!Number.isSafeInteger(available) || available < 0) throw new RangeError('cash')
    const groups = new Map()
    let payday = null
    for (const {key, date, amount} of input) {
      if (!items.includes(key) || !Number.isSafeInteger(amount) || amount < 0) throw new RangeError('amount')
      if (!amount) continue
      if (!dateOK(date)) throw new RangeError('date')
      if (!groups.has(date)) groups.set(date, [])
      groups.get(date).push({key, amount})
      if (key === 'pay') payday = date
    }
    let peak = 0, when = null, late = 0, net = 0, delayed = 0
    let before = payday ? 0 : null
    const days = []
    for (const date of [...groups.keys()].sort()) {
      const rows = groups.get(date).sort((a,b) => items.indexOf(a.key)-items.indexOf(b.key))
      for (const {key, amount} of rows) {
        if (!debits.has(key)) continue
        net += amount
        delayed += amount
      }
      if (!Number.isSafeInteger(net) || !Number.isSafeInteger(delayed)) throw new RangeError('total')
      if (net > peak) { peak = net; when = date }
      late = Math.max(late, delayed)
      if (payday && date <= payday) before = peak
      days.push({date, rows, need:Math.max(0, net)})
      // Keep previous positive balances. Do not clamp when credits exceed costs.
      for (const {key, amount} of rows) {
        if (debits.has(key)) continue
        net -= amount
        if (key !== 'employer') delayed -= amount
      }
      if (!Number.isSafeInteger(net) || !Number.isSafeInteger(delayed)) throw new RangeError('total')
    }
    return {peak, when, before, late, gap:Math.max(0, peak-available), days}
  }

  if (typeof document === 'undefined') {
    if (typeof module !== 'undefined') module.exports = {parseAmount, dateOK, calculate}
    return
  }

  const byId = id => document.getElementById(id)
  const root = byId('schedule')
  if (!root || !document.createElement || !Intl.NumberFormat) return
  const unit = byId('currency')
  const initial = Array.from(unit.options).find(o => o.defaultSelected).value
  const messages = root.dataset
  let current = initial
  let modified = false
  const fields = items.map(key => ({
    key, label:byId(key+'-text').textContent, amount:byId(key+'-value'), date:byId(key+'-date')
  }))
  const label = Object.fromEntries(fields.map(x => [x.key, x.label]))
  const mark = (el, ok) => {
    if (ok) el.removeAttribute('aria-invalid')
    else el.setAttribute('aria-invalid', 'true')
    return ok
  }
  function element(tag, text) {
    const node = document.createElement(tag)
    if (text != null) node.textContent = text
    return node
  }
  function draw() {
    const available = parseAmount(byId('cash').value, current)
    let pass = mark(byId('cash'), available !== null)
    const entries = fields.map(row => {
      const amount = parseAmount(row.amount.value, current)
      const date = row.date.value
      if (!mark(row.amount, amount !== null)) pass = false
      if (!mark(row.date, !amount || (!row.date.validity.badInput && dateOK(date)))) pass = false
      return {key:row.key, amount, date}
    })
    byId('error').hidden = pass
    byId('invalid-inline').hidden = pass
    byId('cash-print').hidden = !pass
    byId('recap').hidden = !pass
    byId('results').hidden = !pass
    byId('daily').hidden = !pass
    byId('print').disabled = !pass
    byId('mode').textContent = modified ? messages.personal : messages.sample
    byId('editor-title').textContent = modified ? messages.personal : messages.sample
    if (!pass) return
    const summary = calculate(entries, available)
    const factor = scale(current)
    const fmt = new Intl.NumberFormat(messages.locale, {
      numberingSystem:({'fa-IR':'arabext','ar-EG':'arab'})[messages.locale],
      useGrouping:true, maximumFractionDigits:factor === 1 ? 0 : 2
    })
    const money = q => current+' '+fmt.format(q / factor)
    for (const name of ['peak','before','gap','late']) {
      const n = summary[name]
      byId('result-'+name).textContent = n === null ? messages.absent : money(n)
    }
    byId('cash-label').textContent = money(available)
    byId('compact-peak').textContent = money(summary.peak)
    byId('compact-gap').textContent = money(summary.gap)
    byId('when').textContent = summary.when || '—'
    byId('peak-bar').style.width = (summary.late > 0 ? 100*summary.peak/summary.late : 0)+'%'
    byId('late-bar').style.width = summary.late ? '100%' : '0%'
    const body = document.createDocumentFragment()
    for (const day of summary.days) {
      const tr = element('tr')
      const date = element('th', day.date)
      date.scope = 'row'
      const data = element('td')
      for (const {key, amount} of day.rows) {
        const row = element('div')
        const out = debits.has(key)
        row.className = out ? 'debit' : 'receipt'
        row.append(element('span', label[key]), element('b', (out ? '−' : '+')+money(amount)))
        data.append(row)
      }
      if (day.date === summary.when) tr.className = 'peak'
      tr.append(date, data, element('td', money(day.need)))
      body.append(tr)
    }
    byId('events').replaceChildren(body)
    byId('daily').hidden = summary.days.length === 0
  }

  function changed() {
    modified = true
    draw()
  }
  function clearOrReset(reset) {
    if (modified && !window.confirm(messages.replace)) return
    for (const input of root.querySelectorAll('input')) input.value = reset ? input.defaultValue : ''
    if (reset) current = unit.value = initial
    modified = !reset
    draw()
    byId('cash').focus()
  }
  for (const field of root.querySelectorAll('input')) {
    field.addEventListener('input', changed)
    field.addEventListener('change', changed)
  }
  unit.addEventListener('change', () => {
    if (unit.value === current) return
    const amounts = Array.from(root.querySelectorAll('[inputmode=decimal]'))
    if (amounts.some(e => e.value.trim()) && !window.confirm(messages.warning)) {
      unit.value = current
      return
    }
    current = unit.value
    for (const input of amounts) input.value = ''
    changed()
  })
  byId('restore').addEventListener('click', () => clearOrReset(true))
  byId('blank').addEventListener('click', () => clearOrReset(false))
  byId('print').addEventListener('click', () => window.print())
  if (navigator.clipboard && navigator.clipboard.writeText) {
    for (const [button, content, status] of [
      ['copy','question','copied'], ['copy-local','translation','copied-local']
    ]) {
      const copy = byId(button)
      if (!copy) continue
      copy.hidden = false
      copy.addEventListener('click', async () => {
        // Only the published question, never an amount, address or date.
        try {
          await navigator.clipboard.writeText(byId(content).textContent)
          byId(status).hidden = false
        } catch {
          const range = document.createRange()
          range.selectNodeContents(byId(content))
          const selection = window.getSelection()
          selection.removeAllRanges()
          selection.addRange(range)
          byId(status).hidden = true
        }
      })
    }
  }
  // A history traversal can restore edited fields. Label restored data accurately.
  function refresh() {
    current = unit.value
    modified = initial !== current || Array.from(root.querySelectorAll('input')).some(el => el.value !== el.defaultValue)
    draw()
  }
  window.addEventListener('pageshow', refresh)
  refresh()
  root.hidden = false
  byId('jump-to-edit').hidden = false
  byId('print').hidden = false
})()
