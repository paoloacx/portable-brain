import assert from 'node:assert/strict';
import http from 'node:http';
import {chromium} from 'playwright';
import worker from './site/_worker.js';

const server = http.createServer(async (req, res) => {
  const r = await worker.fetch(new Request('http://127.0.0.1:9321' + req.url, {method: req.method}));
  res.writeHead(r.status, Object.fromEntries(r.headers));
  res.end(Buffer.from(await r.arrayBuffer()));
});
await new Promise(r => server.listen(9321, '127.0.0.1', r));
const browser = await chromium.launch();

try {
  for (const [lang, path] of [['es', '/facil.html'], ['en', '/easy.html']]) {
    for (const width of [320, 390, 1440]) {
      const ctx = await browser.newContext({
        viewport: {width, height: 960},
        permissions: ['clipboard-read', 'clipboard-write']
      });
      const page = await ctx.newPage();
      const errors = [];
      const requests = [];
      page.on('pageerror', e => errors.push(e.message));
      page.on('request', r => requests.push(r));

      await page.goto('http://127.0.0.1:9321' + path);
      assert.equal(await page.locator('html').getAttribute('lang'), lang);
      assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), `overflow ${lang} ${width}`);

      const loaded = requests.length;
      await ctx.setOffline(true);

      // Switch AI platform pills and verify tailored tips
      await page.locator('button[data-ai="claude"]').click();
      assert.ok((await page.locator('#ai-tip').innerText()).includes('Claude'));
      await page.locator('button[data-ai="chatgpt"]').click();
      assert.ok((await page.locator('#ai-tip').innerText()).includes('ChatGPT'));

      // Default mode is "move"
      await page.locator('#easy-copy').click();
      const moveClip = await page.evaluate(() => navigator.clipboard.readText());
      assert.ok(moveClip.includes('export-guide.txt'));
      assert.ok(moveClip.includes(lang === 'es' ? 'in Spanish' : 'in English'));

      // Switch to "save" mode
      await page.locator('button[data-goal="save"]').click();
      await page.locator('#easy-copy').click();
      const saveClip = await page.evaluate(() => navigator.clipboard.readText());
      assert.ok(saveClip.includes('WITHOUT CHANGING ASSISTANTS'));
      assert.ok(saveClip.includes('brain-continuity-agreement/0.1-draft'));

      // Switch to "read" mode: copy button hidden, next link points to consult
      await page.locator('button[data-goal="read"]').click();
      assert.ok(await page.locator('#easy-copy').isHidden());
      const nextHref = await page.locator('#easy-next').getAttribute('href');
      assert.equal(nextHref, lang === 'es' ? '/consult.html' : '/consult-en.html');

      assert.equal(requests.length, loaded);
      assert.deepEqual(await page.evaluate(() => ({local: localStorage.length, session: sessionStorage.length})), {local: 0, session: 0});
      assert.deepEqual(errors, []);
      await ctx.close();
    }
  }
  console.log('PASS easy mode ES/EN 320/390/1440: 3-goal switcher, offline clipboard copy, zero storage/network/errors/overflow.');
} finally {
  await browser.close();
  server.close();
}
