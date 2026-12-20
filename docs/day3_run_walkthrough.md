# Day 3 · Run walkthrough

Name: L10
Project id: sales-proposal
Risky action: send_proposal

## 1. The run I walked through

Question:
Command: `python -m app.agent_graph --walk "<question>"`

## 2. One line per node, in my own words

| # | Node | What it added to state (tool, result, decision) |
| --- | --- | --- |
| 1 | agent | Reads the proposal question and chooses the next tool call |
| 2 | tools | Runs read-only past-win, rate-card, or quote tools and adds their results |
| 3 | approval | Interrupts before send_proposal and waits for manager approval |
| 4 | risky_tools | Runs send_proposal only after the approval decision |

## 3. The tool-call JSON for my risky tool

```json
{"name":"send_proposal","args":{"target":"ACME-CLOUD-MIGRATION","reason":"Comparable past win and rate-card evidence support this proposal","discount_pct":0}}
```

## 4. Approval and RBAC

- Analyst approve: HTTP 403 at Express and at the agent approval node
- Manager approve: the run resumes, send_proposal runs once, and an action id is recorded
- Reject: the agent reports that no action was taken

## 5. Kill and resume

The agent service can stop after a run reaches the approval interrupt. Restarting and approving resumes from the SQLite checkpoint; send_proposal is not run in the read phase and remains idempotent.

## 6. Numbers from one run

Tool calls: 4 · total tokens: 450 · latency: 193 ms · cost: USD 0.000336

## 7. Framework choice

Sales Proposal Builder needs LangGraph because proposal sending is a consequential write action that requires a persistent human approval checkpoint and resumable state.
