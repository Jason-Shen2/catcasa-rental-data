/* Run after python3 -B render.py. Uses only Node's standard library. */
const assert = require("node:assert/strict");
const fs = require("node:fs");
const { calculate, bounds, parseValue, csv } = require("./docs/rent-limit.js");
const html = fs.readFileSync(__dirname + "/docs/workbook.html", "utf8");
const { copy, cities } = JSON.parse(html.match(/id="rent-limit-data">(.+?)<\/script>/)[1]);

assert.equal(Object.keys(copy).length, 6);
assert.equal(cities.length, 7);
assert.equal(cities.reduce((sum, c) => sum + c.n, 0), 173);
const defaults = { total: 400000, entry: 215000, other: 7500, fees: 12500, months: 5, advance: 1, deposit: 2 };
const result = calculate(defaults);
assert.deepEqual(result, { maxRent: 65000, termCap: 70000, entryCap: 65000, returned: 130000,
  cashNeeded: 215000, termSpent: 375000, reason: "byEntry" });
const raised = calculate({ ...defaults, entry: 230000 });
assert.equal(raised.maxRent, 70000);
assert.equal(raised.reason, "byBoth");
assert.equal(raised.termSpent, 400000);
assert.equal(calculate({ ...defaults, advance: 2 }).maxRent, 48750);
assert.equal(calculate({ ...defaults, entry: 220000 }).maxRent, 66666);
assert.equal(calculate({ ...defaults, deposit: 0 }).reason, "byTerm");
assert.equal(calculate({ ...defaults, entry: 20000 }), null);
assert.equal(calculate({ ...defaults, total: 50000 }), null);
const half = calculate({ ...defaults, deposit: 0.5, entry: 20002 });
assert.equal(half.returned, 1);
assert.equal(half.maxRent, 1);
assert.equal(half.cashNeeded, 20002);

["", "1,234.50", "1e5", "1.001", "-10", "1000000.01", "=1+1", "Infinity", "0xF", "2," + "123"].forEach(n =>
  assert.equal(parseValue("entry", n), null));
assert.equal(parseValue("entry", "999999,99"), 99999999);
assert.equal(parseValue("total", "1000000"), 100000000);
assert.equal(parseValue("fees", ".01"), 1);
assert.equal(parseValue("deposit", "0.25"), null);
assert.equal(parseValue("deposit", "12.5"), null);
assert.equal(parseValue("deposit", "11,5"), 11.5);
assert.equal(parseValue("months", "1.5"), null);
assert.equal(parseValue("months", "25"), null);
assert.equal(parseValue("months", "24"), 24);
assert.equal(parseValue("advance", "2", 1), null);
assert.equal(parseValue("advance", "0", 1), null);

let thresholds = 0, prices = 0;
for (const city of cities) {
  for (const [threshold, count] of city.points) {
    assert.deepEqual(bounds(city, 100 * threshold), [count, count]);
    thresholds++;
  }
  let lastLow = 0, lastHigh = 0;
  for (let c = 0; c <= 100 * city.high + 1; c++) {
    const [low, high] = bounds(city, c);
    assert.ok(low >= lastLow && high >= lastHigh && low <= high && high <= city.n);
    if (c < 100 * city.low) assert.equal(high, 0);
    if (c >= 100 * city.high) assert.equal(low, city.n);
    if (c < 100 * city.median) assert.ok(high <= city.n / 2);
    else assert.ok(low >= city.n / 2);
    lastLow = low;
    lastHigh = high;
    prices++;
  }
}
assert.equal(thresholds, 70);
const milan = cities.find(c => c.city === "Milan");
assert.deepEqual(bounds(milan, 65000), [27, 27]);
assert.deepEqual(bounds(milan, 66666), [28, 29]);
assert.deepEqual(bounds(milan, 70000), [38, 38]);
const rows = csv(cities, defaults, result).trim().split("\r\n").map(line => line.split(","));
assert.ok(rows.length === 8 && rows.every(row => row.length === 20));
assert.deepEqual(rows.find(row => row[2] === "Milan").slice(5, 9), ["27", "27", "4000.00", "2150.00"]);

// Check maximality independently. At the answer the two expenses must fit.
// Increasing rent by one cent must break one of the two constraints.
let seed = 1217;
function random(n) {
  seed = (Math.imul(1664525, seed) + 1013904223) >>> 0;
  return Math.floor((seed / 4294967296) * n);
}
let accepted = 0, impossible = 0;
for (let i = 0; i < 50000; i++) {
  const months = random(24) + 1;
  const advance = random(months) + 1;
  const deposit = random(25) / 2;
  const fees = random(100000);
  const other = random(30000);
  const entry = random(i % 2 ? 100000001 : 1500000);
  const total = random(i % 2 ? 100000001 : 1500000);
  const answer = calculate({ total, entry, fees, other, months, advance, deposit });
  const fits = cents => {
    const upfront = Math.ceil((cents * deposit * 2) / 2) + cents * advance + other + fees;
    const remaining = (months - advance) * cents + (months - 1) * other;
    return upfront <= entry && upfront + remaining - Math.ceil(cents * deposit) <= total;
  };
  if (answer) {
    accepted++;
    assert.ok(Number.isSafeInteger(answer.maxRent) && fits(answer.maxRent) && !fits(answer.maxRent + 1));
    assert.ok(answer.cashNeeded <= entry && answer.termSpent <= total);
  } else {
    impossible++;
    assert.ok(!fits(1));
  }
}
console.log({ languages: Object.keys(copy).length, thresholds, prices, accepted, impossible });
