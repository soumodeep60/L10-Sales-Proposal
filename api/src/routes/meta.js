// Project info, health and day-wise progress for the React Progress page.
const express = require('express');
const fs = require('fs');
const { requireAuth } = require('../middleware/auth');
const agent = require('../services/agent');
const { progressFile } = require('../config');
const { entries } = require('../audit');

const router = express.Router();

router.get('/health', async (req, res) => {
  let agentStatus = 'unreachable';
  try { const { status } = await agent.health(); agentStatus = status === 200 ? 'ok' : `error ${status}`; } catch { /* keep */ }
  res.json({ api: 'ok', agent: agentStatus });
});

router.get('/project', requireAuth, async (req, res) => {
  try { const { status, data } = await agent.project(); res.status(status).json(data); }
  catch (err) { res.status(502).json({ error: `Agent service unreachable: ${err.message}` }); }
});

router.get('/progress', requireAuth, (req, res) => {
  if (!fs.existsSync(progressFile)) {
    return res.json({ generated_at: null, days: [], hint: 'Run: python tools/check_progress.py --day 2' });
  }
  return res.json(JSON.parse(fs.readFileSync(progressFile, 'utf-8')));
});

router.get('/audit', requireAuth, (req, res) => {
  res.json(req.user.role === 'manager' ? entries.slice(-50) : entries.filter((e) => e.user_id === req.user.id).slice(-50));
});

module.exports = router;
