import assert from 'node:assert/strict';
import {execFileSync} from 'node:child_process';
import fs from 'node:fs';
import http from 'node:http';
import os from 'node:os';
import path from 'node:path';
import {chromium} from 'playwright';
import worker from './site/_worker.js';
import {buildBrainBundle} from './site/brain-zip.js';
import {scanSensitiveItems, buildRepairPrompt} from './site/copy-helpers.js';

// 1. Unit-test ZIP integrity with Python's stdlib zipfile (CRC-32 + UTF-8 filenames + exact JSON)
const example = JSON.parse(fs.readFileSync('./site/example.json', 'utf8'));
for (const lang of ['es', 'en']) {
  const bundle = buildBrainBundle(example, {lang});
  const tmpZip = path.join(os.tmpdir(), `pb-test-${lang}-${Date.now()}.zip`);
  fs.writeFileSync(tmpZip, bundle.bytes);
  try {
    const pyOut = execFileSync('python3', ['-c', `
import json, sys, zipfile
with zipfile.ZipFile(sys.argv[1], 'r') as zf:
    assert zf.testzip() is None, 'CRC check failed'
    names = zf.namelist()
    assert len(names) == 4, names
    json_name = [n for n in names if n.endswith('.json')][0]
    parsed = json.loads(zf.read(json_name).decode('utf-8'))
    assert parsed['package_id'] == 'context-demo-fictional-001'
    md_name = [n for n in names if n.endswith('.md')][0]
    assert 'Huerto Demo' in zf.read(md_name).decode('utf-8')
print('ZIP_OK', len(names))
`, tmpZip], {encoding: 'utf8'});
    assert.ok(pyOut.includes('ZIP_OK 4'));
  } finally {
    fs.rmSync(tmpZip, {force: true});
  }
}

// 2. Unit-test heuristic sensitive-data scanner (synthetic fake strings only; never echoes secret)
const fakeSensitivePkg = {
  memories: [
    {id: 'm-key', text: 'Fictional key sk-1234567890abcdefghijklmnop'},
    {id: 'm-safe', text: 'Normal memory about gardening'}
  ],
  instructions: [{id: 'i-iban', text: 'Fictional IBAN ES91 2100 0418 4502 0005 1332'}],
  works: []
};
const hits = scanSensitiveItems(fakeSensitivePkg);
assert.equal(hits.length, 2);
assert.equal(hits[0].id, 'm-key');
assert.ok(hits[0].kinds.includes('key'));
assert.equal(hits[1].id, 'i-iban');
assert.ok(hits[1].kinds.includes('iban'));
assert.ok(buildRepairPrompt('missing field', 'es').includes('missing field'));

// 3. Browser E2E: /copy.html search/filter, repair prompt, sensitive alert, ZIP download, and /diff.html ES/EN
const server = http.createServer(async (req, res) => {
  const r = await worker.fetch(new Request('http://127.0.0.1:9322' + req.url, {method: req.method}));
  res.writeHead(r.status, Object.fromEntries(r.headers));
  res.end(Buffer.from(await r.arrayBuffer()));
});
await new Promise(r => server.listen(9322, '127.0.0.1', r));
const browser = await chromium.launch();

try {
  // Test /copy.html new features (ES & EN)
  for (const [lang, copyPath] of [['es', '/copy.html'], ['en', '/copy-en.html']]) {
    const ctx = await browser.newContext({
      viewport: {width: 390, height: 900},
      permissions: ['clipboard-read', 'clipboard-write'],
      acceptDownloads: true
    });
    const page = await ctx.newPage();
    const errors = [];
    page.on('pageerror', e => errors.push(e.message));
    await page.goto('http://127.0.0.1:9322' + copyPath);

    // Invalid JSON triggers 1-click repair box
    await page.locator('#package-file').setInputFiles({
      name: 'broken.json',
      mimeType: 'application/json',
      buffer: Buffer.from('{not valid json')
    });
    await page.locator('#repair-box').waitFor({state: 'visible'});
    await page.locator('#copy-repair').click();
    const repairClip = await page.evaluate(() => navigator.clipboard.readText());
    assert.ok(repairClip.includes('portable-brain.schema.json'));

    // Sensitive data warning + search filter + ZIP download
    const pkgWithSecret = JSON.parse(JSON.stringify(example));
    pkgWithSecret.memories[0].text = 'Synthetic token sk-1234567890abcdefghijklmnop for testing';
    await page.locator('#package-file').setInputFiles({
      name: 'secret-test.json',
      mimeType: 'application/json',
      buffer: Buffer.from(JSON.stringify(pkgWithSecret))
    });
    await page.locator('#sensitive-alert').waitFor({state: 'visible'});
    const alertText = await page.locator('#sensitive-alert').innerText();
    assert.ok(alertText.includes('fictional-project'));
    assert.ok(!alertText.includes('sk-1234567890'));

    // Search filter
    await page.locator('#filter-query').fill('fictional-tone');
    assert.ok((await page.locator('#filter-count').innerText()).includes('1'));
    await page.locator('#filter-query').fill('');

    // Select all & download ZIP bundle
    await page.locator('#select-all').click();
    const dl = page.waitForEvent('download');
    await page.locator('#download-zip').click();
    const download = await dl;
    assert.ok(download.suggestedFilename().endsWith('.zip'));
    const zipPath = await download.path();
    const check = execFileSync('python3', ['-c', `
import sys, zipfile
with zipfile.ZipFile(sys.argv[1], 'r') as zf:
    assert zf.testzip() is None
    print(len(zf.namelist()))
`, zipPath], {encoding: 'utf8'}).trim();
    assert.equal(check, '4');

    assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
    assert.deepEqual(await page.evaluate(() => ({local: localStorage.length, session: sessionStorage.length})), {local: 0, session: 0});
    assert.deepEqual(errors, []);
    await ctx.close();
  }

  // Test /diff.html & /diff-en.html across 320/390/1440 offline
  for (const [lang, diffPath] of [['es', '/diff.html'], ['en', '/diff-en.html']]) {
    for (const width of [320, 390, 1440]) {
      const ctx = await browser.newContext({viewport: {width, height: 900}});
      const page = await ctx.newPage();
      const errors = [];
      page.on('pageerror', e => errors.push(e.message));
      await page.goto('http://127.0.0.1:9322' + diffPath);
      await ctx.setOffline(true);
      await page.locator('#diff-demo').click();
      await page.locator('#diff-result').waitFor({state: 'visible'});
      assert.equal(await page.locator('#stat-added').innerText(), '+1');
      assert.equal(await page.locator('#stat-changed').innerText(), '~2');
      assert.equal(await page.locator('#stat-removed').innerText(), '−1');
      assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), `diff overflow ${lang} ${width}`);
      assert.deepEqual(await page.evaluate(() => ({local: localStorage.length, session: sessionStorage.length})), {local: 0, session: 0});
      assert.deepEqual(errors, []);
      await ctx.close();
    }
  }

  console.log('PASS bundle + helpers + diff ES/EN: valid ZIP (CRC-32 verified), heuristic secret alert without leaking value, 1-click repair prompt, search/filter, offline diff comparator 320/390/1440.');
} finally {
  await browser.close();
  server.close();
}
