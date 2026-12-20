// Test helpers: a fake agent service on a random port and a login helper.
const express = require('express');

function startFakeAgent() {
  const seen = [];
  const fake = express();
  fake.use(express.json());
  fake.post('/runs', (req, res) => {
    seen.push({ headers: req.headers, body: req.body });
    res.json({ run_id: 'run_test1', status: 'completed', answer: 'Test answer', model: 'mock-slm',
      route: { label: 'invoice_check', model_used: 'slm' }, tokens: 120, latency_ms: 300, cost_usd: 0.0001, simulated: true });
  });
  fake.get('/runs/:id/trace', (req, res) => res.json({ run_id: req.params.id, steps: [{ name: 'classify' }] }));
  fake.get('/runs/:id/stream', (req, res) => {
    res.setHeader('Content-Type', 'text/event-stream');
    res.end('event: step\ndata: {"name":"classify"}\n\nevent: done\ndata: {"status":"completed"}\n\n');
  });
  fake.post('/runs/:id/approve', (req, res) => res.status(409).json({ detail: 'Approvals unlock on Day 3' }));
  fake.get('/health', (req, res) => res.json({ status: 'ok' }));
  return new Promise((resolve) => {
    const server = fake.listen(0, () => resolve({ server, url: `http://127.0.0.1:${server.address().port}`, seen }));
  });
}

async function login(request, app, username) {
  const res = await request(app).post('/api/auth/login').send({ username, password: `${username}123` });
  return res.body.token;
}

module.exports = { startFakeAgent, login };
