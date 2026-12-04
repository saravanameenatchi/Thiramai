// AI research: a small multi-agent run over today's picks. Starts only when the user triggers it.
//   1. one research agent per pick (parallel, 3 at a time): Claude + web search, reads the rule-based signal and checks recent
//      news, earnings dates, analyst actions and risks, and returns a structured verdict (CONFIRM / CAUTION / AVOID);
//   2. one synthesis agent: ranks the picks and chooses which go to the separate "AI picks" list.
// Only ticker symbols and indicator numbers are sent to the Claude API (nothing about the user). The AI layer is NOT part of the
// backtests: it is an opinion on top of the rule-based signals, never a replacement for them.
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import Anthropic from '@anthropic-ai/sdk';

export const AI_MODEL = process.env.LTI_AI_MODEL || 'claude-opus-5-5';
export const MAX_PICKS = 12;
const CONCURRENCY = 3;

export function aiStatus() {
  // API key, auth token, or an `ant auth login` profile (the SDK reads all three)
  const configured = !!(process.env.ANTHROPIC_API_KEY || process.env.ANTHROPIC_AUTH_TOKEN || fs.existsSync(path.join(os.homedir(), '.config', 'anthropic')));
  return { configured, model: AI_MODEL, maxPicks: MAX_PICKS };
}

// ───────────── prompts and schemas ─────────────
const RESEARCH_SYSTEM = `You are an equity research analyst helping a disciplined long-term position investor (typical holding period: months, median ~62 trading days, wide 10x ATR trailing stop; NOT a short-term day/swing trader).
A rule-based, backtested system (trend template, market regime, quality score, Wyckoff risk phase, pullback entries, wide ATR / month-end SMA 200 exits) has flagged a stock today.
Your job is to check the signal against the real world, not to repeat it. Use web search for recent material news (last 30-60 days): upcoming earnings date and recent guidance/revisions, structural thesis risks (competitive moat erosion, accounting/SEC investigations, regulatory/legal shocks, major dilution/M&A), and sector or macro headwinds.
Be skeptical. A fresh buy signal right before earnings, a guidance cut, an accounting problem, or heavy share dilution is a reason for CAUTION or AVOID. If you find nothing material, say so.
Verdicts: CONFIRM = nothing material contradicts the long-term thesis or signal; CAUTION = a specific, named risk (say what and when); AVOID = a material fundamental or structural negative that price rules cannot see.
Rules: use only facts you found; if you could not verify something, write "unverified"; put 1 to 5 source URLs you actually used in sources; no price targets; this is research, not personal financial advice.
Reply with one JSON object and nothing else.`;

const RESEARCH_SCHEMA = {
  type: 'object',
  properties: {
    verdict: { type: 'string', enum: ['CONFIRM', 'CAUTION', 'AVOID'] },
    conviction: { type: 'integer', description: '1 (low) to 5 (high) confidence in the verdict' },
    headline: { type: 'string', description: 'One sentence, max 140 characters' },
    thesis: { type: 'string', description: '2 to 4 sentences: why the signal does or does not deserve trust' },
    catalysts: { type: 'array', items: { type: 'string' } },
    risks: { type: 'array', items: { type: 'string' } },
    next_earnings: { type: 'string', description: 'Date if known, otherwise "unknown"' },
    swing_note: { type: 'string', description: 'One sentence for a swing trade (days to weeks)' },
    long_term_note: { type: 'string', description: 'One sentence for a long-term holder' },
    sources: { type: 'array', items: { type: 'string' } },
  },
  required: ['verdict', 'conviction', 'headline', 'thesis', 'catalysts', 'risks', 'next_earnings', 'swing_note', 'long_term_note', 'sources'],
  additionalProperties: false,
};

const SYNTH_SYSTEM = `You are the portfolio-desk lead for a multi-month long-term equity position portfolio (10-15 slots, wide trailing stops). You receive the rule-based signal and a research verdict for each of today's picks, written by separate analysts.
Rank the picks for a position investor who must allocate limited portfolio slots. Prefer: signal and research agree, strong quality score and volatility-adjusted momentum, low loss-risk, no imminent earnings shock or structural thesis risk, and avoid crowding into one sector.
Choose action ADD_TO_AI_PICKS only for picks that deserve a portfolio slot today (normally 0 to 4 of them); WAIT for acceptable but not urgent; SKIP for AVOID or contradicted picks.
Do not invent facts. Mention disagreement between analysts and signals. Not personal financial advice. Reply with one JSON object and nothing else.`;

const SYNTH_SCHEMA = {
  type: 'object',
  properties: {
    summary: { type: 'string', description: '3 to 5 sentences: what today looks like and what matters most' },
    ranked: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          symbol: { type: 'string' },
          rank: { type: 'integer' },
          action: { type: 'string', enum: ['ADD_TO_AI_PICKS', 'WAIT', 'SKIP'] },
          reason: { type: 'string' },
        },
        required: ['symbol', 'rank', 'action', 'reason'],
        additionalProperties: false,
      },
    },
    caveats: { type: 'array', items: { type: 'string' } },
  },
  required: ['summary', 'ranked', 'caveats'],
  additionalProperties: false,
};

// ───────────── helpers ─────────────
const pct = (x, d = 1) => (Number.isFinite(x) ? (x * 100).toFixed(d) + '%' : 'n/a');
const num = (x, d = 2) => (Number.isFinite(x) ? Number(x).toFixed(d) : 'n/a');

/** The facts the model gets about one pick (indicator output only). */
export function brief(r) {
  return [
    `Symbol: ${r.symbol}${r.name ? ` (${r.name})` : ''}`,
    `Last bar: ${r.date}, close ${num(r.close)} (${pct(r.change)} on the day)`,
    `Rule-based signal today: ${r.key}`,
    `Wyckoff phase: ${r.wyName || 'n/a'}; quality score ${pct(r.score, 0)}${Number.isFinite(r.core) ? `, core business quality ${pct(r.core, 0)}` : ''}${r.lowData ? ' (low data: price rules decide)' : ''}`,
    `Market regime: ${r.regime ? 'ON' : 'OFF'}; momentum leader: ${r.leader ? 'yes' : 'no'}; RSI(14) ${num(r.rsi14, 0)}`,
    r.metrics && r.metrics.stabilityPct != null ? `Priority (Low Loss-Risk): ${r.metrics.stabilityPct}% (VAM ${num(r.metrics.vam)}, 60d vol ${pct(r.metrics.annVol60, 0)})` : '',
    r.dataStatus ? `Price data verification: ${r.dataStatus}` : '',
    `Stop level in the plan: ${num(r.stop)}`,
    r.lastSignal ? `Last chart signal: ${r.lastSignal.kind} on ${r.lastSignal.date}` : '',
  ].filter(Boolean).join('\n');
}

export function parseJson(text) {
  const t = String(text || '').trim();
  const tryParse = (s) => { try { return JSON.parse(s); } catch { return null; } };
  const direct = tryParse(t);
  if (direct && typeof direct === 'object') return direct;
  const fenced = t.match(/```(?:json)?\s*([\s\S]*?)```/);
  if (fenced) { const j = tryParse(fenced[1]); if (j) return j; }
  const a = t.indexOf('{'), b = t.lastIndexOf('}');
  if (a >= 0 && b > a) { const j = tryParse(t.slice(a, b + 1)); if (j) return j; }
  throw new Error('The model did not return valid JSON');
}

const safeUrls = (a) => (Array.isArray(a) ? a : []).filter((u) => /^https?:\/\//i.test(String(u))).map(String).slice(0, 6);
const str = (x, n) => String(x == null ? '' : x).slice(0, n);
const strs = (a, n, m) => (Array.isArray(a) ? a : []).slice(0, n).map((x) => str(x, m));

export function cleanResearch(j) {
  const v = ['CONFIRM', 'CAUTION', 'AVOID'].includes(j.verdict) ? j.verdict : 'CAUTION';
  return {
    verdict: v, conviction: Math.min(5, Math.max(1, Math.round(Number(j.conviction) || 1))), headline: str(j.headline, 200), thesis: str(j.thesis, 900),
    catalysts: strs(j.catalysts, 6, 240), risks: strs(j.risks, 6, 240), nextEarnings: str(j.next_earnings, 60), swingNote: str(j.swing_note, 300),
    longTermNote: str(j.long_term_note, 300), sources: safeUrls(j.sources),
  };
}

// request variants, most capable first; a 400 moves to the next one and the working variant is remembered
const VARIANTS = [
  { fallbacks: true, format: true },
  { fallbacks: false, format: true },
  { fallbacks: false, format: false },
];
let variantIdx = 0;

/** One agent: run Claude (optionally with web search) until it returns its final JSON. */
async function agent(client, { model, system, user, schema, tools, effort = 'medium', signal, usage }) {
  const messages = [{ role: 'user', content: user }];
  for (let turn = 0; turn < 6; turn++) {
    let msg;
    for (;;) {
      const v = VARIANTS[variantIdx];
      const params = { model, max_tokens: 16000, system, messages, output_config: { effort } };
      if (v.format) params.output_config.format = { type: 'json_schema', schema };
      if (tools) params.tools = tools;
      if (v.fallbacks) { params.betas = ['server-side-fallback-2026-07-01']; params.fallbacks = 'default'; }
      try {
        msg = await client.beta.messages.stream(params, { signal }).finalMessage();
        break;
      } catch (e) {
        if (e instanceof Anthropic.BadRequestError && variantIdx < VARIANTS.length - 1) { variantIdx++; continue; }
        throw e;
      }
    }
    if (msg.usage && usage) { usage.input += msg.usage.input_tokens || 0; usage.output += msg.usage.output_tokens || 0; }
    if (msg.stop_reason === 'pause_turn') { messages.push({ role: 'assistant', content: msg.content }); continue; }
    if (msg.stop_reason === 'refusal') throw new Error('The model declined this request' + (msg.stop_details && msg.stop_details.category ? ` (${msg.stop_details.category})` : ''));
    if (msg.stop_reason === 'max_tokens') throw new Error('The model ran out of output tokens');
    return parseJson((msg.content || []).filter((b) => b.type === 'text').map((b) => b.text).join(''));
  }
  throw new Error('The model kept pausing; try again');
}

export async function researchOne(client, row, { model = AI_MODEL, signal, usage } = {}) {
  const today = row.date || new Date().toISOString().slice(0, 10);
  const j = await agent(client, {
    model, system: RESEARCH_SYSTEM, schema: RESEARCH_SCHEMA, signal, usage,
    tools: [{ type: 'web_search_20260209', name: 'web_search', max_uses: 5 }],
    user: `Today is ${today}. Research this stock and check the signal against the news.\n\n${brief(row)}`,
  });
  return cleanResearch(j);
}

export async function synthesize(client, items, { model = AI_MODEL, signal, usage } = {}) {
  const body = items.map((it) => `### ${it.row.symbol}\n${brief(it.row)}\nResearch verdict: ${it.research ? `${it.research.verdict} (conviction ${it.research.conviction}/5)\nHeadline: ${it.research.headline}\nThesis: ${it.research.thesis}\nRisks: ${it.research.risks.join('; ') || 'none found'}\nNext earnings: ${it.research.nextEarnings}` : `not available (${it.error || 'failed'})`}`).join('\n\n');
  const j = await agent(client, { model, system: SYNTH_SYSTEM, schema: SYNTH_SCHEMA, signal, usage, user: `Today's picks and research:\n\n${body}` });
  const known = new Set(items.map((i) => i.row.symbol));
  return {
    summary: str(j.summary, 1500),
    ranked: (Array.isArray(j.ranked) ? j.ranked : []).filter((r) => known.has(String(r.symbol).toUpperCase())).map((r) => ({
      symbol: String(r.symbol).toUpperCase(), rank: Math.round(Number(r.rank) || 99), reason: str(r.reason, 400),
      action: ['ADD_TO_AI_PICKS', 'WAIT', 'SKIP'].includes(r.action) ? r.action : 'WAIT',
    })).sort((a, b) => a.rank - b.rank),
    caveats: strs(j.caveats, 5, 300),
  };
}

// ───────────── job runner (in memory; the UI polls) ─────────────
const jobs = new Map();
let seq = 0;
const publicJob = (j) => ({ id: j.id, status: j.status, startedAt: j.startedAt, finishedAt: j.finishedAt || null, model: j.model, error: j.error || null, usage: j.usage, items: j.items.map((i) => ({ symbol: i.row.symbol, state: i.state, error: i.error || null, research: i.research || null, row: { symbol: i.row.symbol, key: i.row.key, close: i.row.close, date: i.row.date } })), synthesis: j.synthesis || null });

export function startJob(rows, { client = new Anthropic(), model = AI_MODEL } = {}) {
  const id = String(++seq) + '-' + Date.now().toString(36);
  const ctl = new AbortController();
  const job = { id, status: 'running', startedAt: new Date().toISOString(), model, usage: { input: 0, output: 0 }, ctl, items: rows.slice(0, MAX_PICKS).map((row) => ({ row, state: 'queued' })), synthesis: null };
  jobs.set(id, job);
  for (const k of [...jobs.keys()].slice(0, Math.max(0, jobs.size - 10))) jobs.delete(k);
  (async () => {
    let next = 0;
    const worker = async () => {
      while (next < job.items.length && !ctl.signal.aborted) {
        const it = job.items[next++]; it.state = 'researching';
        try { it.research = await researchOne(client, it.row, { model, signal: ctl.signal, usage: job.usage }); it.state = 'done'; }
        catch (e) { it.state = 'error'; it.error = ctl.signal.aborted ? 'cancelled' : (e.message || String(e)).slice(0, 300); }
      }
    };
    await Promise.all(Array.from({ length: Math.min(CONCURRENCY, job.items.length) }, worker));
    if (ctl.signal.aborted) { job.status = 'cancelled'; job.finishedAt = new Date().toISOString(); return; }
    const ok = job.items.filter((i) => i.research);
    if (!ok.length) { job.status = 'error'; job.error = job.items[0] && job.items[0].error || 'No research finished'; job.finishedAt = new Date().toISOString(); return; }
    try { job.synthesis = await synthesize(client, job.items, { model, signal: ctl.signal, usage: job.usage }); }
    catch (e) { job.synthesis = { summary: '', ranked: [], caveats: ['Ranking step failed: ' + (e.message || e)] }; }
    job.status = ctl.signal.aborted ? 'cancelled' : 'done'; job.finishedAt = new Date().toISOString();
  })().catch((e) => { job.status = 'error'; job.error = e.message || String(e); job.finishedAt = new Date().toISOString(); });
  return publicJob(job);
}

export const getJob = (id) => (jobs.has(id) ? publicJob(jobs.get(id)) : null);
export function cancelJob(id) { const j = jobs.get(id); if (!j) return null; if (j.status === 'running') j.ctl.abort(); return publicJob(j); }
