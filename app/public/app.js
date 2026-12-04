/* LTI Chart front end. Chart: TradingView Lightweight Charts (open source). Signals come from /api/analyze. */
'use strict';
const { createChart, CandlestickSeries, LineSeries, HistogramSeries, CrosshairMode, LineStyle, LineType, createSeriesMarkers } = window.LightweightCharts;

const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
let prefTimer = null;
const syncServerPrefs = () => {
  clearTimeout(prefTimer);
  prefTimer = setTimeout(() => {
    fetch('/api/prefs', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'X-LTI': '1' },
      body: JSON.stringify({ params: S.params, wl: S.wl, groups: S.groups, grpOf: S.grpOf, opts: S.opts }),
    }).catch(() => {});
  }, 250);
};
const SYNC_KEYS = new Set(['params', 'wl', 'wlgroups', 'wlgrpof', 'opts']);
const store = {
  get: (k, d) => { try { const v = localStorage.getItem('lti.' + k); return v == null ? d : JSON.parse(v); } catch { return d; } },
  set: (k, v) => { localStorage.setItem('lti.' + k, JSON.stringify(v)); if (SYNC_KEYS.has(k)) syncServerPrefs(); },
};

const TRADE_KINDS = new Set(['SELL', 'CANCEL', 'BUY', 'HALF', 'ADD', 'SETUP', 'EARLY', 'FSPRING', 'FEP', 'RISKOFF', 'RISKON']);
const SHAPE = { SELL: 'arrowDown', RISKOFF: 'circle', RISKON: 'circle', BUY: 'arrowUp', HALF: 'arrowUp', ADD: 'arrowUp', EARLY: 'arrowUp', FSPRING: 'arrowUp', FEP: 'arrowUp', SETUP: 'circle', CANCEL: 'circle', WY: 'square', UT: 'circle', SOW: 'circle', BC: 'circle', SPRING: 'circle', SOS: 'circle', SC: 'circle' };
const BRIGHT = { RISKOFF: '#ff9f1c', RISKON: '#2ee6a6', BUY: '#00ff85', HALF: '#d9ff3d', ADD: '#1de9ff', SELL: '#ff2d55', SETUP: '#5b9bff', CANCEL: '#a8b0c0', EARLY: '#2cf0ff', FSPRING: '#00e5ff', FEP: '#76ff03', UT: '#ffd21f', SOW: '#ff8a50', BC: '#e05cff', SPRING: '#8ae8ff', SOS: '#c8ff3a', SC: '#4d8dff' };
const PHASE = { ACCUMULATION: ['▣', '#8c9bff', 1], MARKUP: ['↗', '#2ee6a6', 2], DISTRIBUTION: ['◈', '#ffa01f', 3], MARKDOWN: ['↘', '#ff3d8b', 4] };
const phaseOf = (t) => PHASE[(t.match(/^[A-Z]+/) || [''])[0]];
const ICON = { RISKOFF: '⛔', RISKON: '✅', BUY: '▲', HALF: '◐', ADD: '＋', SELL: '▼', SETUP: '◆', CANCEL: '✕', EARLY: '❀', FSPRING: '🌱', FEP: '⚡', UT: '⚠', SOW: '🔻', BC: '🟣', SPRING: '🌀', SOS: '🚀', SC: '⚓', WY: '■' };
const PRICED = new Set(['BUY', 'HALF', 'ADD', 'SELL', 'FSPRING', 'FEP']);
const evColor = (e) => (e.kind === 'WY' && phaseOf(e.text) ? phaseOf(e.text)[1] : BRIGHT[e.kind] || e.color);
const PILL = new Set(['SELL', 'BUY', 'HALF', 'ADD', 'EARLY', 'FSPRING', 'FEP', 'SETUP']);
const DEFAULT_WATCHLIST = ['SPY', 'QQQ', 'AAPL', 'MSFT', 'NVDA', 'GOOGL', 'AMZN', 'META', 'TSLA', 'AVGO'];

// watchlist groups: a symbol can sit in several groups (older versions stored one group per symbol as a string)
function migrateGroups(o) { const r = {}; for (const [k, v] of Object.entries(o || {})) { const a = (Array.isArray(v) ? v : [v]).filter(Boolean); if (a.length) r[k] = [...new Set(a)]; } return r; }
const S = {
  symbol: (location.hash.slice(1) || store.get('symbol', 'AAPL')).toUpperCase(),
  data: null, params: store.get('params', {}), range: store.get('range', 504),
  opts: store.get('opts', { trade: true, wy: true, ribbon: true, sr: true, gaps: true, bg: true, rsi: true, full: false }),
  wl: store.get('wl', DEFAULT_WATCHLIST), groups: store.get('wlgroups', []), grpOf: migrateGroups(store.get('wlgrpof', {})), grp: store.get('wlgrp', ''), sort: store.get('wlsort', { k: '', d: 1 }), scan: store.get('scan', {}), pinned: null, idx: new Map(), evByDate: new Map(), loadId: 0,
};

/* ───────────── colours ───────────── */
const TONES = { green: '#00c853', red: '#d50000', orange: '#fb8c00', blue: '#2962ff', teal: '#00897b', aqua: '#00b8d4', gray: '#4b5563', good: '#1b8f4f', bad: '#b3303a', purple: '#8e24aa' };
function tone(t) {
  if (!t) return TONES.gray;
  if (TONES[t]) return TONES[t];
  const pal = S.data && S.data.palette; const m = /^wy(\d)$/i.exec(t);
  if (m && pal) return pal.WY[m[1]];
  if (pal && pal[t]) return pal[t];
  return TONES.gray;
}
const WYN = { 1: 'ACCUMULATION', 2: 'MARKUP', 3: 'DISTRIBUTION', 4: 'MARKDOWN' };
const WYC = { 1: '#8c9bff', 2: '#2ee6a6', 3: '#ffa01f', 4: '#ff3d8b' };
const WYS = { 1: 'ACCUM', 2: 'MARKUP', 3: 'DISTRIB', 4: 'MARKDOWN' };
const fmt = (x, d = 2) => (x == null || Number.isNaN(x) ? 'n/a' : (+x).toLocaleString('en-US', { minimumFractionDigits: d, maximumFractionDigits: d }));
const pct = (x, d = 1) => (x == null || Number.isNaN(x) ? 'n/a' : (x * 100).toFixed(d) + '%');
const fmtVol = (v) => (v >= 1e9 ? (v / 1e9).toFixed(2) + 'B' : v >= 1e6 ? (v / 1e6).toFixed(1) + 'M' : v >= 1e3 ? (v / 1e3).toFixed(0) + 'K' : String(v));

/* ───────────── chart ───────────── */
const chart = createChart($('#chart'), {
  autoSize: true,
  layout: { background: { type: 'solid', color: 'rgba(0,0,0,0)' }, textColor: '#9aa6bd', fontSize: 12, panes: { separatorColor: 'rgba(255,255,255,.08)', separatorHoverColor: 'rgba(120,160,255,.5)', enableResize: true } },
  grid: { vertLines: { visible: false }, horzLines: { visible: false } },
  crosshair: { mode: CrosshairMode.Normal, vertLine: { color: '#5a6a8a', labelBackgroundColor: '#2a3550' }, horzLine: { color: '#5a6a8a', labelBackgroundColor: '#2a3550' } },
  rightPriceScale: { borderColor: 'rgba(255,255,255,.07)', scaleMargins: { top: 0.06, bottom: 0.2 } },
  timeScale: { borderColor: 'rgba(255,255,255,.07)', rightOffset: 14, timeVisible: false, minBarSpacing: 0.4 },
});
const fixedRange = (min, max) => () => ({ priceRange: { minValue: min, maxValue: max } });

const sBg = chart.addSeries(HistogramSeries, { priceScaleId: 'bg', priceLineVisible: false, lastValueVisible: false, autoscaleInfoProvider: fixedRange(0, 1) });
chart.priceScale('bg').applyOptions({ scaleMargins: { top: 0, bottom: 0 }, visible: false });
const sVol = chart.addSeries(HistogramSeries, { priceScaleId: 'vol', priceFormat: { type: 'volume' }, priceLineVisible: false, lastValueVisible: false });
chart.priceScale('vol').applyOptions({ scaleMargins: { top: 0.84, bottom: 0.035 }, visible: false });
const sRibbon = chart.addSeries(HistogramSeries, { priceScaleId: 'ribbon', priceLineVisible: false, lastValueVisible: false, autoscaleInfoProvider: fixedRange(0, 1) });
chart.priceScale('ribbon').applyOptions({ scaleMargins: { top: 0.972, bottom: 0 }, visible: false });
const candles = chart.addSeries(CandlestickSeries, { upColor: '#19e6a0', downColor: '#ff4d6a', wickUpColor: '#19e6a0', wickDownColor: '#ff4d6a', borderVisible: false, priceLineVisible: true });
// overlay lines never stretch the price axis: only the candles decide the scale (a 200-day average of old pre-split prices would otherwise squash the chart)
const line = (color, w, extra = {}) => chart.addSeries(LineSeries, { color, lineWidth: w, priceLineVisible: false, lastValueVisible: false, crosshairMarkerVisible: false, autoscaleInfoProvider: () => null, ...extra });
const sSma50 = line('#ffb020', 1.5), sSma200 = line('#ff3b4f', 2);
let stopLines = []; // one line series per trade, so the stop is never drawn between a SELL and the next BUY
const sIdx = line('#00e5ff', 2, { lineType: LineType.WithSteps });

let sRsi14 = null, sRsi2 = null;

/* unfilled-gap boxes as a series primitive */
class GapPrimitive {
  constructor() { this.gaps = []; this.visible = true; }
  attached(p) { this.chart = p.chart; this.series = p.series; this.req = p.requestUpdate; }
  set(g, vis) { this.gaps = g; this.visible = vis; if (this.req) this.req(); }
  updateAllViews() {}
  paneViews() {
    const me = this;
    return [{ zOrder: () => 'bottom', renderer: () => ({ draw(target) {
      if (!me.visible || !me.chart) return;
      target.useBitmapCoordinateSpace((sc) => {
        const ctx = sc.context, hr = sc.horizontalPixelRatio, vr = sc.verticalPixelRatio;
        for (const g of me.gaps) {
          const y1 = me.series.priceToCoordinate(g.top), y2 = me.series.priceToCoordinate(g.bottom);
          if (y1 == null || y2 == null) continue;
          let x1 = me.chart.timeScale().timeToCoordinate(g.from); if (x1 == null) x1 = 0;
          const top = Math.min(y1, y2) * vr, h = Math.max(Math.abs(y2 - y1) * vr, 2);
          const x = Math.max(x1, 0) * hr, w = sc.mediaSize.width * hr - x;
          ctx.fillStyle = g.up ? 'rgba(0,200,83,.13)' : 'rgba(229,57,59,.13)'; ctx.fillRect(x, top, w, h);
          ctx.strokeStyle = g.up ? 'rgba(0,200,83,.55)' : 'rgba(229,57,59,.55)'; ctx.lineWidth = hr; ctx.strokeRect(x + 0.5, top + 0.5, w - 1, h - 1);
          ctx.fillStyle = g.up ? '#4cd98a' : '#f07a7c'; ctx.font = `${11 * hr}px sans-serif`; ctx.textAlign = 'right';
          ctx.fillText(g.up ? 'gap up: support' : 'gap down: resistance', sc.mediaSize.width * hr - 70 * hr, top + h / 2 + 4 * vr);
        }
      });
    } }) }];
  }
}
/* signal badges: unique bright icon per signal; BUY / ADD / SELL carry their price under the label */
class SignalPrimitive {
  constructor() { this.items = []; }
  attached(p) { this.chart = p.chart; this.series = p.series; this.req = p.requestUpdate; }
  set(items) { this.items = items; if (this.req) this.req(); }
  updateAllViews() {}
  paneViews() {
    const me = this;
    return [{ zOrder: () => 'top', renderer: () => ({ draw(target) {
      if (!me.chart || !me.items.length) return;
      target.useBitmapCoordinateSpace((sc) => {
        const ctx = sc.context, W = sc.mediaSize.width;
        ctx.save(); ctx.scale(sc.horizontalPixelRatio, sc.verticalPixelRatio);
        ctx.textBaseline = 'middle'; ctx.textAlign = 'left';
        const FONT = '-apple-system, "Segoe UI", Helvetica, sans-serif';
        const placed = []; // rectangles already drawn this frame: later badges are pushed away instead of overlapping
        const hit = (r) => placed.some((q) => r.x1 < q.x2 + 2 && r.x2 > q.x1 - 2 && r.y1 < q.y2 + 2 && r.y2 > q.y1 - 2);
        for (const it of me.items) {
          const x = me.chart.timeScale().timeToCoordinate(it.date);
          if (x == null || x < -80 || x > W + 80) continue;
          const below = it.pos !== 'above';
          const yEdge = me.series.priceToCoordinate(below ? it.low : it.high);
          if (yEdge == null) continue;
          const col = it.col, style = it.style;
          ctx.font = `800 12px ${FONT}`;
          const tw = style === 'badge' ? 0 : ctx.measureText(it.text).width;
          const w = style === 'badge' ? 24 : style === 'phase' ? tw + 38 : tw + 44;
          const h0 = style === 'pill' ? 28 : 24, hp = it.price != null ? 20 : 0, h = h0 + hp;
          let off = 0, top, rect;
          for (let k = 0; k < 40; k++) {
            top = below ? yEdge + 9 + off : yEdge - 9 - off - h;
            rect = { x1: x - w / 2, x2: x + w / 2, y1: top, y2: top + h };
            if (!hit(rect)) break;
            off += h + 3;
          }
          placed.push(rect);
          const x0 = x - w / 2, cy = top + h0 / 2;
          ctx.shadowColor = col; ctx.shadowBlur = 16;
          if (style === 'badge') {
            ctx.fillStyle = col; ctx.beginPath(); ctx.arc(x, cy, 11, 0, 6.283); ctx.fill(); ctx.shadowBlur = 0;
            ctx.fillStyle = '#03060a'; ctx.font = `900 14px ${FONT}`; ctx.textAlign = 'center'; ctx.fillText(it.icon, x, cy + 0.5);
          } else {
            ctx.fillStyle = 'rgba(5,8,13,.88)'; ctx.strokeStyle = col; ctx.lineWidth = 1.8;
            ctx.beginPath(); ctx.roundRect(x0, top, w, h0, style === 'pill' ? 14 : 6); ctx.fill(); ctx.stroke(); ctx.shadowBlur = 0;
            const r = style === 'pill' ? 11 : 9;
            ctx.fillStyle = col; ctx.beginPath(); if (style === 'pill') ctx.arc(x0 + 15, cy, r, 0, 6.283); else ctx.roundRect(x0 + 6, cy - r, r * 2, r * 2, 4); ctx.fill();
            ctx.fillStyle = '#03060a'; ctx.font = `900 ${style === 'pill' ? 14 : 13}px ${FONT}`; ctx.textAlign = 'center'; ctx.fillText(it.icon, style === 'pill' ? x0 + 15 : x0 + 6 + r, cy + 0.5);
            ctx.fillStyle = col; ctx.font = `800 12px ${FONT}`; ctx.textAlign = 'left'; ctx.fillText(it.text, x0 + (style === 'pill' ? 31 : 29), cy + 0.5);
            if (it.price != null) {
              ctx.font = `700 12px ${FONT}`; const s = fmt(it.price), sw = ctx.measureText(s).width + 16, py = top + h0 + 3;
              ctx.shadowColor = col; ctx.shadowBlur = 8; ctx.fillStyle = 'rgba(5,8,13,.9)'; ctx.strokeStyle = col; ctx.lineWidth = 1.2;
              ctx.beginPath(); ctx.roundRect(x - sw / 2, py, sw, 17, 8); ctx.fill(); ctx.stroke(); ctx.shadowBlur = 0;
              ctx.fillStyle = '#fff'; ctx.textAlign = 'center'; ctx.fillText(s, x, py + 9);
            }
          }
        }
        ctx.restore();
      });
    } }) }];
  }
}
const sigPrim = new SignalPrimitive();
candles.attachPrimitive(sigPrim);
const gapPrim = new GapPrimitive();
candles.attachPrimitive(gapPrim);

function setRsi(on) {
  if (on && !sRsi14) {
    sRsi14 = chart.addSeries(LineSeries, { color: '#b39ddb', lineWidth: 2, priceLineVisible: false, lastValueVisible: true, title: 'RSI 14', autoscaleInfoProvider: fixedRange(0, 100) }, 1);
    sRsi2 = chart.addSeries(LineSeries, { color: 'rgba(38,198,218,.5)', lineWidth: 1, priceLineVisible: false, lastValueVisible: false, crosshairMarkerVisible: false, title: 'RSI 2' }, 1);
    for (const [p, c] of [[70, '#5a6277'], [50, '#2c3445'], [30, '#5a6277']]) sRsi14.createPriceLine({ price: p, color: c, lineWidth: 1, lineStyle: LineStyle.Dashed, axisLabelVisible: false });
    const panes = chart.panes(); if (panes[1]) panes[1].setHeight(130);
    if (S.data) fillRsi();
  } else if (!on && sRsi14) { chart.removeSeries(sRsi14); chart.removeSeries(sRsi2); sRsi14 = sRsi2 = null; }
}
function fillRsi() {
  const d = S.data, dates = d.bars.map((b) => b[0]);
  sRsi14.setData(pts(dates, d.series.rsi14)); sRsi2.setData(pts(dates, d.series.rsi2));
}
const pts = (dates, arr) => { const o = []; for (let i = 0; i < dates.length; i++) o.push(arr[i] == null ? { time: dates[i] } : { time: dates[i], value: arr[i] }); return o; };

/* ───────────── render ───────────── */
let priceLines = [];
function render(d) {
  S.data = d;
  const dates = d.bars.map((b) => b[0]);
  S.idx = new Map(dates.map((x, i) => [x, i]));
  S.evByDate = new Map(); for (const e of d.events) { if (!S.evByDate.has(e.date)) S.evByDate.set(e.date, []); S.evByDate.get(e.date).push(e); }

  candles.setData(d.bars.map((b) => ({ time: b[0], open: b[1], high: b[2], low: b[3], close: b[4] })));
  sVol.setData(d.bars.map((b) => ({ time: b[0], value: b[5], color: b[4] >= b[1] ? 'rgba(38,166,154,.30)' : 'rgba(239,83,80,.30)' })));
  sSma50.setData(pts(dates, d.series.sma50)); sSma200.setData(pts(dates, d.series.sma200));
  for (const s of stopLines) chart.removeSeries(s);
  stopLines = [];
  for (let i = 0; i < dates.length;) {
    if (d.series.stop[i] == null) { i++; continue; }
    const seg = []; while (i < dates.length && d.series.stop[i] != null) { seg.push({ time: dates[i], value: d.series.stop[i] }); i++; }
    const ls = line('#ff4df0', 2); ls.setData(seg); stopLines.push(ls);
  }
   sIdx.setData(pts(dates, d.series.idxLevel));
  sBg.setData(dates.map((t, i) => (S.opts.bg && d.series.zone[i] ? { time: t, value: 1, color: d.series.zone[i] === 1 ? 'rgba(41,98,255,.10)' : 'rgba(229,57,59,.10)' } : { time: t })));
  sRibbon.setData(dates.map((t, i) => (S.opts.ribbon && d.series.wy[i] ? { time: t, value: 1, color: WYC[d.series.wy[i]] } : { time: t })));
  setRsi(S.opts.rsi); if (sRsi14) fillRsi();
  gapPrim.set(d.gaps, S.opts.gaps);
  drawMarkers(); drawLevels(); renderHeader(); renderPanel(); renderSignals(); renderLegend(null);
  applyRange(); requestAnimationFrame(applyRange); // again after layout, so the chosen range always wins
}

function drawMarkers() {
  if (!S.data) return;
  const items = [];
  for (const e of S.data.events) {
    const trade = TRADE_KINDS.has(e.kind);
    if (trade ? !S.opts.trade : !S.opts.wy) continue;
    const k = S.idx.get(e.date); if (k == null) continue;
    const b = S.data.bars[k];
    const ph = e.kind === 'WY' ? phaseOf(e.text) : null;
    items.push({ date: e.date, pos: e.pos, kind: e.kind, col: evColor(e), icon: ph ? ph[0] : ICON[e.kind] || '●', text: e.text.replace(' (avoid)', ''), style: PILL.has(e.kind) ? 'pill' : ph ? 'phase' : 'badge', low: b[3], high: b[2], price: PRICED.has(e.kind) ? b[4] : null });
  }
  sigPrim.set(items);
}

function drawLevels() {
  for (const l of priceLines) candles.removePriceLine(l);
  priceLines = [];
  const d = S.data; if (!d) return;
  if (S.opts.sr) {
    d.sr.resistance.forEach((p, i) => priceLines.push(candles.createPriceLine({ price: p, color: 'rgba(239,83,80,.65)', lineWidth: 1, lineStyle: LineStyle.Dashed, axisLabelVisible: true, title: `R${i + 1}` })));
    d.sr.support.forEach((p, i) => priceLines.push(candles.createPriceLine({ price: p, color: 'rgba(38,166,154,.7)', lineWidth: 1, lineStyle: LineStyle.Dashed, axisLabelVisible: true, title: `S${i + 1}` })));
  }
  const w = d.now.watch;
  if (w && w.lvl != null && w.key) priceLines.push(candles.createPriceLine({ price: w.lvl, color: tone(w.tone), lineWidth: 2, lineStyle: LineStyle.Dashed, axisLabelVisible: true, title: `WATCH ${w.key} ${w.op} ${fmt(w.lvl)}${w.volShort ? '  vol ' + w.volShort : ''}` }));
}

let logUser = null; // null = automatic (log scale when the visible range spans a huge multiple, e.g. reverse-split ETFs)
function applyLogScale() {
  const bars = S.data ? S.data.bars : []; if (!bars.length) return;
  const slice = S.range ? bars.slice(-S.range) : bars;
  let hi = -Infinity, lo = Infinity; for (const b of slice) { if (b[2] > hi) hi = b[2]; if (b[3] < lo) lo = b[3]; }
  const log = logUser == null ? hi / Math.max(lo, 1e-9) > 6 : logUser;
  chart.priceScale('right').applyOptions({ mode: log ? 1 : 0 });
  $('#o-log').checked = log;
}
function applyRange() {
  const n = S.data ? S.data.bars.length : 0; if (!n) return;
  applyLogScale();
  // a dragged / zoomed price axis switches autoscale off and would keep the old stock's price range: always reset it here
  chart.priceScale('right').applyOptions({ autoScale: true });
  if (!S.range) chart.timeScale().fitContent();
  else chart.timeScale().setVisibleLogicalRange({ from: Math.max(0, n - S.range), to: n + Math.min(14, Math.max(1, Math.round(S.range * 0.12))) });
}

function renderHeader() {
  const m = S.data.meta;
  $('#t-sym').textContent = m.symbol; $('#t-name').textContent = m.name + (m.exchange ? ' · ' + m.exchange : '');
  $('#t-px').textContent = fmt(m.close) + ' ' + m.currency;
  const c = $('#t-chg'); c.textContent = (m.change >= 0 ? '+' : '') + pct(m.change, 2); c.className = m.change >= 0 ? 'up' : 'dn';
  const v = S.data.verification;
  let vBadge = '';
  if (v && v.price) {
    const fBad = v.fundamentals && v.fundamentals.status === 'MISMATCH';
    const isBad = v.price.status === 'MISMATCH' || fBad;
    const isOk = !isBad && v.price.status === 'VERIFIED';
    const cls = isBad ? 'vbadge bad' : isOk ? 'vbadge ok' : 'vbadge unv';
    const lbl = isBad ? '⚠ Data mismatch' : isOk ? '✓ Verified' : '○ Single source';
    const fTip = fBad ? ' | SEC vs Yahoo mismatch: ' + v.fundamentals.discrepancies.map((x) => `${x.field} (${x.diffPct}%)`).join(', ') : '';
    vBadge = ` <span class="${cls}" title="${esc((v.price.message || '') + fTip)}">${lbl}</span>`;
  }
  $('#status').innerHTML = `Daily · last bar ${esc(m.lastDate)}` + (m.provisional ? ' <span class="prov">· intraday: final at the close</span>' : '') + (m.isIndexMode ? ' · index mode' : '') + vBadge;
  document.title = `${m.symbol} ${S.data.now.key} · LTI Chart`;
  const customN = Object.keys(S.params || {}).length;
  const setBtn = $('#btn-settings');
  setBtn.textContent = customN ? `⚙ Inputs (${customN})` : '⚙ Inputs';
  setBtn.title = customN ? `Custom overrides active: ${Object.entries(S.params).map(([k, v]) => `${k}=${v}`).join(', ')}` : 'Indicator inputs';
  const w = $('#warn'); if (S.data.warnings.length) { w.hidden = false; w.textContent = S.data.warnings.join('  ·  '); } else w.hidden = true;
}

function renderPanel() {
  const d = S.data, n = d.now;
  $('#now-card').style.background = `linear-gradient(135deg, ${tone(n.tone)}, ${tone(n.tone)}cc)`;
  $('#now-card').innerHTML = `<div class="k">NOW · ${esc(d.meta.lastDate)}</div><div class="v">${esc(n.key)}</div>
    <div class="sub"><b>Don't own it</b>${esc(n.dontOwn)}</div><div class="sub"><b>Own it</b>${esc(n.own)}</div>` + (n.note ? `<div class="sub"><b>Bottom watch</b>${esc(n.note)}</div>` : '');
  const rows = d.table.filter((r) => !['NOW', "Don't own it", 'Own it'].includes(r.label) && (S.opts.full || !r.full));
  $('#rows').innerHTML = rows.map((r) => {
    const v = r.label.startsWith('WATCH') ? `<div class="watchbox" style="border-color:${tone(r.tone)}">${esc(r.value)}</div>` : esc(r.value);
    return `<div class="row"${r.tip ? ` title="${esc(r.tip)}"` : ''}><div class="lb">${esc(r.label)}</div><div class="vl"><span class="pip" style="background:${tone(r.tone)}"></span>${v}</div></div>`;
  }).join('');
  $('#o-full').checked = S.opts.full;
}

/* trades summary (simple: first entry to exit, at the signal-bar close) */
function tradeStats(events) {
  const px = (date) => S.data.bars[S.idx.get(date)]?.[4];
  const trades = []; let open = null;
  for (const e of events) {
    if (['BUY', 'HALF'].includes(e.kind) && !open) open = { d: e.date, p: px(e.date) };
    else if (e.kind === 'SELL' && open) { const q = px(e.date); trades.push({ d0: open.d, d1: e.date, r: q / open.p - 1, days: (Date.parse(e.date) - Date.parse(open.d)) / 864e5 }); open = null; }
  }
  return { trades, open };
}
function renderSignals() {
  const d = S.data; if (!d) return;
  const showT = $('#sig-filters [data-k=trade]').checked, showW = $('#sig-filters [data-k=wy]').checked;
  const st = tradeStats(d.events);
  const wins = st.trades.filter((t) => t.r > 0).length;
  const med = st.trades.length ? [...st.trades].map((t) => t.r).sort((a, b) => a - b)[Math.floor(st.trades.length / 2)] : NaN;
  const avgDays = st.trades.length ? st.trades.reduce((a, t) => a + t.days, 0) / st.trades.length : NaN;
  $('#sig-sum').innerHTML = st.trades.length
    ? `${st.trades.length} closed trades in ${d.bars.length} bars · ${pct(wins / st.trades.length, 0)} winners · median ${pct(med)} · avg hold ${Math.round(avgDays)} days` + (st.open ? ` · open since ${esc(st.open.d)}` : '') + `<br><span class="small">First entry to exit at the signal-bar close, no costs. A study, not a promise.</span>`
    : 'No closed trades in this history.';
  const list = [...d.events].reverse().filter((e) => (TRADE_KINDS.has(e.kind) ? showT : showW));
  $('#sig-list').innerHTML = list.slice(0, 400).map((e) => `<div class="sig" data-d="${e.date}"><span class="dt">${e.date}</span><span class="tx"><i class="dot" style="background:${evColor(e)};box-shadow:0 0 8px ${evColor(e)}"></i>${esc(e.text)}</span></div>`).join('') || '<p class="muted">Nothing to show.</p>';
}

/* ───────────── hover legend + tips ───────────── */
function timeKey(t) { if (!t) return null; if (typeof t === 'string') return t; if (typeof t === 'object') return `${t.year}-${String(t.month).padStart(2, '0')}-${String(t.day).padStart(2, '0')}`; return null; }
function renderLegend(date) {
  const d = S.data; if (!d) { $('#legend').innerHTML = ''; return; }
  const i = date != null && S.idx.has(date) ? S.idx.get(date) : d.bars.length - 1;
  const b = d.bars[i], prev = d.bars[i - 1] ? d.bars[i - 1][4] : b[1], ch = b[4] / prev - 1, up = ch >= 0, s = d.series;
  const sw = (c, t) => `<span class="sw" style="background:${c}"></span>${t}`;
  $('#legend').innerHTML = `<div class="l1"><b>${esc(d.meta.symbol)}</b> O ${fmt(b[1])} H ${fmt(b[2])} L ${fmt(b[3])} C <span class="${up ? 'up' : 'dn'}">${fmt(b[4])} ${up ? '+' : ''}${pct(ch, 2)}</span> · Vol ${fmtVol(b[5])}</div>
    <div class="l2">${sw('#ffb020', 'SMA50 ' + fmt(s.sma50[i]))} &nbsp; ${sw('#ff3b4f', 'SMA200 ' + fmt(s.sma200[i]))}${s.stop[i] != null ? ' &nbsp; ' + sw('#ff4df0', 'Stop ' + fmt(s.stop[i])) : ''}</div>
    <div class="l2">${s.wy[i] ? sw(WYC[s.wy[i]], WYN[s.wy[i]]) + ' · ' : ''}Score ${pct(s.score[i], 0)} · Core ${pct(s.core[i], 0)} · Regime ${['OFF', 'ON', 'ON (FTD)'][s.regime[i]] || 'n/a'} · RSI14 ${fmt(s.rsi14[i], 1)} · RSI2 ${fmt(s.rsi2[i], 1)}</div>`;
}
function showTip(date) {
  const el = $('#bar-tip'), evs = date && S.evByDate.get(date);
  if (!evs || !evs.length) { el.hidden = true; return; }
  el.innerHTML = `<div style="color:#8691a5;margin-bottom:6px">${esc(date)}${S.pinned === date ? ' · pinned (Esc to close)' : ''}</div>` +
    evs.map((e) => `<div class="h"><i class="d" style="background:${evColor(e)}"></i>${esc(e.text)}</div><div style="margin-bottom:10px">${esc(e.tip)}</div>`).join('');
  el.hidden = false;
}
chart.subscribeCrosshairMove((p) => {
  const key = timeKey(p.time);
  renderLegend(key);
  if (S.pinned) return;
  showTip(key);
});
chart.subscribeClick((p) => { const key = timeKey(p.time); if (key && S.evByDate.has(key)) { S.pinned = key; showTip(key); } else if (S.pinned) { S.pinned = null; $('#bar-tip').hidden = true; } });
document.addEventListener('keydown', (e) => {
  if (e.key === 'Escape') { S.pinned = null; $('#bar-tip').hidden = true; }
  if (e.key === '/' && document.activeElement.tagName !== 'INPUT') { e.preventDefault(); $('#sym').focus(); $('#sym').select(); }
});
$('#sig-list').addEventListener('click', (e) => {
  const row = e.target.closest('.sig'); if (!row) return;
  const date = row.dataset.d, i = S.idx.get(date); if (i == null) return;
  const n = S.data.bars.length;
  chart.timeScale().setVisibleLogicalRange({ from: Math.max(0, i - 90), to: Math.min(n + 14, i + 90) });
  S.pinned = date; showTip(date);
});

/* ───────────── loading ───────────── */
async function load(symbol, { refresh = false } = {}) {
  symbol = symbol.trim().toUpperCase(); if (!symbol) return;
  const id = ++S.loadId;
  $('#loading').hidden = false; $('#loading-txt').textContent = `Loading ${symbol}…`;
  try {
    const r = await fetch(`/api/analyze?symbol=${encodeURIComponent(symbol)}&params=${encodeURIComponent(JSON.stringify(S.params))}${refresh ? '&refresh=1' : ''}`);
    const j = await r.json();
    if (id !== S.loadId) return;
    if (!r.ok) throw new Error(j.error || r.statusText);
    S.symbol = j.meta.symbol; store.set('symbol', S.symbol); history.replaceState(null, '', '#' + S.symbol);
    S.pinned = null; $('#bar-tip').hidden = true;
    render(j); updateWatchRow(j); renderWatch(); syncLeader(j.defaults);
  } catch (e) {
    if (id !== S.loadId) return;
    const w = $('#warn'); w.hidden = false; w.textContent = `Could not load ${symbol}: ${e.message}`;
  } finally { if (id === S.loadId) $('#loading').hidden = true; }
}

/* ───────────── leader zone quick field (toolbar) ───────────── */
function syncLeader(defs) { const d = (defs || (S.data && S.data.defaults) || {}).leaderStay; $('#o-leader').value = S.params.leaderStay ?? d ?? 10; }
$('#o-leader').addEventListener('change', (e) => {
  const d = (S.data && S.data.defaults || {}).leaderStay ?? 10; let v = parseFloat(e.target.value);
  if (!Number.isFinite(v)) v = d; v = Math.min(40, Math.max(1, Math.round(v)));
  const p = { ...S.params }; if (v === d) delete p.leaderStay; else p.leaderStay = v;
  e.target.value = v; S.params = p; store.set('params', p); S.scan = {}; store.set('scan', S.scan); load(S.symbol);
});

/* ───────────── symbol search ───────────── */
let sugT = null, sugSel = -1;
$('#sym').addEventListener('input', (e) => {
  clearTimeout(sugT); const q = e.target.value.trim();
  if (q.length < 2) { $('#suggest').hidden = true; return; }
  sugT = setTimeout(async () => {
    try {
      const j = await (await fetch('/api/search?q=' + encodeURIComponent(q))).json();
      const box = $('#suggest'); sugSel = -1;
      box.innerHTML = j.results.map((x) => `<div data-s="${esc(x.symbol)}"><b>${esc(x.symbol)}</b><span>${esc(x.name)} · ${esc(x.exchange)}</span></div>`).join('');
      box.hidden = !j.results.length;
    } catch { $('#suggest').hidden = true; }
  }, 280);
});
$('#sym').addEventListener('keydown', (e) => {
  const items = $$('#suggest div'); if ($('#suggest').hidden || !items.length) return;
  if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { e.preventDefault(); sugSel = (sugSel + (e.key === 'ArrowDown' ? 1 : -1) + items.length) % items.length; items.forEach((x, i) => x.classList.toggle('sel', i === sugSel)); }
  if (e.key === 'Enter' && sugSel >= 0) { e.preventDefault(); pick(items[sugSel].dataset.s); }
});
$('#suggest').addEventListener('mousedown', (e) => { const r = e.target.closest('div[data-s]'); if (r) { e.preventDefault(); pick(r.dataset.s); } });
document.addEventListener('click', (e) => { if (!e.target.closest('#symform')) $('#suggest').hidden = true; });
function pick(s) { $('#sym').value = ''; $('#suggest').hidden = true; load(s); }
$('#symform').addEventListener('submit', (e) => { e.preventDefault(); const v = $('#sym').value.trim(); $('#sym').value = ''; $('#suggest').hidden = true; if (v) load(v); });

/* ───────────── toolbar + tabs ───────────── */
$$('#ranges button').forEach((b) => b.addEventListener('click', () => { S.range = +b.dataset.r; store.set('range', S.range); $$('#ranges button').forEach((x) => x.classList.toggle('on', x === b)); applyRange(); }));
$$('#ranges button').forEach((b) => b.classList.toggle('on', +b.dataset.r === S.range));
for (const k of ['trade', 'wy', 'ribbon', 'sr', 'gaps', 'bg', 'rsi']) {
  const el = $('#o-' + k); el.checked = !!S.opts[k];
  el.addEventListener('change', () => { S.opts[k] = el.checked; store.set('opts', S.opts); if (S.data) { if (k === 'rsi') { setRsi(el.checked); } else render(S.data); } });
}
$('#o-log').addEventListener('change', (e) => { logUser = e.target.checked; applyLogScale(); });
$('#o-full').addEventListener('change', (e) => { S.opts.full = e.target.checked; store.set('opts', S.opts); renderPanel(); });
$$('#sig-filters input').forEach((i) => i.addEventListener('change', renderSignals));
$$('#tabs button').forEach((b) => b.addEventListener('click', () => { $$('#tabs button').forEach((x) => x.classList.toggle('on', x === b)); $$('.tab').forEach((t) => t.classList.toggle('on', t.id === 'tab-' + b.dataset.tab)); }));
$('#btn-refresh').addEventListener('click', () => load(S.symbol, { refresh: true }));

/* ───────────── watchlist ───────────── */
function updateWatchRow(j) {
  S.scan[j.meta.symbol] = { symbol: j.meta.symbol, close: j.meta.close, change: j.meta.change, key: j.now.key, tone: j.now.tone, wy: j.state.wy, wyName: j.state.wyName, score: j.fundamentals.score, metrics: j.metrics, dataStatus: j.verification && j.verification.price ? j.verification.price.status : null, date: j.meta.lastDate };
  store.set('scan', S.scan);
}
const saveGroups = () => { store.set('wlgroups', S.groups); store.set('wlgrpof', S.grpOf); store.set('wlgrp', S.grp); };
const inGrp = (s, g) => (S.grpOf[s] || []).includes(g);
const addToGrp = (s, g) => { const a = S.grpOf[s] || []; if (!a.includes(g)) S.grpOf[s] = [...a, g]; };
const dropFromGrp = (s, g) => { const a = (S.grpOf[s] || []).filter((x) => x !== g); if (a.length) S.grpOf[s] = a; else delete S.grpOf[s]; };
const visibleWl0 = () => (S.grp && S.groups.includes(S.grp) ? S.wl.filter((x) => inGrp(x, S.grp)) : S.wl);
// Sorting: click a column heading (1st click = best/A first, 2nd = reverse, 3rd = back to my own order). Symbols without data always sit at the bottom.
const SIG_ORDER = [/^BUY/, /^ADD/, /^EARLY BUY/, /setup armed|^WAIT for pullback/, /^HOLD/, /^EARLY ZONE/, /^WAIT \(no buy\)|^WAIT/, /^AVOID/, /^SELL/];   // best first
const SIG_RANK = (r) => { const k = String((r && r.key) || '').trim(); const n = SIG_ORDER.findIndex((re) => re.test(k)); return n < 0 ? 6 : n; };
const SORT_VAL = {
  sym: (s) => s, price: (s, r) => r.close, chg: (s, r) => r.change, now: (s, r) => SIG_RANK(r), phase: (s, r) => r.wy || 9,
  score: (s, r) => (r.score == null || Number.isNaN(r.score) ? null : r.score),
  pri: (s, r) => (r.metrics && r.metrics.stabilityPct != null ? r.metrics.stabilityPct : null),
};
const SORT_DEFAULT_DESC = { price: 1, chg: 1, score: 1, pri: 1 };   // numbers: biggest first on the first click
function visibleWl() {
  const l = visibleWl0(), k = S.sort && S.sort.k, f = SORT_VAL[k];
  if (!f) return l;
  const dir = S.sort.d, val = (s) => { const r = S.scan[s]; if (k === 'sym') return s; return r && !r.error ? f(s, r) : null; };
  return [...l].sort((a, b) => {
    const x = val(a), y = val(b);
    if (x == null && y == null) return 0; if (x == null) return 1; if (y == null) return -1;   // no data: last, whatever the direction
    return (typeof x === 'string' ? x.localeCompare(y) : x - y) * dir || a.localeCompare(b);
  });
}
function sortHead() {
  document.querySelectorAll('#wl-table th[data-sort]').forEach((th) => {
    const on = S.sort.k === th.dataset.sort;
    th.classList.toggle('sorted', on);
    th.querySelector('i').textContent = on ? (S.sort.d === 1 ? '▲' : '▼') : '';
  });
}
function renderGroups() {
  if (S.grp && !S.groups.includes(S.grp)) S.grp = '';
  const cnt = (g) => S.wl.filter((x) => inGrp(x, g)).length;
  $('#wl-groups').innerHTML = `<button class="gchip ${S.grp ? '' : 'on'}" data-g="">All <span class="small">${S.wl.length}</span></button>`
    + S.groups.map((g) => `<button class="gchip ${S.grp === g ? 'on' : ''}" data-g="${esc(g)}">${esc(g)} <span class="small">${cnt(g)}</span></button>`).join('')
    + `<button class="gchip add" data-g-new title="New group">＋ Group</button>`
    + (S.grp ? `<button class="gchip add" data-g-ren title="Rename this group">✎</button><button class="gchip add" data-g-del title="Delete this group (symbols stay in All and their other groups)">🗑</button>` : '');
}
function renderWatch() {
  renderGroups(); sortHead();
  const tb = $('#wl-table tbody');
  const rmBtn = (s) => `<button class="rm" data-rm="${s}" title="${S.grp ? `Take ${s} out of ${esc(S.grp)} (stays in All and its other groups)` : `Remove ${s} from the watchlist and every group`}">✕</button>`;
  // Group column: one tag per group the symbol is in (✕ takes it out of that group) + a picker to add it to another group
  const sel = (s) => {
    const mine = S.grpOf[s] || [], rest = S.groups.filter((g) => !mine.includes(g));
    return `<td class="gcell">${mine.map((g) => `<span class="gtag">${esc(g)}<button data-ungrp="${esc(g)}" data-s2="${s}" title="Take ${esc(s)} out of ${esc(g)}">×</button></span>`).join('')}`
      + (rest.length ? `<select class="gsel" data-mv="${s}" title="Also add to a group"><option value="">＋</option>${rest.map((g) => `<option>${esc(g)}</option>`).join('')}</select>` : '') + '</td>';
  };
  tb.innerHTML = visibleWl().map((s) => {
    const r = S.scan[s];
    if (!r) return `<tr data-s="${s}"><td><b>${esc(s)}</b></td><td class="r muted">–</td><td></td><td class="muted">not scanned</td><td></td><td></td><td></td>${sel(s)}<td>${rmBtn(s)}</td></tr>`;
    if (r.error) return `<tr data-s="${s}"><td><b>${esc(s)}</b></td><td colspan="6" class="err">${esc(r.error)}</td>${sel(s)}<td>${rmBtn(s)}</td></tr>`;
    const isBuy = /^(BUY|ADD|EARLY BUY)/.test(r.key || '');
    const pri = r.metrics && r.metrics.stabilityPct != null ? r.metrics.stabilityPct : null;
    const priCls = pri == null ? 'muted' : pri >= 70 ? 'up' : pri < 45 ? 'dn' : '';
    const priTip = pri == null ? 'Needs 60+ bars' : `Low Loss-Risk Priority: ${pri}% (60d vol ${pct(r.metrics.annVol60, 0)}, ${pct(r.metrics.dist52, 0)} from 52w hi, worst day ${pct(r.metrics.worstDrop60, 1)})`;
    return `<tr data-s="${s}" class="${S.symbol === s ? 'cur' : ''}${isBuy ? ' buyrow' : ''}"><td><b>${esc(s)}</b></td><td class="r">${fmt(r.close)}</td><td class="r small ${r.change >= 0 ? 'up' : 'dn'}">${r.change >= 0 ? '+' : ''}${pct(r.change, 1)}</td>
      <td><span class="chip${isBuy ? ' buychip' : ''}" style="${isBuy ? '' : `background:${tone(r.tone)}`}">${esc(r.key.replace(' (setup armed)', '').replace(' (half position)', '').replace(' (index mode: cash)', ' (cash)'))}</span></td>
      <td><span class="chip" style="background:${WYC[r.wy] || '#444'}" title="${esc(WYN[r.wy] || '')}">${esc(WYS[r.wy] || '–')}</span></td><td class="r">${r.score == null || Number.isNaN(r.score) ? '–' : pct(r.score, 0)}</td>
      <td class="r small ${priCls}" title="${esc(priTip)}">${pri == null ? '–' : pri + '%'}</td>
      ${sel(s)}<td>${rmBtn(s)}</td></tr>`;
  }).join('') || `<tr><td colspan="9" class="muted" style="padding:14px">No symbols in this group yet. Add some above, or use the ＋ in the Group column (in All or another group). A symbol can be in several groups.</td></tr>`;
}
$('#wl-groups').addEventListener('click', (e) => {
  const b = e.target.closest('button'); if (!b) return;
  if (b.hasAttribute('data-g-new')) {
    const n = (prompt('New group name (for example: Long-term, Swing, Semis)') || '').trim().slice(0, 24);
    if (n && !S.groups.some((g) => g.toLowerCase() === n.toLowerCase())) { S.groups.push(n); S.grp = n; }
  } else if (b.hasAttribute('data-g-ren')) {
    const n = (prompt('Rename group', S.grp) || '').trim().slice(0, 24);
    if (n && n !== S.grp && !S.groups.some((g) => g.toLowerCase() === n.toLowerCase())) {
      S.groups = S.groups.map((g) => (g === S.grp ? n : g));
      for (const k of Object.keys(S.grpOf)) S.grpOf[k] = S.grpOf[k].map((g) => (g === S.grp ? n : g));
      S.grp = n;
    }
  } else if (b.hasAttribute('data-g-del')) {
    if (confirm(`Delete group "${S.grp}"? The symbols stay in All and in their other groups.`)) {
      for (const k of Object.keys(S.grpOf)) dropFromGrp(k, S.grp);
      S.groups = S.groups.filter((g) => g !== S.grp); S.grp = '';
    }
  } else S.grp = b.dataset.g;
  saveGroups(); renderWatch();
});
$('#wl-table thead').addEventListener('click', (e) => {
  const th = e.target.closest('th[data-sort]'); if (!th) return;
  const k = th.dataset.sort, first = SORT_DEFAULT_DESC[k] ? -1 : 1;
  if (S.sort.k !== k) S.sort = { k, d: first };
  else if (S.sort.d === first) S.sort = { k, d: -first };
  else S.sort = { k: '', d: 1 };                       // third click: back to my own order
  store.set('wlsort', S.sort); renderWatch();
});
$('#wl-table').addEventListener('change', (e) => {
  const m = e.target.closest('[data-mv]'); if (!m) return;
  if (m.value) addToGrp(m.dataset.mv, m.value);
  saveGroups(); renderWatch();
});
$('#wl-table').addEventListener('click', (e) => {
  const rm = e.target.closest('[data-rm]');
  const ug = e.target.closest('[data-ungrp]');
  if (ug) { dropFromGrp(ug.dataset.s2, ug.dataset.ungrp); saveGroups(); renderWatch(); return; }
  if (rm) {
    const s = rm.dataset.rm;
    if (S.grp && S.groups.includes(S.grp)) dropFromGrp(s, S.grp);        // inside a group: take it out of this group only
    else { S.wl = S.wl.filter((x) => x !== s); delete S.grpOf[s]; }      // in All: remove it everywhere
    store.set('wl', S.wl); saveGroups(); renderWatch(); return;
  }
  if (e.target.closest('select')) return;
  const tr = e.target.closest('tr[data-s]'); if (tr) load(tr.dataset.s);
});
$('#wl-form').addEventListener('submit', (e) => {
  e.preventDefault();
  for (const s of $('#wl-add').value.toUpperCase().split(/[\s,;]+/).filter((x) => /^[A-Z0-9.\-^=]{1,15}$/.test(x))) { if (!S.wl.includes(s)) S.wl.push(s); if (S.grp) addToGrp(s, S.grp); }
  $('#wl-add').value = ''; store.set('wl', S.wl); saveGroups(); renderWatch();
});
let scanning = false;
$('#wl-scan').addEventListener('click', async () => {
  if (scanning) return; scanning = true; const btn = $('#wl-scan'); btn.disabled = true;
  const list = [...visibleWl()]; let done = 0;
  for (let i = 0; i < list.length; i += 3) {
    const chunk = list.slice(i, i + 3);
    $('#wl-prog').textContent = `Scanning ${done + 1}–${Math.min(done + chunk.length, list.length)} of ${list.length}…`;
    try {
      const j = await (await fetch(`/api/scan?symbols=${encodeURIComponent(chunk.join(','))}&params=${encodeURIComponent(JSON.stringify(S.params))}`)).json();
      for (const r of j.rows) S.scan[r.symbol] = r;
    } catch (e) { for (const s of chunk) S.scan[s] = { symbol: s, error: e.message }; }
    done += chunk.length; store.set('scan', S.scan); renderWatch();
  }
  $('#wl-prog').textContent = `Done · ${new Date().toLocaleTimeString()}`; btn.disabled = false; scanning = false;
});

/* ───────────── AI research tab (runs only when triggered) ───────────── */
S.aiPicks = store.get('aipicks', []); S.aiLast = store.get('ailast', null); S.aiJob = null;
const VCOL = { CONFIRM: '#1b8f4f', CAUTION: '#fb8c00', AVOID: '#b3303a' };
const AIACT = { ADD_TO_AI_PICKS: 'Add to AI picks', WAIT: 'Wait', SKIP: 'Skip' };
const isPick = (r) => !!(r && !r.error && r.key && /^(BUY|ADD|EARLY BUY)/.test(r.key));
const isArmed = (r) => !!(r && !r.error && r.key && /setup armed/.test(r.key));
function aiCandidates() {
  return S.wl.map((s) => S.scan[s]).filter((r) => isPick(r) || isArmed(r)).sort((a, b) => (isPick(b) - isPick(a)) || a.symbol.localeCompare(b.symbol));
}
function renderAiCands() {
  const box = $('#ai-cands'), c = aiCandidates();
  const seen = box.dataset.seen ? new Set([...box.querySelectorAll('input')].map((x) => x.value)) : new Set();
  const on = new Set([...box.querySelectorAll('input:checked')].map((x) => x.value));
  box.innerHTML = c.length ? c.map((r) => {
    const checked = seen.has(r.symbol) ? on.has(r.symbol) : isPick(r);
    return `<label class="aic"><input type="checkbox" value="${esc(r.symbol)}" ${checked ? 'checked' : ''}> <b>${esc(r.symbol)}</b>
      <span class="chip" style="background:${tone(r.tone)}">${esc(r.key.replace(' (setup armed)', ' · setup'))}</span>
      <span class="muted small">${fmt(r.close)} · ${esc(r.wyName || '')} · score ${pct(r.score, 0)}</span></label>`;
  }).join('') : '<p class="muted small">No fresh BUY / ADD signals in your scanned watchlist. Press Refresh signals (scans every symbol in All), or add symbols in the Watchlist tab.</p>';
  box.dataset.seen = '1';
}
function renderAiPicks() {
  $('#ai-picks').innerHTML = S.aiPicks.length ? `<table id="ai-pick-table"><tbody>${S.aiPicks.map((p) => `<tr data-s="${esc(p.symbol)}"><td><b>${esc(p.symbol)}</b><br><span class="muted small">${esc(p.date)}</span></td>
    <td><span class="chip" style="background:${VCOL[p.verdict] || '#444'}">${esc(p.verdict)} ${esc(p.conviction)}/5</span></td><td class="small">${esc(p.headline)}</td><td><button class="rm" data-rm="${esc(p.symbol)}" title="Remove">✕</button></td></tr>`).join('')}</tbody></table>
    <div class="wl-actions"><button id="ai-clear">Clear list</button></div>` : '<p class="muted small">Nothing yet. Picks the lead agent recommends are added here after a run.</p>';
}
function renderAiOut(job) {
  if (!job) { $('#ai-out').innerHTML = ''; return; }
  const items = job.items.map((i) => {
    const r = i.research;
    if (!r) return `<div class="aicard"><b>${esc(i.symbol)}</b> <span class="muted small">${i.state === 'error' ? 'failed: ' + esc(i.error || '') : i.state === 'researching' ? 'researching…' : 'queued'}</span></div>`;
    const links = r.sources.map((u, k) => `<a href="${esc(u)}" target="_blank" rel="noopener noreferrer">${k + 1}</a>`).join(' ');
    const ul = (a) => (a.length ? `<ul>${a.map((x) => `<li>${esc(x)}</li>`).join('')}</ul>` : '<span class="muted small"> none found</span>');
    return `<div class="aicard"><div><b>${esc(i.symbol)}</b> <span class="chip" style="background:${VCOL[r.verdict]}">${esc(r.verdict)} · ${r.conviction}/5</span> <span class="muted small">${esc(i.row.key)} · next earnings: ${esc(r.nextEarnings || 'unknown')}</span></div>
      <div class="aih">${esc(r.headline)}</div><p>${esc(r.thesis)}</p><div class="small"><b>Catalysts</b>${ul(r.catalysts)}<b>Risks</b>${ul(r.risks)}</div>
      <p class="small"><b>Swing:</b> ${esc(r.swingNote)}<br><b>Long term:</b> ${esc(r.longTermNote)}</p><div class="small muted">Sources: ${links || 'none'}</div></div>`;
  }).join('');
  const sy = job.synthesis;
  const rank = sy ? `<div class="aicard lead"><b>Lead agent</b><p>${esc(sy.summary)}</p>${sy.ranked.map((x) => `<div class="small"><b>${x.rank}. ${esc(x.symbol)}</b>
    <span class="chip" style="background:${x.action === 'ADD_TO_AI_PICKS' ? '#1b8f4f' : x.action === 'SKIP' ? '#b3303a' : '#4b5563'}">${esc(AIACT[x.action])}</span> ${esc(x.reason)}</div>`).join('')}
    ${sy.caveats.length ? `<ul class="small muted">${sy.caveats.map((x) => `<li>${esc(x)}</li>`).join('')}</ul>` : ''}</div>` : '';
  const u = job.usage || {};
  $('#ai-out').innerHTML = rank + items + `<div class="muted small">${esc(job.model)} · ${esc(job.status)}${u.input ? ` · ${(u.input / 1000).toFixed(0)}K in / ${(u.output / 1000).toFixed(0)}K out tokens` : ''}</div>`;
}
async function aiStatus() {
  try {
    const st = await (await fetch('/api/ai/status')).json(); S.aiSt = st;
    $('#ai-status').innerHTML = st.configured ? `Claude: ready (<code>${esc(st.model)}</code>). Up to ${st.maxPicks} picks per run.`
      : 'Claude: <b class="dn">not connected</b>. Stop the server and start it with <code>ANTHROPIC_API_KEY=your-key node server.js</code>, then reload.';
    $('#ai-run').disabled = !st.configured || !!S.aiJob;
  } catch { $('#ai-status').textContent = 'Could not reach the server.'; }
}
async function aiPoll(id) {
  for (;;) {
    await new Promise((r) => setTimeout(r, 2500));
    let job;
    try { job = await (await fetch('/api/ai/job?id=' + encodeURIComponent(id))).json(); } catch { $('#ai-msg').textContent = 'Lost contact with the server.'; break; }
    if (!job.items) { $('#ai-msg').textContent = job.error || 'Job lost (server restarted?)'; break; }
    S.aiJob = job; renderAiOut(job);
    const done = job.items.filter((i) => i.state === 'done' || i.state === 'error').length;
    $('#ai-msg').textContent = job.status === 'running' ? `Researching ${done}/${job.items.length}…` : job.status === 'done' ? 'Done.' : job.status === 'cancelled' ? 'Cancelled.' : 'Failed: ' + (job.error || '');
    if (job.status !== 'running') {
      if (job.status === 'done' && job.synthesis) {
        for (const r of job.synthesis.ranked.filter((x) => x.action === 'ADD_TO_AI_PICKS')) {
          const it = job.items.find((i) => i.symbol === r.symbol);
          if (!it || !it.research) continue;
          S.aiPicks = S.aiPicks.filter((p) => p.symbol !== r.symbol);
          S.aiPicks.unshift({ symbol: r.symbol, date: String(it.row.date || '').slice(0, 10), verdict: it.research.verdict, conviction: it.research.conviction, headline: it.research.headline });
        }
        S.aiPicks = S.aiPicks.slice(0, 40); store.set('aipicks', S.aiPicks); renderAiPicks();
        try { store.set('ailast', job); } catch { /* storage full */ }
      }
      break;
    }
  }
  S.aiJob = null; $('#ai-cancel').hidden = true; $('#ai-run').disabled = !(S.aiSt && S.aiSt.configured);
}
$('#ai-run').addEventListener('click', async () => {
  const syms = [...document.querySelectorAll('#ai-cands input:checked')].map((x) => x.value);
  if (!syms.length) { $('#ai-msg').textContent = 'Tick at least one pick.'; return; }
  if (!confirm(`Run AI research on ${syms.length} pick${syms.length > 1 ? 's' : ''} (${syms.join(', ')})?\n\nEach one starts a Claude agent with web search, then one more agent ranks them. This uses your Anthropic API credit (model: ${S.aiSt ? S.aiSt.model : 'Claude'}).`)) return;
  $('#ai-run').disabled = true; $('#ai-msg').textContent = 'Starting…'; $('#ai-out').innerHTML = '';
  try {
    const r = await fetch('/api/ai/run', { method: 'POST', headers: { 'Content-Type': 'application/json', 'X-LTI': '1' }, body: JSON.stringify({ symbols: syms, params: S.params }) });
    const j = await r.json();
    if (!r.ok) throw new Error(j.error || 'Failed to start');
    S.aiJob = j; $('#ai-cancel').hidden = false; renderAiOut(j); aiPoll(j.id);
  } catch (e) { $('#ai-msg').textContent = e.message; $('#ai-run').disabled = !(S.aiSt && S.aiSt.configured); }
});
$('#ai-cancel').addEventListener('click', async () => {
  if (!S.aiJob) return;
  await fetch('/api/ai/cancel?id=' + encodeURIComponent(S.aiJob.id), { method: 'POST', headers: { 'X-LTI': '1' } });
  $('#ai-msg').textContent = 'Cancelling…';
});
$('#ai-scan').addEventListener('click', async () => {
  const btn = $('#ai-scan'); btn.disabled = true; const list = [...S.wl];
  for (let i = 0; i < list.length; i += 3) {
    const chunk = list.slice(i, i + 3); $('#ai-prog').textContent = `Scanning ${i + 1}–${Math.min(i + 3, list.length)} of ${list.length}…`;
    try {
      const j = await (await fetch(`/api/scan?symbols=${encodeURIComponent(chunk.join(','))}&params=${encodeURIComponent(JSON.stringify(S.params))}`)).json();
      for (const r of j.rows) S.scan[r.symbol] = r;
    } catch (e) { for (const s of chunk) S.scan[s] = { symbol: s, error: e.message }; }
    store.set('scan', S.scan); renderAiCands();
  }
  $('#ai-prog').textContent = `Done · ${new Date().toLocaleTimeString()}`; btn.disabled = false; renderWatch();
});
$('#ai-picks').addEventListener('click', (e) => {
  if (e.target.id === 'ai-clear') { S.aiPicks = []; store.set('aipicks', S.aiPicks); renderAiPicks(); return; }
  const rm = e.target.closest('[data-rm]');
  if (rm) { S.aiPicks = S.aiPicks.filter((p) => p.symbol !== rm.dataset.rm); store.set('aipicks', S.aiPicks); renderAiPicks(); return; }
  const tr = e.target.closest('tr[data-s]'); if (tr) load(tr.dataset.s);
});
$$('#tabs button').forEach((b) => b.addEventListener('click', () => { if (b.dataset.tab === 'ai') { aiStatus(); renderAiCands(); } }));
renderAiPicks(); renderAiCands(); if (S.aiLast) renderAiOut(S.aiLast); aiStatus();

/* ───────────── settings (indicator inputs) ───────────── */
const SCHEMA = [
  ['Engine mode (Round 42 blind 495-stock validated)', [['engineMode', 'Signal engine', 's', { options: ['Weinstein + VCP + Wyckoff', 'Supertrend + Wyckoff', 'Classic 8787'] }]]],
  ['Quality score', [['entryThr', 'Setup needs score ≥ (0–1)', 'n', { step: 0.05, min: 0.1, max: 1 }], ['avoidThr', 'Stay away / exit when score <', 'n', { step: 0.05, min: 0.1, max: 1 }], ['useLeader', 'Also allow momentum leaders', 'b'], ['leaderNear', 'Leader: within % of 52-week high', 'n', { step: 1, min: 1, max: 30 }], ['leaderStay', 'Leader: stay valid while armed / buying within %', 'n', { step: 1, min: 1, max: 40 }], ['useLowData', 'Low data (<6 of 12 points): price rules decide', 'b'], ['idxMode', 'Index mode: 10-month average rule', 's', { options: ['Auto (ETFs)', 'On', 'Off'] }]]],
  ['Market regime (SPY vs 200 SMA)', [['useRegime', 'Block new buys when regime is off', 'b'], ['regBuf', 'Regime off: % below SPY 200 SMA', 'n', { step: 0.5, min: 0 }], ['regDays', '…for N consecutive closes', 'n', { step: 1, min: 1 }], ['useFTD', 'Regime back ON on a follow-through day', 'b'], ['ftdCorr', 'FTD: SPY ≥ % below 1-year high', 'n', { step: 0.5, min: 1 }], ['ftdGain', 'FTD: up-day gain %', 'n', { step: 0.05, min: 0.1 }], ['ftdDay', 'FTD: earliest rally day', 'n', { step: 1, min: 1 }]]],
  ['Pullback & VCP entry', [['rsi2Lvl', 'RSI(2) ≤', 'n', { step: 1, min: 1, max: 50 }], ['rsi4Lvl', 'RSI(4) <', 'n', { step: 1, min: 1, max: 50 }], ['useD7', 'Close at lowest close of 7 bars', 'b'], ['ibsMax', 'Trigger bar IBS ≤ (weak close)', 'n', { step: 0.05, min: 0.05, max: 1 }], ['gapSkip', 'Skip triggers on gap bars > %', 'n', { step: 0.5, min: 1 }], ['maxWait', 'Max bars to wait after SETUP', 'n', { step: 1, min: 1 }], ['useVcp', 'Minervini VCP breakout (ATR10 < 0.85×ATR50, 10d high, vol > 1.2×)', 'b'], ['useAvwap', 'Brian Shannon AVWAP filter (close > 52w-low Anchored VWAP)', 'b'], ['useBrk', 'Breakout entry: new 52-week high on heavy volume', 'b'], ['brkVol', 'Breakout: volume × 50-bar average', 'n', { step: 0.1, min: 1 }], ['timeoutAct', 'When the wait times out', 's', { options: ['Buy full', 'Buy starter', 'Keep waiting', 'Cancel'] }]]],
  ['Exits', [['atrLen', 'ATR length', 'n', { step: 1, min: 5 }], ['initMult', 'Initial stop: ATR ×', 'n', { step: 0.5, min: 0.5 }], ['maxInitPct', 'Initial stop: max % below entry', 'n', { step: 1, min: 2 }], ['trailMult', 'Trailing stop: ATR × below highest close', 'n', { step: 0.5, min: 1 }], ['useWyTrail', 'Tighten trailing stop in Wyckoff Distribution / Markdown', 'b'], ['wyTrailMult', '…Distribution / Markdown trail: ATR ×', 'n', { step: 0.5, min: 1 }], ['trendBuf', 'Trend exit: close % below 200 SMA', 'n', { step: 0.5, min: 0 }], ['trendDays', '…or N consecutive closes below', 'n', { step: 1, min: 1 }], ['trendME', 'Trend exit: only on the last trading day of the month', 'b'], ['exitOnScore', 'Exit when quality falls below stay-away level', 'b'], ['scoreBasis', '…quality measure for that exit', 's', { options: ['Core quality', 'Total score'] }], ['scoreDays', '…after N closes in a row below it', 'n', { step: 1, min: 1 }]]],
  ['Wyckoff phase', [['useWyck', 'AVOID: block buys in Distribution / Markdown', 'b'], ['useWyConf', 'Wyckoff VSA confluence (no-supply dip, climax guard, stepping-stone ½ & safe ADD)', 'b'], ['wyLen', 'Trading-range lookback (bars)', 'n', { step: 1, min: 10, max: 200 }], ['wyVol', 'Breakout volume × 50-bar average', 'n', { step: 0.1, min: 1 }], ['wyDnUp', 'Distribution: down-vol / up-vol >', 'n', { step: 0.1, min: 1 }], ['useEarly', 'Show EARLY BUY ⅓ after a Selling Climax', 'b'], ['earlyWin', 'EARLY BUY: SC? within N bars', 'n', { step: 10, min: 20 }], ['baseLen', 'EARLY BUY stop: lowest low of N bars', 'n', { step: 10, min: 20, max: 500 }]]],
  ['Fundamental base-to-rally (1,124-stock backtest, 2012-26)', [['useFundBase', 'Show FUND SPRING ⅓ / FUND EP ⅓ starter signals (FCF>0, Safe, RevG>0, Core≥55%)', 'b']]],
  ['Risk filters (volatility rule on by default; markers only)', [['riskVolOn', 'RISK OFF / ON when SPY 21-day volatility is high (backtest passed)', 'b'], ['riskVolThr', '…volatility above % (yearly)', 'n', { step: 1, min: 15, max: 80 }], ['riskCorrOn', 'RISK OFF / ON in corrections (lower risk, lower return; not approved)', 'b']]],
  ['Gaps and support / resistance', [['showGaps', 'Track unfilled gaps', 'b'], ['gapMinPct', 'Minimum gap size %', 'n', { step: 0.1, min: 0.1 }], ['gapMax', 'Max gaps shown', 'n', { step: 1, min: 1, max: 40 }], ['gapFar', 'Drop gaps farther than % from price', 'n', { step: 5, min: 5 }], ['showSR', 'Support / resistance levels', 'b'], ['srLen', 'Pivot strength (bars each side)', 'n', { step: 1, min: 3, max: 50 }], ['srCount', 'Levels above and below', 'n', { step: 1, min: 1, max: 6 }], ['srMerge', 'Merge levels closer than %', 'n', { step: 0.1, min: 0.1 }]]],
];
function buildSettings() {
  const defs = (S.data && S.data.defaults) || {}, cur = { ...defs, ...S.params };
  $('#set-body').innerHTML = SCHEMA.map(([title, fields]) => `<h4>${esc(title)}</h4>` + fields.map(([k, label, t, o = {}]) => {
    const v = cur[k], changed = defs[k] !== undefined && v !== defs[k];
    const input = t === 'b' ? `<input type="checkbox" data-k="${k}" ${v ? 'checked' : ''}>` : t === 's' ? `<select data-k="${k}">${o.options.map((x) => `<option ${x === v ? 'selected' : ''}>${esc(x)}</option>`).join('')}</select>`
      : `<input type="number" data-k="${k}" value="${v}" step="${o.step}" ${o.min != null ? `min="${o.min}"` : ''} ${o.max != null ? `max="${o.max}"` : ''}>`;
    return `<div class="f${changed ? ' chg' : ''}"><label>${esc(label)}</label>${input}</div>`;
  }).join('')).join('');
}
$('#btn-settings').addEventListener('click', () => { buildSettings(); $('#settings').showModal(); });
$('#set-reset').addEventListener('click', () => { S.params = {}; store.set('params', S.params); $('#settings').close(); load(S.symbol); });
$('#set-export').addEventListener('click', () => {
  const payload = JSON.stringify({ params: S.params, wl: S.wl, groups: S.groups, grpOf: S.grpOf, opts: S.opts });
  navigator.clipboard?.writeText(payload).catch(() => {});
  prompt('Copy your Inputs & Watchlist JSON (copied to clipboard if allowed):', payload);
});
$('#set-import').addEventListener('click', () => {
  const raw = prompt('Paste exported Inputs & Watchlist JSON:');
  if (!raw) return;
  try {
    const j = JSON.parse(raw);
    if (j.params && typeof j.params === 'object') { S.params = j.params; store.set('params', S.params); }
    if (Array.isArray(j.wl)) { S.wl = j.wl; store.set('wl', S.wl); }
    if (Array.isArray(j.groups)) { S.groups = j.groups; store.set('wlgroups', S.groups); }
    if (j.grpOf && typeof j.grpOf === 'object') { S.grpOf = j.grpOf; store.set('wlgrpof', S.grpOf); }
    if (j.opts && typeof j.opts === 'object') { S.opts = { ...S.opts, ...j.opts }; store.set('opts', S.opts); }
    $('#settings').close(); renderWatch(); load(S.symbol);
  } catch (e) { alert('Invalid JSON: ' + e.message); }
});
$('#settings').addEventListener('close', () => {
  if ($('#settings').returnValue !== 'ok') return;
  const defs = S.data.defaults, p = {};
  $$('#set-body [data-k]').forEach((el) => {
    const k = el.dataset.k, d = defs[k]; let v = el.type === 'checkbox' ? el.checked : el.tagName === 'SELECT' ? el.value : parseFloat(el.value);
    if (typeof d === 'number' && !Number.isFinite(v)) v = d;
    if (v !== d) p[k] = v;
  });
  S.params = p; store.set('params', p); S.scan = {}; store.set('scan', S.scan); load(S.symbol);
});

/* ───────────── legend tab ───────────── */
function buildHelp() {
  const HI = { SETUP: '◆', BUY: '▲', 'BUY ½': '◐', ADD: '＋', SELL: '▼', 'setup cancelled': '✕', ACCUMULATION: '▣', MARKUP: '↗', DISTRIBUTION: '◈', MARKDOWN: '↘' };
  const item = (c, shape, t, d) => `<div class="li"><span style="color:${c};font-size:17px;width:20px;text-align:center;text-shadow:0 0 8px ${c}">${HI[t] || '●'}</span><div><b>${t}</b> <span class="muted">${d}</span></div></div>`;
  const P = { BUY: BRIGHT.BUY, HALF: BRIGHT.HALF, ADD: BRIGHT.ADD, SETUP: BRIGHT.SETUP, SELL: BRIGHT.SELL, CANCEL: BRIGHT.CANCEL };
  $('#tab-help').innerHTML = `
    <h4>How the flow works</h4>
    <p>Daily chart, US stocks. WATCH → <b>SETUP</b> (quality + trend + market OK) → wait for a pullback → <b>BUY</b> on a weak-close bar → HOLD with a ratcheting ATR stop → <b>SELL</b> on stop / month-end 200-SMA break / quality collapse.</p>
    <h4>Markers</h4>
    ${item(P.SETUP, '', 'SETUP', 'checks passed, not a buy yet')}${item(P.BUY, '', 'BUY', 'pullback inside an armed setup')}${item(P.HALF, '', 'BUY ½', 'no pullback in 20 bars: half position')}
    ${item(P.ADD, '', 'ADD', 'dip while holding a half position')}${item(P.SELL, '', 'SELL', 'STOP / TREND / SCORE / 10-MONTH')}${item(P.CANCEL, '', 'setup cancelled', 'a check failed before a pullback')}
    <h4>Wyckoff phase ribbon</h4>
    ${[1, 2, 3, 4].map((w) => item(WYC[w], 'sq', WYN[w], w < 3 ? (w === 1 ? 'base after a fall: wait' : 'uptrend: only phase where buys appear') : 'AVOID: no buys or adds')).join('')}
    <h4>Lines</h4>
    ${item('#FF9800', '', 'SMA 50', 'ADD and EARLY BUY need a close above it')}${item('#e53935', '', 'SMA 200', 'long-term trend; exits key off it')}${item('#e040fb', '', 'Stop', 'higher of initial and 10×ATR trailing stop')}${item('#00e5ff', '', 'Index level', 'index mode: 10-month average to beat at month-end')}
    <h4>Shading</h4><p><span style="color:#6b8cff">Blue</span> = setup armed, waiting for a pullback. <span style="color:#f0777a">Red</span> = stay-away zone (core quality too low).</p>
    <h4>Data and limits</h4>
    <p>Prices: Yahoo Finance public chart API (unofficial, can throttle). Fundamentals: SEC EDGAR XBRL annual filings, rebuilt into the same 16-point quality score; TradingView's own Altman Z / Piotroski values differ slightly. Foreign (IFRS) filers and ETFs have no US-GAAP data, so the price rules decide. The last bar is provisional until the close. Educational tool, not investment advice.</p>
    <h4>Shortcuts</h4><p><b>/</b> focus search · <b>Esc</b> close pinned note · click a marker bar to pin its explanation.</p>`;
}
buildHelp();

/* ───────────── start ───────────── */
(async () => {
  // Hydrate from server-side prefs when opening on a new port / fresh browser origin
  if (localStorage.getItem('lti.params') == null && localStorage.getItem('lti.wl') == null) {
    try {
      const p = await (await fetch('/api/prefs')).json();
      if (p && typeof p === 'object') {
        if (p.params && typeof p.params === 'object') { S.params = p.params; localStorage.setItem('lti.params', JSON.stringify(S.params)); }
        if (Array.isArray(p.wl) && p.wl.length) { S.wl = p.wl; localStorage.setItem('lti.wl', JSON.stringify(S.wl)); }
        if (Array.isArray(p.groups)) { S.groups = p.groups; localStorage.setItem('lti.wlgroups', JSON.stringify(S.groups)); }
        if (p.grpOf && typeof p.grpOf === 'object') { S.grpOf = migrateGroups(p.grpOf); localStorage.setItem('lti.wlgrpof', JSON.stringify(S.grpOf)); }
        if (p.opts && typeof p.opts === 'object') { S.opts = { ...S.opts, ...p.opts }; localStorage.setItem('lti.opts', JSON.stringify(S.opts)); }
      }
    } catch { /* ignore */ }
  }
  renderWatch();
  load(S.symbol);
})();
window.addEventListener('hashchange', () => { const s = location.hash.slice(1).toUpperCase(); if (s && s !== S.symbol) load(s); });
