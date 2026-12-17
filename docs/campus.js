(() => {
  'use strict';
  const byId = id => document.getElementById(id);
  const {rows, both} = JSON.parse(byId('campus-data').textContent);
  const campuses = new Map(rows.map(row => [row.id, row]));
  const a = byId('first'), b = byId('second'), cap = byId('monthly');
  const limits = new Set([...cap.options].map(option => option.value));
  const set = (id, value) => { byId(id).textContent = value; };
  const count = (key, limit) => {
    const row = campuses.get(key);
    return limit === 'all' ? row.size : row.caps[limit];
  };
  const lookup = (first, second, limit) => {
    const left = count(first, limit), right = count(second, limit);
    const shared = both[[first, second].sort().join('|')]?.[limit];
    if (![left, right, shared].every(Number.isInteger)) return null;
    return {left, right, shared, total: left + right - shared};
  };
  let priorA, priorB;
  function show(update = true) {
    if (a.value === b.value) {
      if (a.value !== priorA) b.value = priorA;
      else a.value = priorB;
    }
    priorA = a.value;
    priorB = b.value;
    const first = campuses.get(a.value), second = campuses.get(b.value);
    const value = cap.value;
    const selected = lookup(a.value, b.value, value);
    const label = value === 'all' ? 'at all rents' : 'at €' + value + ' or less';
    const status = selected ? 'Every ad counts once in the combined result. Two IDs may describe one home.'
      : 'A budget breakdown requires at least five ads in each full sample. Switch to “All rents” to compare these campuses.';
    set('pair-title', first.name + ' and ' + second.name);
    set('cap-text', selected ? label : 'small sample');
    set('union', selected ? selected.total : '—');
    set('only-a', first.name + ' only');
    set('only-b', second.name + ' only');
    set('reason', status);
    const ad = n => n === 1 ? 'ad' : 'ads';
    const values = selected ? [selected.left - selected.shared, selected.shared, selected.right - selected.shared] : [];
    for (const [i, id] of ['left', 'shared', 'right'].entries()) {
      set(id, values[i] ?? '—');
      document.querySelectorAll('.segments i')[i].style.width = (selected?.total ? 100 * values[i]/selected.total : 0) + '%';
    }
    if (selected) {
      const {left, right, shared, total} = selected;
      set('reading', first.name + ' has ' + left + ' matching ' + ad(left) + '. ' + second.name + ' has ' +
        right + ' and adds ' + (right - shared) + ' more. ' +
        (total ? 'The two searches share ' + shared + ' ' + ad(shared) + '.' : 'No ads in either sample fit this budget.'));
    } else {
      set('reading', 'Full samples before applying the rent cap · ' + first.name + ' ' + first.size + ', ' + second.name + ' ' + second.size + '.');
    }
    document.querySelectorAll('[data-pin], [data-ring], [data-place]').forEach(node => {
      const id = node.dataset.pin || node.dataset.ring || node.dataset.place;
      node.classList.toggle('primary-pin', id === a.value);
      node.classList.toggle('second-pin', id === b.value);
      if (node.dataset.pin) {
        const c = count(id, value);
        const which = id === a.value ? 'First campus' : id === b.value ? 'Second campus' : 'Select';
        node.setAttribute('aria-label', which + ' · ' + campuses.get(id).name + ' · ' +
          (c == null ? 'budget count withheld' : c + ' ' + ad(c) + ' ' + label));
      }
      if (node.dataset.place) node.querySelector('[data-count]').textContent = count(id, value) ?? '—';
    });
    set('cap-head', value === 'all' ? 'All rents' : 'Up to €' + value);
    const hash = '#' + new URLSearchParams({first: a.value, second: b.value, cap: value});
    byId('share-view').setAttribute('href', hash);
    if (update && location.hash !== hash) history.replaceState(null, '', hash);
  }
  function restore() {
    const params = new URLSearchParams(location.hash.slice(1));
    const x = params.get('first'), y = params.get('second');
    a.value = campuses.has(x) ? x : 'bocconi';
    b.value = campuses.has(y) && y !== a.value ? y : (a.value === 'naba' ? 'bocconi' : 'naba');
    cap.value = limits.has(params.get('cap')) ? params.get('cap') : '750';
    show(false);
  }
  for (const input of [a, b, cap]) input.addEventListener('change', () => show());
  document.querySelectorAll('[data-pin]').forEach(node => node.addEventListener('click', event => {
    if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    a.value = node.dataset.pin;
    show();
  }));
  byId('swap').addEventListener('click', () => {
    [a.value, b.value] = [b.value, a.value];
    show();
  });
  byId('share-view').addEventListener('click', async event => {
    if (!navigator.clipboard || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    try {
      await navigator.clipboard.writeText(byId('share-view').href);
      set('share-view', 'Link copied');
    } catch {
      history.replaceState(null, '', byId('share-view').hash);
      set('share-view', 'Copy the address bar URL');
    }
    setTimeout(() => set('share-view', 'Copy view link'), 2500);
  });
  window.addEventListener('hashchange', () => {
    if (!location.hash || location.hash.startsWith('#first=')) restore();
  });
  restore();
  byId('controls').hidden = byId('switches').hidden = false;
  if (navigator.clipboard) set('share-view', 'Copy view link');
})();
