const DAY = 86400000;
function civilDay(value) {
  if (!/^\d{4}-\d{2}-\d{2}$/.test(value) || value.startsWith('0000')) return null;
  const ms = Date.parse(value + 'T00:00:00Z');
  return Number.isFinite(ms) && new Date(ms).toISOString().slice(0,10) === value ? ms / DAY : null;
}
function cents(raw, optional) {
  const v = raw.trim();
  if (!v && optional) return 0;
  if (!/^\d+(?:[.,]\d{1,2})?$/.test(v)) return null;
  const parts = v.split(/[.,]/);
  const n = Number(parts[0]) * 100 + Number((parts[1] || '').padEnd(2,'0'));
  return Number.isSafeInteger(n) ? n : null;
}
function totals(q, shift) {
  const start = q.arrive + shift, stop = q.leave + shift;
  if (start < civilDay('0001-01-01') || stop > civilDay('9999-12-31')) return null;
  const n = stop - start;
  const early = Math.min(n, Math.max(0, q.switchDay - start));
  const late = n - early;
  const a = q.flat * n + q.feeA;
  const b = q.before * early + q.after * late + q.feeB;
  if (n < 1 || !Number.isSafeInteger(a) || !Number.isSafeInteger(b)) return null;
  return {start, stop, n, early, late, a, b, diff:b-a};
}
module.exports = {civilDay, cents, totals};
