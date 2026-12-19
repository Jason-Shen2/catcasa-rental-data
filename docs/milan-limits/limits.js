((root) => {
  "use strict";
  // The same ID has the same asking rent in the two campus searches.
  function compare(m, a, b, i, j) {
    if (!Object.hasOwn(m.campuses,a) || !Object.hasOwn(m.campuses,b) || a === b ||
        ![i,j].every(n => Number.isInteger(n) && n >= 0 && n < m.limits.length)) {
      throw new RangeError("Choose two distinct campuses and valid rent limits");
    }
    const x = m.campuses[a].hits[i], y = m.campuses[b].hits[j];
    const z = m.overlaps[[a,b].sort().join("|")][Math.min(i,j)];
    return {x, y, z, left:x-z, shared:z, right:y-z, u:x+y-z};
  }
  const initial = () => ({a:"naba", b:"ied-sciesa", i:8, j:7});
  function parse(m, hash) {
    // A section link can be opened in a new tab, before a language is selected.
    const anchor = /^#pick-([a-z]{2})$/.exec(hash);
    if (anchor && Object.hasOwn(m.copy,anchor[1])) return [anchor[1],initial()];
    const [lang,a,p,b,q,...rest] = hash.replace(/^#/,"").split("/");
    const k = Object.hasOwn(m.copy,lang) ? lang : "zh";
    const i = m.limits.indexOf(Number(p)), j = m.limits.indexOf(Number(q));
    if (k !== lang || a === b || !Object.hasOwn(m.campuses,a) || !Object.hasOwn(m.campuses,b) ||
        i < 0 || j < 0 || String(m.limits[i]) !== p || String(m.limits[j]) !== q || rest.length) {
      return [k,initial()];
    }
    return [k,{a,b,i,j}];
  }
  if (typeof module !== "undefined" && module.exports) {
    module.exports = {compare,parse};
    return;
  }
  const m = JSON.parse(document.getElementById("ml-data").textContent);
  const langs = Object.keys(m.copy);
  const nav = {
    zh:["研究文章","查询数据","统计方法","数据表","2026 年 12 月 18 日"],
    it:["Studi","Esplora","Metodo","Dati","18 dicembre 2026"],
    en:["Studies","Explore","Methods","Data","18 December 2026"]
  };
  let key, state;
  const url = lang => "#" + [lang,state.a,m.limits[state.i],state.b,m.limits[state.j]].join("/");
  const msg = (tpl,obj) => tpl.replace(/{([a-z]+)}/g, (_,name) => String(obj[name]));
  function show(update = true) {
    const el = document.getElementById(key);
    const t = m.copy[key], {a,b,i,j} = state;
    const values = compare(m,a,b,i,j), reverse = compare(m,a,b,j,i);
    const first = m.campuses[a], second = m.campuses[b];
    document.documentElement.lang = t.lang;
    document.title = t.title + " · CatCasa Rental Data";
    document.querySelectorAll("nav a:not(.brand)").forEach((e,n) => {e.textContent=nav[key][n];});
    document.querySelectorAll("footer a").forEach((e,n) => {
      if (n < 2) e.textContent = nav[key][n*2];
    });
    document.querySelector("footer time").textContent=nav[key][4];
    for (const lang of langs) {
      document.getElementById(lang).hidden=lang!==key;
      const tab = document.querySelector('[data-lang="'+lang+'"]');
      tab.href = url(lang);
      if (lang===key) tab.setAttribute("aria-current","true");
      else tab.removeAttribute("aria-current");
    }
    const set = (sel,val) => {el.querySelector(sel).textContent=val;};
    el.querySelectorAll("button,select").forEach(node=>{node.disabled=false;});
    for (const [id,v] of Object.entries({collegeA:a,collegeB:b,ceilingA:i,ceilingB:j})) {
      el.querySelector('[data-key="'+id+'"]').value = v;
    }
    set("[data-total]",values.u);
    set("[data-sum]",msg(t.sum,values));
    set("[data-alt]",i===j?t.alone:msg(t.swap,{v:reverse.u}));
    set("[data-note]",msg(t.sample,{sa:first.size,sb:second.size}));
    set('[data-name="a"]',"A · "+first.name);
    set('[data-name="b"]',"B · "+second.name);
    const bars = el.querySelectorAll(".ml-bar i");
    ["left","shared","right"].forEach((part,n) => {
      set('[data-count="'+part+'"]',values[part]);
      bars[n].style.width=(100*values[part]/(values.u||1))+"%";
    });
    const top = compare(m,a,b,9,9).u;
    for (const btn of el.querySelectorAll("[data-a]")) {
      const row=+btn.dataset.a,col=+btn.dataset.b, selected=row===i && col===j;
      const u=compare(m,a,b,row,col).u;
      btn.textContent=u;
      btn.className="ml-t"+Math.ceil(u*5/(top||1));
      btn.setAttribute("aria-label",msg(t.cell,{p:m.limits[row],q:m.limits[col],u}));
      btn.setAttribute("aria-pressed",String(selected));
      btn.tabIndex=selected?0:-1;
    }
    el.querySelectorAll(".ml-plot thead th").forEach((n,k)=>n.classList.toggle("ml-axis",k===j+1));
    el.querySelectorAll(".ml-plot tbody th").forEach((n,k)=>n.classList.toggle("ml-axis",k===i));
    el.querySelector("[data-link]").href=url(key);
    if (update && location.hash!==url(key)) history.replaceState(null,"",url(key));
  }
  function move(i,j,focus) {
    state.i=i;
    state.j=j;
    show();
    if (focus) document.querySelector("#"+key+' [aria-pressed="true"]').focus({preventScroll:true});
  }
  for (const lang of langs) {
    const el=document.getElementById(lang);
    el.addEventListener("change",e=>{
      const value=e.target.value;
      switch(e.target.dataset.key) {
        case "collegeA":
          if (value===state.b) state.b=state.a;
          state.a=value;
          break;
        case "collegeB":
          if (value===state.a) state.a=state.b;
          state.b=value;
          break;
        case "ceilingA":state.i=+value;break;
        case "ceilingB":state.j=+value;break;
        default:return;
      }
      show();
    });
    el.querySelector("[data-reset]").onclick=()=>{state=initial();show();};
    el.querySelector("[data-swap]").onclick=()=>move(state.j,state.i,false);
    el.querySelector("[data-try]").onclick=event=>{
      if (event.ctrlKey || event.metaKey || event.altKey || event.shiftKey) return;
      event.preventDefault();
      [key,state]=parse(m,event.currentTarget.hash);
      show();
      el.querySelector(".ml-calc").scrollIntoView();
      el.querySelector("select").focus({preventScroll:true});
    };
    el.querySelector("[data-back]").onclick=e=>{
      if (e.ctrlKey || e.metaKey || e.altKey || e.shiftKey) return;
      e.preventDefault();
      el.querySelector(".ml-calc").scrollIntoView();
      el.querySelector("select").focus({preventScroll:true});
    };
    const table=el.querySelector(".ml-plot table");
    table.addEventListener("click",e=>{
      if (e.target.hasAttribute("data-a")) move(+e.target.dataset.a,+e.target.dataset.b,false);
    });
    table.addEventListener("keydown",e=>{
      if (!e.target.hasAttribute("data-a") || e.ctrlKey || e.altKey || e.metaKey) return;
      const delta={ArrowUp:[-1,0],ArrowDown:[1,0],ArrowLeft:[0,-1],ArrowRight:[0,1]};
      if (!Object.hasOwn(delta,e.key)) return;
      e.preventDefault();
      const [dr,dc]=delta[e.key], bound=n=>Math.max(0,Math.min(9,n));
      move(bound(+e.target.dataset.a+dr),bound(+e.target.dataset.b+dc),true);
    });
  }
  function openLink() {
    const keepSelection = key && location.hash === "#pick-"+key;
    if (!keepSelection) [key,state] = parse(m,location.hash);
    show(false);
    if (location.hash === "#pick-"+key) {
      document.getElementById("pick-"+key).scrollIntoView({block:"start"});
    }
  }
  root.addEventListener("hashchange",openLink);
  openLink();
})(globalThis);
