// Day 2 acceptance tests for the Express side of the seam.
const request = require('supertest');
const { startFakeAgent, login } = require('./helpers');

let fake; let app;

beforeAll(async () => {
  fake = await startFakeAgent();
  process.env.AGENT_URL = fake.url;          // point Express at the fake agent before loading the app
  jest.resetModules();
  app = require('../src/app');
});
afterAll(() => fake.server.close());

describe('Day 2 Express seam', () => {
  it('rejects /api/ask without login', async () => {
    const res = await request(app).post('/api/ask').send({ question: 'Is this invoice fine?' });
    expect(res.status).toBe(401);
  });

  it('returns model, tokens and latency from /api/ask', async () => {
    const token = await login(request, app, 'analyst');
    const res = await request(app).post('/api/ask').set('Authorization', `Bearer ${token}`)
      .send({ question: 'Is this invoice fine?' });
    expect(res.status).toBe(200);
    expect(res.body).toEqual(expect.objectContaining({ model: 'mock-slm', tokens: 120, latency_ms: 300 }));
  });

  it('sends only question, user_id and role to the agent, never the JWT', async () => {
    const call = fake.seen.at(-1);
    expect(call.headers.authorization).toBeUndefined();
    expect(Object.keys(call.body).sort()).toEqual(['question', 'role', 'user_id']);
    expect(call.body.role).toBe('analyst');
  });

  it('validates the question with zod', async () => {
    const token = await login(request, app, 'analyst');
    const res = await request(app).post('/api/ask').set('Authorization', `Bearer ${token}`).send({ question: 'x' });
    expect(res.status).toBe(400);
  });

  it('passes the SSE stream through to React', async () => {
    const token = await login(request, app, 'analyst');
    const res = await request(app).get('/api/runs/run_test1/stream').set('Authorization', `Bearer ${token}`);
    expect(res.headers['content-type']).toContain('text/event-stream');
    expect(res.text).toContain('event: done');
  });

  it('lets only a manager reach approve (agent answers 409 until Day 3)', async () => {
    const analyst = await login(request, app, 'analyst');
    const manager = await login(request, app, 'manager');
    const a = await request(app).post('/api/runs/run_test1/approve').set('Authorization', `Bearer ${analyst}`).send({ decision: 'approve' });
    const m = await request(app).post('/api/runs/run_test1/approve').set('Authorization', `Bearer ${manager}`).send({ decision: 'approve' });
    expect(a.status).toBe(403);
    expect(m.status).toBe(409);
  });
});
