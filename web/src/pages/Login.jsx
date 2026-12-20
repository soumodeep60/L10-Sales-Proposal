import React, { useState } from 'react';
import { api } from '../api.js';

export default function Login({ onLogin }) {
  const [username, setUsername] = useState('analyst');   // lab users: analyst / analyst123, manager / manager123
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');

  const submit = async (e) => {
    e.preventDefault();
    setError('');
    try { onLogin(await api.login(username, password)); } catch (err) { setError(err.message); }
  };

  return (
    <form className="card login" onSubmit={submit}>
      <h1>Capstone Agent Console</h1>
      <label>Username<input value={username} onChange={(e) => setUsername(e.target.value)} /></label>
      <label>Password<input type="password" value={password} onChange={(e) => setPassword(e.target.value)} /></label>
      <button type="submit">Log in</button>
      {error && <p className="error" role="alert">{error}</p>}
      <p className="hint">Lab users: analyst / analyst123 · manager / manager123</p>
    </form>
  );
}
