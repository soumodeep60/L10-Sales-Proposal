import React, { useEffect, useState } from 'react';
import { api } from '../api.js';

// Day 3: runs paused before the risky action. The manager sees exactly what the agent wants to do, then decides.
// CHANGE: labels and the order of fields for your domain (keep Approve and Reject).
export default function ManagerQueue() {
  const [runs, setRuns] = useState([]);
  const [error, setError] = useState('');
  const [message, setMessage] = useState('');

  const load = () => api.approvals().then((d) => setRuns(d.runs)).catch((e) => setError(e.message));
  useEffect(() => { load(); }, []);

  const decide = async (runId, decision) => {
    setError(''); setMessage('');
    try {
      const r = await api.approve(runId, decision);
      setMessage(`${runId}: ${r.answer}`);
      load();
    } catch (e) {
      setError(e.message);
    }
  };

  return (
    <section>
      <div className="card">
        <h2>Approval queue</h2>
        <p className="hint">Runs wait here before the risky action in your project.yaml. Nothing has been written yet.</p>
        {error && <p className="error" role="alert">{error}</p>}
        {message && <p className="answer" role="status">{message}</p>}
        {runs.length === 0 && <p>No runs are waiting for approval.</p>}
      </div>
      {runs.map((r) => (
        <div className="card" key={r.run_id}>
          <h3>{r.action}</h3>
          <p className="hint">Run {r.run_id} · requested by {r.requested_by} · {new Date(r.requested_at).toLocaleString()}</p>
          <table>
            <tbody>
              {Object.entries(r.args || {}).map(([k, v]) => (
                <tr key={k}><th scope="row">{k}</th><td>{String(v)}</td></tr>
              ))}
            </tbody>
          </table>
          <button onClick={() => decide(r.run_id, 'approve')}>Approve</button>{' '}
          <button onClick={() => decide(r.run_id, 'reject')}>Reject</button>
        </div>
      ))}
    </section>
  );
}
