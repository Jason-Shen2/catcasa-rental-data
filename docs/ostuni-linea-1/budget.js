/* STP winter reference only. Money is stored in euro cents. No network calls. */
(function () {
  "use strict";
  const order = ["town", "coast", "riders", "days", "extra", "fare", "walk", "margin"];
  const bounds = {riders: [1, 6], days: [0, 14], extra: [0, 14], walk: [0, 180], margin: [0, 180]};
  const prices = [110, 130, 200];
  const defaults = ["690", "716", "2", "4", "0", "", "14", "10"];

  function parse(key, value) {
    const v = String(value).trim();
    if (Object.hasOwn(bounds, key)) {
      const [lo, hi] = bounds[key];
      return /^\d{1,3}$/.test(v) && +v >= lo && +v <= hi ? +v : null;
    }
    if (!/^\d{1,5}([,.]\d{1,2})?$/.test(v)) return null;
    const [euros, cents=""] = v.split(/[,.]/);
    return +euros * 100 + Number(cents.padEnd(2, "0"));
  }

  function compute(inputs) {
    const invalid=[], v={};
    for (const key of order) {
      const empty = key === "fare" && String(inputs[key] ?? "").trim() === "";
      if (!empty && (v[key] = parse(key, inputs[key])) === null) invalid.push(key);
    }
    if (v.days !== null && v.extra !== null && v.extra > v.days) invalid.push("extra");
    if (invalid.length) return {invalid};
    const tickets = 2 * v.riders * (v.days + v.extra);
    const saving = v.coast - v.town;
    const cap = tickets && saving >= 0 ? Math.floor(saving / tickets) : null;
    const rows = (v.fare === undefined ? prices : [...prices, v.fare]).map(fare => {
      const travel = fare * tickets;
      return {fare, travel, total: v.town + travel, delta: travel - saving};
    });
    const leave = [1160, 1125, 1160].map(n => n - v.walk - v.margin);
    return {invalid, tickets, cap, rows, leave, coast: v.coast, saving};
  }

  if (typeof module !== "undefined" && module.exports) module.exports = {parse, compute, order, defaults};
  if (typeof document === "undefined") return;
  const labels = JSON.parse(document.getElementById("bus-copy").textContent);
  const pages = Array.from(document.querySelectorAll("[data-bus-page]"));
  const tabs = Array.from(document.querySelectorAll(".bx-languages a"));
  const inputs = Object.fromEntries(order.map((key,i)=>[key,defaults[i]]));
  const clock = n => [Math.floor(n / 60), n % 60].map(x => String(x).padStart(2, "0")).join(":");
  const amounts = {};
  function render(page) {
    const one = s => page.querySelector(s);
    const lang = page.dataset.busPage;
    const text = labels[lang];
    const r = compute(inputs);
    order.forEach(key => {
      const field = one('[data-key="' + key + '"]');
      if (field.value !== inputs[key]) field.value = inputs[key];
      if (r.invalid.includes(key)) field.setAttribute("aria-invalid", "true");
      else field.removeAttribute("aria-invalid");
    });
    const valid = !r.invalid.length;
    one(".bx-error").hidden = valid;
    one(".bx-values").hidden = !valid;
    one(".bx-schedule").hidden = !valid;
    if (!valid) return;
    const decimals = amounts[lang] || (amounts[lang] = new Intl.NumberFormat(lang==="it"?"it-IT":"en-US",
      {minimumFractionDigits:2, maximumFractionDigits:2, useGrouping:false}));
    const money = n => (lang==="it"?"":"€") + decimals.format(n/100) + (lang==="it"?" €":"");
    one("[data-qty]").textContent = r.tickets;
    one("[data-cap]").textContent = r.cap !== null ? money(r.cap) : (r.tickets ? text.over : text.noTrips);
    one("[data-coast]").textContent = money(r.coast);
    page.querySelectorAll("[data-price-row]").forEach((line,i) => {
      const spot = r.rows[i];
      line.hidden = !spot;
      if (!spot) return;
      const {fare, travel, total, delta} = spot;
      const sign = delta === 0 ? "equal" : (delta < 0 ? "win" : "lose");
      const result = text[sign].replace("{v}", money(Math.abs(delta)));
      [money(fare), money(travel), money(total), result].forEach((value,j)=>{
        line.querySelectorAll("[data-amount]")[j].textContent = value;
      });
      line.dataset.side = sign;
    });
    page.querySelectorAll("[data-leave]").forEach((cell,i)=>{cell.textContent = clock(r.leave[i]);});
  }

  function language() {
    const k = location.hash.slice(1);
    const active = Object.hasOwn(labels, k) ? k : "it";
    document.documentElement.lang = labels[active].lang;
    document.title = labels[active].title + " · CatCasa Rental Data";
    for (const el of tabs) {
      if (el.hash === "#" + active) el.setAttribute("aria-current","page");
      else el.removeAttribute("aria-current");
    }
    for (const page of pages) {
      page.hidden = page.dataset.busPage !== active;
      if (!page.hidden) render(page);
    }
  }
  for (const page of pages) {
    page.addEventListener("input", e => {
      if (!order.includes(e.target.dataset.key)) return;
      inputs[e.target.dataset.key] = e.target.value;
      render(page);
    });
    page.addEventListener("click", e => {
      const btn = e.target.closest("button[data-plan]");
      if (!btn) return;
      const what = btn.dataset.plan;
      if (what === "reset") order.forEach((k,i)=>{ inputs[k] = defaults[i]; });
      else inputs.extra = what === "more" ? inputs.days : "0";
      render(page);
    });
  }
  window.addEventListener("hashchange", language);
  language();
})();
