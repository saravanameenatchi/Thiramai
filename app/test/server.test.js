import test, { before, after } from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { spawn } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { walk } from './helpers.js';

const here = path.dirname(fileURLToPath(import.meta.url));
const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'lti-srv-'));
const port = 8800 + Math.floor(Math.random() * 150);
let child;
const csv = (b) => 'date,open,high,low,close,volume\n' + b.date.map((d, i) => [d, b.o[i], b.h[i], b.l[i], b.c[i], b.v[i]].join(',')).join('\n');

before(async () => {
  fs.writeFileSync(path.join(dir, 'FAKE.csv'), csv(walk({ n: 1400, seed: 21 })));
  fs.writeFileSync(path.join(dir, 'SPY.csv'), csv(walk({ n: 1400, seed: 22, p0: 300, vol: 0.009 })));
  child = spawn(process.execPath, [path.join(here, '..', 'server.js')], { env: { ...process.env, PORT: String(port), LTI_OFFLINE: '1', LTI_LOCAL_DIR: dir, LTI_CACHE_DIR: path.join(dir, 'cache') }, stdio: 'ignore' });
  for (let i = 0; i < 40; i++) { try { if ((await fetch(`http://127.0.0.1:${port}/api/health`)).ok) return; } catch { /* wait */ } await new Promise((r) => setTimeout(r, 150)); }
  throw new Error('server did not start');
});
after(() => { child && child.kill(); fs.rmSync(dir, { recursive: true, force: true }); });

const get = (p) => fetch(`http://127.0.0.1:${port}${p}`);

test('analyze returns bars, series, events and a plan (local CSV data, no network)', async () => {
  const r = await get('/api/analyze?symbol=FAKE');
  assert.equal(r.status, 200);
  const j = await r.json();
  assert.equal(j.meta.symbol, 'FAKE'); assert.ok(j.bars.length > 1000);
  assert.equal(j.series.sma200.length, j.bars.length);
  assert.ok(j.now.key && j.now.plan); assert.ok(Array.isArray(j.table));
  assert.ok(j.warnings.some((w) => /local price files/i.test(w)));
});

test('parameter overrides change the result and unknown parameters are ignored', async () => {
  const base = await (await get('/api/analyze?symbol=FAKE')).json();
  const p = encodeURIComponent(JSON.stringify({ entryThr: 0.9, trailMult: 3, evil: 1, maxWait: 'x' }));
  const alt = await (await get('/api/analyze?symbol=FAKE&params=' + p)).json();
  assert.equal(alt.params.trailMult, 3); assert.equal(alt.params.entryThr, 0.9);
  assert.equal(alt.params.evil, undefined); assert.equal(alt.params.maxWait, base.defaults.maxWait);
});

test('scan returns compact rows and reports unknown symbols as errors, not crashes', async () => {
  const j = await (await get('/api/scan?symbols=FAKE,NOPE')).json();
  assert.equal(j.rows.length, 2);
  assert.ok(j.rows[0].key); assert.ok(j.rows[1].error);
});

test('input validation and static file safety', async () => {
  assert.equal((await get('/api/analyze?symbol=%3Cscript%3E')).status, 400);
  assert.equal((await get('/api/analyze')).status, 400);
  assert.ok([403, 404].includes((await get('/..%2f..%2fpackage.json')).status));
  assert.equal((await get('/')).status, 200);
  assert.equal((await get('/vendor/lightweight-charts.standalone.production.js')).status, 200);
});

test('AI endpoints: status works, a run needs credentials and a same-site header', async () => {
  const st = await (await get('/api/ai/status')).json();
  assert.equal(typeof st.configured, 'boolean'); assert.ok(st.model);
  const bad = await fetch(`http://127.0.0.1:${port}/api/ai/run`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ symbols: ['FAKE'] }) });
  assert.equal(bad.status, 403);
  const cross = await fetch(`http://127.0.0.1:${port}/api/ai/run`, { method: 'POST', headers: { 'Content-Type': 'application/json', Origin: 'https://evil.example', 'X-LTI': '1' }, body: JSON.stringify({ symbols: ['FAKE'] }) });
  assert.equal(cross.status, 403);
  if (!st.configured) {
    const r = await fetch(`http://127.0.0.1:${port}/api/ai/run`, { method: 'POST', headers: { 'Content-Type': 'application/json', 'X-LTI': '1' }, body: JSON.stringify({ symbols: ['FAKE'] }) });
    assert.equal(r.status, 400); assert.match((await r.json()).error, /ANTHROPIC_API_KEY/);
  }
});
