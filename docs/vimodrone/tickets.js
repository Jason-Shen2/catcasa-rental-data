(() => {
  "use strict";
  const example = ["820","800","0","0","5"];
  const options = [["5","0","0"],["0","5","0"],["0","0","5"],["0","2","3"]];
  const price = input => {
    const text=String(input).trim();
    if (!/^\d{1,5}(?:[.,]\d{1,2})?$/.test(text)) return null;
    const [whole,part=""] = text.split(/[.,]/);
    return 100*Number(whole)+Number(part.padEnd(2,"0"));
  };
  const months = input => {
    const text=String(input).trim();
    return /^\d{1,2}$/.test(text) && Number(text)<=12 ? Number(text) : null;
  };
  function compare(fields) {
    if (!Array.isArray(fields) || fields.length!==5) throw new RangeError("Expected five values");
    const [a,b] = fields.slice(0,2).map(price);
    const periods=fields.slice(2).map(months);
    const n=periods.reduce((x,y)=>x+y,0);
    const bad=[a===null,b===null,...periods.map(v=>v===null)];
    if (bad[0] || bad[1]) return {error:"badRent",bad};
    if (bad.some(Boolean) || n<1 || n>12) {
      return {error:"badMonths",bad:bad.some(Boolean)?bad:[false,false,true,true,true]};
    }
    const [std,both,city] = periods;
    const m=3900*std+2200*(both+city), v=5000*(std+city)+3750*both;
    const premium=v-m, required=Math.ceil(premium/n);
    const milan=a*n+m, vimodrone=b*n+v;
    const ceiling=a>=required?a-required:null;
    return {n,m,v,premium,required,milan,vimodrone,difference:vimodrone-milan,
      ceiling,rounded:premium%n!==0,rows:[[a*n,b*n],[m,v],[milan,vimodrone]]};
  }
  if (typeof module!=="undefined" && module.exports) {
    module.exports={price,months,compare,options,example};
    return;
  }
  const copy=JSON.parse(document.getElementById("vm-text").textContent);
  const nav = {
    it:["Studi","Esplora","Metodo","Dati","18 dicembre 2026"],
    zh:["研究文章","查询数据","统计方法","数据表","2026 年 12 月 18 日"],
    en:["Studies","Explore","Methods","Data","18 December 2026"]
  };
  let values=example.slice(), language="it";
  function render(sync) {
    const t=copy[language], box=document.getElementById(language);
    const find=s=>box.querySelector(s);
    const format=cents=>new Intl.NumberFormat(language==="it"?"it-IT":"en-IE",{
      style:"currency",currency:"EUR",minimumFractionDigits:cents%100?2:0,maximumFractionDigits:2
    }).format(cents/100);
    const result=compare(values);
    const fields=[...box.querySelectorAll("[data-field]")];
    fields.forEach((input,n)=>{
      if (sync) input.value=values[n];
      input.setAttribute("aria-invalid",String(Boolean(result.bad?.[n])));
    });
    const active=options.findIndex(option=>option.every((n,k)=>months(values[k+2])===+n));
    box.querySelectorAll("[data-example]").forEach((btn,i)=>btn.setAttribute("aria-pressed",String(i===active)));
    find("[data-scenario]").textContent=t.examples[active]||"";
    find("[data-scenario]").hidden=active<0;
    find("[data-answer]").hidden=Boolean(result.error);
    find("[data-error]").hidden=!result.error;
    if (result.error) {
      find("[data-error]").textContent=t[result.error];
      return;
    }
    const {difference,ceiling,rows,required,premium,n,rounded}=result;
    const who=t.places[difference>0?0:1];
    find("[data-period]").textContent=n===1?t.outcomeOne:t.outcome.replace("{n}",n);
    find("[data-who]").textContent=difference?t.best.replace("{place}",who):t.tie;
    find("[data-amount]").textContent=format(Math.abs(difference));
    rows.forEach(([a,b],i)=>{
      find('[data-val="a'+i+'"]').textContent=format(a);
      find('[data-val="b'+i+'"]').textContent=format(b);
    });
    find("[data-threshold]").hidden=ceiling===null;
    find(".vm-month").hidden=ceiling===null;
    find("[data-limit]").textContent=ceiling===null?"":format(ceiling);
    find("[data-explain]").textContent=ceiling===null?t.high:t.premium
      .replace("{p}",format(premium)).replace("{t}",format(required));
    find("[data-round]").hidden=ceiling===null||!rounded;
  }
  function activate(){
    const k=location.hash.slice(1);
    language=Object.hasOwn(copy,k)?k:"it";
    for (const l of Object.keys(copy)){
      const selected=l===language;
      document.getElementById(l).hidden=!selected;
      const tab=document.querySelector('[data-lang="'+l+'"]');
      if (selected) tab.setAttribute("aria-current","true");
      else tab.removeAttribute("aria-current");
    }
    document.documentElement.lang=copy[language].lang;
    document.title=copy[language].title+" · CatCasa Rental Data";
    document.querySelectorAll("nav a:not(.brand)").forEach((e,i)=>{e.textContent=nav[language][i];});
    document.querySelectorAll("footer a").forEach((e,i)=>{if (i<2) e.textContent=nav[language][2*i];});
    document.querySelector("footer time").textContent=nav[language][4];
    render(true);
  }
  for (const key of Object.keys(copy)){
    const box=document.getElementById(key);
    box.querySelectorAll("button,input").forEach(e=>{e.disabled=false;});
    box.addEventListener("input",event=>{
      const input=event.target;
      if (!input.hasAttribute("data-field")) return;
      values[+input.dataset.field]=input.value;
      render(false);
    });
    box.querySelectorAll("[data-example]").forEach((button,i)=>{
      button.onclick=()=>{values=values.slice(0,2).concat(options[i]);render(true);};
    });
    box.querySelector("[data-reset]").onclick=()=>{values=example.slice();render(true);};
  }
  addEventListener("hashchange",activate);
  activate();
})();
