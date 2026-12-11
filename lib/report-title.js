'use strict';
/**
 * lib/report-title.js: the ONE place the daily report's title is built.
 *
 * Harv, Friday 12/11/26: "make a unique title so it'll kind of make people click
 * and read the report ... do something humorous, but at the same time data need
 * to be correct." So the template may carry an optional `title_hook`, which goes
 * FIRST (it is what an inbox shows), followed by the standard title:
 *
 *   Rates Stuck on Unlucky 7 + ... | "At a Glance" Local Housing STATS and News 12/11/26
 *
 * Without `title_hook` the title is byte identical to before.
 *
 * The standard title stays in full on purpose: check-surfaces.sh finds the sent
 * email by 'At a Glance' + the MM/DD/YY date, and verify-broadcast.js finds the
 * "[Agent Hub] Confirmation: <title>" email by the date. Both still match.
 *
 * The hook must be plain printable ASCII with no apostrophes or quotes: the
 * Supabase notes-api mailer smart-quotes the note title and then writes a broken
 * RFC 2047 Subject (memory project_open_supabase_encoding_bug.md), and the note
 * title becomes the broadcast's subject. No dashes either (house style).
 */

const BASE = (date) => `"At a Glance" Local Housing STATS and News ${date}`;

function checkHook(hook) {
  if (/[^\x20-\x7E]/.test(hook)) throw new Error(`title_hook must be plain ASCII: ${JSON.stringify(hook)}`);
  if (/['"`]/.test(hook)) throw new Error(`title_hook must not contain quotes or apostrophes: ${JSON.stringify(hook)}`);
  if (/ - |--/.test(hook)) throw new Error(`title_hook must not use a dash: ${JSON.stringify(hook)}`);
  if (hook.length > 90) throw new Error(`title_hook is ${hook.length} chars; keep it under 90`);
}

function reportTitle(data) {
  const base = BASE(data.date);
  const hook = (data.title_hook || '').trim();
  if (!hook) return base;
  checkHook(hook);
  return `${hook} | ${base}`;
}

module.exports = { reportTitle, BASE };
