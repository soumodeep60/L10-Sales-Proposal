// Day 3 acceptance tests: approvals, RBAC and the Manager queue on the Express side.
const express = require('express');
const request = require('supertest');
const { login } = require('./helpers');

let fake; let app; const seen = [];

beforeAll(async () => {
  const agent = express();
  agent.use(express.json());
  agent.post('/runs', (req, res) => res.json({ run_id: 'run_d3', status: 'awaiting_approval',
    pending: { action: 'create_exception_ticket', args: { invoice_id: 'INV-2210', reason: 'rate above contract' } },
    answer: 'Waiting for a manager', model: 'agent:mock', route: { label: 'agent', model_used: 'llm' },
    tokens: 900, latency_ms: 20, cost_usd: 0.004, simulated: true }));
  agent.post('/runs/:id/approve', (req, res) => { seen.push(req.body); res.json({ run_id: req.params.id, status: 'completed', answer: 'Ticket CET-0001 raised' }); });
  await new Promise((resolve) => { fake = agent.listen(0, resolve); });
  process.env.AGENT_URL = `http://127.0.0.1:${fake.address().port}`;
  jest.resetModules();
  app = require('../src/app');
});
afterAll(() => fake.close());

describe('Day 3 approvals', () => {
  it('puts a paused run in the Manager queue', async () => {
    const analyst = await login(request, app, 'analyst');
    const ask = await request(app).post('/api/ask').set('Authorization', `Bearer ${analyst}`).send({ question: 'Check invoice INV-2210' });
    expect(ask.body.status).toBe('awaiting_approval');
    const manager = await login(request, app, 'manager');
    const queue = await request(app).get('/api/approvals').set('Authorization', `Bearer ${manager}`);
    expect(queue.body.runs.map((r) => r.run_id)).toContain('run_d3');
  });

  it('refuses approve for an analyst with 403', async () => {
    const analyst = await login(request, app, 'analyst');
    const res = await request(app).post('/api/runs/run_d3/approve').set('Authorization', `Bearer ${analyst}`).send({ decision: 'approve' });
    expect(res.status).toBe(403);
    expect(seen.length).toBe(0);                       // the agent was never called
  });

  it('lets a manager approve, sends only user_id and role, and empties the queue', async () => {
    const manager = await login(request, app, 'manager');
    const res = await request(app).post('/api/runs/run_d3/approve').set('Authorization', `Bearer ${manager}`).send({ decision: 'approve' });
    expect(res.status).toBe(200);
    expect(seen[0]).toMatchObject({ decision: 'approve', role: 'manager' });
    expect(JSON.stringify(seen[0])).not.toMatch(/eyJ/);   // no JWT reaches the agent
    const queue = await request(app).get('/api/approvals').set('Authorization', `Bearer ${manager}`);
    expect(queue.body.runs.length).toBe(0);
  });

  it('keeps the queue for managers only', async () => {
    const analyst = await login(request, app, 'analyst');
    const res = await request(app).get('/api/approvals').set('Authorization', `Bearer ${analyst}`);
    expect(res.status).toBe(403);
  });
});
