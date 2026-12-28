(() => {
  'use strict';
  const el = id => document.getElementById(id);
  const ui = JSON.parse(el('terms').textContent);
  const txt = (node, value) => { node.textContent = value; };
  const one = (n, singular, plural) => String(n) + ' ' + (n === 1 ? singular : plural);
  const feedback = button => button.parentNode.querySelector('.feedback');
  const root = document.querySelector('link[rel=canonical]').href;
  const checks = ['late', 'access', 'agent'];
  const fields = ['guests', 'nights', 'rooms', ...checks];
  const clear = () => document.querySelectorAll('.feedback').forEach(x => x.replaceChildren());
  function compose() {
    const people = Number(el('guests').value);
    const nights = Number(el('nights').value);
    const rooms = Math.min(people, Number(el('rooms').value));
    for (const opt of el('rooms').options) opt.disabled = Number(opt.value) > people;
    el('rooms').value = String(rooms);
    const msg = [
      'Buongiorno, vorrei un preventivo per ' + one(people, 'persona', 'persone') +
        ' e ' + one(nights, 'notte', 'notti') + '.',
      (people === 1 ? 'Cerco' : 'Cerchiamo') + ' un alloggio con almeno ' +
        one(rooms, 'camera da letto', 'camere da letto') + '.',
      'Potete confermare se ' + (people === 1 ? 'avrò' : 'avremo') +
        ' l’intero alloggio e indicare quanti letti ci sono in ciascuna camera?',
      'Quanto costa in totale il soggiorno, comprese le spese obbligatorie?',
      'Potete indicare a parte la cauzione rimborsabile?',
    ];
    if (el('late').checked) msg.push('Fino a che ora si possono ritirare le chiavi? Ci sono supplementi per l’arrivo in tarda serata?');
    if (el('access').checked) msg.push('Si arriva dalla strada alla camera senza fare gradini?');
    if (el('agent').checked) msg.push('Chi gestisce la prenotazione, il proprietario o un intermediario? Ci sono commissioni?');
    msg.push('Grazie.');
    txt(el('draft'), msg.join(' '));
    clear();
  }
  async function copy(button, value) {
    const box = feedback(button);
    clear();
    try {
      if (!navigator.clipboard || !navigator.clipboard.writeText) throw new Error('clipboard unavailable');
      await navigator.clipboard.writeText(value);
      const message = button.dataset.copy === 'draft' ?
        ui.copiedText : ui.copied;
      txt(box, message);
    } catch (_) {
      const label = document.createElement('label');
      const input = document.createElement('textarea');
      input.value = value;
      input.readOnly = true;
      input.rows = button.dataset.copy === 'draft' ? 6 : 2;
      if (button.dataset.copy === 'draft') input.lang = 'it';
      label.append(ui.manual, input);
      box.replaceChildren(label);
      input.focus();
      input.select();
    }
  }
  for (const id of fields) el(id).addEventListener('change', compose);
  compose();
  const draftCopy = document.querySelector('[data-copy=draft]');
  draftCopy.addEventListener('click', () => copy(draftCopy, el('draft').textContent));
  draftCopy.hidden = false;
  el('fields').hidden = false;
  document.querySelector('[data-private]').hidden = false;

  const dataset = window.CatCasaStays;
  if (!dataset || Object.keys(dataset.towns || {}).length !== 7896 || !dataset.areas || !dataset.aliases) {
    txt(el('info'), ui.error);
    return;
  }
  const {towns, areas, aliases} = dataset;
  const pair = [ui.left, ui.right];
  const buttons = Array.from(document.querySelectorAll('[data-switch]'));
  const locales = Array.from(document.querySelectorAll('nav a')).map(a => [a,a.href]);
  const decimal = ['zh-Hans','ja','en'].includes(ui.lang) ? '.' : ',';
  const group = decimal === '.' ? ',' : ui.lang === 'fr' ? '\u202f' : ui.lang === 'pt-PT' ? '\u00a0' : '.';
  const unit = ['fr','de','es'].includes(ui.lang) ? '\u00a0%' : '%';
  const integer = n => n === null ? '—' : String(n).replace(/\B(?=(\d{3})+(?!\d))/g, group);
  const normalize = s => s.normalize('NFKD').toLowerCase().replace(/[\u0300-\u036f]/g, '').replace(/[.’' \-\/()]+/g,' ').trim();
  const area = k => areas[k.slice(0,3)];
  const positions = Object.keys(towns).map(k => ({
    k, name:normalize(towns[k][0]), full:normalize(towns[k][0]+' '+area(k)+' '+k+' '+(aliases[k]||'')),
    aliases:normalize(aliases[k]||'').split(' '),
  }));
  const examples = ['074012','059009','059014','058091','015146','027042','090003','008055','037006','013075','017179','063049'];
  const valid = k => typeof k === 'string' && /^\d{6}$/.test(k) && Object.hasOwn(towns,k);
  const fragment = () => '#a='+pair[0]+'&b='+pair[1];
  function chart(node, a, b) {
    const permille = a === null || b === null || b === 0 ? null : Math.floor((2000*a+b)/(2*b));
    txt(node.querySelector('strong'), permille === null ? '—' : Math.floor(permille/10) + decimal + (permille%10) + unit);
    txt(node.querySelector('dd span'), integer(a)+' / '+integer(b));
    node.querySelector('i b').style.width = (permille === null ? 0 : permille/10)+'%';
    node.querySelector('i').hidden = permille === null;
  }
  function render(isLinked) {
    for (const [i, side] of ['a','b'].entries()) {
      const code=pair[i];
      const [name,h,a,b,t]=towns[code];
      const box=el('place-'+side);
      txt(box.querySelector('.loc span'),area(code));
      txt(box.querySelector('.loc span:last-child'),code);
      txt(box.querySelector('h3'),name);
      box.querySelector('button').setAttribute('aria-label',ui.find+' · '+name);
      chart(box.querySelector('.est'),h,a);
      chart(box.querySelector('.bed'),b,t);
      const hint = box.querySelector('.caution');
      txt(hint, h===null ? ui.mark : h<10 ? ui.small : '');
      hint.hidden = !hint.textContent;
    }
    for (const [a,href] of locales) a.href=href+(isLinked ? fragment() : '');
    clear();
  }
  function announce() {
    txt(el('info'),pair.map(k=>towns[k][0]+' · '+area(k)).join(' / '));
  }
  const search=el('search');
  const finder=el('finder');
  const list=el('suggestions');
  let side=-1;
  function dismiss(focus) {
    const old=side;
    side=-1;
    for(const btn of buttons)btn.setAttribute('aria-expanded','false');
    finder.hidden=true;
    search.value='';
    list.replaceChildren();
    if (focus && old>=0) buttons[old].focus();
  }
  function sync(a,b,isLinked) {
    if (!valid(a)||!valid(b)||a===b) return;
    pair[0]=a;
    pair[1]=b;
    try { history.replaceState(null, '', location.pathname+location.search+(isLinked ? fragment() : '#compare')); }
    catch (_) { /* Local print copies may not allow History API writes. */ }
    render(isLinked);
    announce();
  }
  function choose(k) {
    if (side===-1||!valid(k)) return;
    if (k===pair[1-side]) {txt(el('count'),ui.missingPair);return;}
    pair[side]=k;
    dismiss(true);
    sync(pair[0],pair[1],true);
  }
  function find() {
    const term=normalize(search.value);
    const tokens=term.split(/\s+/);
    let matches;
    if(!term) matches=[...new Set([...pair,...examples])];
    else {
      const rank=o=>o.k===term || o.name===term ? 0 : o.aliases.includes(term) ? 1 :
        o.name.startsWith(term)||o.k.startsWith(term) ? 2 : o.name.includes(term) ? 3 : 4;
      matches=positions.filter(o=>tokens.every(q=>o.full.includes(q)))
        .sort((a,b)=>rank(a)-rank(b)||a.name.localeCompare(b.name,'it')||a.k.localeCompare(b.k)).map(o=>o.k);
    }
    const short=matches.slice(0,12);
    txt(el('count'),!matches.length ? ui.none : term ?
      ui.commonCount+' · '+integer(short.length)+' / '+integer(matches.length) : '');
    list.replaceChildren(...short.map(k=>{
      const btn=document.createElement('button');
      btn.type='button';
      btn.dataset.code=k;
      const label=document.createElement('strong');
      const areaName=document.createElement('small');
      txt(label,towns[k][0]);
      txt(areaName,area(k)+' · '+k);
      btn.append(label,areaName);
      btn.addEventListener('click',()=>choose(k));
      return btn;
    }));
  }
  function open(index) {
    if(side===index) return dismiss(true);
    dismiss(false);
    side=index;
    buttons[side].setAttribute('aria-expanded','true');
    txt(finder.querySelector('label'),ui.label+' · '+towns[pair[side]][0]);
    finder.hidden=false;
    find();
    search.focus();
  }
  buttons.forEach((button,index)=>{
    button.addEventListener('click',()=>open(index));
    button.hidden=false;
  });
  el('exit').addEventListener('click',()=>dismiss(true));
  search.addEventListener('input',find);
  finder.addEventListener('keydown',e=>{
    if (e.isComposing) return;
    if (e.key==='Escape') {e.preventDefault();dismiss(true);return;}
    const results=Array.from(list.children);
    const i=results.indexOf(e.target);
    if(e.target!==search && i===-1)return;
    if(e.key==='Enter'&&e.target===search&&results.length===1) {
      e.preventDefault();choose(results[0].dataset.code);
    } else if (e.key==='ArrowDown' && results.length) {
      e.preventDefault();results[Math.min(i+1,results.length-1)].focus();
    } else if(e.key==='ArrowUp' && i>=0) {
      e.preventDefault();(i ? results[i-1] : search).focus();
    }
  });
  el('reset').addEventListener('click',()=>{dismiss(false);sync(ui.left,ui.right,false);});
  el('print').addEventListener('click',()=>window.print());
  const share=document.querySelector('[data-copy=pair]');
  share.addEventListener('click',()=>copy(share,root+fragment()));
  el('actions').hidden=false;
  function restore() {
    if (!location.hash || location.hash==='#compare') {
      render(pair[0]!==ui.left || pair[1]!==ui.right);
      return;
    }
    if(!location.hash.includes('='))return;
    const picked=/^#a=(\d{6})&b=(\d{6})$/.exec(location.hash);
    dismiss(false);
    if (!picked || !valid(picked[1]) || !valid(picked[2]) || picked[1]===picked[2]) {
      pair[0]=ui.left;pair[1]=ui.right;render(false);
      txt(el('info'),ui.invalid);
      return;
    }
    pair[0]=picked[1];pair[1]=picked[2];
    render(true);
    txt(el('info'),'');
    if(typeof el('compare').scrollIntoView==='function')el('compare').scrollIntoView();
  }
  render(false);
  restore();
  window.addEventListener('hashchange', restore);
})();
