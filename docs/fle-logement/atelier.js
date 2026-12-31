// All practice stays in the current page. No account, persistence or transport.
(() => {
  'use strict'
  const byId = (s) => document.getElementById(s)
  const quizzes = [...document.querySelectorAll('#quiz fieldset')]
  const cash = [...document.querySelectorAll('#prices input')]
  const choices = [
    [1, 'Le logement entier fait 64 m². Relisez le début de l’annonce.'],
    [0, 'L’eau et le chauffage sont compris dans le prix.'],
    [2, 'L’annonce parle du chauffage, sans préciser qui paie l’électricité.'],
    [2, 'L’heure de Jo figure dans son projet. Camille n’a donné aucun horaire dans l’annonce.']
  ]
  const totals = [
    [480 + 28 + 12, 'Additionnez le loyer, l’électricité et internet.'],
    [480 + 450, 'Seuls le premier loyer et le dépôt sont dus à la remise des clés.'],
    [28 + 12, 'Reste à payer la part d’électricité et d’internet de Jo pour mars.'],
    [3 * (480 + 28 + 12) + 450, 'Comptez trois mois, tous frais compris, et un seul dépôt.'],
    [3 * (480 + 28 + 12), 'Dans ce jeu, le dépôt est rendu intégralement.']
  ]
  const groups = [
    {items: quizzes, selector: 'hint', answers: choices, button: 'check', again: 'reset', live: 'score',
      read: (el) => el.querySelector(':checked')?.value ?? '',
      clear: (el) => { for (const opt of el.querySelectorAll('input')) opt.checked = false },
      first: (el) => el.querySelector('input')},
    {items: cash, selector: 'amount', answers: totals, button: 'calculate', again: 'retry', live: 'cashscore',
      read: (el) => el.value.trim(),
      clear: (el) => { el.value = '' }, first: (el) => el}
  ]
  function inform(el, style, message) {
    el.dataset.result = style
    el.textContent = message
  }
  for (const g of groups) {
    const field = (i) => byId(g.selector + i)
    const result = byId(g.live)
    for (const [i, el] of g.items.entries()) {
      const clearOld = () => {
        inform(field(i), '', '')
        result.textContent = ''
      }
      el.addEventListener('input', clearOld)
      el.addEventListener('change', clearOld)
    }
    byId(g.button).addEventListener('click', () => {
      let correct = 0, pending = 0
      for (const [i, el] of g.items.entries()) {
        const value = g.read(el)
        const [answer, reason] = g.answers[i]
        if (value === '') {
          pending++
          inform(field(i), 'missing', 'À compléter.')
        } else if (!/^(?:\d{1,6}|\d{1,3}[ \u00a0\u202f]\d{3})$/.test(value)) {
          inform(field(i), 'wrong', 'Écrivez un nombre entier en euros, sans symbole.')
        } else {
          const ok = Number(value.replace(/\s/g, '')) === answer
          if (ok) correct++
          inform(field(i), ok ? 'ok' : 'wrong', (ok ? 'Exact. ' : 'À revoir. ') + reason)
        }
      }
      result.textContent = (correct === g.items.length ? 'Bravo ! ' : '') +
        'Réponses correctes · ' + correct + ' sur ' + g.items.length + '.' +
        (pending ? ' À compléter · ' + pending + '.' : '')
    })
    byId(g.again).addEventListener('click', () => {
      g.items.forEach((el,i) => {
        g.clear(el)
        inform(field(i), '', '')
      })
      result.textContent = 'Vous pouvez recommencer.'
      g.first(g.items[0]).focus()
    })
  }

  const draft = byId('draft')
  function count() {
    const n = draft.value.trim().split(/\s+/u).filter(Boolean).length
    byId('words').textContent = n + (n > 1 ? ' mots' : ' mot')
  }
  draft.addEventListener('input', count)
  byId('erase').addEventListener('click', () => { draft.value = ''; count(); draft.focus() })
  count()
  for (const actions of document.querySelectorAll('.actions')) actions.hidden = false
  function reveal() {
    const part = location.hash.slice(1)
    if (part === 'camille' || part === 'jo') byId(part).open = true
  }
  window.addEventListener('hashchange', reveal)
  document.querySelector('a[href="#camille"]').addEventListener('click', () => { byId('camille').open = true })
  reveal()
})()
