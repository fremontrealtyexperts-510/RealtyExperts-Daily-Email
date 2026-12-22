/**
 * lib/mls-export.js
 * The day's MLS export, found by its date, as { city, status, type } listings.
 *
 * Source for both inventory charts (harvrealtor.com and the Agent Hub) and for the
 * Stage 5 checker. Until 12/22/26 they read the master sheet's RE-v2 and Interactive
 * tabs, whose formulas also count rows pasted below the export: Fremont showed 214
 * active homes when the export had 116. A daily export lists each home once, so
 * toListings() refuses one that repeats a home.
 */

const sa = require('./google-sa');

const EXPORTS_QUERY = "(name contains 'MLS_Defined' or name contains 'MLS_Listing_Summary')"
  + " and mimeType='application/vnd.google-apps.spreadsheet' and trashed=false";
const RANGE = 'A1:U10000'; // no tab name -> first sheet of the dated file

// The Drive folder "Daily-Realty-Experts". Anyone who knows the service account's address
// can share a sheet with it, so only a file in this folder counts as the day's export.
const EXPORTS_FOLDER = '1rtcSYiJnjEG29488p1igwwZ6eJES6Ie6';

// Paragon's spellings -> display names.
const CITY_ALIASES = {
  'CASTROVAEY': 'CASTRO VALLEY',
  'CASTROVALLEY': 'CASTRO VALLEY',
  'SANLEANDRO': 'SAN LEANDRO',
  'UNIONCITY': 'UNION CITY',
  'SANRAMON': 'SAN RAMON',
};

const cell = (row, i) => String(row[i] == null ? '' : row[i]).trim().toUpperCase();

function cleanCity(name) {
  return CITY_ALIASES[name.replace(/\s+/g, '')] || name;
}

/** The export whose name ends in the report date's MMDDYY. `files` is newest first. */
function pickExport(files, date) {
  const want = date.replace(/\//g, '');
  const exports = files.filter((f) => (f.parents || []).includes(EXPORTS_FOLDER));
  const found = exports.find((f) => (f.name.match(/(\d{6})\s*$/) || [])[1] === want);
  if (!found) {
    throw new Error(`no MLS export in the Daily-Realty-Experts folder is named for ${date} (newest there: "${exports.length ? exports[0].name : 'none'}"); upload it or fix its name in Drive`);
  }
  return found;
}

/** Raw sheet rows (header first) -> [{ city, status, type }]. */
function toListings(rows) {
  const header = (rows[0] || []).map((h) => String(h).trim());
  const [id, status, city, type] = ['MLS No', 'Status', 'City', 'BT'].map((name) => {
    const i = header.indexOf(name);
    if (i === -1) throw new Error(`the MLS export has no "${name}" column (got: ${header.join(' | ')})`);
    return i;
  });
  const homes = rows.slice(1).filter((row) => cell(row, id));
  const repeats = homes.length - new Set(homes.map((row) => cell(row, id))).size;
  if (repeats) throw new Error(`the MLS export repeats ${repeats} listing(s), so its counts would be too high; remove the extra rows`);
  return homes.map((row) => ({ city: cleanCity(cell(row, city)), status: cell(row, status), type: cell(row, type) }));
}

/** Read the listings in the export for `date` ("MM/DD/YY"). */
async function loadListings(date) {
  const token = await sa.getAccessToken(`${sa.SCOPES.DRIVE_RO} ${sa.SCOPES.SHEETS_RO}`);
  const file = pickExport(await sa.listDriveFiles(EXPORTS_QUERY, token), date);
  return toListings(await sa.getSheetValues(file.id, RANGE, token));
}

module.exports = { loadListings, pickExport, toListings, EXPORTS_FOLDER };
