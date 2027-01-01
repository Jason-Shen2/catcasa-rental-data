// Dates are civil days. A written total covers a fixed stay, irrespective of its nightly average.
(() => {
  'use strict'
  const root = document.querySelector('article#moving[data-workbook]')
  if (!root) return
  const ordinal = day => Date.parse(day+'T00:00:00Z') / 86400000
  root.workbook = {
    compute(v) {
      const a = ordinal(v.startA), b = ordinal(v.startB), end = ordinal(v.end)
      if (!(a < b && b < end)) return null
      const nights = b-a
      return {stayA:end-a, stayB:end-b, nights, rentA:v.rentA, rentB:v.rentB, extraA:0,
        extraB:nights*v.nightly+v.once, cap:Math.floor((v.rentA-v.rentB-v.once)/nights)}
    },
    paint(section,v,r) {
      const range = section.querySelectorAll('.qw-range span')
      range[0].textContent=v.startA
      range[1].textContent=v.end
      section.querySelector('.qw-strip span').style.width = 100*r.nights/r.stayA+'%'
    }
  }
})()
