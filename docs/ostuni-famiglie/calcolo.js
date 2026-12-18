/* Whole cents and whole minutes only. No form submission or URL data. */
(function(){
  "use strict";
  const fields=["a","b","days","extra","fuel","park","tripA","tripB"];
  function parse(field,s){
    s=String(s).trim();
    if(["days","extra","tripA","tripB"].includes(field)){
      const limit=field.startsWith("trip")?720:31;
      return /^\d{1,3}$/.test(s) && +s<=limit ? +s : null;
    }
    if (!/^\d{1,5}([,.]\d{1,2})?$/.test(s))return null;
    const [a,b=""]=s.split(/[,.]/);
    return Number(a)*100+Number(b.padEnd(2,"0"));
  }
  function calculate(data){
    const invalid=[],p={};
    for(const field of fields){
      p[field]=parse(field,data[field]);
      if(p[field]===null) invalid.push(field);
    }
    if(p.extra!==null && p.days!==null && p.extra>p.days)invalid.push("extra");
    if(invalid.length)return {invalid};
    const {a,b,days,extra,fuel,park,tripA,tripB}=p;
    const once=days,twice=days+extra;
    const cases=[[once,once],[twice,once],[twice,twice]].map(([trips,passes])=>{
      const travel=trips*fuel+passes*park;
      const total=a+travel;
      return {trips,passes,travel,total,gap:total-b,ma:trips*tripA,mb:trips*tripB};
    });
    return {invalid,cases,b,available:b-a};
  }
  if (typeof module!=="undefined"&&module.exports){
    module.exports={calculate,parse,fields};
    return;
  }
  const words=JSON.parse(document.getElementById("fa-dict").textContent);
  const pages=[...document.querySelectorAll(".fa-page")];
  const inputs=e=>[...e.querySelectorAll("[data-key]")];
  const snapshot=e=>Object.fromEntries(inputs(e).map(el=>[el.dataset.key,el.value]));
  const example=snapshot(pages[0]);
  let page=null, data=example;
  const update=(el,value)=>{if(el.textContent!==String(value))el.textContent=value;};
  function set(newData){
    for(const input of inputs(page))input.value=newData[input.dataset.key];
    refresh();
  }
  function refresh(){
    const q=x=>page.querySelector(x);
    const w=words[page.id];
    data=snapshot(page);
    const r=calculate(data);
    for(const input of inputs(page)){
      if (r.invalid.includes(input.dataset.key))input.setAttribute("aria-invalid","true");
      else input.removeAttribute("aria-invalid");
    }
    q(".fa-results").hidden=r.invalid.length>0;
    q(".fa-warn").hidden=!r.invalid.length;
    const days=parse("days",data.days);
    q('[data-choice="some"]').disabled=days===null||days<2;
    q('[data-choice="all"]').disabled=days===null;
    q('[data-choice="print"]').disabled=!!r.invalid.length;
    if(r.invalid.length)return;
    const fmt=new Intl.NumberFormat(w.lang,{style:"currency",currency:"EUR",minimumFractionDigits:0,maximumFractionDigits:2});
    const eur=v=>fmt.format(v/100);
    const duration=m=>[m>=60?Math.floor(m/60)+" "+w.hours:"",m%60||!m?(m%60)+" "+w.mins:""].filter(Boolean).join(" ");
    update(q(".fa-head b"),eur(r.b));
    for(const block of page.querySelectorAll("[data-scenario]")){
      const p=r.cases[Number(block.dataset.scenario)];
      const room=p.gap<0?"A":p.gap>0?"B":"equal";
      block.dataset.best=room;
      const amounts=[p.trips,p.passes,eur(p.travel)];
      block.querySelectorAll("dd").forEach((dd,i)=>update(dd,amounts[i]));
      update(block.querySelector(".fa-sum b"),eur(p.total));
      update(block.querySelector(".fa-outcome"),p.gap?w.better.replace("{room}",room).replace("{gap}",eur(Math.abs(p.gap))):w.equal);
    }
    update(q(".fa-budget"),(r.available<0?w.costlier:w.condition).replace("{gap}",eur(Math.abs(r.available))));
    const {ma,mb}=r.cases[2],max=Math.max(1,ma,mb);
    page.querySelectorAll(".fa-lines>div").forEach((el,i)=>{
      const time=i?mb:ma;
      el.querySelector("i").style.setProperty("--pct",(100*time/max)+"%");
      update(el.querySelector("strong"),duration(time));
    });
    update(q(".fa-lines p"),ma===mb?w.timeEq:w.saving.replace("{room}",ma<mb?"A":"B").replace("{time}",duration(Math.abs(ma-mb))));
  }
  function change(){
    const loc=location.hash.slice(1);
    const k=Object.hasOwn(words,loc)?loc:"it";
    page=document.getElementById(k);
    document.documentElement.lang=words[k].lang;
    document.title=words[k].title+" · CatCasa Rental Data";
    for(const el of pages)el.hidden=el!==page;
    for(const a of document.querySelectorAll(".fa-langs a")){
      if(a.dataset.fa===k)a.setAttribute("aria-current","page");
      else a.removeAttribute("aria-current");
    }
    set(data);
    if(k===loc)window.scrollTo({top:0,behavior:"instant"});
  }
  for(const p of pages){
    for(const el of inputs(p)){
      el.disabled=false;
      el.addEventListener("input",refresh);
    }
    for(const btn of p.querySelectorAll("button")){
      btn.disabled=false;
      btn.addEventListener("click",()=>{
        switch(btn.dataset.choice){
          case "never":set({...data,extra:"0"});break;
          case "some":set({...data,extra:"2"});break;
          case "all":set({...data,extra:data.days});break;
          case "restore":set(example);break;
          case "print":window.print();break;
        }
      });
    }
  }
  change();
  window.addEventListener("hashchange",change);
})();
