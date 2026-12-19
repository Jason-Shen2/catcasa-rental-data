const root = document.getElementById('cc-night');
const it = root.lang === 'it';
const by = id => root.querySelector('#'+id);
const euro = new Intl.NumberFormat(it?'it-IT':'en-IE',{style:'currency',currency:'EUR',minimumFractionDigits:0,maximumFractionDigits:2});
const rate = new Intl.NumberFormat(it?'it-IT':'en-IE',{style:'currency',currency:'EUR',minimumFractionDigits:2,maximumFractionDigits:2});
const short = new Intl.DateTimeFormat(it?'it-IT':'en-GB',{timeZone:'UTC',month:'short',day:'numeric'});
const money = x => euro.format(x / 100);
const iso = d => new Date(d*DAY).toISOString().slice(0,10);
const day = d => short.format(new Date(d*DAY));
const text = (el,v) => {el.textContent = v;};
function nights(n) {
  return n+' '+(it?(n===1?'notte':'notti'):(n===1?'night':'nights'));
}
function showError(el,s){
  if(el) el.setAttribute('aria-invalid','true');
  text(by('warning'),s);
  by('warning').hidden=false;
  by('answer').hidden=true;
}
function readInputs(){
  const q={};
  for(const e of root.querySelectorAll('input')) e.removeAttribute('aria-invalid');
  for(const name of ['arrive','leave','switchDay']){
    const input=by(name);
    q[name]=civilDay(input.value);
    if(q[name]===null) {
      showError(input,it?'Inserisci una data completa.':'Enter a complete date.');
      return null;
    }
  }
  if(q.leave<=q.arrive){
    showError(by('leave'),it?'La partenza deve essere successiva all’arrivo.':'Choose a departure after arrival.');
    return null;
  }
  for(const name of ['flat','feeA','before','after','feeB']){
    const input=by(name);
    q[name]=cents(input.value,name==='feeA'||name==='feeB');
    if(q[name]===null){
      showError(input,it?'Usa importi da zero in su, senza separatore delle migliaia e con al massimo due decimali.':'Use zero or a positive amount, up to two decimals and no thousands separator.');
      return null;
    }
  }
  return q;
}
function render(){
  const q=readInputs();
  if(!q)return;
  const current=totals(q,0);
  if(!current){
    showError(null,it?'Riduci gli importi o la durata.':'Use smaller amounts or a shorter stay.');
    return;
  }
  by('warning').hidden=true;
  by('answer').hidden=false;
  text(by('early-txt'),nights(current.early)+(it?' prima':' before'));
  text(by('late-txt'),nights(current.late)+(it?' dalla variazione':' from the switch'));
  by('early-band').style.width=(100*current.early/current.n)+'%';
  const diff=current.diff, low=diff>0?'A':'B';
  const verdict=diff===0?(it?'Stesso totale':'Same total'):(it?'Con '+low+' risparmi '+money(Math.abs(diff)):low+' costs '+money(Math.abs(diff))+' less');
  text(by('outcome'),verdict+(it?' per ':' for ')+nights(current.n));
  text(by('average'),(it?'Media a notte per il gruppo':'Average per night for the group')+' · A '+rate.format(current.a/100/current.n)+' · B '+rate.format(current.b/100/current.n));
  for(const [delta,id] of [[-1,'prev'],[0,'same'],[1,'next']]){
    const x=totals(q,delta),tr=by(id);
    tr.hidden=x===null;
    if(!x)continue;
    const span=tr.querySelector('.date');
    const label=day(x.start)+(delta<0?' (−1)':delta>0?' (+1)':'');
    text(span,label.trim());
    const button=tr.querySelector('button');
    if(button){
      const verb=delta<0?(it?'Anticipa di un giorno':'Shift one day earlier'):(it?'Posticipa di un giorno':'Shift one day later');
      button.setAttribute('aria-label',verb+', '+iso(x.start)+' – '+iso(x.stop));
      button.title=verb+' · '+iso(x.start)+' – '+iso(x.stop);
    }
    const cells=tr.querySelectorAll('td');
    text(cells[0],money(x.a));
    text(cells[1],money(x.b));
    text(cells[2],x.diff===0?(it?'Pari':'Tie'):(x.diff>0?'A ':'B ')+money(Math.abs(x.diff)));
  }
}
function shiftStay(delta){
  const q=readInputs();
  if(!q)return;
  const row=totals(q,delta);
  if(!row)return;
  by('arrive').value=iso(row.start);
  by('leave').value=iso(row.stop);
  render();
}
by('prev').querySelector('button').addEventListener('click',()=>shiftStay(-1));
by('next').querySelector('button').addEventListener('click',()=>shiftStay(1));
by('reset').addEventListener('click',()=>{for(const e of root.querySelectorAll('input'))e.value=e.defaultValue;render();});
root.addEventListener('input',render);
root.addEventListener('change',render);
render();
