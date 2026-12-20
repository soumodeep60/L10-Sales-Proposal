// All calls to Express. React never talks to the Python agent directly.
let token = sessionStorage.getItem('token') || null;

export function setToken(t) {
  token = t;
  if (t) sessionStorage.setItem('token', t); else sessionStorage.removeItem('token');
}
export const getToken = () => token;

async function request(path, options = {}) {
  const res = await fetch(`/api${path}`, {
    ...options,
    headers: { 'Content-Type': 'application/json', ...(token ? { Authorization: `Bearer ${token}` } : {}) },
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.error || `Request failed (${res.status})`);
  return data;
}

export const api = {
  login: (username, password) => request('/auth/login', { method: 'POST', body: JSON.stringify({ username, password }) }),
  ask: (question) => request('/ask', { method: 'POST', body: JSON.stringify({ question }) }),
  trace: (runId) => request(`/runs/${runId}/trace`),
  approve: (runId, decision) => request(`/runs/${runId}/approve`, { method: 'POST', body: JSON.stringify({ decision }) }),
  approvals: () => request('/approvals'),            // Day 3: Manager queue
  project: () => request('/project'),
  progress: () => request('/progress'),
};

// Live steps over server-sent events (EventSource cannot send headers, so the token goes in the query).
export function streamRun(runId, onStep, onDone) {
  const source = new EventSource(`/api/runs/${runId}/stream?token=${encodeURIComponent(token)}`);
  source.addEventListener('step', (e) => onStep(JSON.parse(e.data)));
  source.addEventListener('done', (e) => { onDone(JSON.parse(e.data)); source.close(); });
  source.onerror = () => source.close();
  return () => source.close();
}
