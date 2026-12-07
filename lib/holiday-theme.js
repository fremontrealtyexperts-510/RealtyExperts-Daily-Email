/**
 * lib/holiday-theme.js: optional seasonal styling for the daily report, plus the photo
 * gallery for top_note. Added Monday, December 7, 2026 for the REALTY EXPERTS® Holiday
 * Party edition (Harv: put the party photos at the top, Christmas look, keep it simple).
 * Zero dependencies.
 *
 * OPT IN PER DAY in daily-market-template.json:
 *   "theme": "holiday"                         festive ribbon, Holiday Edition line,
 *                                              evergreen top panel, footer greeting
 *       ("christmas" is accepted too). Greetings say Happy Holidays, never Merry
 *       Christmas (Harv, 12/07/26: "we want to say Happy Holiday").
 *   "top_note": { ..., "gallery": [ {url, alt, wide?}, ... ], "sign_off": "..." }
 *       gallery renders after the body paragraphs: a `wide` photo takes the full width,
 *       the others pair up two to a row (a lone leftover goes full width).
 *       sign_off is one closing line in serif italic.
 * With no theme and no gallery every helper returns '' (or the normal colors), so an
 * ordinary day renders exactly as before. Delete the keys the next day.
 *
 * Email safe on purpose: tables, bgcolor and inline styles only (Outlook ignores flex
 * and <style>), and nothing DOMPurify strips from an Agent Hub note body.
 */

const XMAS = {
  evergreen: '#173B2C',
  cranberry: '#A3202D',
  gold: '#D4AF37',
  goldText: '#E9CB6B',
  cream: '#F4EFE1',
  creamSoft: '#D6CFBC',
  frame: '#B89A3E',
};

function isHolidayTheme(data) {
  const t = data ? String(data.theme || '').toLowerCase() : '';
  return t === 'holiday' || t === 'christmas';
}

function escAttr(s) {
  return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/"/g, '&quot;').replace(/</g, '&lt;');
}

// A thin ribbon: cranberry, gold, evergreen, gold, cranberry.
function ribbon(heightPx = 6) {
  const cells = [XMAS.cranberry, XMAS.gold, XMAS.evergreen, XMAS.gold, XMAS.cranberry]
    .map(c => `<td width="20%" bgcolor="${c}" style="background-color:${c};height:${heightPx}px;font-size:1px;line-height:1px;">&nbsp;</td>`)
    .join('');
  return `<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="border-collapse:collapse;"><tr>${cells}</tr></table>`;
}

/**
 * Photo gallery. items: [{url, alt, wide}]. opts:
 *   maxWidth   px width of a full row (email container content width)
 *   gap        px between photos
 *   frame      border color
 *   lightbox   true only on the GitHub Pages web copy (adds its zoom onclick)
 */
function galleryHtml(items, opts = {}) {
  const list = (items || []).filter(g => g && g.url);
  if (!list.length) return '';
  const maxWidth = opts.maxWidth || 600;
  const gap = opts.gap == null ? 10 : opts.gap;
  const frame = opts.frame || XMAS.frame;
  const half = Math.floor((maxWidth - gap) / 2);
  const zoom = opts.lightbox ? ' onclick="openLightbox(this.href); return false;"' : '';
  const cls = opts.lightbox ? ' class="clickable-image"' : '';
  const img = (g, w) => `<a href="${escAttr(g.url)}" target="_blank" rel="noopener noreferrer"${zoom} style="display:block;text-decoration:none;"><img src="${escAttr(g.url)}" alt="${escAttr(g.alt)}" width="${w}"${cls} style="display:block;width:100%;max-width:${w}px;height:auto;border:1px solid ${frame};" /></a>`;

  const rows = [];
  let pending = null;
  for (const g of list) {
    if (g.wide) {
      if (pending) { rows.push([pending]); pending = null; }
      rows.push([g]);
    } else if (pending) {
      rows.push([pending, g]);
      pending = null;
    } else {
      pending = g;
    }
  }
  if (pending) rows.push([pending]);

  const table = (inner) => `<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="border-collapse:collapse;margin:0 0 ${gap}px;"><tr>${inner}</tr></table>`;
  return rows.map(r => (r.length === 1
    ? table(`<td valign="top" style="padding:0;">${img(r[0], maxWidth)}</td>`)
    : table(`<td width="50%" valign="top" style="padding:0 ${Math.floor(gap / 2)}px 0 0;">${img(r[0], half)}</td><td width="50%" valign="top" style="padding:0 0 0 ${Math.ceil(gap / 2)}px;">${img(r[1], half)}</td>`)
  )).join('\n');
}

// Small centered ornament line for the evergreen panel.
function ornament(color = XMAS.goldText) {
  return `<div style="text-align:center;font-size:12px;letter-spacing:10px;color:${color};margin:4px 0 8px;">&#10022;&#10022;&#10022;</div>`;
}

module.exports = { XMAS, isHolidayTheme, ribbon, galleryHtml, ornament, escAttr };
