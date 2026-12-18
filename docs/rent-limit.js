/* Rent and fees enter as euros. Keep all calculations in integer cents.
 * For a half-month deposit, round a half cent UP so the payment stays covered.
 */
(function () {
  "use strict";

  function parseValue(key, raw, months) {
    const value = raw.trim().replace(",", ".");
    if (!/^(?:\d+(?:\.\d{0,2})?|\.\d{1,2})$/.test(value)) return null;
    const n = Number(value);
    if (key === "months") return Number.isInteger(n) && n >= 1 && n <= 24 ? n : null;
    if (key === "advance") return Number.isInteger(n) && n >= 1 && n <= (months ?? 24) ? n : null;
    if (key === "deposit") return Number.isInteger(2 * n) && n >= 0 && n <= 12 ? n : null;
    return n <= 1000000 ? Math.round(n * 100) : null;
  }

  function calculate({ total, entry, other, fees, months, advance, deposit }) {
    const termCap = Math.floor((total - fees) / months) - other;
    const entryCap = Math.floor((entry - fees - other) / (advance + deposit));
    const maxRent = Math.min(termCap, entryCap);
    if (maxRent <= 0) return null;
    const returned = Math.ceil(deposit * maxRent);
    const cashNeeded = fees + other + advance * maxRent + returned;
    const termSpent = fees + months * (maxRent + other);
    const reason = termCap === entryCap ? "byBoth" : termCap < entryCap ? "byTerm" : "byEntry";
    return { maxRent, termCap, entryCap, returned, cashNeeded, termSpent, reason };
  }

  function bounds({ low, median, high, n, points }, cents) {
    if (cents < low * 100) return [0, 0];
    if (cents >= high * 100) return [n, n];
    // At least half the observations are on each side of the median (including ties).
    let min = 1, max = n - 1;
    if (cents >= median * 100) min = Math.ceil(n / 2);
    else max = Math.floor(n / 2);
    for (const [limit, count] of points) {
      if (cents >= limit * 100) min = Math.max(min, count);
      if (cents <= limit * 100) max = Math.min(max, count);
    }
    return [min, max];
  }

  function csv(cities, inputs, result) {
    const header = ["sample_date_utc", "provider", "city", "unit", "ads", "minimum_matches", "maximum_matches",
      "stay_budget_eur", "day_one_budget_eur", "monthly_extras_eur", "one_off_fees_eur", "months", "prepaid_months",
      "deposit_months", "maximum_monthly_rent_eur", "stay_cost_eur", "day_one_cash_eur", "refundable_deposit_eur",
      "stay_based_ceiling_eur", "cash_based_ceiling_eur"];
    const euros = cents => (cents / 100).toFixed(2);
    const values = [inputs.total, inputs.entry, inputs.other, inputs.fees].map(euros);
    const summary = [result.maxRent, result.termSpent, result.cashNeeded, result.returned,
      result.termCap, result.entryCap].map(euros);
    const lines = cities.map(city => ["2026-12-17", "Spacest", city.city, "room", city.n, ...bounds(city, result.maxRent),
      ...values, inputs.months, inputs.advance, inputs.deposit, ...summary]);
    return [header, ...lines].map(row => row.join(",") + "\r\n").join("");
  }

  if (typeof document === "undefined") {
    module.exports = { parseValue, calculate, bounds, csv };
    return;
  }

  const root = document.getElementById("rent-limit");
  const get = id => document.getElementById("rl-" + id);
  const { cities, copy } = JSON.parse(document.getElementById("rent-limit-data").textContent);
  const fields = Array.from(root.querySelectorAll("input[data-key]"));
  const bars = Array.from(get("chart").querySelectorAll("li"));
  const codes = { en: "en-IE", it: "it-IT", pt: "pt-PT", zh: "zh-CN", es: "es-ES", fr: "fr-FR" };
  const language = get("language");
  const form = get("form");
  const errors = { months: "error_month", advance: "error_pre", deposit: "error_deposit" };
  let words, whole, precise;

  const money = cents => (cents % 100 ? precise : whole).format(cents / 100);

  function update() {
    const inputs = {};
    for (const field of fields) {
      const name = field.dataset.key;
      const parsed = parseValue(name, field.value, inputs.months);
      const message = get("note-" + name);
      field.setAttribute("aria-invalid", String(parsed === null));
      message.hidden = parsed !== null;
      message.textContent = parsed === null ? words[errors[name] || "error_money"] : "";
      inputs[name] = parsed;
    }
    const invalid = Object.values(inputs).includes(null);
    const result = invalid ? null : calculate(inputs);
    get("stats").hidden = !result;
    get("chart").hidden = !result;
    get("export").disabled = !result;
    get("number").textContent = result ? money(result.maxRent) : "—";
    get("reason").textContent = invalid ? words.unavailable : !result ? words.impossible : words[result.reason];
    get("try").disabled = inputs.entry === 230000;
    if (!result) return null;
    for (const node of root.querySelectorAll("[data-value]")) node.textContent = money(result[node.dataset.value]);
    get("budget").textContent = money(result.maxRent);
    cities.forEach((city, index) => {
      const [min, max] = bounds(city, result.maxRent);
      const bar = bars[index];
      bar.querySelector("i").style.width = 100 * min / city.n + "%";
      bar.querySelector("b").style.width = 100 * (max - min) / city.n + "%";
      const count = min === max ? min : min + "–" + max;
      bar.querySelector(".rl-ratio").textContent = count + " / " + city.n;
    });
    return { inputs, result };
  }

  function translate() {
    const token = location.hash.match(/^#rent-limit-([a-z]{2})$/)?.[1];
    const lang = copy[token] ? token : "en";
    root.lang = lang;
    language.value = lang;
    words = copy[lang];
    const euro = { style: "currency", currency: "EUR" };
    whole = new Intl.NumberFormat(codes[lang], { ...euro, maximumFractionDigits: 0, minimumFractionDigits: 0 });
    precise = new Intl.NumberFormat(codes[lang], euro);
    for (const elt of root.querySelectorAll("[data-label]")) elt.textContent = words[elt.dataset.label];
    words.cities.split("|").forEach((name, index) => { bars[index].querySelector("[data-city]").textContent = name; });
    get("try").title = words.change;
    update();
  }

  language.addEventListener("change", () => {
    const fragment = language.value === "en" ? "#rent-limit" : "#rent-limit-" + language.value;
    history.replaceState(null, "", fragment);
    translate();
  });
  window.addEventListener("hashchange", translate);
  window.addEventListener("pageshow", translate);
  form.addEventListener("submit", event => { event.preventDefault(); update(); });
  form.addEventListener("input", update);
  form.addEventListener("reset", () => { requestAnimationFrame(update); });
  get("try").addEventListener("click", () => {
    get("entry").value = "2300";
    update();
  });
  get("export").addEventListener("click", () => {
    const current = update();
    if (!current) return;
    const data = csv(cities, current.inputs, current.result);
    const blob = new Blob([data], { type: "text/csv;charset=utf-8" });
    const link = document.createElement("a");
    link.href = URL.createObjectURL(blob);
    link.download = "catcasa-room-budget.csv";
    document.body.appendChild(link);
    link.click();
    link.remove();
    setTimeout(() => URL.revokeObjectURL(link.href), 30000);
  });
  translate();
  language.hidden = false;
  form.hidden = false;
  root.querySelector(".rl-download").hidden = false;
})();
