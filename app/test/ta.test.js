import test from 'node:test';
import assert from 'node:assert/strict';
import { sma, rma, rsi, atr, stdev, highest, lowest, rsum, shift, pivot } from '../lib/engine/ta.js';

const eq = (a, b, msg) => assert.equal(a.length, b.length, msg) || a.forEach((x, i) => (Number.isNaN(b[i]) ? assert.ok(Number.isNaN(x), `${msg} [${i}] expected NaN got ${x}`) : assert.ok(Math.abs(x - b[i]) < 1e-9, `${msg} [${i}] ${x} vs ${b[i]}`)));

test('sma is NaN until the window is full', () => eq(sma([1, 2, 3, 4], 2), [NaN, 1.5, 2.5, 3.5], 'sma'));
test('sma propagates NaN inside the window only', () => eq(sma([1, NaN, 3, 4, 5], 2), [NaN, NaN, NaN, 3.5, 4.5], 'sma-nan'));
test('rma seeds with the SMA of the first n values, then Wilder smoothing', () => eq(rma([2, 4, 6, 8], 2), [NaN, 3, 4.5, 6.25], 'rma'));
test('rsi (n=2) hand-computed', () => {
  // changes +1,+1,-1: avg up 1/avg down 0 -> 100; next up=.5 down=.5 -> 50
  eq(rsi([1, 2, 3, 2], 2), [NaN, NaN, 100, 50], 'rsi');
});
test('rsi is 100 on a straight rise and 0 on a straight fall', () => {
  const up = rsi(Array.from({ length: 30 }, (_, i) => i + 1), 14), dn = rsi(Array.from({ length: 30 }, (_, i) => 30 - i), 14);
  assert.equal(up[29], 100); assert.equal(dn[29], 0);
});
test('atr uses high-low on bar 0 and true range afterwards', () => {
  const h = [10, 12, 11], l = [8, 9, 9], c = [9, 11, 10];
  // tr: 2, max(3,1,2)=3, max(2,0,2)=2 -> rma n=2 seeded at index 1: (2+3)/2=2.5 ; index 2: (2+1*2.5)/2=2.25
  eq(atr(h, l, c, 2), [NaN, 2.5, 2.25], 'atr');
});
test('stdev is the population standard deviation', () => assert.ok(Math.abs(stdev([1, 2, 3, 4], 4)[3] - Math.sqrt(1.25)) < 1e-12));
test('highest / lowest include the current bar', () => { eq(highest([1, 3, 2, 5], 2), [NaN, 3, 3, 5], 'hi'); eq(lowest([4, 3, 5, 1], 3), [NaN, NaN, 3, 1], 'lo'); });
test('rsum and shift', () => { eq(rsum([1, 2, 3, 4], 2), [NaN, 3, 5, 7], 'sum'); eq(shift([1, 2, 3], 1), [NaN, 1, 2], 'shift'); });
test('pivot high is reported `right` bars after the pivot bar', () => {
  const a = [1, 2, 5, 2, 1, 1, 1];
  const p = pivot(a, 2, 2, true);
  assert.ok(Number.isNaN(p[3])); assert.equal(p[4], 5);
});
test('pivot low', () => { const p = pivot([5, 4, 1, 4, 5, 6], 2, 2, false); assert.equal(p[4], 1); });
