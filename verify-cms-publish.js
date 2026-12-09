#!/usr/bin/env node
/**
 * verify-cms-publish.js  [--date MM/DD/YY] [--local] [--quiet]
 *
 * Stage 5 VALUE-CHECK for the harvrealtor.com daily publish.
 *
 * A presence check ("did Plotly draw? are there bars?") is NOT a correctness
 * check. On 2026-07-17 the interactive chart rendered 35 bars and passed every
 * presence test while the entire "New" column was silently 0 (a column-mapping
 * regression that had shipped for a week). This verifier checks the PLOTTED
 * VALUES, not just that pixels exist:
 *
 *   1. The chart JS the LIVE page loads is reachable + parseable.
 *   2. All 12 chart cities are present.
 *   3. NO category ("CO","DE","TH","Active All","New","CS","PEND") is entirely
 *      zero across cities  ← the exact "blank column" failure mode.
 *   4. Per city: Active All == CO + DE + TH   (internal consistency).
 *   5. Per city / per category: the chart value EQUALS a value recomputed
 *      INDEPENDENTLY from the RE-v2 tab (its own header-based column lookup, so
 *      it cannot share a bug with generate-cms-page.js). This is the real
 *      value-check: it catches wrong numbers, not just missing ones.
 *   6. Structural: newsletter markers + Plotly lib + live-inventory strip
 *      (`hb-li-total` + teaser `<script src>`) present in the live HTML.
 *   7. The Bay East MLS Rule 12.9 notice is on the live page (dates from
 *      09/28/26 on; see lib/mls-notice.js).
 *   8. The share image loads (dates from 10/26/26 on): InCom builds og:image
 *      from the body's FIRST <img src>, so an off-site first picture shares
 *      "https://www.harvrealtor.comhttps://...". post-to-incom.js hosts it on
 *      harvrealtor.com (lib/incom-share-image.js); this checks the live result.
 *      No og:image at all = no picture in that day's body, which is not a fail.
 *
 * Note: the live-inventory COUNT is filled by JS at runtime, so over HTTP the
 * strip shows its "hundreds of" fallback — this script confirms the strip is
 * present; the count-is-a-number check stays the Chrome-MCP step in the runbook.
 *
 * Targets the two LIVE pages by default. --local additionally value-checks the
 * on-disk alameda-chart-MMDDYY.js as a PRE-publish gate. Exit 0 = all pass.
 *
 * Usage:
 *   node verify-cms-publish.js                 # verify today's live blog + landing
 *   node verify-cms-publish.js --date 07/17/26
 *   node verify-cms-publish.js --local         # also gate the on-disk chart JS
 */
const https = require('https');
const fs = require('fs');
const path = require('path');
const sa = require('./lib/google-sa');
const { TEMPLATE_PATH } = require('./lib/config');

const SHEET_ID = '1YxbK29giJO6XDQAV3RHXml2vjMejmtBpZfD3ICW_gTw';
const REV2_RANGE = 'RE-v2!A1:Z40';
const SCOPE = 'https://www.googleapis.com/auth/spreadsheets.readonly';
// Mirror generate-cms-page.js (kept local so the verifier stays independent of it).
const CATS = ['CO', 'DE', 'TH', 'Active All', 'New', 'CS', 'PEND'];
const CITY_ORDER = [
  'Fremont', 'Union City', 'Castro Valley', 'Danville', 'Hayward', 'Livermore',
  'Newark', 'Pleasanton', 'San Ramon', 'Dublin', 'San Leandro', 'Milpitas',
];

function httpGet(url, headers = {}) {
  return new Promise((resolve, reject) => {
    https.get(url, { headers }, (r) => {
      let s = '';
      r.on('data', (c) => (s += c));
      r.on('end', () => resolve({ status: r.statusCode, body: s }));
    }).on('error', reject);
  });
}

// Independent RE-v2 -> expected chart values (header-based; does NOT reuse the
// generator's parseRev2, so a shared off-by-one cannot hide here).
async function expectedFromRev2() {
  const token = await sa.getAccessToken(SCOPE);
  const r = await httpGet(
    `https://sheets.googleapis.com/v4/spreadsheets/${SHEET_ID}/values/${encodeURIComponent(REV2_RANGE)}?valueRenderOption=UNFORMATTED_VALUE`,
    { Authorization: `Bearer ${token}` }
  );
  if (r.status !== 200) throw new Error(`RE-v2 read HTTP ${r.status}: ${r.body.slice(0, 200)}`);
  const rows = JSON.parse(r.body).values || [];
  if (rows.length < 2) throw new Error('RE-v2 returned no data rows');
  const H = rows[0].map((h) => String(h || '').trim().toLowerCase());
  const col = {
    thA: H.findIndex((h) => h.startsWith('th active')),
    thP: H.findIndex((h) => h.startsWith('th pending')),
    coA: H.findIndex((h) => h.startsWith('co active')),
    coP: H.findIndex((h) => h.startsWith('co pending')),
    ddA: H.findIndex((h) => h.includes('du/de/ph') && h.includes('active')),
    ddP: H.findIndex((h) => h.includes('du/de/ph') && h.includes('pending')),
    cs: H.findIndex((h) => h.includes('all cs')),
    nw: H.findIndex((h) => h.includes('all new')),
  };
  for (const [k, v] of Object.entries(col)) {
    if (v === -1) throw new Error(`RE-v2 header missing the ${k} column (got: ${rows[0].join(' | ')})`);
  }
  const n = (row, i) => { const x = parseInt(row[i], 10); return Number.isFinite(x) ? x : 0; };
  const byCity = {};
  for (const row of rows.slice(1)) {
    const city = String(row[0] || '').trim();
    if (!city) continue;
    const thA = n(row, col.thA), coA = n(row, col.coA), ddA = n(row, col.ddA);
    byCity[city.toLowerCase()] = {
      CO: coA, DE: ddA, TH: thA, 'Active All': thA + coA + ddA,
      New: n(row, col.nw), CS: n(row, col.cs), PEND: n(row, col.thP) + n(row, col.coP) + n(row, col.ddP),
    };
  }
  return byCity;
}

function parseChartData(js) {
  const chunk = js.split(/var\s+baseLayout/)[0];
  const m = chunk.match(/var\s+data\s*=\s*(\[[\s\S]*\])\s*;?\s*$/);
  if (!m) throw new Error('could not locate `var data = [...]` in chart JS');
  return JSON.parse(m[1]);
}

// The core value-check. Returns an array of human-readable issues ([] = pass).
function checkChartValues(chartData, expected) {
  const issues = [];
  const names = new Set(chartData.map((d) => d.name));
  for (const c of CITY_ORDER) if (!names.has(c)) issues.push(`missing city series: ${c}`);

  const catTotal = Object.fromEntries(CATS.map((c) => [c, 0]));
  for (const d of chartData) {
    for (const cat of CATS) { const i = d.x.indexOf(cat); if (i >= 0) catTotal[cat] += (d.y[i] || 0); }
  }
  for (const cat of CATS) if (catTotal[cat] === 0) issues.push(`category "${cat}" is ZERO for every city (blank column)`);

  for (const d of chartData) {
    const val = (c) => d.y[d.x.indexOf(c)];
    const co = val('CO'), de = val('DE'), th = val('TH'), aa = val('Active All');
    if (aa !== co + de + th) issues.push(`${d.name}: "Active All" ${aa} != CO+DE+TH (${co + de + th})`);
    const exp = expected[d.name.toLowerCase()];
    if (!exp) { issues.push(`${d.name}: no RE-v2 row to cross-check against`); continue; }
    for (const cat of CATS) {
      const cv = val(cat);
      if (cv !== exp[cat]) issues.push(`${d.name} "${cat}": chart ${cv} != RE-v2 ${exp[cat]}`);
    }
  }
  return { issues, catTotal };
}

// Which section bars this day's body actually carries. Read off the LOCAL
// generated page so the live check expects exactly what we published.
// 2026-09-05: 'CRYPTOCURRENCY' had been hardcoded into the sentinel list, so the
// jobs-special edition (Real Estate + Economy only, no Stocks or Crypto stat
// cards) false-FAILED even though all five charts, the disclaimer, the live
// strip and every chart value were correct on both live pages. This is the SAME
// bug class the comment below already warned about, one level up: a sentinel
// that encodes what a typical day looks like rather than what this day is.
function expectedSections(short) {
  const ALL = ['REAL ESTATE', 'STOCKS', 'ECONOMY', 'CRYPTOCURRENCY'];
  try {
    const body = fs.readFileSync(path.join(__dirname, `alameda-interactive-${short}.html`), 'utf8');
    const found = ALL.filter((s) => body.includes(s));
    if (found.length) return found;
  } catch (_) { /* fall through */ }
  return ['REAL ESTATE', 'ECONOMY'];
}

function structural(html, short) {
  return {
    // Truncation sentinels only — these must be STRUCTURAL, never topical. A daily
    // story word ('homebuilder', 07/17's chart topic) was hardcoded here and
    // false-FAILED every later run whose chart changed subject (caught 07/20).
    // 'Disclaimer' is the LAST element of the newsletter, so it is the real
    // Drupal-truncation check; the section bars prove the body arrived intact.
    newsletter: [...expectedSections(short), 'harvrealtor.net/live-inventory', 'Disclaimer']
      .every((s) => html.includes(s)),
    // 2026-07-19 redesign: the chart is self-rendering (ranked bars) — Plotly must
    // be GONE from the live body. Its presence means a stale pre-redesign body.
    noPlotly: !/plotly/i.test(html),
    liveStrip: html.includes('hb-li-total') && html.includes('live-inventory-teaser.js'),
    // Bay East MLS Rule 12.9 notice (lib/mls-notice.js), required on every page
    // dated 09/28/26 or later. Marker kept local so this check stays independent.
    mlsNotice: html.includes('Based on information from the Bay East Association of REALTORS'),
    chartSrc: (html.match(/src=["']([^"']*alameda-chart-\d+\.js[^"']*)["']/) || [])[1] || null,
  };
}

// The notice shipped 09/28/26; pages before that never carried it.
function needsMlsNotice(short) {
  const mm = short.slice(0, 2), dd = short.slice(2, 4), yy = short.slice(4, 6);
  return `20${yy}${mm}${dd}` >= '20260928';
}

// Share images were fixed on 10/26/26 (by hand that day, by post-to-incom.js after).
function needsShareImage(short) {
  const mm = short.slice(0, 2), dd = short.slice(2, 4), yy = short.slice(4, 6);
  return `20${yy}${mm}${dd}` >= '20261026';
}

// Status and content type of a URL, without reading the body.
function httpHead(url) {
  return new Promise((resolve, reject) => {
    https.get(url, (r) => { resolve({ status: r.statusCode, type: r.headers['content-type'] || '' }); r.destroy(); })
      .on('error', reject);
  });
}

// Since 12/07/26 InCom lists the agent profile picture (/files/agent_profile_pics/) as an
// og:image FIRST on every content page, so read ALL og:image tags and look for ours.
async function shareImage(html, label, short) {
  const all = [...html.matchAll(/<meta property="og:image" content="([^"]*)"/gi)].map((m) => m[1]);
  if (!all.length) return { ok: true, line: 'share image: none (no picture in this day\'s body, nothing to share)' };
  const fix = label === 'LANDING'
    ? 'node post-to-incom.js --landing-only (today, after the blog is fixed)'
    : `node edit-incom-node.js --share-image-only --date ${short.slice(0, 2)}/${short.slice(2, 4)}/${short.slice(4, 6)}`;
  const ours = /^https:\/\/www\.harvrealtor\.com\/files\/blog\/\d+\/\d+\.(?:jpe?g|png|gif)$/i;
  const profile = /^https:\/\/www\.harvrealtor\.com\/files\/agent_profile_pics\//i;
  const og = all.find((u) => ours.test(u));
  if (!og) {
    const other = all.find((u) => !profile.test(u));
    return other
      ? { ok: false, line: `share image: BROKEN og:image ${other} (fix: ${fix})` }
      : { ok: true, line: 'share image: none (no picture in this day\'s body; only the profile picture)' };
  }
  const path = (u) => u.replace(/^https?:\/\/[^/]+/, '');
  const note = og === all[0] ? '' : `; InCom lists ${path(all[0])} first`;
  const r = await httpHead(og);
  return r.status === 200 && /^image\//i.test(r.type)
    ? { ok: true, line: `share image: OK (${path(og)}${note})` }
    : { ok: false, line: `share image: ${og} answers ${r.status} ${r.type} (fix: ${fix})` };
}

async function verifyPage(label, url, short, expected) {
  const out = { label, url, ok: true, lines: [] };
  const r = await httpGet(url + `?cb=${label}${short}`);
  if (r.status !== 200) { out.ok = false; out.lines.push(`page HTTP ${r.status}`); return out; }
  const s = structural(r.body, short);
  out.lines.push(`newsletter+strip: ${s.newsletter && s.liveStrip ? 'OK' : 'MISSING'}  no-plotly: ${s.noPlotly ? 'OK' : 'STILL PRESENT (stale body)'}`);
  if (!(s.newsletter && s.liveStrip && s.noPlotly)) out.ok = false;
  if (needsMlsNotice(short)) {
    out.lines.push(`12.9 notice: ${s.mlsNotice ? 'OK' : 'MISSING (Bay East MLS notice not on the live page)'}`);
    if (!s.mlsNotice) out.ok = false;
  }
  if (needsShareImage(short)) {
    const si = await shareImage(r.body, label, short);
    out.lines.push(si.line);
    if (!si.ok) out.ok = false;
  }
  if (!s.chartSrc) { out.ok = false; out.lines.push('no chart <script src> found'); return out; }
  out.lines.push(`chart src: ${s.chartSrc.replace(/^https?:\/\//, '')}`);
  let data;
  try { data = await chartFromUrl(s.chartSrc); }
  catch (e) { out.ok = false; out.lines.push(`chart JS: ${e.message}`); return out; }
  const { issues, catTotal } = checkChartValues(data, expected);
  out.lines.push(`category totals: ${CATS.map((c) => `${c}=${catTotal[c]}`).join('  ')}`);
  if (issues.length) { out.ok = false; issues.forEach((i) => out.lines.push('✗ ' + i)); }
  else out.lines.push(`values cross-checked against RE-v2: ${data.length} cities × ${CATS.length} categories all match`);
  return out;
}

async function chartFromUrl(url) {
  const r = await httpGet(url);
  if (r.status !== 200) throw new Error(`${url} -> HTTP ${r.status}`);
  return parseChartData(r.body);
}

async function main() {
  const argv = process.argv.slice(2);
  const opt = (n) => { const i = argv.indexOf(n); return i >= 0 ? argv[i + 1] : undefined; };
  let date = opt('--date');
  if (!date) { try { date = JSON.parse(fs.readFileSync(TEMPLATE_PATH, 'utf8')).date; } catch (_) { /* none */ } }
  if (!date) { console.error('No date — pass --date MM/DD/YY or ensure daily-market-template.json exists.'); process.exit(1); }
  const short = date.replace(/\//g, '');

  console.log('='.repeat(64));
  console.log(`  Stage 5 value-check — ${date}`);
  console.log('='.repeat(64));

  let expected;
  try { expected = await expectedFromRev2(); }
  catch (e) { console.error(`\n❌ Could not read RE-v2 source of truth: ${e.message}`); process.exit(1); }

  const targets = [
    ['BLOG', `https://www.harvrealtor.com/HarvRealtor-daily-market-glance-${short}`],
    ['LANDING', 'https://www.harvrealtor.com/alameda-Interactive'],
  ];
  const results = [];

  if (argv.includes('--local')) {
    const local = path.join(__dirname, `alameda-chart-${short}.js`);
    const out = { label: 'LOCAL', url: local, ok: true, lines: [] };
    try {
      const data = parseChartData(fs.readFileSync(local, 'utf8'));
      const { issues, catTotal } = checkChartValues(data, expected);
      out.lines.push(`category totals: ${CATS.map((c) => `${c}=${catTotal[c]}`).join('  ')}`);
      if (issues.length) { out.ok = false; issues.forEach((i) => out.lines.push('✗ ' + i)); }
      else out.lines.push('values match RE-v2 (pre-publish gate OK)');
    } catch (e) { out.ok = false; out.lines.push(e.message); }
    results.push(out);
  }

  for (const [label, url] of targets) {
    try { results.push(await verifyPage(label, url, short, expected)); }
    catch (e) { results.push({ label, url, ok: false, lines: [e.message] }); }
  }

  for (const r of results) {
    console.log(`\n  ── ${r.label}  ${r.ok ? '✅ PASS' : '❌ FAIL'}  (${r.url})`);
    r.lines.forEach((l) => console.log('     ' + l));
  }

  const allOk = results.every((r) => r.ok);
  console.log('\n' + '='.repeat(64));
  console.log(allOk ? '  ✅ Stage 5 value-check PASSED' : '  ❌ Stage 5 value-check FAILED — do not consider the publish done');
  process.exit(allOk ? 0 : 1);
}

if (require.main === module) {
  main().catch((e) => { console.error('Fatal:', e.message); process.exit(1); });
}

module.exports = { checkChartValues, parseChartData, expectedFromRev2, shareImage };
