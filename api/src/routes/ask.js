// POST /api/ask: React -> Express -> agent POST /runs. Returns the answer plus model, tokens and latency.
const express = require('express');
const { z } = require('zod');
const { requireAuth } = require('../middleware/auth');
const agent = require('../services/agent');
const { audit } = require('../audit');
const pending = require('../services/pending');

const router = express.Router();
const AskBody = z.object({ question: z.string().min(3).max(2000) });   // zod in Express, Pydantic in Python

router.post('/', requireAuth, async (req, res) => {
  const parsed = AskBody.safeParse(req.body);
  if (!parsed.success) return res.status(400).json({ error: 'question must be 3 to 2000 characters' });
  try {
    const { status, data } = await agent.createRun(parsed.data.question, req.user);
    if (status !== 200) return res.status(status).json({ error: data.detail || 'Agent error' });
    audit('ask', req.user, { run_id: data.run_id, model: data.model, tokens: data.tokens, status: data.status });
    if (data.status === 'awaiting_approval') pending.add(data, req.user);   // Day 3: goes to the Manager queue
    return res.json({
      run_id: data.run_id, status: data.status, pending: data.pending, answer: data.answer, model: data.model, route: data.route,
      tokens: data.tokens, latency_ms: data.latency_ms, cost_usd: data.cost_usd, simulated: data.simulated,
    });
  } catch (err) {
    return res.status(502).json({ error: `Agent service unreachable: ${err.message}` });
  }
});

module.exports = router;
