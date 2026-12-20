# Architecture and API contract

The 4 endpoints between Express and the agent service stay the same all week.

| Endpoint (agent service) | Express route | Who | Purpose |
| --- | --- | --- | --- |
| `POST /runs` | `POST /api/ask` | any logged-in user | Start a run. Express sends `question`, `user_id`, `role` only |
| `GET /runs/{id}/stream` | `GET /api/runs/:id/stream` | any logged-in user | Server-sent events: one `step` event per step, then `done` |
| `POST /runs/{id}/approve` | `POST /api/runs/:id/approve` | `manager` only | Approve, reject or edit the risky action (from Day 3) |
| `GET /runs/{id}/trace` | `GET /api/runs/:id/trace` | any logged-in user | Steps with tokens, cost, latency |

Rules:
- The JWT never leaves Express. The agent trusts the `user_id` and `role` Express sends.
- RBAC and the audit log live in Express.
- React never calls the agent directly.

What changes during the week is what happens **inside** `POST /runs`:

| Day | Inside POST /runs |
| --- | --- |
| 2 | LCEL chain: classify (SLM router) -> retrieve -> answer |
| 3 | LangGraph agent with your tools; pauses before the risky action |
| 4 | Same, with tracing, guardrails and an evaluation gate |
| 5 | Supervisor with Retriever, Analyst and Actioner agents |
