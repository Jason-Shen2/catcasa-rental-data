(() => {
  "use strict";
  // Monetary input and all comparisons use integer cents.
  function cents(value) {
    const m = /^([0-9]{1,4})(?:[.,]([0-9]{1,2}))?$/.exec(value.trim());
    return m ? 100 * Number(m[1]) + Number((m[2] || "").padEnd(2, "0")) : null;
  }
  function totals(table, a, b, cost) {
    if (!table[a] || !table[b] || b <= a || !Number.isInteger(cost) || cost < 0 || cost > 999999) return null;
    const count = b - a, first = table[a].rent * 100, second = table[b].rent * 100;
    const extra = count * cost;
    return { first, second, extra, limit: Math.floor((first - second) / count), net: first - second - extra };
  }
  function state(hash, days, words) {
    const [key, args = "", surplus] = hash.replace(/^#/, "").split("/");
    const lang = Object.prototype.hasOwnProperty.call(words, key) ? key : "it";
    const triple = /^(\d{1,2})-(\d{1,2})-(\d{1,6})$/.exec(args);
    if (triple && surplus === undefined) {
      const [a, b, cost] = triple.slice(1).map(Number);
      if (days.includes(a) && days.includes(b) && a < b) return {lang, a, b, cost};
    }
    return {lang, a: 15, b: 16, cost: 8000};
  }
  if (typeof document === "undefined") {
    if (typeof module === "object") module.exports = {cents, totals, state};
    return;
  }
  const {days, data, words} = JSON.parse(document.getElementById("vd-config").textContent);
  const editions = Array.from(document.querySelectorAll(".vd-edition"));
  const languages = Array.from(document.querySelectorAll(".vd-languages a"));
  const locales = {it:"it-IT", es:"es-ES", en:"en-IE", zh:"zh-CN"};
  const fmt = (lang, n) => {
    let parts = (Math.abs(n) / 100).toFixed(n % 100 === 0 ? 0 : 2).split(".");
    const comma = lang === "it" || lang === "es";
    parts[0] = parts[0].replace(/\B(?=(\d{3})+(?!\d))/g, comma ? "." : ",");
    return comma ? parts.join(",") + "\u00a0€" : "€" + parts.join(".");
  };
  const encode = (lang,a,b,cost) => "#" + lang + "/" + a + "-" + b + "-" + cost;
  const fields = s => ["from","to","night"].map(n=>s.querySelector('[data-part="'+n+'"]'));
  function show(s, updateURL) {
    const [from, to, price] = fields(s);
    const tag = s.id, copy = words[tag];
    const a = Number(from.value);
    for (const opt of to.options) opt.disabled = Number(opt.value) <= a;
    if (Number(to.value) <= a) to.value = String(days.find(n=>n>a));
    const b = Number(to.value), cost = cents(price.value);
    const invalid = cost === null;
    price.setAttribute("aria-invalid", String(invalid));
    s.querySelector(".vd-bad").hidden = !invalid;
    s.querySelector(".vd-answer").hidden = invalid;
    s.querySelector(".vd-share").hidden = invalid;
    for (const row of s.querySelectorAll("tr[data-day]")) {
      row.classList.toggle("vd-chosen", [a,b].includes(Number(row.dataset.day)));
    }
    if (invalid) {
      for (const link of languages) link.setAttribute("href", "#"+link.dataset.lang);
      if (updateURL) history.replaceState(null, "", "#"+tag);
      return;
    }
    const money = n=>fmt(tag,n);
    const count = b-a;
    s.querySelector(".vd-nights").textContent = count + " " + copy.nights[Number(count!==1)] + " × " + money(cost) + " = " + money(count*cost);
    for (const card of s.querySelectorAll(".vd-card")) {
      const q = totals(data[card.dataset.type], a, b, cost);
      const put = (c,t) => { card.querySelector(".vd-"+c).textContent = t; };
      put("a", copy.first.replace("{a}",a));
      put("b", copy.second.replace("{b}",b));
      put("first",money(q.first));
      put("second",money(q.second));
      put("extra",money(q.extra));
      put("limit",money(q.limit));
      put("verdict",copy.result[q.net===0?2:q.net>0?0:1].replace("{v}",money(q.net)));
      card.dataset.result = q.net > 0 ? "saving" : q.net < 0 ? "increase" : "equal";
    }
    const url = encode(tag, a, b, cost);
    for (const el of languages) el.setAttribute("href",encode(el.dataset.lang,a,b,cost));
    s.querySelector(".vd-share").setAttribute("href",url);
    if (updateURL) history.replaceState(null,"",url);
  }
  function load() {
    const {lang,a,b,cost} = state(location.hash, days, words);
    for (const el of languages) {
      if (el.dataset.lang === lang) el.setAttribute("aria-current","page");
      else el.removeAttribute("aria-current");
    }
    for (const s of editions) s.hidden = s.id!==lang;
    const s = document.getElementById(lang);
    document.querySelector(".vd-languages").setAttribute("aria-label",s.dataset.language);
    const nav = words[lang].nav;
    document.documentElement.lang = words[lang].lang;
    document.querySelectorAll("nav a:not(.brand)").forEach((a,i)=>{a.textContent = nav[i];});
    document.querySelectorAll("footer a").forEach((a,i)=>{if(i<2)a.textContent = nav[2*i];});
    document.querySelector("footer time").textContent = words[lang].date;
    document.title = words[lang].title + " · CatCasa Rental Data";
    const [from,to,price] = fields(s);
    from.value=String(a);
    to.value=String(b);
    price.value = new Intl.NumberFormat(locales[lang], {useGrouping:false,maximumFractionDigits:2}).format(cost/100);
    s.querySelector(".vd-kit").hidden = false;
    show(s,false);
  }
  for (const s of editions) {
    const [from,to,price] = fields(s);
    for (const field of [from,to]) field.addEventListener("change",()=>show(s,true));
    price.addEventListener("input",()=>show(s,true));
    s.querySelector(".vd-ops button").addEventListener("click",()=>{
      from.value="15"; to.value="16"; price.value="80"; show(s,true);
    });
  }
  window.addEventListener("hashchange",load);
  load();
})();
