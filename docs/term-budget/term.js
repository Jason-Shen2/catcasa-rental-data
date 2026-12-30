// All prices stay local. Compute with exact ratios, then round each displayed number once.
(() => {
  'use strict';
  if (typeof BigInt !== 'function') return;
  const byId = id => document.getElementById(id);
  const model = JSON.parse(byId('data').textContent);
  const {rows, ui, rates, canonical, defaults, numbers} = model;
  const names = Object.keys(defaults);
  const sides = ['a', 'b'];
  const types = new Set(rows.map(r => r.type));
  const index = new Map(rows.map(r => [r.type + '/' + r.id, r]));
  const lookup = (t, area) => index.get(t + '/' + area);
  const own = (o, key) => Object.prototype.hasOwnProperty.call(o, key);
  const valid = (v, max) => /^[1-9]\d{0,2}$/.test(String(v)) && +v <= max;
  const ratio = v => {
    const [whole, part = ''] = v.split('.');
    return [BigInt(whole + part), 10n ** BigInt(part.length)];
  };
  const fx = Object.fromEntries(Object.entries(rates).map(([id, rate]) => [id, ratio(rate)]));
  const value = (r, times, code) => {
    const [n1,d1] = fx[code], [n2,d2] = fx[r.currency];
    return [BigInt(r.mid) * BigInt(times) * n1 * d2, 100n * d1 * n2];
  };
  const absolute = n => n < 0n ? -n : n;
  const decimal = ([n,d], code) => {
    const places = model.zero.includes(code) ? 0 : 2;
    const u = (2n * n * 10n**BigInt(places) + d) / (2n * d);
    if (!places) return u.toString();
    const s = u.toString().padStart(places + 1,'0');
    return s.slice(0,-places) + '.' + s.slice(-places);
  };
  const show = (q, code) => {
    const [whole, fraction] = decimal(q, code).split('.');
    return code + '\u00a0' + whole.replace(/\B(?=(\d{3})+(?!\d))/g, numbers[0])
      + (fraction ? numbers[1] + fraction : '');
  };
  const quote = (r,k) => show([BigInt(r[k]),100n],r.currency);
  const label = (id, v) => { byId(id).textContent = v; };
  const fields = byId('fields');
  const nav = document.querySelectorAll('nav a[hreflang]');
  const baseLinks = new Map([...nav].map(a => [a, a.href]));
  let current = null;
  let changing = 0;

  function parseHash() {
    if (location.hash.length > 220 || !location.hash.includes('=')) return null;
    const params = new URLSearchParams(location.hash.slice(1));
    const raw = Object.fromEntries(params);
    if ([...params].length !== names.length || names.some(k => params.getAll(k).length !== 1)) return null;
    if (!types.has(raw.unit) || !own(fx,raw.fx) || !valid(raw.w,104)) return null;
    if (!sides.every(s => valid(raw['m'+s],24) && lookup(raw.unit,raw[s]))) return null;
    return raw;
  }
  function choices(type, wanted) {
    const pool = rows.filter(r => r.type === type);
    for (const side of sides) {
      const field = byId(side);
      const options = document.createDocumentFragment();
      if (!lookup(type,wanted[side])) {
        const previous = rows.find(r => r.id === wanted[side]);
        const missing = new Option('— ' + previous.choice + ' —', previous.id);
        missing.disabled = true;
        options.appendChild(missing);
      }
      for (const row of pool) options.appendChild(new Option(row.choice, row.id));
      field.replaceChildren(options);
      field.value = wanted[side];
    }
  }
  // Reused by the term, exchange and budget tools. Never read personal amounts here.
  function rentExample(link,guide,type,months,limitCents,place) {
    if (!link) return
    link.hidden=true
    link.removeAttribute('href')
    link.removeAttribute('hreflang')
    link.removeAttribute('aria-label')
    if (!Number.isInteger(months) || months<1 || months>12 || !['room','studio','apartment'].includes(type)) return
    const url=new URL(guide)
    if (url.pathname.endsWith('/tokyo')) return
    if (url.origin!=='https://catcasa.io' || !/^\/(en|zh|it|fr|es|de|pt)\/[a-z0-9-]+$/.test(url.pathname)) return
    const code=url.pathname.split('/')[1]
    const other=code!==document.documentElement.lang.split('-')[0]
    const types=type==='apartment'?'one-bedroom,multi-bedroom':type
    url.search=new URLSearchParams({term:'long',types,rentMonths:String(months)})
    if (limitCents!==undefined) {
      if (!Number.isInteger(limitCents) || limitCents<=0 || limitCents>5000000) return
      url.searchParams.set('max',String(limitCents/100))
    }
    url.hash='rent-budget'
    link.href=url.href
    link.hreflang=code
    const label=months===1?link.dataset.one:link.dataset.many.replace('{n}',String(months))
    link.textContent=label+(other?' · '+code.toUpperCase():'')+' ↗'
    if (place) link.setAttribute('aria-label',link.textContent.slice(0,-2)+' · '+place)
    link.hidden=false
  }
  function panel(side, row, total, part, code, weeks, months) {
    const at = key => byId('panel-'+side).querySelector('[data-'+key+']');
    const set = (k, v) => { at(k).textContent = v; };
    set('code', row.id);
    set('n', row.n);
    set('mid', quote(row,'mid'));
    set('range', quote(row,'low')+' – '+quote(row,'high'));
    set('total', show(total,code));
    set('week', show([total[0],total[1]*BigInt(weeks)],code));
    at('bar').style.width = part + '%';
    set('homes',(row.country === 'JP' ? ui.tokyo : ui.search)+' ↗');
    rentExample(at('stay'),row.guide,row.type,Number(months),undefined,row.display);
    at('homes').href = row.listings;
    at('city').href = row.guide;
  }
  function state() {
    return Object.fromEntries(names.map(k=>[k,byId(k).value]));
  }
  function render() {
    changing++;
    current = null;
    byId('manual').hidden = true;
    label('message','');
    const p = state();
    let invalid = false;
    for (const k of ['w','ma','mb']) {
      const wrong = !valid(p[k], k==='w' ? 104 : 24);
      invalid ||= wrong;
      if (wrong) byId(k).setAttribute('aria-invalid','true');
      else byId(k).removeAttribute('aria-invalid');
    }
    const pair = sides.map(s => lookup(p.unit, p[s]));
    const missing = sides.filter((s,i)=>!pair[i]);
    for (const s of sides) {
      if (missing.includes(s)) byId(s).setAttribute('aria-invalid','true');
      else byId(s).removeAttribute('aria-invalid');
    }
    label('warning', missing.length ? missing.map(s=>s.toUpperCase()).join(' / ')+' · '+ui.warning : '');
    label('error', invalid ? ui.error : '');
    invalid ||= !pair.every(Boolean) || !own(fx,p.fx);
    for (const el of document.querySelectorAll('.charge,#actions,#summary,#fx-line')) el.hidden = invalid;
    const hash = invalid ? '' : '#' + new URLSearchParams(p).toString();
    for (const [a, url] of baseLinks) a.href = url + hash;
    if (invalid) {
      document.querySelectorAll('[data-stay]').forEach(a=>rentExample(a));
      document.querySelectorAll('.links,.sample,.meta').forEach(el=>{el.hidden=true;});
      return;
    }
    document.querySelectorAll('.links,.sample,.meta').forEach(el=>{el.hidden=false;});
    const cost = pair.map((r,i) => value(r,p['m'+sides[i]],p.fx));
    const [a,b] = cost;
    const scaled = [a[0]*b[1], b[0]*a[1]];
    const delta = scaled[0] - scaled[1];
    const biggest = delta > 0n ? scaled[0] : scaled[1];
    const diff = [absolute(delta), a[1]*b[1]];
    for (const [i,s] of sides.entries()) {
      const width = Number((scaled[i]*10000n + biggest/2n) / biggest)/100;
      panel(s,pair[i],cost[i],width,p.fx,p.w,p['m'+s]);
    }
    const lower = delta < 0n ? 0 : 1;
    label('winner',delta === 0n ? ui.equal : [ui.lower,sides[lower].toUpperCase(),pair[lower].display].join(' · '));
    label('gap',show(diff,p.fx));
    const codes = [...new Set([p.fx,...pair.map(r=>r.currency)])].filter(x=>x !== 'EUR').sort();
    byId('fx-line').querySelector('span').textContent = codes.length
      ? '1 EUR = '+codes.map(v=>v+' '+rates[v]).join(' · ') : 'EUR → EUR';
    current = {p,pair,cost,diff,url:canonical+hash};
  }
  function replaceURL(value) {
    if (location.protocol === 'https:' || location.protocol === 'http:') {
      try { history.replaceState(null,'', location.pathname+location.search+value); } catch {}
    }
  }
  function load(p, focus) {
    for (const k of ['unit','fx','w','ma','mb']) byId(k).value = p[k];
    choices(p.unit,p);
    render();
    if (focus) byId('compare').scrollIntoView?.({block:'start'});
  }
  function update(e) {
    const control = e.target;
    if (sides.includes(control.id)) control.querySelector('option:disabled')?.remove();
    if (!names.includes(control.id)) return;
    if (control.id === 'unit') choices(control.value,state());
    render();
    replaceURL(current ? current.url.slice(canonical.length) : '');
  }
  function download() {
    if (!current) return;
    const {p,pair,cost,diff,url} = current;
    const csv = [['page','rent_snapshot_utc','fx_date','side','area_id','country','unit','n','monthly_median',
        'rent_currency','rent_currency_per_eur','payments','weeks','display_currency','fx_per_eur','total',
        'per_study_week','absolute_difference','rent_source','fx_source']];
    for (const [i,s] of sides.entries()) {
      const r = pair[i];
      csv.push([url,model.snapshot,model.fxDate,s.toUpperCase(),r.id,r.country,p.unit,r.n,
        decimal([BigInt(r.mid),100n],r.currency),r.currency,rates[r.currency],p['m'+s],p.w,p.fx,rates[p.fx],
        decimal(cost[i],p.fx),decimal([cost[i][0],cost[i][1]*BigInt(p.w)],p.fx),decimal(diff,p.fx),model.source,model.ecb]);
    }
    const body = csv.map(row=>row.map(v=>'"'+String(v).replaceAll('"','""')+'"').join(',')).join('\r\n')+'\r\n';
    const href = URL.createObjectURL(new Blob([body], {type:'text/csv;charset=utf-8'}));
    const link = document.createElement('a');
    link.href = href;
    link.download = 'catcasa-'+p.a+'-'+p.b+'-'+p.fx+'.csv';
    document.body.appendChild(link);
    link.click();
    link.remove();
    setTimeout(()=>URL.revokeObjectURL(href),1000);
  }
  async function share() {
    if (!current) return;
    const target = current.url, at = changing;
    try {
      await navigator.clipboard.writeText(target);
      if (at === changing) label('message',ui.copied);
    } catch {
      if (at !== changing) return;
      const manual = byId('manual');
      const box = manual.querySelector('input');
      manual.hidden = false;
      box.value = target;
      box.focus();
      box.select();
    }
  }
  fields.addEventListener('input',e=>{if(e.target.tagName==='INPUT') update(e);});
  fields.addEventListener('change',e=>{if(e.target.tagName==='SELECT') update(e);});
  byId('reset').addEventListener('click',()=>{load(defaults,false); replaceURL('#compare');});
  byId('share').addEventListener('click',share);
  byId('download').addEventListener('click',download);
  byId('print').addEventListener('click',()=>window.print());
  const go = () => {
    const p = parseHash();
    if (p) load(p,true);
    else if (!location.hash || location.hash.includes('=')) load(defaults,false);
  };
  window.addEventListener('hashchange',go);
  document.querySelector('[data-gbp]')?.addEventListener('click',e=>{
    if (e.currentTarget.hash === location.hash) go();
  });
  const parsed = parseHash();
  load(parsed || defaults, Boolean(parsed));
  fields.disabled = false;
  byId('reset').hidden = false;
})();
