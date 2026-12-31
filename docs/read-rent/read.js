(() => {
  'use strict'
  const get = id => document.getElementById(id)
  const dict = JSON.parse(document.body.dataset.copy)
  const form = get('lesson')
  const score = get('score')
  const cards = [...form.querySelectorAll('.piece')]
  function clearMark(card) {
    card.classList.remove('right', 'wrong')
    const mark = card.querySelector('.mark')
    mark.hidden = true
    mark.textContent = ''
    card.querySelector('.answer').open = false
  }
  form.addEventListener('submit', e => {
    e.preventDefault()
    let good = 0
    for (const card of cards) {
      const chosen = card.querySelector('input:checked')
      const ok = chosen && chosen.value === card.querySelector('fieldset').dataset.key
      clearMark(card)
      card.classList.add(ok ? 'right' : 'wrong')
      const message = card.querySelector('.mark')
      message.hidden = false
      message.textContent = !chosen ? dict.select : ok ? dict.good : dict.again
      if (chosen) card.querySelector('.answer').open = true
      if (ok) good++
    }
    score.textContent = good + ' / ' + cards.length + ' ' + dict.correct
  })
  form.addEventListener('change', e => {
    clearMark(e.target.closest('.piece'))
    score.textContent = ''
  })
  form.addEventListener('reset', () => {
    cards.forEach(clearMark)
    for (const detail of form.querySelectorAll('details')) detail.open = false
    score.textContent = ''
  })
  function setRuby() {
    document.body.classList.toggle('plain', !get('ruby').checked)
  }
  get('ruby').addEventListener('change', setRuby)
  setRuby()
  get('control').hidden = false
  form.querySelector('.actions').hidden = false
  for (const panel of document.querySelectorAll('details.use')) {
    const area = panel.querySelector('textarea')
    const button = panel.querySelector('button')
    button.addEventListener('click', () => {
      area.focus()
      area.select()
    })
    button.hidden = false
  }
  const entry = get('amount')
  const yen = n => '¥' + String(n).replace(/\B(?=(\d{3})+(?!\d))/g, dict.edition === 'id' ? '.' : ',')
  const render = explicit => {
    const digits = entry.value.replace(/[０-９]/g, c => String(c.charCodeAt(0)-65296)).trim()
    const valid = /^\d{1,6}$/.test(digits) && Number(digits) <= 100000
    entry.setAttribute('aria-invalid', String(!valid))
    get('result').hidden = !valid
    get('bad').hidden = valid
    if (!valid) {
      if (explicit) entry.focus()
      return
    }
    const amount = Number(digits)
    const a = 61000 + 4000 + amount
    const b = 71000 + Math.max(0, amount - 8000)
    const space = ['ja','ko'].includes(dict.edition) ? '' : ' '
    const cheaper = (a < b ? 'A' : 'B') + space + dict.lower + ' ' + yen(Math.abs(a-b))
    get('used').textContent = yen(amount)
    get('a').textContent = yen(a)
    get('b').textContent = yen(b)
    get('winner').textContent = a === b ? dict.same : cheaper
  }
  get('change').addEventListener('submit', e => {
    e.preventDefault()
    render(true)
  })
  entry.addEventListener('input', () => {
    get('bad').hidden = true
    get('result').hidden = true
    entry.removeAttribute('aria-invalid')
  })
  get('change').hidden = false
  render(false)
})()
