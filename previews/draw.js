/* The charts are drawn locally. No web fonts, remote images or trackers. */
"use strict";
const W = 1200, H = 630;
const LOCALES = {en:"en-US",de:"de-DE",it:"it-IT",es:"es-ES",pt:"pt-PT",fr:"fr-FR",zh:"zh-CN",ja:"ja-JP"};
const TYPO = {zh:'"PingFang SC", "Noto Sans CJK SC", "Microsoft YaHei"', ja:'"Hiragino Sans", "Noto Sans CJK JP", Meiryo'};
const ink = "#12332f", slate = "#345351", evergreen = "#004943", aqua = "#a9ead8";
const green = "#00675d", apricot = "#ffbf85", paper = "#faf9f3", cream = "#f8f5ec";
function showNumber(item, row) {
  const [, value, outOf] = row;
  if (outOf != null) return value + " / " + outOf;
  const nf = new Intl.NumberFormat(LOCALES[item.lang], {maximumFractionDigits: 2});
  const s = nf.format(value);
  if (item.unit === "€") return ["en","zh"].includes(item.lang) ? "€" + s : s + " €";
  return s + item.unit;
}
function drawChart(canvas, item) {
  canvas.width = W;
  canvas.height = H;
  const ctx = canvas.getContext("2d",{alpha:false});
  const cjk = TYPO[item.lang];
  const font = (size, weight=500, family='"Helvetica Neue", Arial') => {
    ctx.font = weight + " " + size + "px " + family + (cjk ? ", " + cjk : "") + ", sans-serif";
    ctx.textAlign = "left";
    ctx.textBaseline = "alphabetic";
  };
  const box = (x,y,w,h,c) => {ctx.fillStyle=c;ctx.fillRect(x,y,w,h)};
  const boxes=[], errors=[], widths=[];
  const measure = s => ctx.measureText(s).width;
  function word(s,x,y,color,zone,maxWidth,align="left"){
    ctx.fillStyle=color;ctx.textAlign=align;
    const met=ctx.measureText(s);
    const b=[x-met.actualBoundingBoxLeft,y-met.actualBoundingBoxAscent,x+met.actualBoundingBoxRight,y+met.actualBoundingBoxDescent,zone];
    if (b[0]<26 || b[2]>W-26 || b[1]<22 || b[3]>H-22 || met.width>maxWidth+.4) errors.push([s,b,met.width,maxWidth]);
    for (const prev of boxes) {
      if (prev[0]<b[2]+1 && prev[2]+1>b[0] && prev[1]<b[3]+1 && prev[3]+1>b[1]) errors.push([prev,b]);
    }
    ctx.fillText(s,x,y);boxes.push(b);
  }
  function sizeFor(lines,maxWidth,largest,smallest,weight,family){
    let s=largest;
    for (;s>=smallest;s--){
      font(s,weight,family);
      if(lines.every(x=>measure(x)<=maxWidth))return s;
    }
    errors.push(["line too wide",lines]);return smallest;
  }
  const segments=new Intl.Segmenter(LOCALES[item.lang],{granularity:"word"});
  function wrap(content,width){
    const tokens=[];
    for(const {segment:s} of segments.segment(content)){
      if(!tokens.length){ tokens.push(s);continue; }
      const prev=tokens[tokens.length-1];
      const attach=/^\s|^[.,!?:…。，、！？％’）)]/u.test(s)
        || /[’'¥(（-]$/u.test(prev)
        || (/€$/u.test(prev) && /^\d/u.test(s))
        || (s==="€" && /\d\s*$/u.test(prev))
        || (/[\d]$/u.test(prev) && /^(円|万|件|日|条|座|间|欧元|所|か月|日元|个|分)/u.test(s))
        || (/^\d/u.test(s) && /\d\s+$/u.test(prev))
        || (!cjk && !/\s$/u.test(prev) && s!=="€");
      if(attach) tokens[tokens.length-1]+=s; else tokens.push(s);
    }
    const n=tokens.length,solution=new Array(n+1);
    solution[n]={penalty:0,lines:[]};
    for(let i=n-1;i>=0;i--){
      let row="";
      for(let j=i;j<n;j++){
        row+=tokens[j];
        const clean=row.trimEnd(),w=measure(clean);
        if(w>width)break;
        const rest=solution[j+1];
        if(!rest)continue;
        let penalty=rest.penalty+width*width+Math.pow(width-w,2)*(j===n-1 ? .74 : 1);
        if(/[，。；,.:!?]$/u.test(clean))penalty-=width*6;
        if(w<width*.28)penalty+=width*width*.24;
        if(!solution[i]||solution[i].penalty>penalty)solution[i]={penalty,lines:[clean,...rest.lines]};
      }
    }
    return solution[0]?.lines || [content];
  }
  box(0,0,W,H,paper);box(624,0,W-624,H,evergreen);
  ctx.save();ctx.translate(47,37);ctx.scale(1.38,1.38);
  ctx.fillStyle=green;
  ctx.fill(new Path2D("M4 16 20 4l16 12v19H4z"));
  ctx.lineWidth=4;ctx.strokeStyle=paper;ctx.stroke(new Path2D("M11 28v-6m9 6V14m9 14v-9"));ctx.restore();
  font(35,700);word("CatCasa",113,79,ink,"brand",240);
  const date=item.date.replaceAll("-",".");
  font(24,500);word(date,570,78,slate,"date",188,"right");
  box(53,114,517,2,"#b9cec2");
  sizeFor([item.section],517,28,20,600);
  word(item.section,53,176,green,"section",517);
  const heading=item.heading.split("\n");
  const titleSize=sizeFor(heading,522,cjk?67:71,44,700);
  const gap=Math.round(titleSize*(cjk?1.27:1.12));
  heading.forEach((s,i)=>word(s,51,254+Math.round((i-.5)*gap)+42,ink,"title",522));
  let fs=cjk?29:30,desc=[];
  for (;fs>=23;fs--){
    font(fs,cjk?500:400);
    desc=wrap(item.description,507);
    if(desc.length<=4 && desc.every(s=>measure(s)<=520))break;
  }
  if(fs<23)errors.push(["long description",desc]);
  const lead=Math.round(fs*(cjk?1.46:1.3));
  desc.forEach((s,i)=>word(s,53,449+i*lead,slate,"note",520));
  const L=678,R=1148,CW=R-L;
  const n=item.rows.length, ratios=item.rows.every(r=>r[2]!=null);
  const hi=item.unit==="%"?100:Math.max(...item.rows.map(r=>r[1]));
  const msize=sizeFor([item.metric],CW,32,22,600);
  word(item.metric,L,83,cream,"metric",CW);
  box(L,114,CW,2,"#39716b");
  const top=147,bottom=566,block=(bottom-top)/n;
  let size=n===4?39:46;
  const vals=item.rows.map(row=>showNumber(item,row));
  font(size,700);
  let maxNum=Math.max(...vals.map(measure));
  for(;size>35 && maxNum>154;){
    size--;font(size,700);maxNum=Math.max(...vals.map(measure));
  }
  const labelWidth=CW-maxNum-16;
  const labelSize=sizeFor(item.rows.map(r=>r[0]),labelWidth,29,19,500);
  for(let i=0;i<n;i++){
    const [label,value,denom]=item.rows[i],mid=Math.round(top+(i+.5)*block),base=mid-4;
    font(labelSize,500);word(label,L,base,cream,"label",labelWidth);
    font(size,700);word(vals[i],R,base,cream,"value",maxNum+.25,"right");
    const y=mid+19,h=n===4?17:25,track=denom||hi,frac=value/track;
    if(frac<0||frac>1||!isFinite(frac))errors.push(["invalid",value,track]);
    const color=i===0?apricot:aqua;
    if(ratios && denom<=28){
      const gap=4,step=(CW+gap)/denom;
      for(let j=0;j<denom;j++){
        box(Math.round(L+step*j),y,Math.round(L+step*(j+1))-Math.round(L+step*j)-gap,h,j<value?color:"#3e756e");
      }
    }else{
      box(L,y,CW,h,"#386e68");
      if(value)box(L,y,Math.round(frac*CW),h,color);
    }
    widths.push([value,track,frac]);
  }
  return {errors,boxes,widths,titleSize,fs,msize,labelSize,size,desc,vals};
}
