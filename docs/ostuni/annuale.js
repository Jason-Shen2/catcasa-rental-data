// The 12 prices are independent inputs. No rate is inferred from the first month.
(() => {
  'use strict'
  const root = document.querySelector('article#annual[data-workbook]')
  if (!root) return
  root.workbook = {
    compute(v) {
      const rents = Array.from({length: 12}, (_, i) => v['m' + (i + 1)])
      const rentA = rents.reduce((s,x) => s+x, 0)
      const rentB = 12*v.fixed
      const extraA = v.extra*v.nightA
      const extraB = v.extra*v.nightB
      return {rentA, rentB, extraA, extraB, dayA:v.m1+v.depositA, dayB:v.fixed+v.depositB,
        cap:Math.floor((rentA+extraA-extraB)/12)}
    },
    paint(section,v) {
      const marks = Array.from(section.querySelectorAll('.qw-annual span'))
      const amounts = marks.map((_,i) => v['m'+(i+1)])
      const max = Math.max(1, v.fixed, ...amounts)
      marks.forEach((x,i) => { x.style.height = 100*amounts[i]/max+'%' })
      section.querySelector('.qw-annual i').style.bottom = 100*v.fixed/max+'%'
    }
  }
})()
