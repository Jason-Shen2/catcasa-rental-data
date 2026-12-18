/* All calculations stay in this page. Times use hundredths of seconds. */
(() => {
  "use strict";
  const el = id => document.getElementById("cw-" + id);
  const {keys, short, pairs, stations, initial} = JSON.parse(el("data").textContent);
  const fields = Object.keys(initial);
  let previous = {...initial};
  const it = document.documentElement.lang === "it";
  const number = new Intl.NumberFormat(it ? "it-IT" : "en-GB", {
    minimumFractionDigits: 1, maximumFractionDigits: 1
  });
  function text(id, value) {
    el(id).textContent = value;
  }
  function part(tag, value, className) {
    const p = document.createElement(tag);
    if (value !== undefined) p.textContent = value;
    if (className) p.className = className;
    return p;
  }
  function update(who, write) {
    // On a collision, swap the destinations. Keep the full choice of either address in either slot.
    if (el("a").value === el("b").value) {
      if (who === "b") el("a").value = previous.b;
      else el("b").value = previous.a;
    }
    const state = Object.fromEntries(fields.map(k => [k, el(k).value]));
    const {a, b, cap, min, days} = state;
    const flip = keys.indexOf(a) > keys.indexOf(b);
    const key = (flip ? [b, a] : [a, b]).concat(cap, min).join("/");
    const [total, x, y, both, either, low, high, pins] = pairs[key];
    text("selection", short[a] + "  +  " + short[b] + "   ·   " +
      el("cap").selectedOptions[0].textContent + "   ·   " + min + " min");
    text("n", both);
    text("l", (flip ? y : x) - both);
    text("r", (flip ? x : y) - both);
    text("any", either);
    text("points", pins);
    text("total", total);
    const trio = [low, both, high].map((count, i) => {
      const p = part("div");
      p.append(part("span", (+min + 2 * i - 2) + " min"), part("strong", count));
      return p;
    });
    el("test").replaceChildren(...trio);
    text("schedule", days + " × " + short[a] + "   +   " + (5 - days) + " × " + short[b]);
    const stats = Object.entries(stations).map(([name, points]) => {
      const totals = points.map(p => (days * p[a] + (5 - days) * p[b]) / 6000);
      return [name, Math.min(...totals), Math.max(...totals)];
    });
    const max = Math.ceil(Math.max(...stats.map(s => s[2])) / 10) * 10;
    const rows = stats.map(([name, lo, hi]) => {
      const row = part("div", undefined, "cw-row");
      const head = part("div");
      head.append(part("span", name), part("strong", number.format(lo) + "–" + number.format(hi) + " min"));
      const track = part("div", undefined, "cw-track");
      const line = part("i");
      track.setAttribute("aria-hidden", "true");
      line.style.marginLeft = lo * 100 / max + "%";
      line.style.width = (hi - lo) * 100 / max + "%";
      track.append(line);
      row.append(head, track);
      return row;
    });
    const scale = part("div", undefined, "cw-scale");
    scale.setAttribute("aria-hidden", "true");
    scale.append(part("span", "0"), part("span", String(max / 2)), part("span", max + " min"));
    el("bars").replaceChildren(...rows, scale);
    const hash = "#compare?" + new URLSearchParams(state).toString();
    el("share").href = hash;
    if (write && location.hash !== hash) {
      history.replaceState(null, "", hash);
    }
    previous = state;
  }
  function load(prefs) {
    for (const k of fields) {
      const value = prefs.get(k);
      el(k).value = [...el(k).options].some(o => o.value === value) ? value : initial[k];
    }
    if (el("a").value === el("b").value) {
      el("b").value = keys.find(k => k !== el("a").value);
    }
    update(null, false);
  }
  function addressBar() {
    if (!location.hash.startsWith("#compare?")) return;
    load(new URLSearchParams(location.hash.split("?")[1]));
    document.getElementById("compare").scrollIntoView();
  }
  fields.forEach(k => el(k).addEventListener("change", () => update(k, true)));
  el("reset").addEventListener("click", () => {
    load(new URLSearchParams());
    update(null, true);
  });
  load(new URLSearchParams());
  document.querySelectorAll("[data-tool]").forEach(node => { node.hidden = false; });
  window.addEventListener("hashchange", addressBar);
  addressBar();
})();
