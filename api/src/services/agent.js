// The only file that talks to the Python agent service. Python is an API to Express, like a payments service.
const { agentUrl } = require('../config');

async function call(method, path, body) {
  const res = await fetch(`${agentUrl}${path}`, {
    method,
    headers: { 'Content-Type': 'application/json' },        // no Authorization header: the JWT never leaves Express
    body: body ? JSON.stringify(body) : undefined,
  });
  const text = await res.text();
  let data;
  try { data = JSON.parse(text); } catch { data = { detail: text }; }
  return { status: res.status, data };
}

module.exports = {
  // Only user_id and role go to the agent, never the JWT or the password.
  createRun: (question, user) => call('POST', '/runs', { question, user_id: user.id, role: user.role }),
  approve: (runId, decision, user, edit) =>
    call('POST', `/runs/${runId}/approve`, { decision, user_id: user.id, role: user.role, edit }),
  trace: (runId) => call('GET', `/runs/${runId}/trace`),
  project: () => call('GET', '/project'),
  health: () => call('GET', '/health'),
  stream: (runId) => fetch(`${agentUrl}/runs/${runId}/stream`),
};
