(() => {
  'use strict';
  const $ = id => document.getElementById(id);
  const {first, href, items, origins, labels:u, types} = JSON.parse($('dataset').textContent);
  const lang = document.documentElement.lang;
  const programs = new Map(origins.map(p => [p.id, p]));
  const all = new Map();
  for (const b of items) {
    if (!all.has(b.id)) all.set(b.id, new Map());
    all.get(b.id).set(b.type,b);
  }
  const area = $('area'), unit = $('unit'), source = $('from'), rents = $('rent');
  const currency = cents => {
    const num = Math.round(cents);
    const [group, decimal] = {fr:['\u202f',','],'pt-PT':['\xa0',','],nl:['.',','],de:['.',','],it:['.',','],es:['.',',']}[lang] || [',','.'];
    const whole = String(Math.floor(num/100)).replace(/\B(?=(\d{3})+(?!\d))/g,group);
    const value = whole + (num%100 ? decimal + String(num%100).padStart(2,'0') : '');
    if (lang==='en' || lang==='zh-Hans') return '€'+value;
    return lang==='nl' ? '€\xa0'+value : value+'\xa0€';
  };
  const readMoney = id => {
    const str = $(id).value.trim();
    if (!str) return null;
    if (!/^\d{1,5}(?:[.,]\d{1,2})?$/.test(str)) return NaN;
    const [a,b=''] = str.split(/[.,]/);
    return Number(a)*100+Number(b.padEnd(2,'0'));
  };
  const put = (id,text) => { $(id).textContent = text; };
  const present = (id,value) => { $(id).hidden = !value; };
  const clearInputs = () => { $('price').value = $('award').value = ''; };
  const tld = id => all.get(id)?.values().next().value;
  const allowed = (p,id) => all.has(id) && tld(id).country!==p.from;
  function updateUnits(requested) {
    const options = types.filter(t=>all.get(area.value).has(t));
    unit.replaceChildren(...options.map(t=>new Option(u[t],t)));
    unit.value = options.includes(requested) ? requested : options[0];
  }
  function choose(p,id,type,n) {
    source.value = p.id;
    const groups = new Map();
    for (const key of all.keys()) {
      if (!allowed(p,key)) continue;
      const {country,choice} = tld(key);
      if (!groups.has(country)) {
        const opts=document.createElement('optgroup');
        opts.label=country;
        groups.set(country,opts);
      }
      groups.get(country).append(new Option(choice,key));
    }
    area.replaceChildren(...groups.values());
    area.value = allowed(p,id) ? id : p.area;
    rents.value = n;
    updateUnits(type);
    clearInputs();
  }
  function shareURL() {
    return href+'#'+new URLSearchParams({from:source.value,area:area.value,unit:unit.value,rent:rents.value});
  }
  let revision=0;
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
  function show() {
    revision++;
    const p = programs.get(source.value);
    const row = all.get(area.value).get(unit.value);
    const n = Number(rents.value);
    const price=readMoney('price'), award=readMoney('award');
    const bad = [!/^(?:[1-9]|1[0-2])$/.test(rents.value),Number.isNaN(price),Number.isNaN(award)];
    const ok = !bad.some(Boolean);
    const isPrivate = price!==null || award!==null;
    ['rent','price','award'].forEach((id,i)=>$(id).setAttribute('aria-invalid',String(bad[i])));
    present('fallback',false);
    $('copy-link').value='';
    put('copied',isPrivate ? u.personal : '');
    $('share').disabled = !ok || isPrivate;
    $('print').disabled = !ok;
    put('error',ok?'':u.validation);
    put('result-name',p.name+' → '+row.display);
    put('group',row.display+' · '+u[row.type]+' · '+row.n+' '+u.sample);
    put('sample-ref',row.country+' / '+row.id+' · 2026-12-26 UTC');
    put('median',currency(row.mid));
    put('spread',currency(row.low)+' – '+currency(row.high));
    rentExample(document.querySelector('[data-stay]'),row.guide,row.type,ok?n:null,undefined,row.display);
    $('homes').href=row.listings;
    $('guide').href=row.guide;
    const guideLang = new URL(row.guide).pathname.split('/')[1];
    $('guide').hreflang=guideLang;
    put('guide',u.guide+(lang.split('-')[0]===guideLang?'':' · '+guideLang.toUpperCase())+' ↗');
    put('rule',u.rules[p.id]);
    $('evidence').href=p.source;
    $('extra').href=p.extra||p.source;
    present('extra',Boolean(p.extra));
    present('answer',ok);
    present('actual',ok);
    present('private',ok && award!==null);
    if (!ok) {
      for (const id of ['balance','cost','grant','per','ratio','rate','days','effective']) put(id,'');
      return;
    }
    const rate = (['ES','PT'].includes(row.country)?p.group2:p.group1)*100;
    const monthly = price??row.mid, cost = monthly*n;
    // Integer thirtieths of a euro cent keep fractional funded months exact through subtraction.
    const grant30 = award===null ? rate*p.days : award*30;
    const gap30 = cost*30-grant30;
    const fraction = cost>0 ? Math.min(1,grant30/(cost*30)) : 0;
    const pretty = String(Math.round(fraction*1000)/10).replace('.',lang==='en'||lang==='zh-Hans'?'.':',')+'%';
    put('gap-label',gap30>0 ? u.gap : (gap30<0 ? u.above : u.covered));
    put('balance',currency(Math.abs(gap30)/30));
    put('effective',currency(monthly));
    put('price-label',price===null ? u.monthly : u.custom);
    put('grant-label',award===null ? u.eligible : u.personalGrant);
    put('cost',currency(cost));
    put('rate',currency(rate));
    put('days',p.days);
    put('grant',currency(grant30/30));
    put('per',currency(grant30/(30*n)));
    put('ratio',cost>0?pretty:'—');
    $('meter').style.width=(Math.round(fraction*1000)/10)+'%';
    for(const id of ['grant-line','time-line'])present(id,award===null);
  }
  function focusCalculator() {
    $('tool-title').focus({preventScroll:true});
    $('compare').scrollIntoView?.({block:'start'});
  }
  function restore(hash,focus=false) {
    const parts = new URLSearchParams(hash.slice(1));
    const p = programs.get(parts.get('from')),zone=parts.get('area'),kind=parts.get('unit'),n=parts.get('rent');
    const valid = [...parts].length===4 && p && allowed(p,zone) && all.get(zone).has(kind) &&
        /^(?:[1-9]|1[0-2])$/.test(n);
    if (valid) choose(p,zone,kind,n);
    else {
      const base=programs.get(first);
      choose(base,base.area,base.unit,5);
    }
    put('warning',!valid && hash.includes('=') ? u.stale : '');
    show();
    if (focus) focusCalculator();
  }
  const clearShared = () => {
    if (location.hash.includes('=')) history.replaceState(null,'',location.pathname+location.search+'#compare');
    put('warning','');
  };
  source.addEventListener('change',()=>{
    clearShared();
    const p=programs.get(source.value);
    const stays=allowed(p,area.value);
    choose(p,stays?area.value:p.area,stays?unit.value:p.unit,rents.value);
    show();
  });
  area.addEventListener('change',()=>{clearShared();updateUnits(unit.value);clearInputs();show();});
  unit.addEventListener('change',()=>{clearShared();clearInputs();show();});
  for (const id of ['rent','price','award']) $(id).addEventListener('input',()=>{clearShared();show();});
  $('reset').addEventListener('click',()=>{clearShared();restore('');source.focus();});
  for(const a of document.querySelectorAll('[data-example]'))a.addEventListener('click',e=>{
    if(e.defaultPrevented || e.ctrlKey || e.metaKey || e.altKey || e.shiftKey || e.button!==0) return;
    e.preventDefault();
    if(a.hash!==location.hash) history.pushState(null,'',a.hash);
    restore(a.hash,true);
  });
  addEventListener('hashchange',()=>{
    if(location.hash.includes('='))restore(location.hash,true);
    else if(!location.hash)restore('');
  });
  $('share').addEventListener('click',async()=>{
    if ($('share').disabled || $('price').value.trim() || $('award').value.trim()) return;
    const out=shareURL(), ticket=revision;
    try {
      await navigator.clipboard.writeText(out);
      if (ticket===revision) put('copied',u.copied);
    } catch {
      if (ticket!==revision) return;
      $('copy-link').value=out;
      present('fallback',true);
      $('copy-link').select();
    }
  });
  $('print').addEventListener('click',()=>window.print());
  restore(location.hash,location.hash.includes('='));
  $('fields').disabled=false;
  present('actions',true);
  present('reset',true);
})();
