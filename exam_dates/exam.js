/* Local date arithmetic. Only the public calendar key can be in a link. */
(() => {
  'use strict'
  const el = id => document.getElementById(id)
  const { calendars, t, messages, canonical, locale, initial, file } = JSON.parse(el('cases').textContent)
  const course = el('school')
  const day = 86400000
  const next = d => new Date(d + day).toISOString().slice(0, 10)
  const lookup = id => calendars.find(item => item.id === id)
  const localeLinks = [...document.querySelectorAll('[data-edition]')]
  const fmt = (s, args) => s.replace(/\{([a-z]+)\}/g, (_, k) => args[k])
  const date = value => {
    if (!/^\d{4}-\d{2}-\d{2}$/.test(value)) return NaN
    const n = Date.parse(value + 'T00:00:00Z')
    return Number.isFinite(n) && new Date(n).toISOString().slice(0, 10) === value ? n : NaN
  }
  const showDate = (iso, lang) => new Intl.DateTimeFormat(lang, {
    day: 'numeric', month: 'long', year: 'numeric', timeZone: 'UTC', calendar: 'gregory'
  }).format(date(iso))
  const moneyFields = ['night', 'once', 'extension']
  const clearMoney = () => { for (const k of moneyFields) el(k).value = '' }
  const minor = (s, yen) => {
    const pattern = yen ? /^\d{1,9}$/ : /^\d{1,8}(?:[,.]\d{1,2})?$/
    if (!pattern.test(s)) return NaN
    const [whole, cents = ''] = s.split(/[.,]/)
    return yen ? Number(whole) : 100 * Number(whole) + Number(cents.padEnd(2, '0'))
  }
  let selected = null
  // RFC 5545 section 3.1. Count UTF-8 octets and keep each character on one physical line.
  const fold = line => {
    let size = 0
    let output = ''
    for (const item of line) {
      const cp = item.codePointAt(0)
      const bytes = cp < 128 ? 1 : cp < 2048 ? 2 : cp < 65536 ? 3 : 4
      if (size + bytes > 75) {
        output += '\r\n '
        size = 1
      }
      output += item
      size += bytes
    }
    return output
  }
  const textValue = value => value.replace(/\\/g, '\\\\')
    .replace(/\r\n?|\n/g, '\\n').replace(/([;,])/g, '\\$1')
  function checkoutFile() {
    const original = el('out').value
    const from = date(original)
    const exam = date(el('exam').value)
    if (![exam, from].every(Number.isFinite) || exam >= date('9999-12-31')) return null
    const dates = [[original, file.planned]]
    if (exam >= from) dates.push([next(exam), file.later])
    const lines = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//CatCasa//Rental dates 1.0//EN', 'CALSCALE:GREGORIAN']
    const stamp = new Date().toISOString().slice(0,19).replace(/[-:]/g, '') + 'Z'
    const id = Array.from(crypto.getRandomValues(new Uint8Array(16)), b => b.toString(16).padStart(2, '0')).join('')
    // Tentative, transparent, all-day markers. No price, attendees, invitations or reminders.
    for (const [i, [day, label]] of dates.entries()) {
      lines.push('BEGIN:VEVENT', 'UID:' + id + '-' + i + '@catcasa.io',
        'DTSTAMP:' + stamp, 'DTSTART;VALUE=DATE:' + day.replace(/-/g, ''))
      // A DATE without DTEND already spans one day, including the last representable day.
      if (day !== '9999-12-31') lines.push('DTEND;VALUE=DATE:' + next(date(day)).replace(/-/g, ''))
      lines.push('SUMMARY:' + textValue(selected.name + ' · ' + label),
        'DESCRIPTION:' + textValue(file.caution), 'URL:' + canonical + '#' + selected.id,
        'CLASS:PRIVATE', 'STATUS:TENTATIVE', 'TRANSP:TRANSPARENT', 'END:VEVENT')
    }
    lines.push('END:VCALENDAR')
    return lines.map(fold).join('\r\n') + '\r\n'
  }
  const calendarButton = el('save-dates')
  const calendarStatus = el('save-status')
  // An older HTML response can be paired with an updated script during a cache refresh.
  const saveControl = calendarButton && calendarStatus && file
  if (saveControl) calendarButton.addEventListener('click', () => {
    let url
    const a = document.createElement('a')
    try {
      const body = checkoutFile()
      if (!body) { calendarStatus.textContent = file.dates; return }
      const blob = new Blob([body], { type: 'text/calendar;charset=utf-8' })
      url = URL.createObjectURL(blob)
      a.href = url
      a.download = 'catcasa-checkout.ics'
      a.hidden = true
      document.body.appendChild(a)
      a.click()
      calendarStatus.textContent = file.open
    } catch { calendarStatus.textContent = file.failed }
    finally {
      a.remove()
      if (url) setTimeout(() => URL.revokeObjectURL(url), 30000)
    }
  })
  function summary() {
    el('copied').textContent = ''
    const from = date(el('out').value)
    const exam = date(el('exam').value)
    const valid = [from, exam].every(Number.isFinite) && exam < date('9999-12-31')
    if (saveControl) {
      calendarButton.disabled = !valid
      calendarStatus.textContent = valid ? '' : file.dates
    }
    const n = valid ? Math.max(0, (exam + day - from) / day) : null
    const currency = el('currency').value
    const yen = currency === 'JPY'
    const pretty = new Intl.NumberFormat(locale, { style: 'currency', currency })
    const price = total => pretty.format(total / (yen ? 1 : 100))
    const [night, once, extend] = moneyFields.map(id => el(id).value.trim())
    const rate = minor(night, yen)
    const fee = minor(once || '0', yen)
    const quote = minor(extend, yen)
    const invalid = (night && !(rate > 0)) || !Number.isFinite(fee) || (extend && !Number.isFinite(quote))
    el('new-date').textContent = valid ? showDate(next(exam), locale) : '—'
    el('answer').textContent = valid ? (n === 1 ? t.single : fmt(t.numbers, { n })) : '—'
    el('answer').dataset.nights = valid ? String(n) : ''
    const alt = el('alternative')
    const advice = el('difference')
    const canAsk = valid && n > 0
    el('ask-block').hidden = !canAsk
    if (canAsk) {
      const lang = selected.ask
      el('note').lang = lang
      el('note').textContent = fmt(messages[lang], {
        out: showDate(el('out').value, lang), need: showDate(next(exam), lang)
      })
    } else {
      el('note').textContent = ''
    }
    alt.textContent = ''
    advice.textContent = ''
    if (!valid || invalid) {
      advice.textContent = t.invalid
    } else if (!n) {
      advice.textContent = t.stay
    } else if (!night) {
      advice.textContent = t.other
    } else {
      const total = rate * n + fee
      alt.textContent = fmt(n === 1 ? t.oneCost : t.cost, { sum: price(total), n })
      advice.textContent = !extend ? fmt(t.noSaving, { sum: price(total) })
        : quote === total ? t.tie
        : fmt(quote < total ? t.saving : t.lose, { sum: price(Math.abs(total - quote)) })
    }
  }
  function updateHash() {
    try {
      history.replaceState(null, '', '#' + selected.id)
    } catch { /* file previews can disallow replaceState */ }
  }
  function swap(record, persist) {
    selected = record
    course.value = record.id
    for (const link of localeLinks) link.hash = record.id
    const jpy = record.country === 'JP'
    el('currency').value = jpy ? 'JPY' : 'EUR'
    el('school-name').textContent = record.institution
    el('programme').textContent = record.programme
    el('teach').textContent = record.classLabel
    el('exam-range').textContent = record.examLabel
    el('sample-nights').textContent = fmt(t.numbers,{ n: record.nights })
    el('pre-count').textContent = record.before
    el('exam-count').textContent = record.during
    el('official').href = record.source
    el('exception').textContent = record.note
    el('homes').href = record.target
    el('homes').hreflang = record.lang
    el('homes').textContent = record.name + ' · ' + (record.browse || t.find) + ' ↗'
    el('share-status').textContent = ''
    el('out').value = record.checkout_after_teaching
    el('exam').value = record.exam_end
    el('proportion').style.setProperty('--study', record.preparation + '%')
    document.querySelectorAll('[data-key]').forEach(btn => {
      if (btn.dataset.key === record.id) btn.setAttribute('aria-current', 'true')
      else btn.removeAttribute('aria-current')
    })
    el('share-url').textContent = ''
    el('share-url').hidden = true
    changeCurrency()
    if (persist) updateHash()
  }
  function changeCurrency() {
    clearMoney()
    const yen = el('currency').value === 'JPY'
    for (const id of moneyFields) {
      el(id).inputMode = yen ? 'numeric' : 'decimal'
      el(id + '-unit').textContent = yen ? '¥' : '€'
    }
    summary()
  }
  const active = () => lookup(location.hash.slice(1).replace(/^row-/, ''))
  course.addEventListener('change', () => swap(lookup(course.value), true))
  el('currency').addEventListener('change', changeCurrency)
  for (const k of [...moneyFields, 'out', 'exam']) {
    el(k).addEventListener('input', summary)
    el(k).addEventListener('change', summary)
  }
  el('reset').addEventListener('click', () => swap(selected, false))
  for (const btn of document.querySelectorAll('[data-key]')) {
    btn.addEventListener('click', () => {
      swap(lookup(btn.dataset.key), true)
      course.focus()
    })
  }
  window.addEventListener('hashchange', () => {
    const row = active()
    if (row && row.id !== selected.id) swap(row, false)
  })
  async function copy(node, target, text) {
    const snap = selected.id
    try {
      await navigator.clipboard.writeText(text)
      if (snap === selected.id) el(target).textContent = t.done
    } catch {
      if (snap !== selected.id) return
      const range = document.createRange()
      range.selectNodeContents(node)
      const selection = window.getSelection()
      if (selection) { selection.removeAllRanges(); selection.addRange(range) }
      el(target).textContent = t.choose
    }
  }
  el('copy').addEventListener('click', () => {
    const note = el('note')
    if (note.textContent) copy(note, 'copied', note.textContent)
  })
  el('share').addEventListener('click', () => {
    const line = el('share-url')
    line.textContent = canonical + '#' + selected.id
    line.hidden = false
    copy(line, 'share-status', line.textContent)
  })
  swap(active() || lookup(initial), false)
  document.documentElement.classList.add('interactive')
})()
