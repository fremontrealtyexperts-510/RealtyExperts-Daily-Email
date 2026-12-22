// Preloaded into a script under test (node --require ./tests/fake-drive.js). A pretend Google
// Drive with the real export and a newer look-alike that a stranger shared with the service
// account from their own folder. Nothing here reaches the network or the real key file.
const https = require('https');
const crypto = require('crypto');
const fs = require('fs');
const { EventEmitter } = require('events');
const { EXPORTS_FOLDER } = require('../lib/mls-export');

const mimeType = 'application/vnd.google-apps.spreadsheet';
const FILES = [ // last changed first, as Drive lists them
  { id: 'look-alike', name: 'MLS_Defined_Spread_Sheet_4 - 122326', mimeType, modifiedTime: '2026-12-23T16:00:00Z', parents: ['someone-elses-folder'] },
  { id: 'real', name: 'MLS_Defined_Spread_Sheet_4 - 122226', mimeType, modifiedTime: '2026-12-22T16:00:00Z', parents: [EXPORTS_FOLDER] },
];
// Too few columns for generate-live-inventory.js and a "####" price for mls-pipeline.js, so
// both stop right after choosing their file, before they write or draw anything.
const SHEET = [['MLS No', 'Status', 'LP'], ['A1', 'ACTV', '#########']];

function answer(url) {
  const { hostname, pathname, searchParams } = new URL(url);
  if (hostname === 'oauth2.googleapis.com') return { access_token: 'pretend' };
  if (hostname === 'sheets.googleapis.com') return { values: SHEET };
  if (pathname === '/drive/v3/files') {
    const locked = searchParams.get('q').includes(`'${EXPORTS_FOLDER}' in parents`);
    const fields = searchParams.get('fields').match(/files\((.*)\)/)[1].split(',');
    return { files: FILES.filter((f) => !locked || f.parents.includes(EXPORTS_FOLDER))
      .map((f) => Object.fromEntries(fields.map((k) => [k, f[k]]))) };
  }
  throw new Error(`the pretend Drive has no answer for ${url}`);
}

https.request = https.get = (url, options, onResponse) => {
  process.nextTick(() => {
    const res = Object.assign(new EventEmitter(), { statusCode: 200 });
    onResponse(res);
    res.emit('data', Buffer.from(JSON.stringify(answer(url))));
    res.emit('end');
  });
  return Object.assign(new EventEmitter(), { write() {}, end() {} });
};
crypto.createSign = () => ({ update() { return this; }, sign: () => 'pretend' });
const readFileSync = fs.readFileSync;
fs.readFileSync = (file, ...rest) => (String(file).endsWith('google-drive.json')
  ? '{"client_email":"pretend","private_key":"pretend"}' : readFileSync(file, ...rest));
