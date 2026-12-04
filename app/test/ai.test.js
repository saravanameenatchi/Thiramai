import test from 'node:test';
import assert from 'node:assert/strict';
import Anthropic from '@anthropic-ai/sdk';
import { startJob, getJob, cancelJob, parseJson, cleanResearch, brief } from '../lib/ai.js';

const row = (symbol) => ({ symbol, name: symbol + ' Inc', date: '2026-11-27', close: 100, change: 0.01, key: 'BUY', wyName: 'MARKUP', score: 0.8, core: 0.7, regime: 1, leader: true, rsi14: 55, stop: 90, lastSignal: { kind: 'BUY', date: '2026-11-27' } });
const research = (v = 'CONFIRM') => JSON.stringify({ verdict: v, conviction: 4, headline: 'h', thesis: 't', catalysts: ['c'], risks: ['r'], next_earnings: '2027-01-20', swing_note: 's', long_term_note: 'l', sources: ['https://example.com/a', 'javascript:alert(1)'] });
const synth = (syms) => JSON.stringify({ summary: 'sum', ranked: [...syms.map((s, i) => ({ symbol: s, rank: i + 1, action: i === 0 ? 'ADD_TO_AI_PICKS' : 'WAIT', reason: 'r' })), { symbol: 'EVIL', rank: 9, action: 'WAIT', reason: 'x' }], caveats: [] });
const msg = (text, stop = 'end_turn') => ({ stop_reason: stop, content: [{ type: 'text', text }], usage: { input_tokens: 10, output_tokens: 5 } });
const fake = (handler) => ({ beta: { messages: { stream: (params, opts) => ({ finalMessage: async () => handler(params, opts) }) } } });
const done = async (id) => { for (let i = 0; i < 200; i++) { const j = getJob(id); if (j.status !== 'running') return j; await new Promise((r) => setTimeout(r, 10)); } throw new Error('timeout'); };

test('parseJson accepts plain, fenced and wrapped JSON and rejects junk', () => {
  assert.equal(parseJson('{"a":1}').a, 1); assert.equal(parseJson('```json\n{"a":2}\n```').a, 2); assert.equal(parseJson('Here you go: {"a":3} thanks').a, 3);
  assert.throws(() => parseJson('no json here'));
});

test('cleanResearch clamps values and drops non-http sources', () => {
  const r = cleanResearch({ verdict: 'MAYBE', conviction: 99, headline: 'x', sources: ['https://a.com', 'javascript:1', 'ftp://x'] });
  assert.equal(r.verdict, 'CAUTION'); assert.equal(r.conviction, 5); assert.deepEqual(r.sources, ['https://a.com']);
});

test('brief contains only indicator facts', () => {
  const b = brief(row('NVDA')); assert.match(b, /NVDA/); assert.match(b, /Rule-based signal today: BUY/); assert.doesNotMatch(b, /@|api[_ ]?key/i);
});

test('multi-agent run: one research agent per pick, a lead agent ranks, unknown symbols are dropped', async () => {
  const calls = [];
  const c = fake((p) => { calls.push(p); return p.tools ? msg(research()) : msg(synth(['AAA', 'BBB'])); });
  const j0 = startJob([row('AAA'), row('BBB')], { client: c, model: 'test-model' });
  const j = await done(j0.id);
  assert.equal(j.status, 'done'); assert.equal(j.items.length, 2);
  assert.equal(calls.filter((p) => p.tools).length, 2); assert.equal(calls.filter((p) => !p.tools).length, 1);
  assert.equal(calls[0].tools[0].name, 'web_search'); assert.equal(calls[0].model, 'test-model');
  assert.deepEqual(j.synthesis.ranked.map((r) => r.symbol), ['AAA', 'BBB']);
  assert.equal(j.items[0].research.sources.length, 1); assert.equal(j.usage.input, 30);
});

test('pause_turn is continued and a failed pick does not stop the others', async () => {
  let n = 0;
  const c = fake((p) => {
    if (!p.tools) return msg(synth(['OKK']));
    if (String(p.messages[0].content).includes('BAD')) throw new Error('boom');
    n++; return p.messages.length === 1 ? { stop_reason: 'pause_turn', content: [{ type: 'text', text: '...' }], usage: {} } : msg(research('CAUTION'));
  });
  const j = await done(startJob([row('OKK'), row('BAD')], { client: c }).id);
  assert.equal(j.status, 'done'); assert.equal(j.items.find((i) => i.symbol === 'OKK').research.verdict, 'CAUTION');
  assert.equal(j.items.find((i) => i.symbol === 'BAD').state, 'error'); assert.ok(n >= 2);
});

test('a 400 on the newest request shape falls back to a simpler one', async () => {
  const seen = [];
  const c = fake((p) => {
    seen.push(!!p.fallbacks);
    if (p.fallbacks) throw Object.assign(Object.create(Anthropic.BadRequestError.prototype), { message: 'unsupported' });
    return p.tools ? msg(research()) : msg(synth(['ZZZ']));
  });
  const j = await done(startJob([row('ZZZ')], { client: c }).id);
  assert.equal(j.status, 'done'); assert.ok(seen.includes(true) && seen.includes(false));
});

test('cancel stops the run', async () => {
  const c = fake(async (p, o) => { await new Promise((r) => setTimeout(r, 30)); if (o.signal.aborted) throw new Error('aborted'); return p.tools ? msg(research()) : msg(synth(['A1'])); });
  const j0 = startJob([row('A1'), row('A2'), row('A3'), row('A4'), row('A5')], { client: c });
  cancelJob(j0.id);
  const j = await done(j0.id);
  assert.equal(j.status, 'cancelled');
});
