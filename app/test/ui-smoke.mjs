// UI smoke test: drives headless Chrome through the DevTools protocol (no extra packages).
// Usage: node test/ui-smoke.mjs [baseUrl] [outDir]      (server must be running; needs Google Chrome / Chromium)
// Fails on any uncaught exception or console.error in the page, and saves screenshots to outDir.
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';

const base = process.argv[2] || 'http://127.0.0.1:8686';
const out = process.argv[3] || fs.mkdtempSync(path.join(os.tmpdir(), 'lti-ui-'));
fs.mkdirSync(out, { recursive: true });
const CHROME = process.env.CHROME || ['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser'].find((p) => fs.existsSync(p));
if (!CHROME) { console.error('No Chrome/Chromium found (set CHROME=...)'); process.exit(2); }

const port = 9300 + Math.floor(Math.random() * 500);
const profile = fs.mkdtempSync(path.join(os.tmpdir(), 'lti-chrome-'));
const chrome = spawn(CHROME, ['--headless=new', '--disable-gpu', '--hide-scrollbars', `--remote-debugging-port=${port}`, `--user-data-dir=${profile}`, '--window-size=1560,940', 'about:blank'], { stdio: 'ignore' });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

let ws, id = 0; const pending = new Map(); const problems = [];
async function connect() {
  for (let i = 0; i < 50; i++) {
    try { const list = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json(); const t = list.find((x) => x.type === 'page'); if (t) { ws = new WebSocket(t.webSocketDebuggerUrl); break; } } catch { /* not up yet */ }
    await sleep(200);
  }
  if (!ws) throw new Error('could not reach Chrome');
  await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej; });
  ws.onmessage = (m) => {
    const j = JSON.parse(m.data);
    if (j.id && pending.has(j.id)) { pending.get(j.id)(j); pending.delete(j.id); return; }
    if (j.method === 'Runtime.exceptionThrown') problems.push('exception: ' + (j.params.exceptionDetails.exception?.description || j.params.exceptionDetails.text));
    if (j.method === 'Runtime.consoleAPICalled' && j.params.type === 'error') problems.push('console.error: ' + j.params.args.map((a) => a.value || a.description).join(' '));
  };
}
const send = (method, params = {}) => new Promise((res) => { const i = ++id; pending.set(i, res); ws.send(JSON.stringify({ id: i, method, params })); });
const evalJs = async (expr) => { const r = await send('Runtime.evaluate', { expression: expr, awaitPromise: true, returnByValue: true }); if (r.result.exceptionDetails) throw new Error(r.result.exceptionDetails.exception?.description || 'eval failed'); return r.result.result.value; };
const shot = async (name) => { const r = await send('Page.captureScreenshot', { format: 'png' }); fs.writeFileSync(path.join(out, name + '.png'), Buffer.from(r.result.data, 'base64')); console.log('  saved', name + '.png'); };
const waitFor = async (expr, ms = 30000) => { const t0 = Date.now(); while (Date.now() - t0 < ms) { if (await evalJs(expr).catch(() => false)) return true; await sleep(250); } throw new Error('timeout waiting for: ' + expr); };
const check = (ok, msg) => { console.log((ok ? '  ok   ' : '  FAIL ') + msg); if (!ok) problems.push('check failed: ' + msg); };

try {
  await connect();
  await send('Runtime.enable'); await send('Page.enable');
  await send('Emulation.setDeviceMetricsOverride', { width: 1560, height: 940, deviceScaleFactor: 1, mobile: false });
  let nav = 0;
  const open = async (sym) => { await send('Page.navigate', { url: `${base}/?n=${++nav}#${sym}` }); await sleep(600); await waitFor(`document.querySelector('#loading').hidden === true && document.querySelector('#t-sym').textContent === ${JSON.stringify(sym)}`); };

  console.log('1. stock chart (AAPL)');
  await open('AAPL');
  check(await evalJs(`document.querySelector('#now-card .v').textContent.length > 0`), 'NOW card has an action');
  check(await evalJs(`document.querySelectorAll('#rows .row').length >= 8`), 'dashboard rows rendered');
  check(await evalJs(`document.querySelector('#chart canvas') !== null`), 'chart canvas exists');
  await shot('01-stock');

  console.log('2. signals tab + jump to a signal');
  await evalJs(`document.querySelector('#tabs [data-tab=signals]').click()`);
  check(await evalJs(`document.querySelectorAll('#sig-list .sig').length > 3`), 'signal log lists events');
  await evalJs(`document.querySelector('#sig-list .sig').click()`); await sleep(500);
  check(await evalJs(`!document.querySelector('#bar-tip').hidden`), 'clicking a signal pins its explanation');
  await shot('02-signals');

  console.log('2b. stop line is drawn only while a position is open (TSM, SELL 20 Aug 2025 -> next BUY 7 Oct 2025)');
  await open('TSM');
  await evalJs(`document.querySelector('#tabs [data-tab=signals]').click(); document.querySelector('#sig-filters [data-k=trade]').checked = true; document.querySelector('#sig-filters [data-k=trade]').dispatchEvent(new Event('change'))`);
  const jumped = await evalJs(`(()=>{const r=document.querySelector('#sig-list .sig[data-d="2025-08-20"]'); if(!r) return false; r.click(); return true;})()`);
  await sleep(500);
  if (jumped) await shot('02b-stop-gap'); else console.log('  (TSM SELL 2025-08-20 not in this data set: skipped)');
  await open('AAPL');

  console.log('2c. search suggestions are opaque and above the chart');
  await evalJs(`(()=>{const b=document.querySelector('#suggest'); b.innerHTML='<div><b>SOXS</b><span>Direxion Daily Semiconductor Bear 3X · NYSEArca</span></div><div><b>SOXL</b><span>Direxion Daily Semiconductor Bull 3X · NYSEArca</span></div><div class="sel"><b>SOXS.L</b><span>Leverage Shares -4x Short Semic · LSE</span></div>'; b.hidden=false; document.querySelector('#sym').value='SOXS';})()`);
  await sleep(300);
  check(await evalJs(`(()=>{const r=document.querySelector('#suggest').getBoundingClientRect(); const e=document.elementFromPoint(r.left+40, r.top+20); return !!e && !!e.closest('#suggest');})()`), 'the suggestion box is the top-most element (not covered by the chart legend)');
  await shot('02c-suggest'); await evalJs(`document.querySelector('#suggest').hidden=true`);

  console.log('3. watchlist tab');
  await evalJs(`document.querySelector('#tabs [data-tab=watch]').click()`);
  check(await evalJs(`document.querySelectorAll('#wl-table tbody tr').length >= 5`), 'watchlist rows');
  await shot('03-watchlist');

  console.log('4. inputs dialog');
  await evalJs(`document.querySelector('#btn-settings').click()`); await sleep(400);
  check(await evalJs(`document.querySelectorAll('#set-body .f').length > 30`), 'settings fields rendered');
  await shot('04-settings');
  await evalJs(`document.querySelector('#settings').close('cancel')`);

  console.log('5. change an input and reload (trail 10 -> 5 ATR)');
  const before = await evalJs(`document.querySelector('#now-card .sub:nth-of-type(3)')?.textContent || ''`);
  await evalJs(`document.querySelector('#btn-settings').click()`); await sleep(300);
  await evalJs(`(()=>{const el=document.querySelector('#set-body [data-k=trailMult]'); el.value='5'; document.querySelector('#set-apply').click();})()`);
  await sleep(500); await waitFor(`document.querySelector('#loading').hidden === true`);
  check(await evalJs(`JSON.parse(localStorage.getItem('lti.params')).trailMult === 5`), 'changed input is saved and applied');
  await evalJs(`localStorage.removeItem('lti.params')`);

  console.log('6. index mode (SPY is a fund)');
  await evalJs(`localStorage.removeItem('lti.params')`);
  await open('SPY');
  check(await evalJs(`/index mode/i.test(document.querySelector('#status').textContent)`), 'SPY runs in index mode');
  await shot('05-index-mode');

  if (process.env.LTI_SMOKE_HUGE) { // e.g. a local CSV of a reverse-split ETF whose old prices are in the thousands
    console.log('6b. huge price range switches to log scale on its own');
    await evalJs(`localStorage.setItem('lti.range','126')`);
    await open(process.env.LTI_SMOKE_HUGE);
    check(await evalJs(`(()=>{const sc=candles.priceScale(); const lo=candles.coordinateToPrice(document.querySelector('#chart').clientHeight*0.55); return lo > 0;})()`), 'the price axis stays positive and fits the candles (no negative prices)');
    check(await evalJs(`(()=>{const r=chart.timeScale().getVisibleLogicalRange(); return r && (r.to - r.from) < 200;})()`), 'the 6M range is really applied (about 140 bars visible)');
    await shot('05b-huge-range');
  }
  console.log('7. bad symbol shows an error, not a crash');
  await send('Page.navigate', { url: `${base}/?n=${++nav}#ZZZZNOPE` }); await sleep(3000);
  check(await evalJs(`/Could not load/.test(document.querySelector('#warn').textContent)`), 'error banner shown for an unknown symbol');
} catch (e) { problems.push('harness: ' + e.message); }
finally { try { ws && ws.close(); } catch { /* closing */ } chrome.kill(); await sleep(800); try { fs.rmSync(profile, { recursive: true, force: true }); } catch { /* temp dir cleanup is best effort */ } }

console.log(`\nscreenshots in ${out}`);
if (problems.length) { console.log('\nPROBLEMS:\n- ' + problems.join('\n- ')); process.exit(1); }
console.log('UI smoke test passed');
