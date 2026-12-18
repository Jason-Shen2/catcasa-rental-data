// All timestamps count from the start of the operating day in the local timetable.
(function () {
  "use strict";
  const last = [1245, 1470, 1470, 1320, 1170];
  const start = [1240, 10, 4200, 2400, 1, 0, 0, 1, 1];
  const group = ["it", "en", "zh"];
  const pad = x => String(x).padStart(2, "0");
  const clock = minutes => pad(Math.floor(minutes / 60) % 24) + ":" + pad(minutes % 60);
  const integer = (s, n) => /^\d{1,3}$/.test(s) && Number(s) <= n ? Number(s) : NaN;
  function cents(value) {
    const m = String(value).trim().match(/^(\d{1,5})(?:[.,](\d{1,2}))?$/);
    return m ? Number(m[1])*100 + Number((m[2] || "").padEnd(2,"0")) : NaN;
  }
  function valid(a) {
    return a.length === 9 && a.every(Number.isSafeInteger) && a.every(n => n >= 0) &&
      a[0] >= 1080 && a[0] < 1560 && a[1] <= 180 && a[2] < 10000000 && a[3] < 10000000 &&
      a.slice(4).every(n => n <= 31);
  }
  function details(a) {
    if (!valid(a)) return null;
    const at = a[0]+a[1];
    const trip = a.slice(4);
    const gaps = last.map(n => n-at);
    const sum = trip.reduce((s,n)=>s+n,0);
    const late = trip.reduce((s,n,i) => s+(gaps[i]<0 ? n : 0),0);
    const extra = a[3]*late;
    return {at, gaps, sum, late, extra, net: a[2]-extra};
  }
  function decode(s) {
    const [name, payload, ...more] = s.replace(/^#/,"").split("/");
    const k = group.includes(name) ? name : "it";
    const a = payload && !more.length && /^(?:\d{1,7}-){8}\d{1,7}$/.test(payload) ? payload.split("-").map(Number) : [];
    return [k, group.includes(name) && valid(a) ? a : start.slice()];
  }
  if (typeof document === "undefined") {
    if (typeof module === "object") module.exports = {details, valid, cents, integer, decode, clock, start, last};
    return;
  }
  const words = JSON.parse(document.getElementById("v1-words").textContent);
  const select = (root,name)=>root.querySelector('[data-key="'+name+'"]');
  const fmt = (k,n)=> new Intl.NumberFormat(k === "zh" ? "zh-CN" : k, {style:"currency",currency:"EUR", minimumFractionDigits:n%100?2:0,maximumFractionDigits:2}).format(n/100);
  function populate(root,k,a) {
    const amounts = a.slice(2,4).map(v=> (v/100).toFixed(v%100?2:0).replace(".",k==="it"?",":"."));
    const vals = [Math.floor(a[0]/60),a[0]%60,a[1],...amounts,...a.slice(4)];
    root.querySelectorAll("select,input").forEach((e,i)=>{e.value=String(vals[i]);e.removeAttribute("aria-invalid");});
    update(root,k);
  }
  function update(root,k) {
    const w = words[k];
    const inputs = [...root.querySelectorAll("select,input")];
    const nums = inputs.map((input,i)=>{
      const s = input.value.trim();
      const v = i===3||i===4 ? cents(s) : integer(s, [25,59,180][i] ?? 31);
      if (Number.isNaN(v)) input.setAttribute("aria-invalid","true");
      else input.removeAttribute("aria-invalid");
      return v;
    });
    const a = [nums[0]*60+nums[1],...nums.slice(2)];
    const r = details(a);
    const text = (name,value)=>{select(root,name).textContent=value;};
    select(root,"error").hidden=!!r;
    select(root,"results").hidden=!r;
    const share = select(root, "share");
    share.hidden=!r;
    const links=[...document.querySelectorAll(".v1-nav a")];
    for (const l of links) l.href="#"+l.dataset.lang+(r?"/"+a.join("-"):"");
    if (!r) share.removeAttribute("href");
    else share.href="#"+k+"/"+a.join("-");
    root.querySelectorAll(".v1-row").forEach((line,i)=>{
      const gap=r ? r.gaps[i] : 0;
      const state = !r ? "" : gap<0 ? "past" : gap>0 ? "before" : "exact";
      line.dataset.state=state;
      line.dataset.used=!!r && a[4+i]>0 ? "yes" : "no";
      const g=line.querySelector(".v1-gap");
      g.textContent=!r ? "—" : (gap>0?"+":gap<0?"−":"")+Math.abs(gap)+" min";
      const rail=line.querySelector(".v1-rail");
      rail.style.setProperty("--point",r ? ((r.at-1080)/660*100)+"%" : "0%");
      rail.hidden=!r;
    });
    if (!r) {
      text("arrival","—");
      return;
    }
    text("arrival",clock(r.at)+(r.at>=1440?" · "+w.next:""));
    text("late",r.late+" / "+r.sum);
    text("extra",fmt(k,r.extra));
    text("net", !r.sum ? w.nos : !r.net ? w.equal : (r.net>0?w.less:w.more)+" "+fmt(k,Math.abs(r.net)));
    select(root,"net").dataset.sign = !r.sum ? "" : String(Math.sign(r.net));
  }
  for (const k of group) {
    const root = document.getElementById(k);
    root.querySelectorAll("select,input,button").forEach(e=>{e.disabled=false;});
    root.querySelectorAll("select,input").forEach(e => {
      for (const evt of ["change","input"]) e.addEventListener(evt,()=>update(root,k));
    });
    select(root,"reset").addEventListener("click",()=>populate(root,k,start));
    select(root,"week").addEventListener("click",()=>populate(root,k,[1240,10,4200,2400,4,1,1,1,0]));
  }
  function open() {
    const [k,a] = decode(location.hash), w = words[k];
    document.documentElement.lang=w.lang;
    document.title=w.title+" · CatCasa Rental Data";
    document.querySelectorAll("body>nav>a:not(.brand)").forEach((link,i)=>link.textContent=w.nav[i]);
    for (const l of document.querySelectorAll(".v1-nav a")) {
      if (l.dataset.lang===k) l.setAttribute("aria-current","page");
      else l.removeAttribute("aria-current");
    }
    group.forEach(g=>{document.getElementById(g).hidden=g!==k;});
    populate(document.getElementById(k),k,a);
  }
  window.addEventListener("hashchange",open);
  open();
})();
