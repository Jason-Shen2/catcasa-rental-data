(() => {
  "use strict";
  const text=JSON.parse(document.getElementById("cr-copy").textContent);
  const root=document.querySelector(".cr-page");
  const selectLine=root.querySelector("[data-line]");
  const selectCampus=root.querySelector("[data-campus]");
  const cells=[...root.querySelectorAll(".cr-grid a")];
  const tabs=[...document.querySelectorAll(".cr-lang a")];
  const counts=[...root.querySelectorAll(".cr-answer dd")];
  const block=root.querySelector(".cr-app");
  let locale="en",current=null,updateURL;
  const find=(code,line)=>cells.find(item=>item.dataset.code===code&&item.dataset.route===line);
  const link=(key,cell)=>"#"+key+"/"+cell.dataset.code+"/"+cell.dataset.route;
  const setText=(x,v)=>{if(x.textContent!==String(v))x.textContent=v;};
  function view(key,item) {
    if (!item || !Object.hasOwn(text,key)) return;
    const t=text[key];
    document.documentElement.lang=t.lang;
    document.title=t.title+" · CatCasa Rental Data";
    locale=key;
    current=item;
    for(const tab of tabs) {
      tab.setAttribute("href",link(tab.dataset.view,item));
      if(tab.dataset.view===key)tab.setAttribute("aria-current","page");
      else tab.removeAttribute("aria-current");
    }
    for(const el of root.querySelectorAll("[data-tr]")){
      const [k,i]=el.dataset.tr.split(".");
      setText(el,i === undefined?t[k]:t[k][+i]);
    }
    const line=item.dataset.route,code=item.dataset.code;
    selectLine.value=line;
    selectCampus.value=code;
    const campus=selectCampus.selectedOptions[0].textContent;
    const m=Number(item.dataset.lineN);
    const n=Number(item.dataset.size);
    const both=Number(item.dataset.in);
    const extra=n-both,other=m-both,total=m+extra;
    const vars={line,campus,m,n,both,total,extra,other};
    const fmt=s=>s.replace(/\{(\w+)\}/g,(_,field)=>String(vars[field]));
    for(const cell of cells) {
      cell.setAttribute("href",link(key,cell));
      if(cell===item)cell.setAttribute("aria-current","true");
      else cell.removeAttribute("aria-current");
    }
    root.querySelector(".cr-here").setAttribute("href",link(key,item));
    root.querySelector('[data-source="0"]').setAttribute("href",key==="en"?"metro/":"metro/"+key+".html");
    root.querySelector('[data-source="5"]').setAttribute("href","https://catcasa.io/"+(key==="zh"?"":key+"/")+"guides/milan-metro-room-rents");
    setText(block.querySelector("h3"),fmt(t.result));
    setText(block.querySelector(".cr-math"),fmt(t.formula));
    setText(block.querySelector(".cr-reverse"),fmt(t.reverse));
    const regions=[other,both,extra,56-total];
    const colors=regions.flatMap((num,i)=>Array(num).fill(String(i)));
    block.querySelectorAll("dt").forEach((el,i)=>setText(el,fmt(t.parts[i])));
    counts.forEach((el,i)=>setText(el,regions[i]));
    block.querySelectorAll(".cr-dots i").forEach((v,i)=>v.dataset.kind=colors[i]);
  }
  function route(){
    clearTimeout(updateURL);
    const target=location.hash.slice(1);
    if(["rents","lines","data","compare"].includes(target)){
      if(!current)view("en",find("bocconi","M2"));
      if(target==="lines")root.querySelector(".cr-pairs").open=true;
      if(target==="rents")root.querySelector(".cr-price").open=true;
      document.getElementById(target).scrollIntoView({block:"start"});
      return;
    }
    const [lang,campus,line]=target.split("/");
    const found=find(campus,line);
    view(Object.hasOwn(text,lang)?lang:"en",found||find("bocconi","M2"));
    if(found)block.scrollIntoView({block:"start"});
    else if(Object.hasOwn(text,lang))window.scrollTo({top:0,behavior:"instant"});
  }
  for(const input of [selectLine,selectCampus]){
    input.disabled=false;
    input.onchange=()=>{
      const item=find(selectCampus.value,selectLine.value);
      view(locale,item);
      // Always update the visible share link first. Coalesce fast keyboard changes
      // into one history operation and discard it if the user has navigated away.
      clearTimeout(updateURL);
      const urlAtChange=location.href,slug=link(locale,item);
      updateURL=setTimeout(()=>{
        if(urlAtChange===location.href&&current===item&&location.hash!==slug)
          history.replaceState(null,"",slug);
      },240);
    };
  }
  for (const a of cells) a.addEventListener("click",ev=>{
    if(ev.metaKey||ev.ctrlKey||ev.shiftKey||ev.altKey)return;
    if(location.hash===a.getAttribute("href"))block.scrollIntoView({block:"start"});
    selectLine.focus({preventScroll:true});
  });
  window.addEventListener("hashchange",route);
  route();
})();
