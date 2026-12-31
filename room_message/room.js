/* A fixed bilingual phrasebook. No network, free text, storage or form submission. */
(() => {
  "use strict";
  const $ = (id) => document.getElementById(id);
  const data = JSON.parse($("phrases-data").textContent);
  const { lines, presets, limit, page, names, labels } = data;
  const source = $("to");
  const next = $("next-area");
  const originalGuide = { href:next.href, label:next.textContent };
  const start = $("from");
  const finish = $("until");
  const boxes = Array.from($("list").querySelectorAll("input"));
  const swaps = Array.from(document.querySelectorAll("[data-ui]"));
  const patterns = Array.from(document.querySelectorAll("[data-pick]"));
  const has = (obj, key) => Object.prototype.hasOwnProperty.call(obj, key);
  const same = (a,b) => a.length === b.length && a.every((x) => b.includes(x));
  let revision = 0;
  let area = "";
  let defaultLanguage = data.target;
  const date = (s, tag) => {
    const d = new Date(s + "T12:00:00Z");
    try {
      return new Intl.DateTimeFormat(lines[tag].iso, {
        day:"numeric", month:"long", year:"numeric", calendar:"gregory", timeZone:"UTC"
      }).format(d);
    } catch (_) { return s; }
  };
  function valid() {
    if (!start.validity.valid || !finish.validity.valid) return false;
    const a = start.value, b = finish.value;
    if (!a && !b) return true;
    // The native picker must supply two full four-digit ISO dates.
    return [a,b].every(s => /^\d{4}-\d\d-\d\d$/.test(s)
      && Number.isFinite(Date.parse(s)) && new Date(s).toISOString().slice(0,10) === s)
      && a < b;
  }
  const message = (key, chosen) => {
    const t = lines[key];
    const when = start.value ? t.span.replace("{from}", date(start.value,key))
      .replace("{to}",date(finish.value,key)) : t.free;
    const space = ["zh","zh-hant","ja"].includes(key) ? "" : " ";
    return [t.hello + space + when, chosen.map((x,i) => (i+1) + ". " + t.questions[x]).join("\n"),
      t.thanks].filter(Boolean).join("\n\n");
  };
  function draw() {
    revision++;
    $("result").textContent = "";
    const target = has(lines, source.value) ? source.value : data.target;
    const chosen = boxes.filter(b => b.checked).map(b => b.value);
    boxes.forEach(b => { b.disabled = !b.checked && chosen.length >= limit; });
    $("count").textContent = chosen.length + " / " + limit;
    patterns.forEach((button,i) => {
      button.setAttribute("aria-pressed", String(same(chosen,presets[i])));
    });
    const ok = valid();
    $("problem").hidden = ok;
    [start, finish].forEach(x => x.setAttribute("aria-invalid",String(!ok)));
    $("copy").disabled = $("print").disabled = !ok;
    $("language").textContent = names[target];
    $("language").lang = lines[target].iso;
    $("out").lang = ok ? lines[target].iso : lines[page].iso;
    $("out").textContent = ok ? message(target,chosen) : $("problem").textContent;
    $("meaning").hidden = !ok || page === target;
    $("original").textContent = ok && page !== target ? message(page,chosen) : "";
    document.querySelectorAll("[data-key]").forEach(el => {
      el.lang = lines[target].iso;
      el.textContent = lines[target].questions[el.dataset.key];
      el.hidden = page === target;
    });
    $("phrases").classList.toggle("one",page === target);
    // Carry the public place key and phrase choices only. The dates never enter a link.
    for (const a of swaps) {
      a.hash = new URLSearchParams({...(area ? {area}:{}),to:target,ask:chosen.join(",")}).toString();
    }
  }
  function select(items) {
    for (const b of boxes) b.checked = items.includes(b.value);
  }
  function clearDates() {
    start.value = "";
    finish.value = "";
  }
  function initial() {
    const params = new URLSearchParams(window.location.hash.slice(1));
    const to = params.get("to");
    const place = params.get("area");
    area = has(data.areas,place) ? place : "";
    defaultLanguage = area ? data.areas[area][2] : data.target;
    const guide = $("area");
    guide.hidden = !area;
    if (area) {
      const [label,lang] = data.areas[area];
      guide.textContent = data.guide.replace("{area}",label) + " · " + names[lang] + " ↗";
      guide.href = "https://catcasa.io/" + lang + "/" + area;
      guide.hreflang = lines[lang].iso;
      next.href = guide.href;
      next.hreflang = guide.hreflang;
      next.textContent = guide.textContent;
    } else {
      guide.removeAttribute("href");
      guide.textContent = "";
      next.href = originalGuide.href;
      next.textContent = originalGuide.label;
      next.removeAttribute("hreflang");
    }
    source.value = has(lines,to) ? to : defaultLanguage;
    let selected = presets[0];
    if (params.has("ask")) {
      const ids = params.get("ask") ? params.get("ask").split(",") : [];
      if (ids.length <= limit && new Set(ids).size === ids.length &&
          ids.every(id => has(lines[page].questions,id))) selected = ids;
    }
    select(selected);
    draw();
  }
  patterns.forEach((el,i) => el.addEventListener("click", () => {
    select(presets[i]);
    draw();
  }));
  $("clear").addEventListener("click", () => {
    clearDates();
    draw();
    start.focus();
  });
  $("restart").addEventListener("click", () => {
    clearDates();
    source.value = defaultLanguage;
    $("when").open = false;
    select(presets[0]);
    draw();
    source.focus();
  });
  source.addEventListener("change",draw);
  for (const input of [start,finish]) {
    input.addEventListener("input",draw);
    input.addEventListener("change",draw);
  }
  for (const b of boxes) b.addEventListener("change", () => {
    if (boxes.filter(b => b.checked).length > limit) b.checked = false;
    draw();
  });
  $("copy").addEventListener("click",async () => {
    if (!valid()) return;
    const seq = revision;
    try {
      await navigator.clipboard.writeText($("out").textContent);
      if (revision === seq) $("result").textContent = labels.copied;
    } catch (_) {
      if (revision !== seq) return;
      $("result").textContent = labels.fallback;
      const range = document.createRange();
      range.selectNodeContents($("out"));
      const selection = window.getSelection();
      if (selection) {
        selection.removeAllRanges();
        selection.addRange(range);
      }
    }
  });
  $("print").addEventListener("click", () => { if(valid()) window.print(); });
  window.addEventListener("hashchange", () => {
    if (/^#(?:area|to|ask)=/.test(location.hash)) initial();
  });
  window.addEventListener("pageshow",e => { if(e.persisted) draw(); });
  initial();
  $("options").hidden = $("actions").hidden = false;
})();
