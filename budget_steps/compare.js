(() => {
  'use strict';
  const el = (id) => document.getElementById(id);
  const {series, names, labels: w, sample, tag, lang, base} = JSON.parse(el('values').textContent);
  const kind = el('kind'), from = el('lo'), to = el('hi'), area = el('k');
  const owns = (o, key) => Object.prototype.hasOwnProperty.call(o, key);
  const caps = (jp) => Array.from({length: jp ? 11 : 18}, (_, i) => (i + 3) * (jp ? 10000 : 100));
  const steps = (key) => caps(series[key].cc === 'JP');
  const categories = (k) => Object.keys(series[k].values).filter(x => x !== 'all');
  function number(n) {
    if (tag === 'es' && n < 10000) return String(n);
    const sep = ['it','id','nl','de','es'].includes(tag) ? '.' : ['fr','pt'].includes(tag) ? '\u202f' : ',';
    return String(n).replace(/\B(?=(\d{3})+(?!\d))/g, sep);
  }
  function amount(key, price) {
    const n = number(price);
    if (series[key].cc === 'JP') {
      const s={ja:'円', ko:'엔', zh:' 日元', 'zh-hant':' 日圓'};
      return s[tag] ? n + s[tag] : '¥' + n;
    }
    return ['fr','pt','it','de','es'].includes(tag) ? n + '\u00a0€' : (tag === 'nl'||tag === 'id') ? '€\u00a0' + n : '€' + n;
  }
  function link(key, cap, category) {
    const q=new URLSearchParams({term:'long',max:String(cap)});
    if (category !== 'all') {
      if (series[key].cc === 'JP') q.set('query', {room:'個室','shared-room':'相部屋',furnished:'furnished apartment'}[category]);
      else q.set('types',category === 'apartment' ? 'one-bedroom,multi-bedroom' : category);
    }
    q.set('lang',lang);
    const path = key === 'milan' ? '/explore' : key === 'paris' ? '/paris' : '/cities/' + key;
    return 'https://catcasa.io' + path + '?' + q;
  }
  function defaultGoal(key) {
    return series[key].cc==='JP' ? [key,60000,70000,'room'] : [key,700,800,'room'];
  }
  function resolve(hash) {
    const signal = /^#([a-z0-9-]{1,64})\/([1-9]\d{2,5})\/([1-9]\d{2,5})\/([a-z-]{1,14})$/.exec(hash);
    if (!signal) return null;
    const [,key,a,b,g] = signal;
    if (!owns(series,key) || !owns(series[key].values,g)) return null;
    const options = steps(key);
    if (Number(a)>=Number(b)||!options.includes(Number(a))||!options.includes(Number(b))) return null;
    return [key,Number(a),Number(b),g];
  }
  let current=[...sample,'room'];
  let nextCap;
  const put=(id,value)=>{el(id).textContent=String(value)};
  const element=(tag,text) => {
    const n=document.createElement(tag);
    if (text!==undefined) n.textContent=text;
    return n;
  };
  function select(control, list, value, label) {
    if (control.length!==list.length || list.some((v,i)=>control.options[i].value!==String(v))) {
      control.replaceChildren(...list.map(v => {
        const n=element('option',label(v));
        n.value=v;
        return n;
      }));
    }
    control.value=value;
  }
  function makeRows(key,v,q,kinds,lo,hi) {
    const headings = element('thead'), header = element('tr'), body = element('tbody');
    for (const t of ['range',...kinds,'total']) {
      const th=element('th',w[t]);
      th.scope='col';
      header.append(th);
    }
    headings.append(header);
    [...q,null].forEach((cap,j) => {
      const tr=element('tr');
      if (cap===lo) tr.dataset.match='low';
      if (cap===hi) tr.dataset.match='high';
      const th=element('th',cap===null ? w.anyPrice : amount(key,cap));
      th.scope='row';
      tr.append(th);
      for (const g of [...kinds,'all']) tr.append(element('td',number(v[g][j])));
      body.append(tr);
    });
    el('counts').replaceChildren(headings,body);
  }
  function update(state,replace) {
    const [key,lo,hi,g]=state;
    const {cc,values:v}=series[key], q=steps(key), kinds=categories(key);
    const i=q.indexOf(lo), j=q.indexOf(hi);
    const p=n=>amount(key,n), add=a=>v[a][j]-v[a][i];
    const increase=q.findIndex((_,m)=>m>j && v[g][m]>v[g][j]);
    current=state;
    area.value=key;
    select(kind,['all',...kinds],g,k=>w[k]);
    select(from,q.slice(0,-1),lo,p);
    select(to,q.slice(1),hi,p);
    put('where',names[key]);
    put('place',names[key]);
    put('type',w[g]);
    put('before-cap',p(lo));
    put('after-cap',p(hi));
    put('difference-cap','+'+p(hi-lo));
    put('before',number(v[g][i]));
    put('after',number(v[g][j]));
    put('difference',number(add(g)));
    put('added','+'+number(add('all')));
    el('mix').replaceChildren(...kinds.map((type,r) => {
      el('stack').style.setProperty('--p'+r,(100*add(type)/Math.max(1,add('all'))).toFixed(7)+'%');
      const li=element('li'), icon=element('i');
      icon.setAttribute('aria-hidden','true');
      li.append(icon,element('span',w[type]),element('b','+'+number(add(type))));
      return li;
    }));
    nextCap=q[increase];
    el('step').hidden=increase<0;
    const total=v[g][q.length];
    put('answer',increase>=0
      ? w.next.replace('{cap}',p(nextCap)).replace('{n}',number(v[g][increase]-v[g][j]))
      : !total ? w.noData : total>v[g][q.length-1] ? w.overflow : w.noHigher);
    put('scope',cc==='JP' ? w.japan : w.europe);
    const valid=v[g][j]>0;
    const first=el('find'), second=el('any');
    first.hidden=!valid;
    if (valid) first.href=link(key,hi,g);
    else first.removeAttribute('href');
    put('find-value',p(hi));
    const fallback = !v.all[j];
    second.hidden=valid && g==='all';
    if (second.hidden) second.removeAttribute('href');
    else {
      const u=new URL(link(key,hi,'all'));
      if (fallback) u.searchParams.delete('max');
      second.href=u.href;
    }
    second.querySelector('span').textContent=fallback ? w.forAll : w.all;
    put('all-n',number(fallback ? v.all[q.length] : v.all[j]));
    makeRows(key,v,q,kinds,lo,hi);
    put('feedback','');
    el('manual').hidden=true;
    el('manual').value='';
    const fragment='#'+state.join('/');
    document.querySelectorAll('#languages a').forEach(node=>node.hash=fragment);
    if (replace && location.hash!==fragment) {
      try { history.replaceState(null,'',fragment); } catch { /* Copy still uses the canonical link. */ }
    }
  }
  function reveal() {
    const target=el('compare');
    target.focus({preventScroll:true});
    target.scrollIntoView?.({block:'start'});
  }
  for(const control of [area,kind,from,to]) control.addEventListener('change',()=>{
    const key=area.value,opts=steps(key);
    let lo=Number(from.value),hi=Number(to.value),g=kind.value;
    if (!opts.includes(lo)||!opts.includes(hi)) [,lo,hi]=defaultGoal(key);
    if (!owns(series[key].values,g)) g='room';
    if (lo>=hi) {
      if (control===from) hi=opts[opts.indexOf(lo)+1];
      else lo=opts[opts.indexOf(hi)-1];
    }
    update([key,lo,hi,g],true);
  });
  el('reset').addEventListener('click',()=>update([...sample,'room'],true));
  el('step').addEventListener('click',()=>{
    if (nextCap===undefined) return;
    update([current[0],current[2],nextCap,current[3]],true);
    if(el('step').hidden) to.focus({preventScroll:true});
  });
  el('share').addEventListener('click',async()=>{
    const state=current;
    const url=base+'#'+state.join('/');
    try {
      await navigator.clipboard.writeText(url);
      if(current!==state)return;
      put('feedback',w.copied);
      el('manual').hidden=true;
    } catch {
      if(current!==state)return;
      const box=el('manual');
      box.value=url;
      box.hidden=false;
      box.select();
      put('feedback',w.manual);
    }
  });
  el('print').addEventListener('click',()=>window.print());
  for(const node of document.querySelectorAll('[data-key]')) {
    const a=element('a',node.textContent);
    a.dataset.pick=node.dataset.key;
    node.replaceWith(a);
    const state=defaultGoal(a.dataset.pick);
    a.href='#'+state.join('/');
    a.addEventListener('click',e=>{
      if(e.ctrlKey||e.metaKey||e.shiftKey||e.altKey||e.button!==0)return;
      e.preventDefault();
      update(state,true);
      reveal();
    });
  }
  window.addEventListener('hashchange',()=>{
    const state=resolve(location.hash);
    if(state) {update(state,false);reveal()}
  });
  const start=resolve(location.hash);
  update(start || current,false);
  el('controls').hidden=false;
  document.querySelectorAll('[data-js]').forEach(n=>n.hidden=false);
  if(start) reveal();
})();
