// Both inventory charts and the Stage 5 checker count the day's MLS export.
// Run: npm test. All listings here are made up.
const test = require('node:test');
const assert = require('node:assert/strict');

const mlsExport = () => require('../lib/mls-export');
const site = () => require('../generate-cms-page');
const hub = () => require('../scripts/build-interactive-chart');
const checker = () => require('../verify-cms-publish');

const file = (name, folder = mlsExport().EXPORTS_FOLDER) => ({ id: `${folder}/${name}`, name, parents: [folder] });
const HEADER = ['MLS No', 'Status', 'DOM', 'Address', 'Unit', 'City', 'Zip', 'Area', 'LP', 'BT'];
const row = (id, status, city, type) => [id, status, 1, 'x', '', city, '', '', 1, type];
const listing = (city, status, type) => ({ city, status, type });
// One ordinary listing per website city, so the "every city is present" guard is satisfied.
const everyCity = () => site().CITY_ORDER.map((c) => listing(c.toUpperCase(), 'ACTV', 'CO'));
const valuesOf = (inventory, city, cats) => {
  const found = inventory.find((x) => x.city.toUpperCase() === city.toUpperCase());
  return Object.fromEntries(cats.map((cat, i) => [cat, found.values[i]]));
};

// ── finding the day's export ────────────────────────────────────────────────

test('picks the export named for the requested day, not simply the newest', () => {
  const files = [file('MLS_Defined_Spread_Sheet_4 - 122226'), file('MLS_Defined_Spread_Sheet_4 - 122026')];
  assert.equal(mlsExport().pickExport(files, '12/20/26').name, 'MLS_Defined_Spread_Sheet_4 - 122026');
});

test('accepts the ways the export name has really been typed', () => {
  for (const name of ['MLS_Defined_Spread_Sheet_4 121726', 'MLS_Defined_Spread_Sheet_4- 121726', 'MLS_Listing_Summary_Spreadsheet - 121726']) {
    assert.equal(mlsExport().pickExport([file(name)], '12/17/26').name, name);
  }
});

test('refuses a day with no export and names the newest one it did find', () => {
  assert.throws(() => mlsExport().pickExport([file('MLS_Defined_Spread_Sheet_4 - 122226')], '12/23/26'),
    /12\/23\/26.*MLS_Defined_Spread_Sheet_4 - 122226/);
});

test('ignores a look-alike sheet shared from outside the exports folder, even if it is newer', () => {
  const fake = file('MLS_Defined_Spread_Sheet_4 - 122226', 'someone-elses-folder');
  const real = file('MLS_Defined_Spread_Sheet_4 - 122226');
  assert.equal(mlsExport().pickExport([fake, real], '12/22/26').id, real.id);
  assert.throws(() => mlsExport().pickExport([fake], '12/22/26'), /no MLS export .*12\/22\/26/);
});

// ── reading it ──────────────────────────────────────────────────────────────

test('reads city, status and type by column name and fixes the MLS city spellings', () => {
  const rows = [HEADER, row('A1', 'ACTV', 'CASTROVAEY', 'DE'), row('A2', 'PEND', 'SANLEANDRO', 'CO'), row('A3', 'CS', 'Union City ', 'TH ')];
  assert.deepEqual(mlsExport().toListings(rows), [
    listing('CASTRO VALLEY', 'ACTV', 'DE'), listing('SAN LEANDRO', 'PEND', 'CO'), listing('UNION CITY', 'CS', 'TH'),
  ]);
});

test('refuses an export that lists the same home twice', () => {
  const rows = [HEADER, row('A1', 'ACTV', 'FREMONT', 'DE'), [], row('A1', 'PCH', 'FREMONT', 'DE')];
  assert.throws(() => mlsExport().toListings(rows), /repeats 1 listing/);
});

test('refuses an export whose columns were renamed', () => {
  assert.throws(() => mlsExport().toListings([['MLS No', 'Status', 'Town', 'BT'], ['A1', 'ACTV', 'FREMONT', 'DE']]), /"City"/);
});

// ── the harvrealtor.com chart ───────────────────────────────────────────────

test('website chart counts on-market homes by type, with duets and patio homes under detached', () => {
  const inv = site().countCities([...everyCity().filter((l) => l.city !== 'FREMONT'),
    listing('FREMONT', 'ACTV', 'DE'), listing('FREMONT', 'PCH', 'DU'), listing('FREMONT', 'BOMK', 'PT'), listing('FREMONT', 'NEW', 'TH'), listing('FREMONT', 'ACTV', 'CO'),
    listing('FREMONT', 'CS', 'DE'), listing('FREMONT', 'AC', 'DE'), listing('FREMONT', 'PEND', 'DU'), listing('FREMONT', 'PEND', 'CO')]);
  assert.deepEqual(valuesOf(inv, 'Fremont', site().CATS), { CO: 1, DE: 3, TH: 1, 'Active All': 5, New: 1, CS: 1, PEND: 2 });
});

test('website chart keeps its 12 cities in display order', () => {
  assert.deepEqual(site().countCities(everyCity()).map((x) => x.city), site().CITY_ORDER);
});

test('website chart refuses an export with one of its cities missing', () => {
  assert.throws(() => site().countCities(everyCity().filter((l) => l.city !== 'NEWARK')), /Newark/);
});

// ── the Agent Hub chart ─────────────────────────────────────────────────────

test('Hub chart keeps its own definitions: types count every status, Active All is ACTV only', () => {
  const inv = hub().countCities([...everyCity().filter((l) => l.city !== 'FREMONT'),
    listing('FREMONT', 'ACTV', 'DE'), listing('FREMONT', 'PCH', 'DE'), listing('FREMONT', 'PEND', 'DE'), listing('FREMONT', 'AC', 'DE'),
    listing('FREMONT', 'NEW', 'DU'), listing('FREMONT', 'CS', 'TH'), listing('FREMONT', 'ACTV', 'CO')]);
  assert.deepEqual(valuesOf(inv, 'FREMONT', hub().CATS), { CO: 1, DU: 1, DE: 4, TH: 1, 'Active All': 2, New: 1, CS: 1, PEND: 1 });
});

test('Hub chart keeps the 11 cities agents see today, in the same order', () => {
  assert.deepEqual(hub().countCities(everyCity()).map((x) => x.city), ['FREMONT', 'UNION CITY', 'CASTRO VALLEY', 'DANVILLE',
    'HAYWARD', 'LIVERMORE', 'NEWARK', 'PLEASANTON', 'SAN RAMON', 'DUBLIN', 'SAN LEANDRO']);
});

// ── the checker ─────────────────────────────────────────────────────────────

const chartOf = (inventory) => inventory.map(({ city, values }) => ({ name: city, x: site().CATS, y: values }));
const mixedDay = () => site().CITY_ORDER.flatMap((c) => [['ACTV', 'CO'], ['PCH', 'DE'], ['BOMK', 'PT'], ['NEW', 'TH'], ['CS', 'DE'], ['AC', 'CO'], ['PEND', 'DU']]
  .map(([s, t]) => listing(c.toUpperCase(), s, t)));

test('checker passes a chart that matches the export', () => {
  const day = mixedDay();
  assert.deepEqual(checker().checkChartValues(chartOf(site().countCities(day)), checker().expectedFromListings(day)).issues, []);
});

test('checker fails a chart built from rows that were counted twice', () => {
  const day = mixedDay();
  const inflated = [...day, ...day.filter((l) => l.status === 'PCH' || l.status === 'PEND')];
  const { issues } = checker().checkChartValues(chartOf(site().countCities(inflated)), checker().expectedFromListings(day));
  assert.ok(issues.includes('Fremont "Active All": chart 5 != MLS export 4'), issues.slice(0, 4).join(' | '));
});
