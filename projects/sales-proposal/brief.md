# Sales Proposal Builder

**Problem.** Drafts client proposals from past wins and the rate card, and sends them after approval.

**Users.** Sales executive (role `analyst`) asks and runs checks. Sales director (role `manager`) also approves the risky action.

**Risky action (needs approval from Day 3).** `send_proposal`

**Tools you will build (Day 3).** `search_past_wins`, `get_rate_card`, `build_quote`, `send_proposal`

**Day 2 data.** `questions.jsonl` has 20 labelled questions (labels: `proposal_draft`, `pricing_question`, `other`; 5 marked hard). `kb.jsonl` is a small knowledge base for the chain.

**Success at the panel (Day 6).** A user asks a question in React, the agent finds the facts, proposes `send_proposal`, a manager approves it, and every step shows in the trace and the audit log.

**Stretch goals.** Port the agent to LangGraph.js · add one more tool · add a second SLM and compare.
