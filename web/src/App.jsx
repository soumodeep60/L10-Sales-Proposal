import React, { useEffect, useState } from 'react';
import { api, setToken } from './api.js';
import Login from './pages/Login.jsx';
import Ask from './pages/Ask.jsx';
import ManagerQueue from './pages/ManagerQueue.jsx';
import Progress from './pages/Progress.jsx';

export default function App() {
  const [user, setUser] = useState(() => JSON.parse(sessionStorage.getItem('user') || 'null'));
  const [page, setPage] = useState('ask');
  const [project, setProject] = useState(null);

  useEffect(() => {
    if (user) api.project().then(setProject).catch(() => setProject(null));
  }, [user]);

  const onLogin = ({ token, user: u }) => {
    setToken(token);
    sessionStorage.setItem('user', JSON.stringify(u));
    setUser(u);
  };
  const logout = () => { setToken(null); sessionStorage.removeItem('user'); setUser(null); };

  if (!user) return <Login onLogin={onLogin} />;

  return (
    <div className="shell">
      <aside className="sidebar">
        <div className="brand">
          <span className="brand-mark">P</span>
          <div>
            <strong>ProposalIQ</strong>
            <small>L10 · Sales</small>
          </div>
        </div>
        <nav className="sidebar-nav" aria-label="Main navigation">
          <button className={page === 'ask' ? 'active' : ''} onClick={() => setPage('ask')}>
            <span>AI</span> Chat
          </button>
          {user.role === 'manager' && (
            <button className={page === 'queue' ? 'active' : ''} onClick={() => setPage('queue')}>
              <span>✓</span> Approval queue
            </button>
          )}
          <button className={page === 'progress' ? 'active' : ''} onClick={() => setPage('progress')}>
            <span>↗</span> Progress
          </button>
        </nav>
        <div className="sidebar-footer">
          <div className="role-avatar">{user.name?.slice(0, 1) || 'U'}</div>
          <div className="role-details">
            <strong>{user.name}</strong>
            <small>{user.role === 'manager' ? 'Sales Director' : 'Sales Executive'} · {user.role}</small>
          </div>
          <button className="logout-button" onClick={logout} aria-label="Log out" title="Log out">↪</button>
        </div>
      </aside>
      <main className="workspace">
        {page === 'ask' && <Ask project={project} />}
        {page === 'queue' && <ManagerQueue />}
        {page === 'progress' && <Progress />}
      </main>
    </div>
  );
}
