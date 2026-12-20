// Audit log. Day 2: in memory. Day 3: a MongoDB collection with the same fields.
const entries = [];

function audit(event, user, details = {}) {
  const entry = { at: new Date().toISOString(), event, user_id: user?.id, role: user?.role, ...details };
  entries.push(entry);
  return entry;
}

module.exports = { audit, entries };
