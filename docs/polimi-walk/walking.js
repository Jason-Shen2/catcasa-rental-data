(() => {
  "use strict"
  const by = id => document.getElementById(id)
  const read = id => JSON.parse(by(id).textContent)
  const data=read('dataset'),t=read('labels')
  const allowed = (el,val) => Array.from(el.options).some(o => o.value === val)
  const shortNames = {bovisa:'Milano Bovisa',villapizzone:'Villapizzone',dergano:'Dergano M3',piola:'Piola M2',lambrate:'Lambrate M2'}
  const door=by('door'), station=by('station'), node=by('node'), time=by('time'), cap=by('cap')
  let back=false,shareTimer=0,locationTimer=0,active=''
  const select = (element, value, fallback=0) => {
    if(allowed(element,value)) element.value=value
    else element.selectedIndex=fallback
  }
  function setStation(preferred) {
    const here=data.doors[door.value]
    station.replaceChildren(...Object.keys(here.routes).map(id => new Option(data.stations[id],id)))
    select(station,preferred)
  }
  const clockTime = s => (t.pointTime || '{m} min {s} s').replace('{m}', Math.floor(s/60)).replace('{s}', s%60)
  function setNode(preferred) {
    const choices=data.doors[door.value].routes[station.value]
    node.replaceChildren(...choices.map((v,i)=>new Option(t.point+' '+(i+1)+' · '+(back?v[3]:v[1])+' m · '+clockTime(back?v[4]:v[2]),v[0])))
    select(node,preferred)
  }
  function draw() {
    const here=data.doors[door.value], zone=here.zone
    const row=here.routes[station.value].find(p=>p[0]===node.value)
    const [id,outMetres,outSeconds,inMetres,inSeconds,point,there,home]=row
    const [w,h]=data.scenes[zone], line=back?home:there
    const pts=line.slice(1).split(" ").map(p=>p.split(",").map(Number)).concat([point,here.point])
    const xs=pts.map(p=>p[0]),ys=pts.map(p=>p[1])
    const x0=Math.min(...xs),x1=Math.max(...xs),y0=Math.min(...ys),y1=Math.max(...ys)
    // North up. Fit the full geometry and both labels, keeping the scale bar in metres.
    const ratio=w/h
    const width=Math.min(w,Math.max(900,(x1-x0)*1.38,(y1-y0)*ratio*1.66))
    const height=width/ratio
    const bound=(v,lo,hi)=>Math.min(hi,Math.max(lo,v))
    const left=bound((x0+x1-width)/2,0,w-width), top=bound((y0+y1-height)/2,0,h-height)
    const diagram=by('diagram')
    diagram.setAttribute("viewBox",[left,top,width,height].join(" "))
    diagram.style.aspectRatio=w+' / '+h
    const street=by('street')
    street.setAttribute("href",zone+'.svg')
    street.setAttribute("width",w)
    street.setAttribute("height",h)
    diagram.setAttribute("aria-label",t.mapAlt.replace('{s}',data.stations[station.value]).replace('{d}',here.label))
    const compact = diagram.clientWidth<460, scale=compact?width/360:width/635
    for(const [path,weight] of [['walkpath',4.8],['whitepath',9]]) {
      by(path).setAttribute('d',line)
      by(path).setAttribute('stroke-width',scale*weight)
    }
    const dw=diagram.getBoundingClientRect().width, dh=diagram.getBoundingClientRect().height
    const anchors=[point,here.point].map(([x,y])=>[(x-left)/width*dw,(y-top)/height*dh])
    const occupied=[]
    function place(mark,label,index,name) {
      const coords=[point,here.point][index]
      by(mark).setAttribute('transform','translate('+coords.join(" ")+') scale('+(scale*.26)+')')
      const tag=by(label)
      tag.textContent=name
      const [x,y]=anchors[index]
      const tw=tag.offsetWidth, th=tag.offsetHeight, pad=12
      const below=y>=anchors[1-index][1]
      const up=[x-tw/2,y-th-pad], down=[x-tw/2,y+pad]
      const positions=[below?down:up, below?up:down,[x+pad,y-th/2],[x-tw-pad,y-th/2],
        [x-tw-pad,y+pad],[x+pad,y+pad],[x-tw-pad,y-th-pad],[x+pad,y-th-pad]]
      let best, score=Infinity
      for(let p=0;p<positions.length;p++){
        const [ax,ay]=positions[p]
        const u=bound(ax,4,dw-tw-4), v=bound(ay,4,dh-th-4)
        let cost=p+Math.abs(ax-u)*.02+Math.abs(ay-v)*.18
        for(const [a,b] of anchors)if(a>u-10&&a<u+tw+10&&b>v-10&&b<v+th+10)cost+=200
        for(const [a,b,c,d] of occupied)if(u<a+c+4&&v<b+d+4&&u+tw+4>a&&v+th+4>b)cost+=500
        for(const [mx,my] of pts){
          const px=(mx-left)/width*dw,py=(my-top)/height*dh
          if(px>u-3&&px<u+tw+3&&py>v-3&&py<v+th+3)cost+=2
        }
        if(cost<score){score=cost;best=[u,v,tw,th]}
      }
      occupied.push(best)
      tag.style.transform='none'
      tag.style.left=best[0]+'px'
      tag.style.top=best[1]+'px'
    }
    place('baseMark','sta-label',0,shortNames[station.value])
    place('addrMark','gate-label',1,here.short)
    const bar=width>=1600?200:100
    by('metres').textContent=bar+' m'
    by('metres').parentNode.style.width=(bar*100/width)+'%'
    by('source').href='https://www.openstreetmap.org/node/'+id
    by('summary').textContent=back?t.back:t.go
    by('duration').textContent=clockTime(back?inSeconds:outSeconds)
    by('distance').textContent=(back?inMetres:outMetres)+' m'
    by('forward').setAttribute('aria-pressed',String(!back))
    by('return').setAttribute('aria-pressed',String(back))
  }
  function totals(){
    const key=cap.value+'-'+time.value
    for(const tr of document.querySelectorAll('[data-gate]')){
      const code=tr.dataset.gate
      const [total,met,close,local,localMet]=data.rooms[key][code]
      tr.cells[1].textContent=local===null?'—':localMet+' / '+local
      tr.cells[2].textContent=met+' / '+total
      tr.cells[3].textContent=close
      tr.classList.toggle('current',code===door.value)
    }
    for(const tr of document.querySelectorAll('[data-pair]')){
      const [both,one]=data.pairs[key][tr.dataset.pair]
      tr.cells[1].textContent=both
      tr.cells[2].textContent=one
    }
  }
  function apply(save=true) {
    const args=new URLSearchParams({gate:door.value,station:station.value,point:node.value,way:back?'back':'go',cap:cap.value,min:time.value})
    const hash='#'+args.toString()
    clearTimeout(locationTimer)
    if(save && location.hash!==hash){
      locationTimer=setTimeout(()=>{try{history.replaceState(null,'',hash)}catch{}},100)
    }
    active=location.href.split('#')[0]+hash
    for (const link of document.querySelectorAll('#locale a')) link.href=link.href.split('#')[0]+hash
    by('copy').textContent=t.share
    by('shareFallback').hidden=true
    draw()
    totals()
  }
  function init(){
    const value=new URLSearchParams(location.hash.slice(1))
    select(door,value.get('gate'))
    back=value.get('way')==='back'
    setStation(value.get('station'))
    setNode(value.get('point'))
    select(cap,value.get('cap'),cap.options.length-1)
    select(time,value.get('min'),2)
    apply(false)
  }
  door.addEventListener('change',()=>{setStation(station.value);setNode(node.value);apply()})
  station.addEventListener('change',()=>{setNode(null);apply()})
  for(const sel of [cap,time,node])sel.addEventListener('change',()=>apply())
  for(const dir of ['forward','return'])by(dir).addEventListener('click',()=>{back=dir==='return';setNode(node.value);apply()})
  by('copy').addEventListener('click',async()=>{
    const current=active
    try{
      await navigator.clipboard.writeText(current)
      if(active!==current)return
      clearTimeout(shareTimer)
      by('copy').textContent=t.copied
      shareTimer=setTimeout(()=>{by('copy').textContent=t.share},2200)
    }catch{
      by('shareFallback').hidden=false
      by('shareLink').value=active
      by('shareLink').select()
    }
  })
  by('print').addEventListener('click',()=>window.print())
  window.addEventListener('hashchange',init)
  window.addEventListener('resize',draw)
  window.addEventListener('beforeprint',draw)
  window.addEventListener('afterprint',draw)
  init()
  by('print').hidden=false
  by('copy').hidden=false
})()
