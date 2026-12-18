/* Every monetary amount in the model is a whole number of euro cents. */
(function (root) {
  "use strict";
  const fields = ["rent", "bills", "travel", "fees", "deposit", "advance", "out", "back"];
  const integerMax = {months: 24, days: 31, advance: 24, out: 720, back: 720};
  function read(key, input) {
    const value = String(input).trim();
    const max = integerMax[key];
    if (max) {
      if (!/^\d{1,3}$/.test(value)) return null;
      const n = Number(value);
      const min = key === "months" || key === "advance" ? 1 : 0;
      return n >= min && n <= max ? n : null;
    }
    if (!/^\d{1,5}([,.]\d{1,2})?$/.test(value)) return null;
    const [euros, cents = ""] = value.split(/[,.]/);
    const n = Number(euros) * 100 + Number(cents.padEnd(2, "0"));
    return key === "rent" && n === 0 ? null : n;
  }
  function offer(p, months, days, cap) {
    const fixed = p.bills + p.travel;
    const base = p.fees + p.deposit + fixed;
    const monthly = p.rent + fixed;
    const start = base + p.advance * p.rent;
    const cost = monthly * months + p.fees;
    const minutes = (p.out + p.back) * days * months;
    const limit = Math.max(0, Math.min(months, Math.floor((cap - base) / p.rent)));
    const flows = Array.from({length: months}, (_, i) =>
      i === 0 ? start : i < p.advance ? fixed : monthly);
    flows.push(-p.deposit);
    return {start, cost, monthly, minutes, limit, gap: cap - start,
      gross: cost + p.deposit, flows};
  }
  function calculate(raw) {
    const bad = [], args = {};
    function use(key, suffix = "") {
      const n = read(key, raw[key + suffix]);
      if (n === null) bad.push(key + suffix);
      return n;
    }
    for (const key of ["months","days","cap"]) args[key] = use(key);
    for (const v of ["A","B"]) {
      const params = {};
      for (const key of fields) params[key] = use(key, v);
      if (params.advance && args.months && params.advance > args.months)
        bad.push("advance" + v);
      args[v] = params;
    }
    if (bad.length) return {bad};
    const {months, days, cap} = args;
    const A = offer(args.A, months, days, cap), B = offer(args.B, months, days, cap);
    return {A, B, months, days, cap, bad, args};
  }
  function csv(result) {
    if (result.bad.length) throw new TypeError("Invalid inputs");
    const {A, B, args, months, days} = result;
    const euro = n => (n / 100).toFixed(2);
    const lines = [
      ["category", "measure", "unit", "room_a", "room_b"],
      ["context", "duration", "months", months, months],
      ["context", "campus_days_per_month", "days", days, days],
      ["context", "first_month_budget", "EUR", euro(args.cap), euro(args.cap)]
    ];
    for (const k of fields) {
      const unit = k === "advance" ? "months" : integerMax[k] ? "minutes" : "EUR";
      const format = unit === "EUR" ? euro : String;
      lines.push(["input", k, unit, format(args.A[k]), format(args.B[k])]);
    }
    for (let i = 0; i <= months; i++) {
      lines.push(["cash_flow", i === months ? "deposit_return" : "month_" + (i + 1), "EUR",
        euro(A.flows[i]), euro(B.flows[i])]);
    }
    for (const [name,k] of [["first_month","start"],["budget_remaining","gap"],
        ["monthly_recurring","monthly"],["before_deposit_return","gross"],["net_full_stay","cost"]])
      lines.push(["summary", name, "EUR", euro(A[k]), euro(B[k])]);
    lines.push(["summary","commute","minutes",A.minutes,B.minutes]);
    lines.push(["summary","max_advance_in_budget","months",A.limit,B.limit]);
    return lines.map(row => row.join(",")).join("\r\n") + "\r\n";
  }
  const api = {read, calculate, csv, fields};
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else root.CatCasaCash = api;
})(globalThis);
