#!/usr/bin/env node
/**
 * get-brent.js — THE single locked-in Brent source for the daily report.
 *
 * WHY THIS EXISTS (2026-08-05): Brent came back four materially different ways
 * in one morning (Market Briefs $79.62, a search result $81.77, Fortune $89.81,
 * FRED $88.90), none reconciled, and the Economy section shipped without an oil
 * card. The disagreement was not four sources being wrong, it was TWO DIFFERENT
 * INSTRUMENTS being quoted as "Brent":
 *
 *   ICE Brent front-month FUTURES  (Yahoo BZ=F)      08/03 83.77  08/04 79.36
 *   Brent Europe physical SPOT     (FRED DCOILBRENTEU) 08/03 88.90  (2-day lag)
 *
 * Spot runs roughly $7 to $9 above front-month futures and lags two business
 * days. Our own published history is the FUTURES series (we printed $83.73 for
 * 08/03 and $78.94 for 08/04), and futures are what the financial press and
 * Market Briefs quote. So futures it is, permanently.
 *
 * CONVENTION: report the LATEST COMPLETED SESSION CLOSE and its change versus
 * the session before it, both taken from this one series. That matches how we
 * already quote stocks and the 10-Year ("as of the August 4 close"), it is
 * exactly reproducible from a dated series, and it never mixes an intraday
 * quote from one source with a close from another. Do NOT reconcile this
 * against yesterday's published level from a different vendor; reconcile it
 * against the prior close this script prints.
 *
 * Keyless, no dependencies (https only), so it cannot hang on Drive
 * node_modules the way require('qrcode') does.
 *
 * IN-PROGRESS SESSIONS: Yahoo's daily bar for the CURRENT trading day is a live
 * tick, not a settlement, so on a morning run the newest row is unsettled. By
 * default this script drops any bar dated today (New York time) and reports the
 * last SETTLED session, which is what "as of the August 4 close" means in our
 * copy. Pass --include-today to quote the live in-progress bar instead.
 *
 * CONTRACT GUARD (added 2026-12-02, Harv's go): the continuous BZ=F series is
 * only "one series" if Yahoo maps both days to the same contract month, and it
 * does not always. It spliced Nov/Dec on 09/20 (-5.28% that was a calendar
 * spread), printed -1.18% the day after the 09/30 roll (true +4.37%), re-mapped
 * a settled bar to the next month a week before expiry on 10/25, and printed
 * -0.91% on 12/02 comparing February with January's final settle (true +4.81%).
 * So every run now:
 *   1. works out the FRONT MONTH for the reported session by ICE's rule (a
 *      contract expires on the last business day of the second month before
 *      delivery: January 2027 expired Mon Nov 30, 2026);
 *   2. pulls that explicit contract (Yahoo BZ<code><yy>.NYM) and checks BOTH
 *      days BZ=F used against it, to the cent;
 *   3. VERIFIED: prints as before. CORRECTED: BZ=F spliced, so it reports the
 *      front month's own two settles and prints a banner naming the contract;
 *      say so in economy.note. UNVERIFIED (exit 3): the contract could not be
 *      fetched or lacks the session; omit the oil card or check by hand.
 *
 * Usage:
 *   node get-brent.js                  # last settled session (USE THIS)
 *   node get-brent.js --json           # machine readable
 *   node get-brent.js --include-today  # include today's unsettled bar
 *   node get-brent.js --asof 2026-10-02  # replay as if run that day (testing)
 */
const https = require('https');

const BASE = 'https://query1.finance.yahoo.com/v8/finance/chart/';
const URL = BASE + 'BZ=F?range=3mo&interval=1d';
const MONTH_CODES = 'FGHJKMNQUVXZ';
const MONTH_NAMES = ['January', 'February', 'March', 'April', 'May', 'June', 'July',
  'August', 'September', 'October', 'November', 'December'];
const TOL = 0.015; // settlements are to the cent

// ---- ICE Brent expiry rule -------------------------------------------------
// UK holidays that can fall on the last weekday of a month (Good Friday, Easter
// Monday, the last Monday of May and of August), plus the Christmas and New Year
// days for completeness. Only the month-end ones change an expiry date.
function easterSunday(y) {
  const a = y % 19, b = Math.floor(y / 100), c = y % 100, d = Math.floor(b / 4), e = b % 4;
  const f = Math.floor((b + 8) / 25), g = Math.floor((b - f + 1) / 3);
  const h = (19 * a + b - d - g + 15) % 30, i = Math.floor(c / 4), k = c % 4;
  const l = (32 + 2 * e + 2 * i - h - k) % 7, m = Math.floor((a + 11 * h + 22 * l) / 451);
  const month = Math.floor((h + l - 7 * m + 114) / 31), day = ((h + l - 7 * m + 114) % 31) + 1;
  return Date.UTC(y, month - 1, day);
}
function lastMonday(y, m0) {
  const d = new Date(Date.UTC(y, m0 + 1, 0));
  while (d.getUTCDay() !== 1) d.setUTCDate(d.getUTCDate() - 1);
  return d.getTime();
}
function ukHolidays(y) {
  const DAY = 86400000, es = easterSunday(y);
  return new Set([es - 2 * DAY, es + DAY, lastMonday(y, 4), lastMonday(y, 7),
    Date.UTC(y, 0, 1), Date.UTC(y, 11, 25), Date.UTC(y, 11, 26)]);
}
// last business day of month m0 (0-based) in year y, as YYYY-MM-DD
function lastBusinessDay(y, m0) {
  const hol = ukHolidays(y);
  const d = new Date(Date.UTC(y, m0 + 1, 0));
  while (d.getUTCDay() === 0 || d.getUTCDay() === 6 || hol.has(d.getTime())) {
    d.setUTCDate(d.getUTCDate() - 1);
  }
  return d.toISOString().slice(0, 10);
}
// front-month contract for a session date (YYYY-MM-DD): the earliest delivery
// month whose expiry (last business day two months before it) is on or after it
function contractFor(dateStr) {
  const [y, m] = dateStr.split('-').map(Number);
  const m0 = m - 1;
  // the contract expiring at the end of THIS month is front through its last
  // business day; after that, the one expiring at the end of next month
  const add = dateStr <= lastBusinessDay(y, m0) ? 2 : 3;
  const t = new Date(Date.UTC(y, m0 + add, 1));
  const cy = t.getUTCFullYear(), cm0 = t.getUTCMonth();
  const e = new Date(Date.UTC(cy, cm0 - 2, 1)); // expiry month
  const code = `BZ${MONTH_CODES[cm0]}${String(cy).slice(2)}`;
  return {
    code,
    symbol: code + '.NYM',
    label: `${MONTH_NAMES[cm0]} ${cy}`,
    expires: lastBusinessDay(e.getUTCFullYear(), e.getUTCMonth()),
  };
}

function fetchJSON(url) {
  return new Promise((resolve, reject) => {
    https
      .get(url, { headers: { 'User-Agent': 'Mozilla/5.0' } }, (res) => {
        if (res.statusCode !== 200) {
          res.resume();
          return reject(new Error(`HTTP ${res.statusCode} from Yahoo`));
        }
        let body = '';
        res.setEncoding('utf8');
        res.on('data', (c) => (body += c));
        res.on('end', () => {
          try {
            resolve(JSON.parse(body));
          } catch (e) {
            reject(new Error('unparseable JSON from Yahoo'));
          }
        });
      })
      .on('error', reject);
  });
}

const ymd = (sec) => new Date(sec * 1000).toISOString().slice(0, 10);

const argVal = (flag) => {
  const i = process.argv.indexOf(flag);
  return i > -1 ? process.argv[i + 1] : null;
};

async function seriesRows(url, label) {
  const d = await fetchJSON(url);
  const r = d && d.chart && d.chart.result && d.chart.result[0];
  if (!r) throw new Error(`no chart result for ${label}`);
  const ts = r.timestamp || [];
  const closes = ((r.indicators.quote || [])[0] || {}).close || [];
  return ts
    .map((t, i) => ({ date: ymd(t), close: closes[i] }))
    .filter((x) => typeof x.close === 'number' && isFinite(x.close));
}

const fmtPct = (p) => `${p >= 0 ? '+' : ''}${p.toFixed(2)}%`;

(async () => {
  const wantJson = process.argv.includes('--json');
  const asof = argVal('--asof'); // YYYY-MM-DD, replay as if run that day
  if (asof && !/^\d{4}-\d{2}-\d{2}$/.test(asof)) throw new Error('--asof wants YYYY-MM-DD');

  let rows = await seriesRows(URL, 'BZ=F');

  // Today's bar is a live tick, not a settlement. Drop it unless asked.
  const todayNY =
    asof || new Date().toLocaleDateString('en-CA', { timeZone: 'America/New_York' });
  if (asof) rows = rows.filter((x) => x.date <= asof);
  let droppedLive = null;
  if (!process.argv.includes('--include-today')) {
    const lastRow = rows[rows.length - 1];
    if (lastRow && lastRow.date === todayNY) {
      droppedLive = lastRow;
      rows = rows.slice(0, -1);
    }
  }

  if (rows.length < 2) throw new Error('need at least 2 settled sessions');

  const last = rows[rows.length - 1];
  const prev = rows[rows.length - 2];

  // ---- contract guard ------------------------------------------------------
  const front = contractFor(last.date);
  let guard;
  try {
    const fr = await seriesRows(BASE + front.symbol + '?range=3mo&interval=1d', front.symbol);
    const at = (dt) => (fr.find((x) => x.date === dt) || {}).close;
    const fLast = at(last.date), fPrev = at(prev.date);
    if (typeof fLast !== 'number' || typeof fPrev !== 'number') {
      guard = { status: 'unverified',
        reason: `${front.symbol} has no bar for ${typeof fLast !== 'number' ? last.date : prev.date}` };
    } else {
      const okLast = Math.abs(fLast - last.close) <= TOL;
      const okPrev = Math.abs(fPrev - prev.close) <= TOL;
      guard = { status: okLast && okPrev ? 'verified' : 'corrected', fLast, fPrev,
        mismatch: [!okLast && last.date, !okPrev && prev.date].filter(Boolean) };
    }
  } catch (e) {
    guard = { status: 'unverified', reason: `${front.symbol}: ${e.message}` };
  }

  // the numbers we report: the front month's own two settles once verifiable
  const useClose = guard.status === 'corrected' ? guard.fLast : last.close;
  const usePrev = guard.status === 'corrected' ? guard.fPrev : prev.close;
  const chg = useClose - usePrev;
  const pct = (chg / usePrev) * 100;
  const bzfPct = ((last.close - prev.close) / prev.close) * 100;

  const out = {
    symbol: 'BZ=F',
    instrument: 'ICE Brent Crude front-month futures',
    contract: front.code,
    contract_month: front.label,
    contract_expires: front.expires,
    verification: guard.status,
    date: last.date,
    close: Number(useClose.toFixed(2)),
    prior_date: prev.date,
    prior_close: Number(usePrev.toFixed(2)),
    change: Number(chg.toFixed(2)),
    change_pct: Number(pct.toFixed(2)),
    bzf_raw: guard.status === 'corrected'
      ? { close: Number(last.close.toFixed(2)), prior_close: Number(prev.close.toFixed(2)),
          change_pct: Number(bzfPct.toFixed(2)), spliced_dates: guard.mismatch }
      : null,
    unverified_reason: guard.status === 'unverified' ? guard.reason : null,
    settled: droppedLive ? true : last.date !== todayNY,
    live_bar_excluded: droppedLive
      ? { date: droppedLive.date, price: Number(droppedLive.close.toFixed(2)) }
      : null,
    // ready to paste into daily-market-template.json economy.wti
    template_value: `$${useClose.toFixed(2)} (${fmtPct(pct)})`,
    source_url: `https://finance.yahoo.com/quote/${front.symbol}/`,
  };

  if (wantJson) {
    console.log(JSON.stringify(out, null, 2));
    if (guard.status === 'unverified') process.exitCode = 3;
    return;
  }

  console.log(`Brent (ICE front-month futures; front month for ${out.date} is ` +
    `${front.label}, ${front.code}, expires ${front.expires})`);
  if (droppedLive) {
    console.log(
      `  [excluded ${droppedLive.date} live tick $${droppedLive.close.toFixed(2)}, ` +
        'session not settled]'
    );
  }
  if (guard.status === 'corrected') {
    console.log('');
    console.log('  ⚠️  CONTRACT SPLICE CORRECTED: BZ=F does not match ' + front.code +
      ' on ' + guard.mismatch.join(' and ') + '.');
    console.log(`      BZ=F said $${last.close.toFixed(2)} vs $${prev.close.toFixed(2)} ` +
      `(${fmtPct(bzfPct)}), a change across two contract months.`);
    console.log(`      Reporting ${front.label}'s own settles instead. Say so in economy.note.`);
    console.log('');
  }
  if (guard.status === 'unverified') {
    console.log('');
    console.log(`  ❌ UNVERIFIED: could not check the contract (${guard.reason}).`);
    console.log('     BZ=F numbers below may span two contract months. Omit the oil card,');
    console.log(`     or check ${front.symbol} and CNBC @LCO.1 settlePrice by hand.`);
    console.log('');
  }
  console.log(`  ${out.date} close : $${out.close.toFixed(2)}   <- report this`);
  console.log(`  ${out.prior_date} close : $${out.prior_close.toFixed(2)}`);
  console.log(
    `  change        : ${out.change >= 0 ? '+' : ''}${out.change.toFixed(2)} ` +
      `(${fmtPct(out.change_pct)})`
  );
  console.log(`  contract check: ${guard.status.toUpperCase()}` +
    (guard.status === 'verified' ? ` (both days match ${front.code} to the cent)` : ''));
  console.log();
  console.log(`  economy.wti   -> "${out.template_value}"`);
  console.log(`  oil_label     -> "Brent Crude"`);
  console.log(`  note          -> Brent is the ${out.date} settlement of the ${front.label} contract` +
    (guard.status === 'corrected' ? `, against its own ${out.prior_date} settlement.` : '.'));
  if (guard.status === 'unverified') process.exitCode = 3;
})().catch((e) => {
  console.error('❌ get-brent.js failed:', e.message);
  console.error(
    '   Fallback: FRED DCOILBRENTEU is a DIFFERENT instrument (spot, ~$7-9 higher,\n' +
      '   2-day lag). Do not substitute it. Omit the oil card instead.'
  );
  process.exit(1);
});
