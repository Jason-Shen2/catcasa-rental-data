"use strict";
(() => {
  const { groups, labels } = JSON.parse(document.getElementById("si-config").textContent);
  const links = [...document.querySelectorAll("[data-si-lang]")];
  const text = (format, values) => format.replace(/\{(\w+)\}/g, (_, k) => String(values[k]));
  const money = (v, language) => language === "it" ? v + " €" : "€" + v;
  let current;
  function readHash() {
    const [code, rawIndex, rawCap] = location.hash.slice(1).split("/");
    const lang = Object.hasOwn(labels, code) ? code : "zh";
    const index = /^\d+$/.test(rawIndex) && groups[Number(rawIndex)] ? Number(rawIndex) : 0;
    const series = groups[index].series;
    const fallback = index === 0 ? 850 : series[Math.floor(series.length / 2)][0];
    const cap = series.some(([v]) => String(v) === rawCap) ? Number(rawCap) : fallback;
    return { lang, index, cap };
  }
  function address({lang,index,cap}) {
    return "#" + lang + (index === 0 && cap === 850 ? "" : "/" + index + "/" + cap);
  }
  function render(next) {
    current = next;
    const {lang,index,cap} = current;
    const t = labels[lang];
    const g = groups[index];
    const n = g.n;
    const k = g.series.find(([v]) => v === cap)[1];
    const rank = n / 2;
    const good = k < rank ? 0 : k === rank ? rank : n;
    const unit = document.getElementById(lang);
    const field = s => unit.querySelector("[data-" + s + "]");
    for (const link of links) {
      const code = link.dataset.siLang;
      const active = lang === code;
      document.getElementById(code).hidden = !active;
      if (active) link.setAttribute("aria-current", "true");
      else link.removeAttribute("aria-current");
      link.href = address({lang:code,index,cap});
    }
    document.title = t.title + " · CatCasa Rental Data";
    document.documentElement.lang = t.lang;
    document.querySelector('meta[name="description"]').content = t.intro;
    document.querySelector("footer time").textContent = t.date;
    ["./#studies","explore.html","methods.html","./#files"].forEach((href,i)=>{
      document.querySelectorAll('nav a[href="'+href+'"],footer a[href="'+href+'"]').forEach(a=>a.textContent=t.nav[i]);
    });
    field("area").value = String(index);
    const options = field("cap");
    if (options.dataset.group !== String(index)) {
      options.replaceChildren(...g.series.map(([v]) => new Option(money(v,lang),String(v))));
      options.dataset.group = String(index);
    }
    options.value = String(cap);
    field("answer").textContent = t.answers[good === n ? 0 : good === 0 ? 1 : 2];
    field("start").textContent = text(t.ads,{m:money(g.median,lang),n,k,h:n-k});
    field("order").textContent = text(t.remaining,{left:n-1,rank});
    field("meter").style.width = String(100 * good / n) + "%";
    field("ok").textContent = text(t.cases,{a:good,n});
    field("high").textContent = text(t.cases,{a:n-good,n});
    for (const example of unit.querySelectorAll("[data-example]")) {
      if (example.hash === "#" + lang + "/" + index + "/" + cap) example.setAttribute("aria-current","true");
      else example.removeAttribute("aria-current");
    }
  }
  function update(next) {
    history.replaceState(null,"",address(next));
    render(next);
  }
  function jump() {
    const box = document.querySelector(".si:not([hidden]) .si-test");
    box.scrollIntoView({block:"start"});
    box.querySelector("[data-area]").focus({preventScroll:true});
  }
  for (const link of links) {
    const panel = document.getElementById(link.dataset.siLang);
    const area = panel.querySelector("[data-area]");
    area.addEventListener("change", () => {
      const index = Number(area.value);
      const series = groups[index].series;
      const cap = series.some(([v])=> v === current.cap) ? current.cap :
        series.reduce((a,[v])=>Math.abs(v-current.cap)<Math.abs(a-current.cap)?v:a,series[0][0]);
      update({...current,index,cap});
    });
    panel.querySelector("[data-cap]").addEventListener("change", e => update({...current,cap:Number(e.target.value)}));
    panel.querySelector("[data-reset]").addEventListener("click", () => update({...current,index:0,cap:850}));
    for (const item of panel.querySelectorAll("[data-example]")) {
      item.addEventListener("click", e => {
        if (e.ctrlKey || e.altKey || e.shiftKey || e.metaKey || e.button !== 0) return;
        e.preventDefault();
        const [lang,index,cap] = item.hash.slice(1).split("/");
        update({lang,index:Number(index),cap:Number(cap)});
        jump();
      });
    }
    link.addEventListener("click", e => {
      if (e.ctrlKey || e.altKey || e.shiftKey || e.metaKey || e.button !== 0) return;
      e.preventDefault();
      update({...current,lang:link.dataset.siLang});
    });
  }
  function route() {
    render(readHash());
    if (/^#(zh|en|it)\/\d+\/\d+$/.test(location.hash)) jump();
    else scrollTo(0,0);
  }
  addEventListener("hashchange", route);
  route();
  document.documentElement.classList.add("si-on");
})();
