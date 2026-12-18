/* All money is stored in cents. No entries are sent, logged or stored. */
(() => {
  "use strict";
  const article = document.getElementById("annual");
  const get = key => document.getElementById("o-" + key);
  const sample = JSON.parse(get("data").textContent);
  const buttons = [...get("plot").querySelectorAll("button")];
  const fields = ["edit", "base", "extra", "bond"].map(get);
  const fullYear = sample.rents.map(n => n * 100);
  const extraDay = sample.extra * 100;
  const times = ["it", "en", "zh"];
  let month = 5, prices = [...fullYear], locale, words, cents, euro;

  function readMoney(s) {
    if (!/^\d{1,5}([.,]\d{1,2})?$/.test(s)) return null;
    const [a, b = ""] = s.split(/[.,]/);
    return Number(a) * 100 + Number(b.padEnd(2, "0"));
  }
  const money = n => (n % 100 ? cents : euro).format(n / 100);
  const number = n => (n / 100).toFixed(2);
  function editValue(n) {
    const s = n % 100 ? number(n) : String(n / 100);
    return locale === "it" ? s.replace(".", ",") : s;
  }

  function calculate() {
    const values = fields.map(input => readMoney(input.value));
    const [rent, base, extra, deposit] = values;
    const bad = values.includes(null);
    fields.forEach((input, j) => input.setAttribute("aria-invalid", String(values[j] === null)));
    get("err").hidden = !bad;
    get("results").hidden = bad;
    get("live").querySelector("[data-o=blocked]").hidden = !bad;
    get("save").disabled = bad;
    get("short").hidden = bad;
    get("equal").disabled = base === null;
    get("month").disabled = rent === null;
    get("add").textContent = extra === extraDay ? words.remove : words.add;
    for (const btn of buttons) btn.disabled = rent === null;
    if (rent !== null) prices[month] = rent;
    const original = prices.every((v, j) => v === fullYear[j]) &&
      base === sample.reference * 100 && deposit === sample.deposit * 100 && extra === 0;
    get("mode").textContent = original && !bad ? words.example : words.custom;
    const high = Math.max(...prices, 1);
    buttons.forEach((btn, i) => {
      const name = words.months.split(" ")[i];
      btn.title = name + " · " + money(prices[i]);
      btn.setAttribute("aria-label", btn.title);
      btn.setAttribute("aria-pressed", String(i === month));
      btn.classList.toggle("o-over", base !== null && prices[i] > base);
      btn.firstElementChild.style.setProperty("--bar", (100 * prices[i] / high) + "%");
    });
    if (bad) return null;
    const annual = prices.reduce((sum, n) => sum + n, 0);
    const comp = 12 * base;
    const gap = annual - comp;
    const mean = Math.floor((annual + 6) / 12);
    const figures = { rents: annual, mean, comp, gap, days: extra, pay: annual + extra, security: deposit };
    for (const [key, amount] of Object.entries(figures)) {
      get(key).textContent = (key === "gap" && amount > 0 ? "+" : "") + money(amount);
    }
    get("short").querySelector("b").textContent = money(annual + extra) + " ↓";
    get("results").classList.toggle("o-wide", annual >= 10000000 || annual >= 1000000 && annual % 100 !== 0);
    get("gap").className = gap > 0 ? "o-higher" : "";
    return { ...figures, base, original };
  }

  function select(i, focus) {
    if (readMoney(get("edit").value) === null) return;
    month = i;
    get("month").value = String(i);
    get("edit").value = editValue(prices[i]);
    calculate();
    if (focus) {
      get("edit").focus();
      get("edit").select();
    }
  }

  function setLanguage() {
    const tag = location.hash.slice(1);
    if (locale && tag && !times.includes(tag)) return;
    locale = times.includes(tag) ? tag : "it";
    const lang = { it: "it-IT", en: "en-IE", zh: "zh-CN" }[locale];
    words = sample.copy[locale];
    const fmt = d => new Intl.NumberFormat(lang, {style: "currency", currency: "EUR", useGrouping: "always",
      minimumFractionDigits: d, maximumFractionDigits: d});
    cents = fmt(2);
    euro = fmt(0);
    article.lang = get("lang").value = locale;
    const chrome = {"./#studies": 0, "explore.html": 1, "methods.html": 2, "./#files": 3};
    for (const area of document.querySelectorAll("nav,footer")) {
      area.lang = locale;
      for (const link of area.querySelectorAll("a")) {
        const key = link.getAttribute("href");
        if (Object.prototype.hasOwnProperty.call(chrome, key)) link.textContent = words.nav[chrome[key]];
      }
    }
    document.querySelector("footer time").textContent = words.date;
    document.title = words.heading + " · CatCasa Rental Data";
    document.querySelector("meta[name=description]").content = words.intro;
    for (const el of article.querySelectorAll("[data-o]")) el.textContent = words[el.dataset.o];
    for (const a of article.querySelectorAll("[data-source]")) a.textContent = words.links[Number(a.dataset.source)];
    get("plot").setAttribute("aria-label", words.cal);
    get("gaeta").href = "gaeta/" + (locale === "it" ? "" : locale + ".html");
    get("wb").href = "workbook.html#rent-limit" + (locale === "en" ? "" : "-" + locale);
    const months = words.months.split(" "), labels = words.minical.split(" ");
    for (const [i, btn] of buttons.entries()) {
      btn.lastElementChild.textContent = labels[i];
      get("month").options[i].textContent = months[i];
    }
    for (const input of fields) {
      const n = readMoney(input.value);
      if (n !== null) input.value = editValue(n);
    }
    calculate();
  }

  function save() {
    const state = calculate();
    if (!state) return;
    const type = state.original ? "ostuni_2027" : "user_scenario";
    const records = ["case_type,month_index,amount_type,eur"];
    prices.forEach((v, i) => records.push([type, i + 1, "rent", number(v)].join(",")));
    for (const [key, id] of Object.entries({base: "reference_per_month", rents: "annual_rent",
      comp: "annual_reference", gap: "annual_difference", mean: "average_monthly_rent",
      days: "extra_days_amount", pay: "rent_with_extra_days", security: "deposit_excluded"})) {
      records.push([type, "", id, number(state[key])].join(","));
    }
    const file = new Blob([records.join("\r\n") + "\r\n"], {type: "text/csv;charset=utf-8"});
    const a = document.createElement("a");
    const objectURL = URL.createObjectURL(file);
    a.download = "catcasa-" + type + ".csv";
    a.href = objectURL;
    document.body.append(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(objectURL), 3000);
  }

  for (const input of fields) input.addEventListener("input", calculate);
  buttons.forEach((btn, i) => btn.addEventListener("click", () => select(i, true)));
  get("month").addEventListener("change", event => select(Number(event.target.value), false));
  get("add").addEventListener("click", () => {
    get("extra").value = readMoney(get("extra").value) === extraDay ? "0" : String(sample.extra);
    calculate();
  });
  get("equal").addEventListener("click", () => {
    const base = readMoney(get("base").value);
    if (base === null) return;
    prices.fill(base);
    get("edit").value = editValue(base);
    calculate();
  });
  get("reset").addEventListener("click", () => {
    prices = [...fullYear];
    month = 5;
    get("month").value = "5";
    [sample.rents[5], sample.reference, 0, sample.deposit].forEach((n, i) => fields[i].value = String(n));
    calculate();
  });
  get("save").addEventListener("click", save);
  get("short").addEventListener("click", e => {
    e.preventDefault();
    get("live").closest("section").scrollIntoView({block:"center"});
    get("live").setAttribute("tabindex","-1");
    get("live").focus({preventScroll:true});
  });
  get("lang").addEventListener("change", event => {
    const next = event.target.value;
    history.replaceState(null, "", location.pathname + location.search + (next === "it" ? "" : "#" + next));
    setLanguage();
  });
  window.addEventListener("hashchange", setLanguage);
  setLanguage();
  for (const el of article.querySelectorAll("#o-langlabel, #o-controls, .o-tools")) el.hidden = false;
})();
