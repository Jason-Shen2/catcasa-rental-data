/* Loaded from the inline worksheet. Only explicitly shared figures enter a fragment. */
const {t,lang,rules,cities,url,urls} = config;
const local = {zh:"zh-CN",ja:"ja-JP",it:"it-IT",pt:"pt-PT",en:"en-GB"}[lang];
const names = Object.keys(rules);
const parts = Object.fromEntries(names.map(n=>[n,document.getElementById(n)]));
const read = name => [...parts[name].querySelectorAll("input[type=number]")];
const state = {};
const fmt = { EUR:new Intl.NumberFormat(local,{style:"currency",currency:"EUR",minimumFractionDigits:0, maximumFractionDigits:2}),
              JPY:new Intl.NumberFormat(local,{style:"currency",currency:"JPY",maximumFractionDigits:0}) };
const cash = n => fmt.EUR.format(n);
const yen = n => fmt.JPY.format(n);
const range = (a,b,fn=String)=>a===b ? fn(a) : fn(a)+"–"+fn(b);
const which = n => n===0 ? t.tie : n<0 ? t.a : t.b;
const line = (label,money)=>'<div class="row"><span>'+label+'</span><b>'+money+'</b></div>';
function graph(labels, values, fn){
  const max = Math.max(...values,1);
  return values.map((value,i)=>line(labels[i],fn(value))+
    '<div class="bar" aria-hidden="true"><i style="width:'+(100*value/max).toFixed(4)+'%"></i></div>').join("");
}
function headline(label,number) {
  return '<p class="label">'+label+'</p><strong class="amount">'+number+'</strong>';
}
function departure(a,n) {
  const m = n===31?a.aug:a.july, d=n===31?1:n+1;
  if (lang==="zh")return m+" "+d+" 日";
  if (lang==="ja")return m+d+"日";
  return d+(lang==="pt"?" de ":" ")+m;
}
function view(name, result) {
  const l = t[name], r=result;
  const info = v=>'<p class="info">'+v+'</p>';
  if(name==="alghero"){
    return (r.limit<0?info(l.none):headline(l.result, cash(r.limit))) +
      graph(l.labels,r.totals,cash)+line(l.checkout,departure(l,r.nights));
  }
  if(name==="lisboa"){
    return (r.margin<0 ? headline(l.shortfall,cash(-r.margin)):
      headline(l.result,range(r.low,r.high,cash))+
      line(l.other,range(r.total-r.high,r.total-r.low,cash))) +
      line(t.total,cash(r.total))+line(l.half,cash(r.equal))+
      info(r.fits?l.fits:l.fails)+info(r.beds<2?l.beds:l.two);
  }
  if(name==="bills"){
    const tableRow = (city,[lo,hi,n]) => '<tr><th scope="row">'+city+'</th><td>'+range(lo,hi)+'</td><td>'+n+'</td></tr>';
    return (r.limit<0?headline(l.deficit,cash(-r.limit)):headline(l.result,cash(r.limit)))+
      line(l.count,range(r.total[0],r.total[1])+" / "+r.total[2]) +
      '<table><thead><tr>'+t.cols.map(s=>'<th scope="col">'+s+'</th>').join('')+'</tr></thead><tbody>'+
      r.rows.map((row,i)=>tableRow(t.cities[i],row)).join("")+'</tbody><tfoot>'+tableRow(t.total,r.total)+'</tfoot></table>';
  }
  const [,a,b,diff] = r.month;
  return headline(l.result,yen(Math.abs(diff)))+info(which(diff)) + graph(["A","B"],[a,b],yen)+
    '<h4>'+l.terms+'</h4>'+r.runs.map(([lo,hi,c])=>line(t.months+" "+range(lo,hi),which(c))).join("");
}
function getRows(name, values, r) {
  const fields=rules[name];
  const rows=[["case","type","field","value","unit","note"]];
  const add = (field,value,unit=fields.currency,note="")=>rows.push([name,"result",field,value,unit,note]);
  fields.ids.forEach((id,i)=>rows.push([name,"input",id,values[i],
    ["bedrooms","months","nights"].includes(id)?id:fields.currency,t[name].fields[i]]));
  if(name==="alghero"){
    ["move_total","five_month_total","extension_total"].forEach((s,i)=>add(s,r.totals[i]));
    add("max_extension",r.limit<0?"none":r.limit);
    add("checkout",r.nights===31?"2027-08-01":"2027-07-"+String(1+r.nights).padStart(2,"0"),"date");
  } else if(name==="lisboa"){
    add("total",r.total); add("equal",r.equal); add("margin",r.margin);
    if(r.margin>=0){
      add("a_min",r.low); add("a_max",r.high); add("b_min",r.total-r.high); add("b_max",r.total-r.low);
    }
    add("at_least_two_bedrooms",Number(r.beds>=2),"boolean");
    add("equal_split_in_budget",Number(r.fits),"boolean");
  } else if(name==="bills"){
    add("net_limit",r.limit);
    [...r.rows,r.total].forEach(([a,b,n],i)=>{
      const note = (t.cities[i]||t.total)+" · 2026-12-17";
      add("lower",a,"ads",note);add("upper",b,"ads",note);add("sample",n,"ads",note);
    });
  } else {
    for(const [month,a,b,d] of r.schedule){
      const note=t.months+" "+month;
      add("total_A",a,"JPY",note);add("total_B",b,"JPY",note);add("A_minus_B",d,"JPY",note);
    }
  }
  return rows;
}
function exportCSV(name) {
  const s=state[name];
  if(!s)return;
  const rows=getRows(name,s.values,s.r);
  const quote = v=>'"'+String(v).replaceAll('"','""')+'"';
  const data = rows.map(row=>row.map(quote).join(",")).join("\r\n")+"\r\n";
  const href=URL.createObjectURL(new Blob(["\uFEFF",data],{type:"text/csv;charset=utf-8"}));
  const el=document.createElement("a");
  el.href=href; el.download="catcasa-"+name+"-"+lang+".csv";
  document.body.append(el);el.click();el.remove();
  setTimeout(()=>URL.revokeObjectURL(href),3000);
}
function valid(name,values) {
  const q=rules[name];
  return values.length === q.ids.length &&
   values.every((v,i)=>Number.isInteger(v)&&v>=q.mins[i]&&v<=q.maxs[i]);
}
function fragment(name,selected){
  const params=new URLSearchParams();
  for (const key of selected){
    const s=state[key];
    if (!s)continue;
    params.set(key,s.values.join(","));
  }
  return "#"+name+(params.toString()?"?"+params.toString().replaceAll("%2C",","):"");
}
function editions(name){
  const changed=names.filter(k=>state[k]&&state[k].values.some((v,i)=>v!==rules[k].defs[i]));
  document.querySelectorAll("[data-lang]").forEach(a=>{
    a.href = urls[a.dataset.lang]+(changed.length || names.includes(name) ? fragment(name||changed[0],changed) : "");
  });
}
function thresholds(sec,s){
  let holder=sec.querySelector(".bands");
  if (!holder) {
    holder=document.createElement("div");
    holder.className="bands";
    sec.querySelector(".control").append(holder);
  }
  const limit=s?s.r.limit:null;
  const grid=cities[0].counts;
  const cells=grid.map(([v],i)=>{
    const below=grid[i-1]?.[0]??0, above=grid[i+1]?.[0]??Infinity;
    const keep=limit!=null&&limit>below&&limit<above;
    const n=cities.reduce((acc,x)=>acc+x.counts[i][1],0);
    const body='<span>'+cash(v)+'</span><b>'+n+'</b>';
    return keep?'<mark>'+body+'</mark>':'<div>'+body+'</div>';
  });
  holder.innerHTML='<h4>'+t.bills.thresholds+'</h4><p>'+t.bills.explain+'</p><div class="bands-list">'+cells.join("")+'</div>';
}
function refresh(name, sync=true) {
  const sec=parts[name];
  const inputs=read(name);
  const values=inputs.map(n=>/^\d+$/.test(n.value) ? n.valueAsNumber : NaN);
  const ok=valid(name,values);
  sec.querySelector(".share").hidden=true;
  sec.querySelector(".warn").hidden=ok;
  sec.querySelectorAll(".actions button").forEach(b=>b.disabled=!ok);
  inputs.forEach((n,i)=>n.setAttribute("aria-invalid",String(!n.validity.valid || !Number.isInteger(values[i]))));
  const result=sec.querySelector(".answer");
  if (ok) {
    const r = rentDecision(name,values,cities);
    state[name]={values,r};
    result.innerHTML=view(name,r);
  } else {
    state[name]=null;
    result.textContent=t.error;
  }
  if (name==="bills")thresholds(sec,state[name]);
  if (sync) editions(name);
}
function setValues(name,values) {
  read(name).forEach((n,i)=>{n.value=String(values[i]);});
  refresh(name,false);
}
function restore() {
  const raw=location.hash.slice(1);
  const [name,query] = raw.split("?",2);
  const known=names.includes(name);
  if (known && query) {
    const params=new URLSearchParams(query);
    for (const key of names){
      if(!params.has(key))continue;
      const rawNumbers=params.get(key);
      if (!/^[0-9,]{1,72}$/.test(rawNumbers)) continue;
      const values=rawNumbers.split(",").map(v=>/^\d{1,7}$/.test(v)?Number(v):NaN);
      if(valid(key,values))setValues(key,values);
    }
  }
  editions(known?name:"");
  if(known)parts[name].scrollIntoView({block:"start"});
}
for(const name of names) {
  const sec=parts[name];
  read(name).forEach(el=>el.addEventListener("input",()=>refresh(name)));
  sec.querySelector("[data-reset]").onclick=()=>{setValues(name,rules[name].defs);editions(name);};
  sec.querySelector("[data-csv]").onclick=()=>exportCSV(name);
  sec.querySelector("[data-share]").onclick=()=>{
    if(!state[name])return;
    const box=sec.querySelector(".share");
    const field=box.querySelector("input");
    box.hidden=false;field.value=url+fragment(name,[name]);
    field.focus();field.select();
  };
  refresh(name,false);
  sec.querySelector(".interactive").hidden=false;
}
const printBtn=document.querySelector("[data-print]");
printBtn.hidden=false;
printBtn.onclick=()=>window.print();
window.addEventListener("hashchange",restore);
restore();
