# Progress (checked 2026-12-20 23:20)

## Day 2 - Core AI, SLMs, vLLM: 10/10 automated points (reviewer adds up to 10)

| # | Check | Kind | Status | Note |
| --- | --- | --- | --- | --- |
| 1 | llm.py switches model by baseURL only | automated | pass |  |
| 2 | reports/day2_comparison.csv has 20 rows | automated | pass | 20 rows |
| 3 | Router labels at least 80% correctly | automated | pass |  |
| 4 | Hard and off-topic cases fall back to the LLM | automated | pass |  |
| 5 | Express /api/ask returns model, tokens, latency | automated | pass |  |
| 6 | Decision note cites numbers from the CSV | reviewer | review | ready for the evaluator |
| 7 | Router threshold justified | reviewer | review | ready for the evaluator |
| 8 | Temperature and token effects explained | reviewer | review | ready for the evaluator |
| 9 | No keys in code (.env only) | reviewer | review | no keys found |
| 10 | React shows which model answered | reviewer | pass |  |

## Day 3 - Custom agents, approval, RBAC: 10/10 automated points (reviewer adds up to 10)

| # | Check | Kind | Status | Note |
| --- | --- | --- | --- | --- |
| 1 | Agent completes 3 sample requests end to end | automated | pass |  |
| 2 | At least 3 tools with Pydantic input schemas | automated | pass |  |
| 3 | Risky tool returns awaiting_approval | automated | pass |  |
| 4 | Manager approve resumes the run | automated | pass |  |
| 5 | Analyst calling approve gets 403 | automated | pass |  |
| 6 | Audit row for every tool call and approval | reviewer | pass |  |
| 7 | Checkpoint survives an agent restart | reviewer | pass |  |
| 8 | Tool descriptions are specific to the domain | reviewer | review | ready for the evaluator |
| 9 | Express passes only user_id and role, never the JWT | reviewer | pass |  |
| 10 | Manager queue shows the proposed action clearly | reviewer | pass |  |

## Day 4 - Tracing, evaluation, guardrails: 0/10 automated points (reviewer adds up to 10)

| # | Check | Kind | Status | Note |
| --- | --- | --- | --- | --- |
| 1 | One trace ID spans Express and the agent | automated | pending | arrives with this day's branch |
| 2 | golden.jsonl has at least 20 cases, 3 injection | automated | pending | arrives with this day's branch |
| 3 | CI gate fails below threshold (a red run exists) | automated | pending | arrives with this day's branch |
| 4 | Injected document is blocked | automated | pending | arrives with this day's branch |
| 5 | Disallowed tool call is refused | automated | pending | arrives with this day's branch |
| 6 | No PII in traces | reviewer | pending | arrives with this day's branch |
| 7 | Threshold value justified | reviewer | pending | arrives with this day's branch |
| 8 | Golden cases cover the risky action | reviewer | pending | arrives with this day's branch |
| 9 | Guardrail errors reach the UI with a clear message | reviewer | pending | arrives with this day's branch |
| 10 | Trace view shows tokens, cost, latency | reviewer | pending | arrives with this day's branch |

## Day 5 - Multi-agent and deployment: 0/10 automated points (reviewer adds up to 10)

| # | Check | Kind | Status | Note |
| --- | --- | --- | --- | --- |
| 1 | Supervisor routes to 3 specialists | automated | pending | arrives with this day's branch |
| 2 | Retriever has no write tool | automated | pending | arrives with this day's branch |
| 3 | Turn limit stops a loop test | automated | pending | arrives with this day's branch |
| 4 | Token budget stops a long run | automated | pending | arrives with this day's branch |
| 5 | Live URL health check returns 200 | automated | pending | arrives with this day's branch |
| 6 | Secrets in Key Vault, none in repo | reviewer | pending | arrives with this day's branch |
| 7 | Managed identity used | reviewer | pending | arrives with this day's branch |
| 8 | Per-agent permission table complete | reviewer | pending | arrives with this day's branch |
| 9 | React shows each agent's steps | reviewer | pending | arrives with this day's branch |
| 10 | Rollback step documented | reviewer | pending | arrives with this day's branch |

## Day 6 - Capstone: locked (merge the day6 branch)
