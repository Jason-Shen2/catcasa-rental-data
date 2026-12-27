/* Frozen aggregates only. Read settings from four exact fragment keys, never from a remote service. */
(() => {
  'use strict';
  const el = key => document.getElementById(key);
  const {lang,lines,texts:t,cases} = JSON.parse(el('data').textContent);
  const indexOf = code => lines.findIndex(line => line[0] === code);
  const line = i => lines[i][0] + ' · ' + lines[i][2];
  const fields = ['a','b','rent','walk'];
  const defaults = ['Y','F','80000','10'];
  const values = () => fields.map(key => el(key).value);
  const option = name => el(name).selectedOptions[0].textContent;
  const cells = lines.map(([code]) => document.querySelector('tbody tr[data-code="'+code+'"]'));
  const versions = Array.from(document.querySelectorAll('nav a.lang'));
  const valid = fields.map(key => new Set(Array.from(el(key).options, o => o.value)));
  const max = n => n === null ? 'any' : String(n);
  const params = () => new URLSearchParams(fields.map(key => [key,el(key).value])).toString();
  let expanded = false;
  let last = defaults;
  let storedURL = '';
  function readURL() {
    const query = new URLSearchParams(location.hash.slice(1));
    if ([...query].length !== fields.length) return null;
    const state = fields.map(key => query.get(key));
    return state.every((v,i) => valid[i].has(v)) && state[0] !== state[1] ? state : null;
  }
  function jump() {
    el('compare').focus({preventScroll:true});
    el('compare').scrollIntoView({block:'start'});
  }
  function search(caseData, indices) {
    const url = new URL('https://catcasa.io/cities/tokyo');
    const p = url.searchParams;
    p.set('term','long');
    p.set('query','furnished apartment');
    if (indices.length) p.set('lines',indices.map(i => lines[i][1]).join(','));
    if (caseData.max) p.set('max',caseData.max);
    if (caseData.walk) p.set('stationWalk',caseData.walk);
    p.set('lang',lang);
    return url.href;
  }
  function drawRows(matrix,a,b) {
    const rows = cells.map((row,i) => ({
      i,row,ads:matrix[i][i],common:matrix[a][i],extra:matrix[i][i]-matrix[a][i]
    })).sort((x,y) => Number(y.i===a)-Number(x.i===a) || y.extra-x.extra || y.ads-x.ads || x.i-y.i);
    const body = document.querySelector('tbody');
    rows.forEach(({i,row,ads,common,extra},rank) => {
      row.hidden = !expanded && rank >= 7 && i !== b;
      row.className = i===a ? 'base' : i===b ? 'chosen' : '';
      const [label,total,shared,added] = row.cells;
      label.querySelector('small').textContent = i===a ? t.ref : (i===b ? t.selected : '');
      label.querySelector('button').disabled = i===a || i===b;
      total.textContent = ads;
      shared.textContent = common;
      added.textContent = '+' + extra;
      body.appendChild(row);
    });
    el('reveal').hidden = false;
    el('reveal').textContent = expanded ? t.back : t.mask;
    el('reveal').setAttribute('aria-expanded',String(expanded));
  }
  function paint(next, write=true) {
    fields.forEach((key,i) => { el(key).value = next[i]; });
    last = next;
    const [a,b] = next.slice(0,2).map(indexOf);
    const s = cases.find(x => max(x.max)===next[2] && max(x.walk)===next[3]);
    const m = s.counts;
    const x=m[a][a], y=m[b][b], shared=m[a][b], total=x+y-shared;
    const limits = option('rent') + ' · ' + option('walk');
    const results = {
      limits, nameA:line(a), nameB:line(b), onlyA:x-shared, both:shared, onlyB:y-shared,
      union:total, new:'+'+(y-shared), math:x+' + '+y+' − '+shared+' = '+total,
      caption:line(a)+' · '+limits, details:s.all, coverage:s.accessKnown, mentioned:s.represented
    };
    for (const [key,value] of Object.entries(results)) el(key).textContent=value;
    document.querySelectorAll('.strip i').forEach((part,i) => {
      const n=[x-shared,shared,y-shared][i];
      part.style.width = (total ? n*100/total : 0) + '%';
    });
    el('empty').hidden = total!==0;
    [['live',total,[a,b]],['liveA',x,[a]],['liveB',y,[b]]].forEach(([id,n,group]) => {
      el(id).hidden = n===0;
      if (n) el(id).href=search(s,group);
      else el(id).removeAttribute('href');
    });
    el('liveA').textContent=t.liveFirst+' · '+line(a);
    el('liveB').textContent=t.liveSecond+' · '+line(b);
    el('wide').href=search(s.all?s:{},[]);
    el('wide').textContent=s.all?t.liveAll:t.noCity;
    drawRows(m,a,b);
    storedURL = document.querySelector('link[rel="canonical"]').href+'#'+params();
    versions.forEach(link => { link.hash=params(); });
    el('status').textContent='';
    el('fallback').value='';
    el('fallback').parentElement.hidden=true;
    if (write) {
      try { history.replaceState(null,'','#'+params()); } catch (_) { /* file: previews still work */ }
    }
  }
  for (const row of cells) {
    const name = row.querySelector('.station');
    const button = document.createElement('button');
    button.type='button';
    button.textContent=name.textContent;
    button.setAttribute('aria-label', t.choose + ' ' + name.textContent);
    button.addEventListener('click', () => {
      paint([el('a').value,row.dataset.code,el('rent').value,el('walk').value]);
      jump();
    });
    name.replaceWith(button);
  }
  for (const key of fields) el(key).addEventListener('change', () => {
    const data = values();
    if (data[0]===data[1]) {
      const other=key==='a'?1:0;
      data[other]=last[1-other];
    }
    paint(data);
  });
  el('swap').addEventListener('click', () => paint([last[1],last[0],...last.slice(2)]));
  el('reset').addEventListener('click', () => { expanded=false; paint(defaults); });
  for (const button of document.querySelectorAll('[data-pair]')) {
    button.addEventListener('click', () => {
      paint([...button.dataset.pair.split(','),'80000','10']);
      if (button.closest('#campus')) jump();
    });
  }
  el('reveal').addEventListener('click', () => {
    expanded=!expanded;
    const caseData=cases.find(x=>max(x.max)===last[2] && max(x.walk)===last[3]);
    drawRows(caseData.counts,indexOf(last[0]),indexOf(last[1]));
    if (!expanded) el('routes').scrollIntoView({block:'start'});
  });
  el('share').addEventListener('click', async () => {
    const url = storedURL;
    try {
      await navigator.clipboard.writeText(url);
      if (storedURL===url) el('status').textContent=t.done;
    } catch (_) {
      if (storedURL!==url) return;
      el('fallback').parentElement.hidden=false;
      el('fallback').value=url;
      el('fallback').select();
    }
  });
  el('print').addEventListener('click', () => window.print());
  window.addEventListener('hashchange',() => {
    const data=readURL();
    if (data) { paint(data,false); jump(); }
  });
  const initial=readURL();
  paint(initial || defaults,false);
  document.querySelectorAll('.js-only').forEach(x=>{x.hidden=false;});
  el('fallbackText').hidden=true;
  if (initial) requestAnimationFrame(() => el('compare').scrollIntoView({block:'start'}));
})();
