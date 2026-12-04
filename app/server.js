// Local server for the LTI chart app. Only runtime dependency: @anthropic-ai/sdk (AI research tab). Binds to 127.0.0.1 only.
//   node server.js            ->  http://127.0.0.1:8686
//   PORT=9000 node server.js
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { analyze, scanOne, cleanParams } from './lib/analyze.js';
import { searchSymbols, normalizeSymbol } from './lib/data/yahoo.js';
import { cacheRead, cacheWrite } from './lib/data/cache.js';
import { aiStatus, startJob, getJob, cancelJob, MAX_PICKS } from './lib/ai.js';

const ROOT = path.dirname(fileURLToPath(import.meta.url));
const PUB = path.join(ROOT, 'public');
const PORT = Number(process.env.PORT) || 8686;
const HOST = process.env.HOST || '127.0.0.1';
const MIME = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8', '.json': 'application/json', '.svg': 'image/svg+xml', '.png': 'image/png', '.ico': 'image/x-icon' };

const json = (res, code, obj) => { const b = JSON.stringify(obj); res.writeHead(code, { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' }); res.end(b); };
const parseParams = (s) => { try { return s ? JSON.parse(s) : {}; } catch { return {}; } };
const readBody = (req, max = 20000) => new Promise((resolve, reject) => {
  let n = 0; const chunks = [];
  req.on('data', (c) => { n += c.length; if (n > max) { reject(Object.assign(new Error('Request too large'), { status: 413 })); req.destroy(); } else chunks.push(c); });
  req.on('end', () => { try { resolve(JSON.parse(Buffer.concat(chunks).toString('utf8') || '{}')); } catch { reject(Object.assign(new Error('Invalid JSON'), { status: 400 })); } });
  req.on('error', reject);
});
// POSTs spend the user's API credit: refuse cross-site requests and DNS-rebinding hosts.
const sameSite = (req) => {
  const host = String(req.headers.host || ''), o = req.headers.origin;
  if (!/^(127\.0\.0\.1|localhost|\[::1\])(:\d+)?$/.test(host)) return false;
  if (!o) return req.headers['x-lti'] === '1';
  try { return new URL(o).host === host && req.headers['x-lti'] === '1'; } catch { return false; }
};
const validSymbol = (s) => /^[A-Za-z0-9.\-^=]{1,15}$/.test(s || '');

async function pool(items, size, fn) {
  const out = new Array(items.length); let k = 0;
  await Promise.all(Array.from({ length: Math.min(size, items.length) }, async () => { while (k < items.length) { const i = k++; out[i] = await fn(items[i], i); } }));
  return out;
}

const server = http.createServer(async (req, res) => {
  const url = new URL(req.url, `http://${req.headers.host || 'localhost'}`);
  try {
    if (url.pathname === '/api/analyze') {
      const sym = url.searchParams.get('symbol');
      if (!validSymbol(sym)) return json(res, 400, { error: 'Invalid symbol' });
      const out = await analyze(normalizeSymbol(sym), parseParams(url.searchParams.get('params')), { refresh: url.searchParams.get('refresh') === '1', maxBars: Number(url.searchParams.get('bars')) || 3000 });
      return json(res, 200, out);
    }
    if (url.pathname === '/api/scan') {
      const syms = (url.searchParams.get('symbols') || '').split(',').map((s) => s.trim()).filter(validSymbol).slice(0, 60);
      const params = parseParams(url.searchParams.get('params'));
      const refresh = url.searchParams.get('refresh') === '1';
      const rows = await pool(syms, 2, (s) => scanOne(s, params, { refresh }));
      return json(res, 200, { rows });
    }
    if (url.pathname === '/api/search') {
      const q = (url.searchParams.get('q') || '').trim();
      if (!q || q.length > 40) return json(res, 200, { results: [] });
      return json(res, 200, { results: await searchSymbols(q).catch(() => []) });
    }
    if (url.pathname === '/api/ai/status') return json(res, 200, aiStatus());
    if (url.pathname === '/api/ai/run' && req.method === 'POST') {
      if (!sameSite(req)) return json(res, 403, { error: 'Forbidden' });
      // Explicit user action only. The server re-scans the symbols itself (fresh indicator output); the browser's numbers are never trusted.
      if (!aiStatus().configured) return json(res, 400, { error: 'No Anthropic credentials. Start the server with ANTHROPIC_API_KEY set (export ANTHROPIC_API_KEY=...).' });
      const body = await readBody(req);
      const syms = [...new Set((Array.isArray(body.symbols) ? body.symbols : []).map((x) => String(x).trim().toUpperCase()).filter(validSymbol))].slice(0, MAX_PICKS);
      if (!syms.length) return json(res, 400, { error: 'No symbols to research' });
      const rows = (await pool(syms, 2, (s) => scanOne(s, body.params && typeof body.params === 'object' ? body.params : {}, {}))).filter((r) => r && !r.error);
      if (!rows.length) return json(res, 502, { error: 'Could not load price data for any of those symbols' });
      return json(res, 200, startJob(rows));
    }
    if (url.pathname === '/api/ai/job') { const j = getJob(url.searchParams.get('id') || ''); return j ? json(res, 200, j) : json(res, 404, { error: 'Unknown job' }); }
    if (url.pathname === '/api/ai/cancel' && req.method === 'POST') { if (!sameSite(req)) return json(res, 403, { error: 'Forbidden' }); const j = cancelJob(url.searchParams.get('id') || ''); return j ? json(res, 200, j) : json(res, 404, { error: 'Unknown job' }); }
    if (url.pathname === '/api/prefs' && req.method === 'GET') {
      return json(res, 200, cacheRead('prefs', 'user', Infinity) || {});
    }
    if (url.pathname === '/api/prefs' && req.method === 'POST') {
      if (!sameSite(req)) return json(res, 403, { error: 'Forbidden' });
      const b = await readBody(req, 60000);
      const saved = {
        params: cleanParams(b.params),
        wl: Array.isArray(b.wl) ? [...new Set(b.wl.map((x) => String(x).trim().toUpperCase()).filter(validSymbol))].slice(0, 250) : undefined,
        groups: Array.isArray(b.groups) ? b.groups.map((x) => String(x).trim().slice(0, 24)).filter(Boolean).slice(0, 30) : undefined,
        grpOf: b.grpOf && typeof b.grpOf === 'object' ? b.grpOf : undefined,
        opts: b.opts && typeof b.opts === 'object' ? b.opts : undefined,
      };
      const cur = cacheRead('prefs', 'user', Infinity) || {};
      for (const [k, v] of Object.entries(saved)) if (v !== undefined) cur[k] = v;
      cacheWrite('prefs', 'user', cur);
      return json(res, 200, { ok: true, prefs: cur });
    }
    if (url.pathname === '/api/health') return json(res, 200, { ok: true });

    // static files
    let rel = decodeURIComponent(url.pathname); if (rel === '/') rel = '/index.html';
    const file = path.normalize(path.join(PUB, rel));
    if (!file.startsWith(PUB + path.sep)) { res.writeHead(403); return res.end('Forbidden'); }
    fs.readFile(file, (err, data) => {
      if (err) { res.writeHead(404); return res.end('Not found'); }
      res.writeHead(200, { 'Content-Type': MIME[path.extname(file)] || 'application/octet-stream', 'Cache-Control': 'no-cache' });
      res.end(data);
    });
  } catch (e) {
    json(res, e.status || (e.notFound ? 404 : 502), { error: e.message || String(e) });
  }
});

server.listen(PORT, HOST, () => console.log(`LTI chart running at http://${HOST}:${PORT}`));
