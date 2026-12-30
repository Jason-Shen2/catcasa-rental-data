"use strict";

const field = id => document.getElementById(id);
const form = field("offer-form");
const kinds = ["room", "studio"];
const areas = new Map([...document.querySelectorAll("tr[data-area]")].map(row => {
  const { area, room, studio, browse } = row.dataset;
  return [area, {
    name: row.querySelector("th").firstChild.textContent,
    browse,
    room: room.split(",").map(Number),
    studio: studio.split(",").map(Number),
  }];
}));
const euros = new Intl.NumberFormat("en-IE", { style: "currency", currency: "EUR", minimumFractionDigits: 0, maximumFractionDigits: 2 });
const preciseEuros = new Intl.NumberFormat("en-IE", { style: "currency", currency: "EUR", minimumFractionDigits: 2, maximumFractionDigits: 2 });
const integer = new Intl.NumberFormat("en-IE");
const money = amount => (Number.isInteger(amount) ? euros : preciseEuros).format(amount);
const signed = amount => (amount > 0 ? "+" : amount < 0 ? "−" : "") + money(Math.abs(amount));
const cents = amount => Math.round(amount * 100);

function updateBudget() {
  const valid = form.checkValidity();
  const count = field("months").valueAsNumber;
  for (const a of document.querySelectorAll("[data-example]")) {
    a.hidden = !valid || !Number.isInteger(count) || count < 1 || count > 12;
    a.removeAttribute("href");
    if (a.hidden) continue;
    const term = new URLSearchParams({term:"long", types:a.dataset.example, rentMonths:String(count)});
    a.href = "https://catcasa.io/en/" + field("area").value + "?" + term + "#rent-budget";
    const label = a.dataset.example === "room" ? "Room" : "Studio";
    a.textContent = label + " rent for " + count + (count === 1 ? " month" : " months") + " ↗";
  }
  field("invalid").hidden = valid;
  if (!valid) {
    for (const id of ["room-total", "studio-total", "stay-gap"]) field(id).textContent = "—";
    field("gap-note").textContent = "Check the marked inputs";
    return;
  }
  const months = field("months").valueAsNumber;
  const totals = kinds.map(kind => {
    const ongoing = cents(field(kind + "-rent").valueAsNumber) + cents(field(kind + "-extra").valueAsNumber);
    const total = ongoing * months;
    field(kind + "-total").textContent = money(total / 100);
    return total;
  });
  const gap = totals[1] - totals[0];
  const duration = months === 1 ? "1 month" : months + " months";
  field("stay-gap").textContent = money(Math.abs(gap) / 100);
  field("gap-note").textContent = gap === 0 ? "difference over " + duration
    : "more for the " + (gap > 0 ? "studio" : "room") + " over " + duration;
}

function updateSample(id) {
  const area = areas.get(id);
  const scale = Math.ceil(Math.max(area.room[3], area.studio[3]) / 250) * 250;
  field("sample-title").textContent = area.name + " asking rents";
  field("axis-mid").textContent = money(scale / 2);
  field("axis-max").textContent = money(scale);
  field("median-gap").textContent = signed((cents(area.studio[2]) - cents(area.room[2])) / 100);
  field("quartile-gap").textContent = signed((cents(area.studio[1]) - cents(area.room[3])) / 100);
  for (const kind of kinds) {
    const [n, low, median, high] = area[kind];
    field(kind + "-rent").value = median;
    field(kind + "-n").textContent = integer.format(n) + " ads";
    field(kind + "-range").textContent = money(low) + "–" + money(high);
    field(kind + "-median").textContent = money(median);
    const chart = field(kind + "-plot");
    chart.style.setProperty("--p25", low / scale * 100 + "%");
    chart.style.setProperty("--median", median / scale * 100 + "%");
    chart.style.setProperty("--p75", high / scale * 100 + "%");
    const link = field("find-" + kind);
    const url = new URL(area.browse, "https://catcasa.io");
    url.search = new URLSearchParams({
      term: "long", types: kind, lang: "en", utm_source: "catcasa_editorial", utm_medium: "referral",
    }).toString();
    link.href = url;
    link.firstChild.textContent = "Find " + kind + "s in " + area.name + " ";
  }
  updateBudget();
}

const areaSelect = field("area");
const requested = new URLSearchParams(location.search).get("area");
if (areas.has(requested)) areaSelect.value = requested;
for (const control of form.querySelectorAll("select, input")) control.disabled = false;
field("actions").hidden = false;

form.addEventListener("submit", event => event.preventDefault());
form.addEventListener("input", event => {
  if (event.target.type === "number") updateBudget();
});
areaSelect.addEventListener("change", () => {
  updateSample(areaSelect.value);
  const query = new URLSearchParams({ area: areaSelect.value });
  if (location.protocol === "http:" || location.protocol === "https:") {
    history.replaceState(null, "", location.pathname + "?" + query + location.hash);
  }
  field("share-fallback").hidden = true;
  field("share-status").textContent = "";
});
field("reset").addEventListener("click", () => {
  field("months").value = 5;
  for (const kind of kinds) field(kind + "-extra").value = 0;
  updateSample(areaSelect.value);
});
field("copy").addEventListener("click", async () => {
  const url = new URL(document.querySelector("link[rel=canonical]").href);
  url.searchParams.set("area", areaSelect.value);
  try {
    await navigator.clipboard.writeText(url.href);
    field("share-status").textContent = "Area link copied.";
    field("share-fallback").hidden = true;
  } catch {
    field("share-status").textContent = "Copy the selected link.";
    field("share-fallback").hidden = false;
    field("share-url").value = url.href;
    field("share-url").select();
  }
});

updateSample(areaSelect.value);
