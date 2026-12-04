import test from 'node:test';
import assert from 'node:assert/strict';
import { runLTI } from '../lib/engine/lti.js';
import { walk, slice, asSpy } from './helpers.js';

const stock = walk({ n: 1800, seed: 7, drift: 0.0005 });
const market = walk({ n: 1800, seed: 3, drift: 0.0004, vol: 0.009, p0: 200 });
const run = (bars = stock, extra = {}, params = {}) => runLTI({ bars, spy: asSpy(market), fund: null, type: 'stock', ...extra }, params);
const trades = (r) => r.events.filter((e) => ['BUY', 'HALF', 'ADD', 'SELL', 'SETUP', 'CANCEL'].includes(e.kind));

test('runs and produces consistent output lengths', () => {
  const r = run();
  assert.equal(r.n, stock.date.length);
  for (const k of ['sma50', 'sma200', 'stop', 'rsi14', 'score']) assert.equal(r.series[k].length, r.n);
  assert.ok(r.events.length > 0);
  assert.ok(r.now.key.length > 0 && r.now.plan.includes('NOW'));
});

test('no look-ahead: results on a prefix equal the same bars inside the full run', () => {
  const full = trades(run());
  for (const k of [700, 1100, 1500]) {
    const pre = trades(run(slice(stock, k)));
    const same = full.filter((e) => e.i < k - 1); // the last bar of a prefix is "live", compare only completed bars
    assert.deepEqual(pre.filter((e) => e.i < k - 1).map((e) => [e.date, e.kind]), same.map((e) => [e.date, e.kind]), `prefix ${k}`);
  }
});

test('state machine is consistent: BUY only when flat, ADD / SELL only when long, SELL always closes a position', () => {
  const r = run(stock, {}, { useBrk: true });
  let long = false, half = false;
  for (const e of trades(r)) {
    if (e.kind === 'BUY' || e.kind === 'HALF') { assert.equal(long, false, `${e.date} ${e.kind} while long`); long = true; half = e.kind === 'HALF'; }
    else if (e.kind === 'ADD') { assert.equal(long, true, `${e.date} ADD while flat`); half = false; }
    else if (e.kind === 'SELL') { assert.equal(long, true, `${e.date} SELL while flat`); long = false; }
  }
});

test('a BUY is preceded by a SETUP (unless it is the same-bar breakout)', () => {
  const r = run();
  let armed = false;
  for (const e of trades(r)) {
    if (e.kind === 'SETUP') armed = true;
    if (e.kind === 'CANCEL' || e.kind === 'SELL') armed = false;
    if (e.kind === 'BUY' || e.kind === 'HALF') { assert.ok(armed, `${e.date} ${e.kind} without a SETUP`); armed = false; }
  }
});

test('the stop only ratchets up while a position is open', () => {
  const r = run(), s = r.series.stop, st = r.series.state;
  for (let i = 1; i < r.n; i++) if (st[i] === 2 && st[i - 1] === 2 && !Number.isNaN(s[i]) && !Number.isNaN(s[i - 1])) assert.ok(s[i] >= s[i - 1] - 1e-9, `stop fell on ${stock.date[i]}`);
});

test('every SELL has a reason and the market-regime gate blocks buys when SPY is in a bear market', () => {
  const r = run();
  for (const e of r.events.filter((x) => x.kind === 'SELL')) assert.match(e.text, /SELL (STOP|TREND|SCORE)/);
  const bear = walk({ n: 1800, seed: 11, drift: -0.0009, vol: 0.011, p0: 400 });
  const r2 = runLTI({ bars: stock, spy: asSpy(bear), fund: null, type: 'stock' });
  const r3 = runLTI({ bars: stock, spy: asSpy(bear), fund: null, type: 'stock' }, { useRegime: false });
  const buys = (x) => x.events.filter((e) => e.kind === 'BUY' || e.kind === 'HALF').length;
  assert.ok(buys(r2) < buys(r3), 'a falling market must block buys that the unfiltered run takes');
});

test('trend exit is evaluated on month-end bars only (trendME); with trendME off it fires mid-month', () => {
  // wide stops so the TREND rule (close < SMA200 by 2%, or 2 closes below) is what actually sells
  const wide = { trailMult: 200, initMult: 200, maxInitPct: 95, useWyTrail: false };
  const dates = stock.date;
  const isMonthEndCheck = (d) => { const i = dates.indexOf(d), nxt = dates[i + 1]; return !nxt || nxt.slice(5, 7) !== d.slice(5, 7) || (dates[i - 1] && dates[i - 1].slice(5, 7) !== d.slice(5, 7)); };
  const sellsOn = (params) => run(stock, {}, { ...wide, ...params }).events.filter((x) => x.kind === 'SELL' && /^SELL TREND$/.test(x.text));
  const me = sellsOn({}), daily = sellsOn({ trendME: false });
  assert.ok(me.length >= 2, `need TREND sells to test (got ${me.length})`);
  for (const e of me) assert.ok(isMonthEndCheck(e.date), `TREND sell on a mid-month bar ${e.date}`);
  assert.ok(daily.some((e) => !isMonthEndCheck(e.date)), 'the daily rule must also sell mid-month (so this test can tell the two apart)');
});

test('index mode: BUY / SELL only on month-end checks and only the 10-month rule', () => {
  const etf = run(stock, { type: 'fund' });
  assert.equal(etf.isIdx, true);
  const ev = etf.events.filter((e) => ['BUY', 'SELL'].includes(e.kind));
  assert.ok(ev.length > 0);
  const dates = stock.date;
  for (const e of ev) { const i = dates.indexOf(e.date); const lastOfMonth = !dates[i + 1] || dates[i + 1].slice(5, 7) !== e.date.slice(5, 7); const firstOfMonth = dates[i - 1] && dates[i - 1].slice(5, 7) !== e.date.slice(5, 7); assert.ok(lastOfMonth || firstOfMonth, e.date); if (e.kind === 'SELL') assert.match(e.text, /10-MONTH/); }
  assert.equal(etf.events.filter((e) => e.kind === 'SETUP' || e.kind === 'ADD').length, 0);
  assert.equal(run(stock, { type: 'fund' }, { idxMode: 'Off' }).isIdx, false);
});

test('low data: with no fundamentals the price rules decide (gate passes)', () => {
  const r = run();
  assert.equal(r.fundamentals.lowData, true); assert.equal(r.fundamentals.qualOk, true);
});

test('a company with terrible fundamentals is stopped at the gate', () => {
  const n = stock.date.length;
  const bad = { fundPts: new Float64Array(n).fill(0), fundMax: new Float64Array(n).fill(12), corePts: new Float64Array(n).fill(0), coreMax: new Float64Array(n).fill(10), detail: null, fy: null };
  const r = runLTI({ bars: stock, spy: asSpy(market), fund: bad, type: 'stock' });
  assert.equal(r.events.filter((e) => e.kind === 'BUY' || e.kind === 'HALF').length, 0, 'no buys');
  assert.match(r.now.key, /AVOID|WAIT/);
});

test('gap tracking: an unfilled gap-up is kept (and shrinks as price trades into it); a fill removes it', () => {
  const mkBars = (lastLow) => {
    const n = 300, date = walk({ n, seed: 1 }).date, o = [], h = [], l = [], c = [], v = [];
    for (let i = 0; i < n; i++) {
      if (i < 290) { o.push(100); h.push(100.5); l.push(99.5); c.push(100); }
      else if (i === 290) { o.push(104); h.push(104.5); l.push(104); c.push(104.2); }      // gap up: yesterday's high 100.5, today's low 104
      else { o.push(104.2); h.push(104.7); l.push(i === 299 ? lastLow : 103.8); c.push(104.2); }
      v.push(1e6);
    }
    return { date, o, h, l, c, v };
  };
  const open = runLTI({ bars: mkBars(103.8), spy: asSpy(market), fund: null, type: 'stock' }, { gapSkip: 50 });
  assert.equal(open.gaps.length, 1);
  assert.deepEqual([open.gaps[0].up, open.gaps[0].bottom, open.gaps[0].top], [true, 100.5, 103.8]);
  const filled = runLTI({ bars: mkBars(100.2), spy: asSpy(market), fund: null, type: 'stock' }, { gapSkip: 50 });
  assert.equal(filled.gaps.length, 0, 'a bar trading down into the gap fills it');
  const tiny = runLTI({ bars: mkBars(103.8), spy: asSpy(market), fund: null, type: 'stock' }, { gapMinPct: 10 });
  assert.equal(tiny.gaps.length, 0, 'gaps below the minimum size are ignored');
});

test('plan text is produced for every state', () => {
  for (const k of [400, 800, 1200, 1800]) { const r = run(slice(stock, k)); assert.ok(r.now.own.length > 0 && r.now.dontOwn.length > 0); assert.ok(r.table.length > 8); }
});

test('leaderStay: default 10 equals the old rule; a value below leaderNear changes nothing (the larger of the two applies)', () => {
  const n = stock.date.length, F = (a) => Float64Array.from({ length: n }, () => a);
  const fund = { fundPts: F(5), fundMax: F(12), corePts: F(4), coreMax: F(6), detail: null, fy: null };
  const sig = (p) => JSON.stringify(trades(run(stock, { fund }, p)).map((e) => [e.date, e.kind]));
  assert.equal(sig({}), sig({ leaderStay: 10 }));
  assert.equal(sig({ leaderNear: 15 }), sig({ leaderNear: 15, leaderStay: 5 }));
});

test('suggested size (round 29) is information only: same signals with it on or off, size = min(1, 2% / ATR%)', () => {
  const on = run(), off = run(stock, {}, { showSize: false });
  const key = (r) => r.events.map((e) => [e.date, e.kind]);
  assert.deepEqual(key(on), key(off));
  assert.ok(off.events.every((e) => !/size|⚠/.test(e.text)));
  const f = on.size.factor, atrPct = on.last.atr / on.last.close;
  assert.ok(Math.abs(f - Math.min(1, 0.02 / atrPct)) < 1e-12 && f > 0 && f <= 1);
  for (const e of on.events.filter((x) => ['BUY', 'HALF', 'ADD'].includes(x.kind))) assert.match(e.tip, /Suggested size: \d+% of a normal position/);
  const wild = walk({ n: 1800, seed: 7, drift: 0.0005, vol: 0.04, p0: 3 });
  const w = run(wild);
  assert.ok(w.size.factor < 1 && w.size.thin, 'volatile $3 stock: smaller size and a thin/cheap warning');
});

test('Wyckoff VSA confluence (round 38): blocks heavy-volume down-bar knives, runaway BUY ½ chases, and high-cost ADDs', () => {
  const n = 400, dates = walk({ n, seed: 1 }).date;
  const spy = { date: dates, c: Array(n).fill(300).map((x, i) => x + i * 0.1), v: Array(n).fill(1e7) };

  // 1) VSA no-supply pullback: heavy down-volume (>1.5x avg) delays BUY until dry supply
  {
    const o = [], h = [], l = [], c = [], v = [];
    for (let i = 0; i < n; i++) {
      let px = 100 + i * 0.2;
      let vol = 1e6;
      if (i === 320) { px -= 3.0; vol = 3e6; } // 3x volume liquidation bar -> VSA blocks BUY
      else if (i === 321) { px -= 3.2; vol = 0.8e6; } // 0.8x dry-supply pullback -> BUY fires here!
      o.push(px + 0.5); h.push(px + 0.6); l.push(px - 0.05); c.push(px); v.push(vol);
    }
    const rConf = runLTI({ bars: { date: dates, o, h, l, c, v }, spy, fund: null, type: 'stock' }, { useWyConf: true, maxWait: 200 });
    const rOld = runLTI({ bars: { date: dates, o, h, l, c, v }, spy, fund: null, type: 'stock' }, { useWyConf: false, maxWait: 200 });
    const bConf = rConf.events.find((e) => e.kind === 'BUY' && e.i >= 319);
    const bOld = rOld.events.find((e) => e.kind === 'BUY' && e.i >= 319);
    assert.equal(bOld.i, 320, 'without VSA check, buys on the 3x volume down bar');
    assert.equal(bConf.i, 321, 'with VSA check, waits 1 bar for dry-up volume <= 1.5x');
  }

  // 2) Stepping-stone BUY ½ & Safe ADD: surging >8% in 20 bars re-anchors instead of chasing HALF at top
  {
    const o = [], h = [], l = [], c = [], v = [];
    for (let i = 0; i < n; i++) {
      // Steady uptrend: 0.6% per bar after bar 250 (>12% over 20 bars, never dips)
      const px = i < 250 ? 100 + i * 0.15 : 137.5 * Math.pow(1.006, i - 250);
      o.push(px * 0.998); h.push(px * 1.002); l.push(px * 0.995); c.push(px); v.push(1e6);
    }
    const rConf = runLTI({ bars: { date: dates, o, h, l, c, v }, spy, fund: null, type: 'stock' }, { engineMode: 'Classic 8787', useWyConf: true });
    const rOld = runLTI({ bars: { date: dates, o, h, l, c, v }, spy, fund: null, type: 'stock' }, { engineMode: 'Classic 8787', useWyConf: false });
    assert.ok(rOld.events.some((e) => e.kind === 'HALF' && e.i > 260), 'legacy fires runaway BUY ½');
    assert.equal(rConf.events.filter((e) => e.kind === 'HALF' && e.i > 260).length, 0, 'stepping-stone re-anchors instead of chasing >+8% surge');
  }
});

test('Round 39: Wyckoff Distribution / Markdown tightens trailing stop from 10x to 5x ATR', () => {
  const n = 420;
  const dates = Array.from({ length: n }, (_, i) => {
    const d = new Date(Date.UTC(2020, 0, 2 + Math.floor(i * 1.45)));
    return d.toISOString().slice(0, 10);
  });
  const spy = {
    date: dates,
    o: dates.map((_, i) => 100 + i * 0.2),
    h: dates.map((_, i) => 101 + i * 0.2),
    l: dates.map((_, i) => 99 + i * 0.2),
    c: dates.map((_, i) => 100.5 + i * 0.2),
    v: dates.map(() => 1e7),
  };
  const o = [], h = [], l = [], c = [], v = [];
  for (let i = 0; i < n; i++) {
    let px;
    if (i < 340) px = 100 + i * 0.3; // steady uptrend into position
    else px = 202 - (i - 340) * 0.9; // distribution / rollover below SMA50 on heavy down-vol
    const vol = i >= 340 ? 3e6 : 1e6;
    o.push(px * 1.002); h.push(px * 1.015); l.push(px * 0.985); c.push(px); v.push(vol);
  }
  const rTight = runLTI({ bars: { date: dates, o, h, l, c, v }, spy, fund: null, type: 'stock' }, { useWyTrail: true, wyTrailMult: 5.0 });
  const rWide = runLTI({ bars: { date: dates, o, h, l, c, v }, spy, fund: null, type: 'stock' }, { useWyTrail: false });
  const exTight = rTight.events.find((e) => e.kind === 'SELL' && e.i >= 340);
  const exWide = rWide.events.find((e) => e.kind === 'SELL' && e.i >= 340);
  assert.ok(exTight && exWide, 'both variants exit on rollover');
  assert.ok(exTight.i < exWide.i, `useWyTrail exits earlier (${exTight.i} < ${exWide.i}) during Distribution/Markdown`);
});

test('Round 40: Minervini VCP breakout fires BUY on tight volatility contraction + 10d high volume surge', () => {
  const n = 360;
  const dates = Array.from({ length: n }, (_, i) => {
    const d = new Date(Date.UTC(2020, 0, 2 + Math.floor(i * 1.45)));
    return d.toISOString().slice(0, 10);
  });
  const spy = {
    date: dates,
    o: dates.map((_, i) => 100 + i * 0.15),
    h: dates.map((_, i) => 101 + i * 0.15),
    l: dates.map((_, i) => 99 + i * 0.15),
    c: dates.map((_, i) => 100.5 + i * 0.15),
    v: dates.map(() => 1e7),
  };
  const o = [], h = [], l = [], c = [], v = [];
  for (let i = 0; i < n; i++) {
    let px = 100 + i * 0.25;
    let rng = 4.0;
    let vol = 1e6;
    if (i >= 310 && i < 322) { px = 177.5; rng = 0.6; vol = 8e5; } // tight VCP shelf (ATR10 << 0.85 * ATR50)
    if (i === 322) { px = 180.5; rng = 1.5; vol = 2.0e6; }         // 10d high breakout on >1.2x vol
    if (i > 322) { px = 180.5 + (i - 322) * 0.3; rng = 1.5; }
    o.push(px - rng * 0.2); h.push(px + rng * 0.5); l.push(px - rng * 0.5); c.push(px); v.push(vol);
  }
  const rVcp = runLTI({ bars: { date: dates, o, h, l, c, v }, spy, fund: null, type: 'stock' }, { useVcp: true, useAvwap: true, timeoutAct: 'Keep waiting' });
  const rNoVcp = runLTI({ bars: { date: dates, o, h, l, c, v }, spy, fund: null, type: 'stock' }, { useVcp: false, useAvwap: true, timeoutAct: 'Keep waiting' });
  const buyVcp = rVcp.events.find((e) => e.kind === 'BUY' && e.i === 322);
  const buyNoVcp = rNoVcp.events.find((e) => e.kind === 'BUY' && e.i === 322);
  assert.ok(buyVcp, 'with useVcp=true, fires BUY on bar 322 VCP breakout');
  assert.equal(buyNoVcp, undefined, 'with useVcp=false, does not fire BUY on bar 322 up-bar');
});

test('Round 42: all 3 engineModes (Weinstein + VCP + Wyckoff, Supertrend + Wyckoff, Classic 8787) produce distinct causal signals with zero look-ahead', () => {
  const modes = ['Weinstein + VCP + Wyckoff', 'Supertrend + Wyckoff', 'Classic 8787'];
  const outs = modes.map((m) => run(stock, {}, { engineMode: m }));
  for (let idx = 0; idx < modes.length; idx++) {
    const m = modes[idx], full = trades(outs[idx]);
    assert.ok(full.length > 0, `${m} emits trades`);
    // Verify zero look-ahead on prefix 1100
    const pre = trades(run(slice(stock, 1100), {}, { engineMode: m }));
    assert.deepEqual(
      pre.filter((e) => e.i < 1099).map((e) => [e.date, e.kind]),
      full.filter((e) => e.i < 1099).map((e) => [e.date, e.kind]),
      `${m} prefix 1100 zero look-ahead`
    );
  }
  const sigW = JSON.stringify(trades(outs[0]).map((e) => [e.date, e.kind]));
  const sigS = JSON.stringify(trades(outs[1]).map((e) => [e.date, e.kind]));
  const sigC = JSON.stringify(trades(outs[2]).map((e) => [e.date, e.kind]));
  assert.notEqual(sigW, sigC, 'Weinstein + VCP + Wyckoff differs from Classic 8787');
  assert.notEqual(sigS, sigC, 'Supertrend + Wyckoff differs from Classic 8787');
});

test('Fundamental Base-to-Rally: fires FUND SPRING and FUND EP only when Fundamental Fortress + Base Maturity pass', () => {
  const n = 360;
  const dates = Array.from({ length: n }, (_, i) => {
    const d = new Date(Date.UTC(2024, 0, 2) + i * 86400000);
    return d.toISOString().slice(0, 10);
  });
  const spy = { date: dates, c: dates.map((_, i) => 400 + i * 0.2), v: dates.map(() => 1e6) };
  const o = [], h = [], l = [], c = [], v = [];
  for (let i = 0; i < n; i++) {
    // Rally to 220, plunge to 150, then build a flat 50-bar base so SMA50 flattens by bar 335
    let px = i < 140 ? 180 + i * 0.28 : i < 270 ? 220 - (i - 140) * 0.54 : 150;
    let open = px, hi = px + 1, lo = px - 1, vol = 1e6;
    if (i === 265) { open = 152; lo = 150; hi = 158; px = 157; vol = 2.2e6; } // Early knife while SMA50 plunging & no SC? -> must be BLOCKED
    if (i === 335) { open = 146; lo = 144; hi = 154; px = 153; vol = 2.5e6; } // Mature base Spring reversal -> must FIRE
    if (i === 338) { open = 159; lo = 158; hi = 165; px = 164; vol = 2.8e6; } // Mature base EP gap-up -> must FIRE
    o.push(open); h.push(hi); l.push(lo); c.push(px); v.push(vol);
  }
  const bars = { date: dates, o, h, l, c, v };
  const baseFund = {
    fundPts: new Float64Array(n).fill(8), fundMax: new Float64Array(n).fill(12),
    corePts: new Float64Array(n).fill(6), coreMax: new Float64Array(n).fill(9),
    fortress: new Uint8Array(n).fill(1), detail: null, fy: null,
  };
  const weakFund = { ...baseFund, fortress: new Uint8Array(n) };
  const rPass = runLTI({ bars, spy, fund: baseFund, type: 'stock' }, { useFundBase: true });
  const rFail = runLTI({ bars, spy, fund: weakFund, type: 'stock' }, { useFundBase: true });
  const rOff = runLTI({ bars, spy, fund: baseFund, type: 'stock' }, { useFundBase: false });

  assert.equal(rPass.events.some((e) => e.kind === 'FSPRING' && e.i === 265), false, 'blocks early knife while SMA50 is plunging and no SC?');
  assert.ok(rPass.events.some((e) => e.kind === 'FSPRING' && e.i === 335), 'fires FUND SPRING ⅓ on mature base bar 335');
  assert.ok(rPass.events.some((e) => e.kind === 'FEP' && e.i === 338), 'fires FUND EP ⅓ on mature base bar 338');
  assert.equal(rFail.events.filter((e) => e.kind === 'FSPRING' || e.kind === 'FEP').length, 0, 'blocked when Fortress fails');
  assert.equal(rOff.events.filter((e) => e.kind === 'FSPRING' || e.kind === 'FEP').length, 0, 'disabled when useFundBase=false');
});
