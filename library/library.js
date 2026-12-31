(() => {
  'use strict';
  const $ = id => document.getElementById(id);
  const config = JSON.parse($('samples').textContent);
  const {data, labels, countries, types} = config;
  const country = $('country');
  const area = $('area-select');
  const unit = $('unit');
  const topics = $('topics');
  const places = $('places');
  const manual = $('manual');
  const status = $('message');
  const menu = $('languages');
  const languages = [...menu.querySelectorAll('a[data-base]')];
  const studies = [...document.querySelectorAll('article[data-topic]')];
  const sections = new Set(['#publisher','#tables','#references','#reader',...studies.map(s => '#'+s.id)]);
  const message = (template, fields) => template.replace(/\{(\w+)\}/g, (_, k) => fields[k]);
  const key = item => [item.country, item.area, item.unit].join('/');
  const byKey = new Map(data.map(item => [key(item),item]));
  const initial = byKey.get([country.value,area.value,unit.value].join('/'));
  let current = initial;
  let copyId = 0;
  let timeout;
  const fragment = () => '#rent=' + key(current);

  function choices(el, pairs, selected) {
    const list = [...new Map(pairs)];
    const fragment = document.createDocumentFragment();
    for (const [v,label] of list) {
      fragment.append(new Option(label,v,false,v === selected));
    }
    el.replaceChildren(fragment);
  }

  function clearStatus() {
    copyId += 1;
    clearTimeout(timeout);
    status.textContent = '';
    manual.hidden = true;
    manual.value = '';
  }

  function show(row) {
    clearStatus();
    current = row;
    const group = data.filter(d => d.country === row.country);
    country.value = row.country;
    choices(area, group.map(d => [d.area,d.label]), row.area);
    choices(unit, group.filter(d => d.area === row.area).map(d => [d.unit,types[d.unit]]), row.unit);
    const [lo,mid,hi] = row.prices;
    const statement = message(labels.quote, {
      country:countries[row.country], area:row.label, unit:types[row.unit], n:row.count, lo,mid,hi
    });
    const japan = row.country === 'JP';
    const fields = {
      key:key(row),number:row.count,place:row.label,'type-title':types[row.unit],
      q1:lo,q2:mid,q3:hi,statement,cta:japan ? labels.allTokyo : labels.marketing
    };
    for (const [k,v] of Object.entries(fields)) {
      if ($(k).textContent !== v) $(k).textContent = v;
    }
    $('plot').classList.toggle('equal',row.equal);
    $('plot').style.setProperty('--point',row.mark+'%');
    $('tokyo').hidden = !japan;
    $('preview').hidden = row === initial;
    $('listings').href = row.search;
    $('download').href = 'data:text/csv;charset=utf-8,' +
      encodeURIComponent(config.header + '\r\n' + row.line + '\r\n');
    $('download').download = 'catcasa-2026-12-26-' + row.area + '-' + row.unit + '.csv';
    linksTo(fragment());
  }

  function linksTo(section) {
    languages.forEach(a => { a.href = a.dataset.base + section; });
  }

  function change(event) {
    const city = event.target === country ? config.first[country.value] : area.value;
    const available = data.filter(d => d.country === country.value && d.area === city);
    const row = available.find(d => d.unit === unit.value) || available[0];
    if (!row) return show(initial);
    show(row);
    // Avoid trapping the reader in a long history when comparing several areas.
    try { window.history.replaceState(null,'',fragment()); } catch { /* Local files can restrict History. */ }
  }

  function readFragment() {
    const hash = window.location.hash;
    if (hash.startsWith('#rent=')) {
      const found = byKey.get(hash.slice(6));
      show(found || initial);
      if (!found) status.textContent = labels.update;
    } else if (!hash) {
      show(initial);
    } else if (sections.has(hash)) {
      const target = $(hash.slice(1));
      if (target.hidden) {
        reset();
        if (target.scrollIntoView) target.scrollIntoView({block:'start'});
      }
      linksTo(hash);
    } else {
      // Carry over only known fragments. Leave unrecognized input on this page.
      linksTo(fragment());
    }
  }

  async function copy(value) {
    clearStatus();
    const turn = copyId;
    try {
      await navigator.clipboard.writeText(value);
      if (copyId !== turn) return;
      status.textContent = labels.copied;
      timeout = setTimeout(clearStatus,2500);
    } catch {
      if (copyId !== turn) return;
      status.textContent = labels.manual;
      manual.value = value;
      manual.hidden = false;
      manual.focus();
      manual.select();
    }
  }

  function match() {
    let n = 0;
    for (const paper of studies) {
      const areaOK = !places.value || paper.dataset.countries.split(' ').includes(places.value);
      const topicOK = !topics.value || paper.dataset.topic === topics.value;
      paper.hidden = !(areaOK && topicOK);
      if (!paper.hidden) n += 1;
    }
    $('matched').textContent = message(labels.results,{n});
    $('none').hidden = n !== 0;
  }

  function reset() {
    places.value = '';
    topics.value = '';
    match();
  }

  $('picks').addEventListener('change',change);
  $('cite').addEventListener('click',() => copy([
    $('statement').textContent, 'CatCasa · ' + labels.block + ' · ' + key(current),
    config.source,config.csv
  ].join('\n')));
  $('share').addEventListener('click',() => copy(config.page + fragment()));
  $('tools').addEventListener('change',match);
  $('reset').addEventListener('click',reset);
  window.addEventListener('hashchange',readFragment);
  document.addEventListener('click',event => {
    if (!menu.contains(event.target)) menu.open = false;
  });
  document.addEventListener('keydown',event => {
    if (event.key === 'Escape' && menu.open) {
      menu.open = false;
      menu.querySelector('summary').focus();
    }
  });
  if (!window.location.hash.startsWith('#rent=')) show(initial);
  readFragment();
  reset();
  for (const id of ['picks','actions','tools']) $(id).hidden = false;
})();
