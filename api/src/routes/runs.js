// Stream, trace and approve. Express owns who may do what; the agent owns the AI work.
const express = require('express');
const { Readable } = require('stream');
const { z } = require('zod');
const { requireAuth } = require('../middleware/auth');
const { requireRole } = require('../middleware/rbac');
const agent = require('../services/agent');
const { audit } = require('../audit');
const pending = require('../services/pending');

const router = express.Router();

// GET /api/runs/:id/stream  - server-sent events passed straight through from the agent to React
router.get('/:id/stream', requireAuth, async (req, res) => {
  try {
    const upstream = await agent.stream(req.params.id);
    if (!upstream.ok) return res.status(upstream.status).json({ error: 'Run not found' });
    res.setHeader('Content-Type', 'text/event-stream');
    res.setHeader('Cache-Control', 'no-cache');
    res.setHeader('Connection', 'keep-alive');
    Readable.fromWeb(upstream.body).pipe(res);
  } catch (err) {
    res.status(502).json({ error: `Agent service unreachable: ${err.message}` });
  }
});

// GET /api/runs/:id/trace  - tokens, cost and latency per step
router.get('/:id/trace', requireAuth, async (req, res) => {
  try {
    const { status, data } = await agent.trace(req.params.id);
    return res.status(status).json(data);
  } catch (err) {
    return res.status(502).json({ error: `Agent service unreachable: ${err.message}` });
  }
});

// POST /api/runs/:id/approve  - managers only (RBAC check #1). The agent checks the role again (check #2).
const ApproveBody = z.object({ decision: z.enum(['approve', 'reject', 'edit']), edit: z.record(z.any()).optional() });
router.post('/:id/approve', requireAuth, requireRole('manager'), async (req, res) => {
  const parsed = ApproveBody.safeParse(req.body);
  if (!parsed.success) return res.status(400).json({ error: 'decision must be approve, reject or edit' });
  try {
    const { status, data } = await agent.approve(req.params.id, parsed.data.decision, req.user, parsed.data.edit);
    audit('approve_attempt', req.user, { run_id: req.params.id, decision: parsed.data.decision, status });
    if (status === 200) pending.remove(req.params.id);
    return res.status(status).json(status === 200 ? data : { error: data.detail });
  } catch (err) {
    return res.status(502).json({ error: `Agent service unreachable: ${err.message}` });
  }
});

module.exports = router;
