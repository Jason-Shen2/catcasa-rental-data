(() => {
  "use strict";
  const model = window.CatCasaCash;
  const words = JSON.parse(document.getElementById("mc-messages").textContent);
  const pages = [...document.querySelectorAll(".mc-page")];
  const links = [...document.querySelectorAll(".mc-langs a")];
  const inputs = node => [...node.querySelectorAll("[data-input]")];
  const values = node => Object.fromEntries(inputs(node).map(x => [x.dataset.input, x.value]));
  const example = values(pages[0]);
  let showing = null;
  let state = example;
  let result;
  function write(el, str) {
    if (el.textContent !== String(str)) el.textContent = str;
  }
  function show() {
    const k = location.hash.slice(1);
    const key = Object.hasOwn(words, k) ? k : "en";
    showing = document.getElementById(key);
    const t = words[key];
    document.documentElement.lang = t.lang;
    document.title = t.title + " · CatCasa Rental Data";
    for (const page of pages) page.hidden = page !== showing;
    for (const link of links) {
      if (link.dataset.locale === key) link.setAttribute("aria-current", "page");
      else link.removeAttribute("aria-current");
    }
    setInputs(state);
    if (key === k) window.scrollTo({top:0,behavior:"instant"});
  }
  function setInputs(fields) {
    for (const x of inputs(showing)) x.value = fields[x.dataset.input];
    compute();
  }
  function compute() {
    const key = showing.id, t = words[key], zh = key === "zh";
    const q = selector => showing.querySelector(selector);
    state = values(showing);
    result = model.calculate(state);
    const invalid = !!result.bad.length;
    for (const x of inputs(showing)) {
      if (result.bad.includes(x.dataset.input)) x.setAttribute("aria-invalid","true");
      else x.removeAttribute("aria-invalid");
    }
    q('[data-act="two"]').disabled = model.read("months",state.months)<2;
    q(".mc-alert").hidden = !invalid;
    q(".mc-output").hidden = invalid;
    q(".mc-pay").hidden = invalid;
    for (const btn of q(".mc-pay").querySelectorAll("button")) btn.disabled = invalid;
    if (invalid) return;
    const {A, B, cap, months} = result;
    const fmt = new Intl.NumberFormat(t.lang, {style:"currency",currency:"EUR",minimumFractionDigits:0,maximumFractionDigits:2});
    const eur = x => fmt.format(x / 100);
    const duration = x => {
      const hh = Math.floor(x / 60), mm = x % 60;
      return [hh ? hh + " " + t.h : "", !hh || mm ? mm + " " + t.min : ""].filter(Boolean).join(" ");
    };
    const chart = q(".mc-chart");
    const max = Math.max(cap,A.start,B.start);
    chart.style.setProperty("--cap", (cap*100/max)+"%");
    const fit = A.gap>=0 ? (B.gap>=0 ? t.both : t.aOnly) : (B.gap>=0 ? t.bOnly : t.none);
    write(q(".mc-answer"),fit);
    write(q(".mc-mark strong"),eur(cap));
    for (const bar of chart.querySelectorAll(".mc-bar")) {
      const {start, gap} = result[bar.dataset.room];
      const phrase = gap<0 ? t.short : t.spare;
      const amount = eur(Math.abs(gap));
      bar.dataset.state = gap<0 ? "over" : "fit";
      write(bar.querySelector("strong"),eur(start));
      write(bar.querySelector("span"),!gap ? t.even : (zh ? phrase+" "+amount : amount+" "+phrase));
      bar.querySelector("i").style.width = (start*100/max)+"%";
    }
    const cost = A.cost === B.cost ? t.same : t.saves.replace("{room}", A.cost<B.cost?"A":"B").replace("{sum}",eur(Math.abs(A.cost-B.cost)));
    const travel = A.minutes === B.minutes ? t.equalTime : t.faster.replace("{room}", A.minutes<B.minutes?"A":"B").replace("{time}",duration(Math.abs(A.minutes-B.minutes)));
    write(q(".mc-diff"),cost + (zh ? "" : " ") + travel);
    for (const tr of showing.querySelectorAll("[data-total]")) {
      const f = tr.dataset.total;
      const format = f === "minutes" ? duration : f === "limit" ? String : eur;
      write(tr.cells[1],format(A[f]));
      write(tr.cells[2],format(B[f]));
    }
    const body = q(".mc-flows tbody");
    body.replaceChildren();
    for (let i=0; i<=months; i++) {
      const row = body.insertRow(), name = document.createElement("th");
      name.scope = "row";
      name.textContent = i === months ? t.refund : t.month+" "+(i+1)+(zh?" 月":"");
      row.appendChild(name);
      for (const x of [A,B]) write(row.insertCell(),eur(x.flows[i]));
    }
    const last = q(".mc-flows tfoot tr");
    write(last.cells[1],eur(A.cost));
    write(last.cells[2],eur(B.cost));
  }
  function save() {
    if (result.bad.length) return;
    const blob = new Blob([model.csv(result)],{type:"text/csv;charset=utf-8"});
    const el = document.createElement("a");
    el.href = URL.createObjectURL(blob);
    el.download = "catcasa-milan-two-rooms.csv";
    document.body.append(el);
    el.click();
    el.remove();
    setTimeout(() => URL.revokeObjectURL(el.href), 10000);
  }
  for (const page of pages) {
    for (const input of inputs(page)) input.addEventListener("input",compute);
    page.querySelector('[data-act="jump"]').onclick = () => {
      page.querySelector(".mc-panel h2").focus({preventScroll:true});
      page.querySelector(".mc-panel").scrollIntoView({block:"start"});
    };
    page.querySelector('[data-act="edit"]').onclick = () => {
      const input = page.querySelector('[aria-invalid="true"]') || page.querySelector('[data-input="months"]');
      input.focus({preventScroll:true});
      input.scrollIntoView({block:"center"});
    };
    page.querySelector('[data-act="two"]').onclick = () => setInputs({...state,advanceB:"2"});
    page.querySelector('[data-act="one"]').onclick = () => setInputs({...state,advanceA:"1",advanceB:"1"});
    page.querySelector('[data-act="reset"]').onclick = () => setInputs(example);
    page.querySelector('[data-act="export"]').onclick = save;
    page.querySelector('[data-act="print"]').onclick = () => window.print();
  }
  show();
  for (const page of pages) for (const x of page.querySelectorAll("button,input")) x.disabled = false;
  window.addEventListener("hashchange",show);
})();
