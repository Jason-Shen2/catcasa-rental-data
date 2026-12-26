'use strict'
// Only preset values from this fictional case. The page reads no storage, analytics or personal data.
function plan(months, savings, fare) {
  if (!(Number.isInteger(months) && months >= 3 && months <= 12 &&
    [0, 420, 700, 1020, 1300].includes(savings) && [0, 20, 40].includes(fare))) throw new RangeError('Nicht vorgesehene Werte')
  function room(rent, moving, deposit) {
    let balance = savings
    const entries = Array.from({length:months}, (_,i) => {
      const spent = rent + (i===0 ? moving : 0) + (i<3 ? deposit/3 : 0)
      balance += 700 - spent
      return {month:i+1,spent,balance}
    })
    const minimum = entries.reduce((a,b)=>a.balance<=b.balance ? a : b)
    return {rent,entries,total:rent*months+moving,required:Math.max(0,savings-minimum.balance),
      first:entries.find(r=>r.balance<0)?.month,minimum}
  }
  return [room(485+95+30+10+fare,60,480),room(610,240,1050)]
}

if (typeof document !== 'undefined') {
  const byId = id => document.getElementById(id)
  const euro = n => new Intl.NumberFormat('de-DE').format(n)+' €'
  const controls = ['months','saved','fare'].map(byId)
  const show = (id,text) => {byId(id).textContent=text}
  const gap = (name,room) => room.first
    ? 'Bei '+name+' fehlt erstmals in Monat '+room.first+' Geld. Die größte Lücke beträgt '+euro(-room.minimum.balance)+' in Monat '+room.minimum.month+'.'
    : 'Bei '+name+' reicht das Geld jeden Monat.'
  function update(){
    const [months,savings,fare]=controls.map(input=>Number(input.value))
    const [a,b] = plan(months,savings,fare)
    const difference = a.total-b.total
    show('explain','Jeden Monat gehen 700 € ein. A kostet '+euro(a.rent)+' pro Monat, B kostet '+euro(b.rent)+'. Die Tabelle zeigt den Rest am Monatsende vor der Rückgabe der Kaution. Negative Beträge zeigen eine Lücke. Es wird kein Kredit angenommen.')
    show('decision','Für '+months+' Monate kostet A insgesamt '+euro(a.total)+' und B '+euro(b.total)+'. '+
      (difference===0 ? 'Beide Angebote kosten gleich viel.' : (difference>0?'B':'A')+' kostet '+euro(Math.abs(difference))+' weniger.'))
    show('gaps',gap('A',a)+' '+gap('B',b))
    const scale=1400
    byId('balance').style.setProperty('--saved',savings/scale*100+'%')
    document.querySelectorAll('.bar').forEach((el,i)=>{
      const required = [a,b][i].required
      el.querySelector('i').style.width=(100*required/scale)+'%'
      el.querySelector('b').textContent=euro(required)
    })
    show('bartext','Für A braucht Alex mindestens '+euro(a.required)+', für B '+euro(b.required)+'. Vorhanden sind '+euro(savings)+'.')
    const body=byId('entries')
    body.replaceChildren()
    for(let i=0;i<months;i++){
      const tr=body.insertRow()
      const th=document.createElement('th')
      th.scope='row'
      th.textContent=String(i+1)
      tr.append(th)
      for(const value of [a.entries[i].spent,a.entries[i].balance,b.entries[i].spent,b.entries[i].balance]){
        const td=tr.insertCell()
        td.textContent=value.toLocaleString('de-DE').replace('-','−')
        if(value<0)td.className='negative'
      }
    }
  }
  controls.forEach(el=>el.addEventListener('change',update))
  byId('reset').addEventListener('click',()=>{
    controls.forEach(el=>{el.value=el.querySelector('[selected]').value})
    update()
  })
  update()
  document.querySelector('.settings').hidden=false
  byId('balance').hidden=false
}
