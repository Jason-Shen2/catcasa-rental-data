/* Counts only. The triangular table has 21 marginals and 210 intersections per setting. */
(() => {
  "use strict";
  const get = key => document.getElementById("pa-" + key);
  const root = document.getElementById("metro");
  const { lines, settings, copy } = JSON.parse(get("input").textContent);
  const first = get("first"), second = get("second");
  const rent = get("price"), walk = get("walk"), language = get("language");
  const bars = [...get("recap").children];
  const display = value => value.replace("bis", " bis");
  let words;

  function pairIndex(x, y) {
    const a = Math.min(x, y), b = Math.max(x, y);
    return (a * (2 * lines.length - a - 1)) / 2 + (b - a - 1);
  }

  function counts() {
    const a = lines.indexOf(first.value), b = lines.indexOf(second.value);
    const point = settings[rent.value + "-" + walk.value];
    const shared = point.both[pairIndex(a, b)];
    const x = point.hits[a], y = point.hits[b];
    return { x, y, shared, sum: x + y - shared, point };
  }

  function paint() {
    for (const opt of first.options) opt.disabled = opt.value === second.value;
    for (const opt of second.options) opt.disabled = opt.value === first.value;
    const { x, y, shared, sum, point } = counts();
    const singular = sum === 1 || (sum === 0 && root.lang === "fr");
    root.querySelector('[data-copy="count"]').textContent = singular ? words.singular : words.count;
    const a = display(first.value), b = display(second.value);
    const intro = y === shared ? words.missing : y === shared + 1 ? words.nothing :
      (y - shared) + " " + words.extra;
    let gain = intro + " " + b;
    if (root.lang === "zh") gain = "加入 " + b + (y === shared ? " 后没有新增挂牌" : " 后新增 " + (y - shared) + " 条挂牌");
    if (!sum) gain = words.noresult;
    const labels = { one: a, two: b, a: x - shared, b: y - shared, common: shared,
      out: 8 - sum, size: point.n + " / 8", count: sum, more: gain,
      total: x + " (" + a + ") + " + y + " (" + b + ") − " + shared + " = " + sum,
      context: rent.selectedOptions[0].text + " · " + walk.selectedOptions[0].text };
    for (const [id, value] of Object.entries(labels)) get(id).textContent = value;
    [...get("strip").children].forEach((chip, i) => {
      chip.className = i < x - shared ? "pa-one" : i < x ? "pa-overlap" : i < sum ? "pa-two" : "pa-out";
    });
    point.hits.forEach((n, i) => {
      bars[i].querySelector("b").textContent = n;
      bars[i].querySelector("i").style.width = n * 100 / 8 + "%";
      bars[i].classList.toggle("pa-current", lines[i] === first.value || lines[i] === second.value);
    });
  }

  function translate() {
    const tag = location.hash.match(/^#metro-(en|zh)$/)?.[1] || "fr";
    root.lang = language.value = tag;
    words = copy[tag];
    for (const el of root.querySelectorAll("[data-copy]")) el.textContent = words[el.dataset.copy];
    for (const opt of rent.options) {
      opt.text = opt.value === "all" ? words.anyRent :
        new Intl.NumberFormat(tag === "en" ? "en-IE" : tag, {
          style: "currency", currency: "EUR", maximumFractionDigits: 0, minimumFractionDigits: 0
        }).format(Number(opt.value));
    }
    for (const opt of walk.options) opt.text = opt.value === "all" ? words.anyTime : opt.value + " " + words.access;
    get("browse").href = "https://catcasa.io/" + tag + "/paris";
    paint();
  }

  function download() {
    const { x, y, shared, sum, point } = counts();
    const header = "date_utc,sample_ads,ceiling_eur,within_budget,walk_limit_min,line_a,line_b,hits_a,hits_b,both,distinct_ids";
    const row = ["2026-12-18", 8, rent.value, point.n, walk.value, first.value, second.value, x, y, shared, sum];
    const data = new Blob([header + "\r\n" + row.join(",") + "\r\n"], {type: "text/csv;charset=utf-8"});
    const anchor = document.createElement("a");
    anchor.href = URL.createObjectURL(data);
    anchor.download = "catcasa-paris-" + first.value.replace(" ", "-") + "-" + second.value.replace(" ", "-") + ".csv";
    document.body.appendChild(anchor);
    anchor.click();
    anchor.remove();
    setTimeout(() => URL.revokeObjectURL(anchor.href), 30000);
  }

  get("controls").addEventListener("change", paint);
  get("reset").addEventListener("click", () => {
    first.value = "M7";
    second.value = "M7bis";
    rent.value = "2000";
    walk.value = "10";
    paint();
  });
  get("save").addEventListener("click", download);
  language.addEventListener("change", () => {
    const tag = language.value;
    history.replaceState(null, "", tag === "fr" ? "#metro" : "#metro-" + tag);
    translate();
  });
  window.addEventListener("hashchange", translate);
  window.addEventListener("pageshow", translate);
  translate();
  language.hidden = false;
  get("controls").hidden = false;
  root.querySelector(".pa-buttons").hidden = false;
})();
