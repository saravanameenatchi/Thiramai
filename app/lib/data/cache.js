// Tiny JSON file cache with TTL and in-flight de-duplication.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = process.env.LTI_CACHE_DIR || path.join(path.dirname(fileURLToPath(import.meta.url)), '..', '..', '.cache');
const inflight = new Map();

const safe = (k) => k.replace(/[^A-Za-z0-9._^=-]/g, '_');

export function cacheRead(kind, key, ttlMs) {
  const f = path.join(ROOT, kind, safe(key) + '.json');
  try {
    const st = fs.statSync(f);
    if (ttlMs !== Infinity && Date.now() - st.mtimeMs > ttlMs) return null;
    return JSON.parse(fs.readFileSync(f, 'utf8'));
  } catch { return null; }
}

export function cacheWrite(kind, key, data) {
  const dir = path.join(ROOT, kind);
  fs.mkdirSync(dir, { recursive: true });
  fs.writeFileSync(path.join(dir, safe(key) + '.json'), JSON.stringify(data));
}

/** Return cached data when fresh, else call fetcher(). On fetch failure fall back to stale cache (marked stale). */
export async function cached(kind, key, ttlMs, fetcher, { refresh = false } = {}) {
  if (!refresh) {
    const hit = cacheRead(kind, key, ttlMs);
    if (hit) return hit;
  }
  const id = kind + '/' + key;
  if (inflight.has(id)) return inflight.get(id);
  const p = (async () => {
    try {
      const data = await fetcher();
      cacheWrite(kind, key, data);
      return data;
    } catch (e) {
      const stale = cacheRead(kind, key, Infinity);
      if (stale) { stale.__stale = true; return stale; }
      throw e;
    } finally { inflight.delete(id); }
  })();
  inflight.set(id, p);
  return p;
}
