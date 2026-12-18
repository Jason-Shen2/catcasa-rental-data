/* Prices in integer cents. This page makes no network requests. */
(function () {
  "use strict";
  const defaults = [1220,1180,80,60,30,70,1180,0,0,2000].map(String);
  function read(s) {
    const raw=String(s).trim();
    if (!/^\d{1,5}(?:[.,]\d{1,2})?$/.test(raw)) return null;
    const [whole, part=""]=raw.split(/[.,]/);
    return Number(whole)*100+Number(part.padEnd(2,"0"));
  }
  function calculate(values) {
    if (!Array.isArray(values) || values.length!==10) return {error:"invalid",invalid:[]};
    const amounts=values.map(read);
    const invalid=amounts.flatMap((c,i)=> c===null || (i<2 && !c) ? [i] : []);
    if(invalid.length) return {error:"invalid",invalid};
    const [ra,rb,ca,cb,sa,sb,deposit,xa,xb,limit]=amounts;
    if (deposit>2*rb) return {error:"capErr",invalid:[6]};
    const a=ra+ca, b=rb+cb, ma=a+sa, mb=b+sb;
    const first=[a,b+deposit],net=[5*ma+xa,5*mb+xb];
    return {limit, deposit, bases:[a,b], first, net, rows:[first,[ma,mb],[net[0],net[1]+deposit],[0,deposit],net],
      maxDeposit: limit<b ? null : Math.min(limit-b,2*rb)};
  }
  if (typeof module!=="undefined" && module.exports) {
    module.exports={read,calculate,defaults};return;
  }
  const words=JSON.parse(document.getElementById("pb-copy").textContent);
  const langs=Object.keys(words),nav=document.querySelector(".pb-langs");
  let values=defaults.slice();
  function switchLanguage() {
    const key=langs.includes(location.hash.slice(1))?location.hash.slice(1):"fr";
    const t=words[key];
    document.documentElement.lang=t.lang;
    document.title=t.title+" · CatCasa Rental Data";
    for (const a of nav.querySelectorAll("a")) {
      if(a.hash==="#"+key)a.setAttribute("aria-current","true");else a.removeAttribute("aria-current");
    }
    for (const k of langs) document.getElementById(k).hidden=k!==key;
    const outer=document.getElementById(key);
    [...outer.querySelectorAll("[data-field]")].forEach(n=>n.value=values[+n.dataset.field]);
    draw(outer,t);
  }
  function draw(el,t) {
    const fmt=n=>new Intl.NumberFormat(t.lang,{style:"currency",currency:"EUR",minimumFractionDigits:n%100?2:0,maximumFractionDigits:2}).format(n/100);
    const find=s=>el.querySelector(s), res=calculate(values),error=find("[data-msg]");
    const current=read(values[8]);
    find("[data-extra]").disabled=current===null||current+12000>9999999;
    el.querySelectorAll("[data-field]").forEach(n=>n.setAttribute("aria-invalid",String(Boolean(res.invalid?.includes(+n.dataset.field)))));
    error.textContent=res.error?t[res.error]:"";
    error.hidden=!res.error;
    el.querySelectorAll("[data-result]").forEach(n=>n.hidden=!!res.error);
    if(res.error)return;
    const msg=(k,id,n=0)=>t[k].replace("{id}",id).replace("{x}",fmt(n));
    const diff=res.net[0]-res.net[1], advance=res.first[0]-res.first[1];
    const less=diff>0?"B":"A";
    find("[data-early]").textContent=advance?msg("over",advance>0?"A":"B",Math.abs(advance)):t.equalStart;
    find("[data-final]").textContent=diff?msg("saves",less,Math.abs(diff)):t.tie;
    find("[data-flip]").textContent=diff?msg("flip",less,Math.abs(diff)):"";
    const fits=res.first.map((v,i)=>msg(v<=res.limit?"within":"short",i?"B":"A",Math.max(0,v-res.limit)));
    find("[data-fit]").textContent=fits.join(" ");
    find("[data-max]").textContent=res.maxDeposit===null?t.low:msg("max","",res.maxDeposit);
    for (const which of ["first","net"]) {
      const scale=Math.max(...res[which]);
      el.querySelectorAll('[data-plot="'+which+'"] .pb-line').forEach((line,i)=>{
        const total=res[which][i],d=which==="first"&&i?res.deposit:0;
        line.querySelector("b").textContent=fmt(total);
        line.querySelector("i").style.width=((total-d)/scale*100)+"%";
        line.querySelector("em").style.width=(d/scale*100)+"%";
      });
    }
    el.querySelectorAll(".pb-row[data-line]").forEach((row,i)=>{
      row.querySelectorAll("strong").forEach((v,j)=>v.textContent=fmt(res.rows[i][j]));
    });
  }
  for (const key of langs) {
    const el=document.getElementById(key), fields=[...el.querySelectorAll("[data-field]")];
    el.addEventListener("input",e=>{
      if (!e.target.hasAttribute("data-field"))return;
      values[+e.target.dataset.field]=e.target.value;
      draw(el,words[key]);
    });
    el.querySelector("[data-reset]").onclick=()=>{values=defaults.slice();switchLanguage();};
    el.querySelector("[data-extra]").onclick=()=>{
      const v=read(values[8]);
      if (v===null || v+12000>9999999) {
        el.querySelector('[data-field="8"]').focus();
        return;
      }
      values[8]=String((v+12000)/100);
      if(key==="fr")values[8]=values[8].replace(".",",");
      switchLanguage();
    };
    if(fields.length!==10) throw Error("Unexpected fields");
  }
  addEventListener("hashchange",switchLanguage);
  switchLanguage();
})();
