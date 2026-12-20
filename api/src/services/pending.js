// Day 3: runs waiting for a manager. Express owns this list (in your app: a `runs` collection in MongoDB).
const pending = new Map();

module.exports = {
  add: (run, user) => pending.set(run.run_id, {
    run_id: run.run_id, action: run.pending?.action, args: run.pending?.args,
    requested_by: user.id, requested_at: new Date().toISOString(), answer: run.answer,
  }),
  remove: (runId) => pending.delete(runId),
  list: () => [...pending.values()],
};
