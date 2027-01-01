(() => {
  'use strict';
  const byId = id => document.getElementById(id);
  const strings = JSON.parse(byId('labels').textContent);
  const first = byId('start');
  const last = byId('end');
  const inputs = Array.from(byId('prices').querySelectorAll('input'));
  const months = Array.from(byId('bars').children);
  const table = byId('periods');
  const numbers = new Intl.NumberFormat(strings.locale, {maximumFractionDigits: 2, useGrouping: 'always'});
  const euros = new Intl.NumberFormat(strings.locale, {
    style: 'currency', currency: 'EUR', minimumFractionDigits: 0, maximumFractionDigits: 2, useGrouping: 'always'
  });
  const amount = cents => euros.format(cents / 100);
  const signed = cents => (cents > 0 ? '+' : cents < 0 ? '−' : '') + amount(Math.abs(cents));
  const total = values => values.reduce((a, b) => a + b, 0);
  const cells = el => document.createElement(el);
  const parse = raw => {
    const text = raw.trim();
    if (!/^\d{1,6}([,.]\d{1,2})?$/.test(text)) return null;
    const [whole, fraction = ''] = text.split(/[,.]/);
    return Number(whole) * 100 + Number(fraction.padEnd(2, '0'));
  };
  const original = inputs.map(input => parse(input.defaultValue));
  const iso = i => '2027-' + String(i + 1).padStart(2, '0');
  const arrive = byId('arrive'), leave = byId('leave'), only = byId('strict');
  const result = byId('result');
  const boundary = i => i === 12 ? '2028-01-01' : iso(i) + '-01';
  const duration = (i, j) => (Date.UTC(2027, j + 1, 1) - Date.UTC(2027, i, 1)) / 86400000;
  function valid(input) {
    const d=input.value;
    const ms=Date.parse(d+'T00:00:00Z');
    return /^\d{4}-\d{2}-\d{2}$/.test(d) && d>=input.min && d<=input.max &&
      Number.isFinite(ms) && new Date(ms).toISOString().startsWith(d);
  }
  let download = '';
  function update() {
    const start = Number(first.value);
    if (Number(last.value) < start) last.value = String(start);
    Array.from(last.options).forEach((o, i) => { o.disabled = i < start; });
    const end = Number(last.value);
    const length = end - start + 1;
    const values = inputs.map(input => {
      const cents = parse(input.value);
      if (cents === null) input.setAttribute('aria-invalid', 'true');
      else input.removeAttribute('aria-invalid');
      return cents;
    });
    const bad = values.includes(null);
    const sample = values.every((v, i) => v === original[i]);
    const a=arrive.value, b=leave.value;
    const inOrder=a<b, hasA=valid(arrive), hasB=valid(leave);
    const dateError=!hasA || !hasB || !inOrder;
    for (const [input,ok] of [[arrive,hasA],[leave,hasB]]) {
      const problem=!ok || (hasA && hasB && !inOrder);
      if(problem)input.setAttribute('aria-invalid','true');
      else input.removeAttribute('aria-invalid');
      input.setAttribute('aria-describedby',problem?'range result':'range');
    }
    const matches = (i,j) => boundary(i)<=a && b<=boundary(j+1);
    byId('state').textContent = sample ? strings.sample : strings.own;
    byId('warning').hidden = !bad;
    for (const id of ['totals', 'chart', 'comparison']) byId(id).hidden = bad;
    byId('save').disabled = bad || dateError;
    byId('print').disabled = bad || dateError;
    byId('comparison').hidden = bad || dateError;
    result.classList.toggle('issue',bad || dateError);
    if (bad || dateError) result.textContent = dateError ? strings.rangeError : strings.plain;
    download = '';
    if (bad) return;
    const rates = values.slice(0, 12);
    const fixed = values[12] * length;
    const selection = rates.slice(start, end + 1);
    const cost = total(selection);
    byId('total').textContent = amount(cost);
    byId('mean').textContent = amount(Math.round(cost / length));
    byId('flat').textContent = amount(fixed);
    byId('delta').textContent = signed(cost - fixed);
    byId('calc').textContent = selection.map(amount).join(' + ') +
      (length > 1 ? ' = ' + amount(cost) : '');
    const ceiling = Math.max(1, ...rates);
    document.querySelector('.board').classList.toggle('wide', values.some(v => v >= 1000000 || v % 100 !== 0));
    byId('bars').classList.toggle('long', rates.some(v => numbers.format(v / 100).length > 7));
    rates.forEach((v, i) => {
      const li = months[i];
      const active = i >= start && i <= end;
      li.classList.toggle('active', active);
      li.querySelector('i').style.height = (100 * v / ceiling) + '%';
      li.querySelector('b').textContent = numbers.format(v / 100);
      li.setAttribute('aria-label', first.options[i].text + ' ' + amount(v));
    });
    if(dateError)return;
    const costs = rates.slice(0, 13 - length).map((_, i) => total(rates.slice(i, i + length)));
    const max = Math.max(1, ...costs);
    const rows = document.createDocumentFragment();
    const options=costs.filter((_,i)=>matches(i,i+length-1));
    const label=matches(start,end)?strings.chosenYes:strings.chosenNo;
    result.textContent = options.length ?
      strings.matches.replace('{n}',String(options.length)).replace('{total}',String(costs.length))
        .replace('{price}',amount(Math.min(...options)))+' '+label : strings.none;
    result.classList.toggle('issue',!matches(start,end));
    byId('comparison').hidden=only.checked && !options.length;
    const csv = ['first_month,last_month,full_months,rent_eur,flat_eur,rent_minus_flat_eur,rent_minus_selected_eur,selected,nights,checkout_exclusive,need_from,need_until_exclusive,fits,basis'];
    const basis=sample?'fictional_example_v2':'user_scenario_v2';
    const eur = cents => (cents / 100).toFixed(2);
    costs.forEach((sum, i) => {
      const j = i + length - 1;
      const tr = cells('tr');
      const period = cells('th');
      const rent = cells('td');
      const diff = cells('td');
      const bar = cells('i');
      const label = cells('b');
      period.scope = 'row';
      period.textContent = strings.short[i] + (length > 1 ? ' – ' + strings.short[j] : '');
      const ok=matches(i,j);
      const count=cells('small');
      count.textContent=duration(i,j)+' '+strings.nights;
      const fit=cells('small');
      fit.className='eligibility';
      fit.textContent=ok?strings.ok:strings.miss;
      period.append(count,fit);
      tr.className=ok?'fits':'misses';
      tr.hidden=only.checked && !ok;
      bar.style.width = (100 * sum / max) + '%';
      label.textContent = amount(sum);
      rent.append(bar, label);
      if (i === start) tr.setAttribute('aria-current', 'true');
      diff.textContent = i === start ? strings.now : signed(sum - cost);
      tr.append(period, rent, diff);
      rows.append(tr);
      csv.push([iso(i), iso(j), length, eur(sum), eur(fixed), eur(sum - fixed), eur(sum - cost), Number(i === start),duration(i,j),boundary(j+1),a,b,Number(ok),basis].join(','));
    });
    table.replaceChildren(rows);
    download = csv.join('\r\n') + '\r\n';
  }
  byId('reset').addEventListener('click', () => {
    inputs.forEach(input => { input.value = input.defaultValue; });
    arrive.value=arrive.defaultValue;
    leave.value=leave.defaultValue;
    only.checked=false;
    first.value = '5';
    last.value = '7';
    update();
  });
  byId('print').addEventListener('click', () => window.print());
  byId('save').addEventListener('click', () => {
    if (!download) return;
    const blob = new Blob([download], {type: 'text/csv;charset=utf-8'});
    const a = cells('a');
    const url = URL.createObjectURL(blob);
    a.href = url;
    a.download = 'rent-' + iso(Number(first.value)) + '-to-' + iso(Number(last.value)) + '.csv';
    document.body.append(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  });
  first.addEventListener('change', update);
  last.addEventListener('change', update);
  inputs.forEach(input => input.addEventListener('input', update));
  for(const input of [arrive,leave]){
    input.addEventListener('change',update);
    input.addEventListener('input',update);
  }
  only.addEventListener('change',update);
  window.addEventListener('pageshow', update);
  update();
  byId('dates').disabled = false;
  byId('need').disabled = false;
  only.parentElement.hidden = false;
  byId('prices').disabled = false;
  document.querySelector('.tools').hidden = false;
})();
