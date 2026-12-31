// refresh-live-inventory.sh, run for real against a stand-in for GitHub: a git repo in a temp folder.
// Faked: the two web answers (the public page and GitHub's list of website builds), the gh sign-in and
// the MLS reader. Bash, git, python and the script itself are the real ones.
//
// Why: on Wednesday, December 30, 2026 GitHub's builds were backed up for hours. The public page still
// showed the old date, so the 3:00 and 3:30 PM runs pushed the same numbers again, and each push
// cancelled the build that was waiting and sent our update to the back of the line.
const test = require('node:test');
const assert = require('node:assert/strict');
const { execFile, execFileSync } = require('node:child_process');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');

const SCRIPT = path.join(__dirname, '..', 'refresh-live-inventory.sh');
const REPO_URL = 'https://github.com/fremontrealtyexperts-510/RealtyExperts-Daily-Email.git';
const OLD = '12/22/26';
const TODAY = '12/30/26'; // the export the MLS reader finds in every run below

// one website build, the way GitHub lists it (newest first)
const build = (status, conclusion) => ({
  id: 52840457001, name: 'pages build and deployment', path: 'dynamic/pages/pages-build-deployment',
  event: 'dynamic', head_branch: 'main', head_sha: 'b182423', status, conclusion, created_at: '2026-12-30T21:11:00Z',
});

// page: the date the public page shows. repo: the date already in the repo.
// builds: GitHub's list, or null when GitHub does not answer.
async function refresh(t, { page, repo, builds }) {
  const tmp = fs.realpathSync(fs.mkdtempSync(path.join(os.tmpdir(), 'live-inv-test-')));
  t.after(() => fs.rmSync(tmp, { recursive: true, force: true }));
  const at = (...p) => path.join(tmp, ...p);
  const write = (file, text, mode = 0o644) => {
    fs.mkdirSync(path.dirname(at(file)), { recursive: true });
    fs.writeFileSync(at(file), text, { mode });
  };

  write('home/.gitconfig', `[url "file://${at('remote.git')}"]\n\tinsteadOf = ${REPO_URL}\n[user]\n\tname = Test\n\temail = test@example.com\n`);
  write('src/generate-live-inventory.js', `const fs = require('fs');
fs.writeFileSync('live-inventory.json', JSON.stringify({ date: '${TODAY}', generatedAt: new Date().toISOString(), cities: [] }));
fs.writeFileSync('inventory-history.json', JSON.stringify({ dates: ['${TODAY}'] }));
`);
  write('src/trigger-net-rebuild.sh', '#!/bin/bash\nexit 0\n', 0o755);
  write('page.json', JSON.stringify({ date: page }));
  if (builds) write('builds.json', JSON.stringify({ total_count: builds.length, workflow_runs: builds }));
  write('bin/gh', '#!/bin/bash\necho not-a-real-token\n', 0o755);
  write('bin/curl', `#!/bin/bash
for a in "$@"; do
  case "$a" in
    https://fremontrealtyexperts-510.github.io/*) answer="${at('page.json')}" ;;
    https://api.github.com/*) answer="${at('builds.json')}" ;;
  esac
done
[ -f "$answer" ] && exec cat "$answer"
exit 22
`, 0o755);

  const env = { ...process.env, HOME: at('home'), GIT_CONFIG_NOSYSTEM: '1' };
  const git = (...args) => execFileSync('git', args, { env, encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe'] }).trim();
  write('seed/live-inventory.json', JSON.stringify({ date: repo, generatedAt: '2026-12-30T21:08:00Z', cities: [] }));
  git('init', '-q', '--bare', '-b', 'main', at('remote.git'));
  git('init', '-q', '-b', 'main', at('seed'));
  git('-C', at('seed'), 'add', '.');
  git('-C', at('seed'), 'commit', '-q', '-m', 'what the repo holds before this run');
  git('-C', at('seed'), 'push', '-q', at('remote.git'), 'main');

  const options = {
    timeout: 60000,
    env: {
      ...env,
      PATH: `${at('bin')}:${process.env.PATH}`,
      LIVE_INV_SRC_DIR: at('src'),
      LIVE_INV_STAGE: at('stage'),
      LIVE_INV_PUSH_DIR: at('push'), // never the folder a real run uses
    },
  };
  await new Promise((done, stop) => execFile('/bin/bash', [SCRIPT], options, (error, out, err) =>
    error ? stop(new Error(`the job stopped with an error:\n${out}${err}`)) : done()));
  return {
    pushes: Number(git('--git-dir', at('remote.git'), 'rev-list', '--count', 'main')) - 1,
    repoDate: JSON.parse(git('--git-dir', at('remote.git'), 'show', 'main:live-inventory.json')).date,
  };
}

test.describe('refresh-live-inventory.sh', { concurrency: true }, () => {
  for (const status of ['queued', 'in_progress']) {
    test.it(`a website build that is ${status} is left alone when the repo already has today's numbers`, async t => {
      const run = await refresh(t, { page: OLD, repo: TODAY, builds: [build(status, null), build('completed', 'cancelled')] });
      assert.equal(run.pushes, 0);
    });
  }

  test.it('a finished build is left alone while the public page catches up', async t => {
    const run = await refresh(t, { page: OLD, repo: TODAY, builds: [build('completed', 'success'), build('completed', 'failure')] });
    assert.equal(run.pushes, 0);
  });

  test.it('nothing is pushed again when GitHub does not say how the build is doing', async t => {
    const run = await refresh(t, { page: OLD, repo: TODAY, builds: null });
    assert.equal(run.pushes, 0);
  });

  test.it('a failed website build is retried with a new push', async t => {
    const run = await refresh(t, { page: OLD, repo: TODAY, builds: [build('completed', 'failure'), build('completed', 'success')] });
    assert.equal(run.pushes, 1);
  });

  test.it('new MLS numbers go out even while another build is waiting', async t => {
    const run = await refresh(t, { page: OLD, repo: OLD, builds: [build('queued', null)] });
    assert.equal(run.pushes, 1);
    assert.equal(run.repoDate, TODAY);
  });
});
