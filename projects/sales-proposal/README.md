# ProposalIQ - Sales Proposal Builder

ProposalIQ is the L10 full-stack capstone. It uses past proposal wins and a validated rate card to draft proposals, calculate commercial terms, and route risky sends through Sales Director approval.

**Learner:** L10 · **Project id:** `sales-proposal` · **Your branch:** `learner/l10` in [pwc-capstone-lab](https://github.com/nuveprogithub1796465779388_Nuvepro/pwc-capstone-lab)

Drafts client proposals from past wins and the rate card, and sends them after approval.

| | |
| --- | --- |
| Analyst | Sales executive (role `analyst`): asks and runs checks |
| Manager | Sales director (role `manager`): also approves the risky action |
| Read tools | `search_past_wins`, `get_rate_card`, `build_quote` |
| Risky action | `send_proposal` (needs manager approval from Day 3) |

This is the only project included in this repository.

## Set up once (lab GitHub account)

1. Accept the invite to the course repo: email, or https://github.com/notifications, signed in with your lab GitHub account.
2. Clone it and switch to **your** branch:
   ```bash
   git clone https://github.com/nuveprogithub1796465779388_Nuvepro/pwc-capstone-lab.git
   cd pwc-capstone-lab
   git checkout learner/l10
   ```
3. Copy `.env.example` to `.env` and set `PROJECT=sales-proposal`. Never commit `.env` (`git check-ignore .env` must print `.env`).
4. Already have work from a zip or another folder? Copy in your own files (this folder, `docs/`, `reports/`, `ai-log/`, `progress/DAILY_LOG.md`, `.env`), then `git add -A && git commit -m "My work so far" && git push`.

Push only to `learner/l10`. Never push to `main`: it is locked and holds the course code.

## Every morning

```bash
git checkout learner/l10
git add -A && git commit -m "Before update"     # nothing uncommitted (skip if clean)
git branch backup-dayN                          # CHANGE: today's day, a restore point
git pull origin main                            # today's boilerplate; this folder keeps your changes
cd agent-service && pip install -r requirements.txt && cd ..
```

Conflict in your project folder? Keep yours: `git checkout --ours projects/sales-proposal` then `git add` and `git commit`. Something went wrong? `git reset --hard backup-dayN`.
Follow the L10 implementation in `agent-service/app/`, `api/src/`, and `web/src/`.

## Every evening, by 5:00 pm

Fill in today's section of `progress/DAILY_LOG.md` and `ai-log/day-N.md`, then:

```bash
python tools/check_progress.py --day 3          # CHANGE: today's day
git add -A
git commit -m "Day 3: domain tools, approval interrupt, RBAC, audit"
git tag day3-l10-submit                       # CHANGE: dayN-l10-submit
git push origin learner/l10 --tags
```

Commit and push the completed L10 branch before submission.

## What you change in this folder, day by day

| Day | File | What |
| --- | --- | --- |
| 2 | `project.yaml` | `router.confidence_threshold` from your comparison |
| 3 | `tools.py` | Make `search_past_wins`, `get_rate_card`, `build_quote` yours: domain docstrings that say when to call each, real lookups, errors as data; keep `send_proposal` idempotent |
| 4 | `project.yaml` | `pii_fields` and `eval.pass_threshold` |
| 5 | `project.yaml` | `limits.max_turns` and `limits.token_budget` |

## Day 3: done looks like

- [ ] The agent finishes 3 sample requests from `questions.jsonl` end to end
- [ ] `search_past_wins`, `get_rate_card`, `build_quote` each have a Pydantic schema and a description in your domain's words
- [ ] Asking for `send_proposal` pauses the run (`awaiting_approval`)
- [ ] An analyst calling approve gets 403; the sales director (manager) resumes the run
- [ ] Every model call, tool call and decision has an audit row
- [ ] A kill after a read tool resumes with no tool run twice
- [ ] `docs/day3_run_walkthrough.md`: one line per node, the tool-call JSON for `send_proposal`, and the kill-and-resume note

## Files in this folder

| File | What it is |
| --- | --- |
| `brief.md` | The problem, users, tools and what success looks like at the panel |
| `kb.jsonl` | Starting data for your tools |
| `project.yaml` | Your project's settings: roles, labels, tools, risky action, limits |
| `questions.jsonl` | 20 labelled questions for Day 2 and your sample requests |
| `tools.py` | Your agent's tools (Day 3) |
