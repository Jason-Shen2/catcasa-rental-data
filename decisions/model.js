/* Whole currency units in, exact totals out. No network, dates, or browser API. */
"use strict";
function rentDecision(id, values, cities) {
  if (id === "alghero") {
    const [base, full, move, rate, nights, extension] = values;
    const four = base * 4, five = full * 5, extra = move + rate * nights;
    const limit = Math.min(extra, five - four);
    const totals = [four + extra, five, four + extension];
    return {totals, limit, min:Math.min(...totals), nights};
  }
  if (id === "lisboa") {
    const [a,b,rent,bills,beds] = values;
    const total = rent + bills, margin = a + b - total;
    const low = Math.max(0, total - b), high = Math.min(total, a);
    return {total, margin, low, high, equal:total / 2, fits:2*Math.min(a,b)>=total, beds};
  }
  if (id === "bills") {
    const [cap,reserve] = values;
    const limit = cap - reserve;
    const rows = cities.map(({n, counts}) => {
      // Below zero no positive asking rent fits. At other unrecorded limits
      // use inclusive adjacent bands and never interpolate individual rents.
      let lo = 0, hi = limit <= 0 ? 0 : n;
      for (const [r,k] of counts) {
        if (r <= limit) lo = Math.max(lo,k);
        if (r >= limit) hi = Math.min(hi,k);
      }
      return [lo,hi,n];
    });
    const total = [0,1,2].map(c => rows.reduce((sum,row)=>sum+row[c],0));
    return {limit,rows,total};
  }
  if (id === "tokyo") {
    const [startA, monthA, exitA, startB, monthB, exitB, months] = values;
    const fixedA = startA + exitA, fixedB = startB + exitB;
    const schedule = Array.from({length:36},(_,i) => {
      const m = i + 1, a = fixedA + m * monthA, b = fixedB + m * monthB;
      return [m, a, b, a-b];
    });
    const month = schedule[months-1];
    const cheapest = schedule.map(v=>Math.sign(v[3]));
    // Group whole-month choices, including a tie at the start or end.
    const runs = [];
    for (let i=0; i<cheapest.length; i++) {
      const last = runs[runs.length-1];
      if (last && last[2]===cheapest[i]) last[1] = i+1;
      else runs.push([i+1,i+1,cheapest[i]]);
    }
    return {month,schedule,runs,fixedA,fixedB};
  }
  throw new Error("Unknown case");
}
if (typeof module === "object" && typeof module.exports !== "undefined") module.exports = rentDecision;
