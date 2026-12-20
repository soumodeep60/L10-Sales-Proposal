# ProposalIQ - L10 Sales Proposal Builder

ProposalIQ is the L10 capstone. It helps a Sales Executive draft proposals using comparable past wins and a rate card, validates commercial terms, and requires Sales Director approval before sending.

```
React (web/) -> Express (api/) -> FastAPI LangGraph agent -> Azure AI Foundry / vLLM SLM
JWT, RBAC, audit                   router, RAG tools, guardrails, approval checkpoint
```

Everything runs in **mock mode** first: no API keys, simulated latency and cost. Switch to `MODE=live` when your keys and the vLLM endpoint are ready.

## Quick start (3 terminals)

```bash
cp .env.example .env
export PROJECT=sales-proposal

# Terminal 1: agent service (Python)
cd agent-service
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --port 8001 --reload

# Terminal 2: API (Node)
cd api && npm install && npm run dev

# Terminal 3: web (React)
cd web && npm install && npm run dev       # open http://localhost:5173
```

Log in as `analyst / analyst123` or `manager / manager123`.

In GitHub Codespaces the `.devcontainer` installs Python and Node for you. Run `docker compose up` to start everything in containers instead.

## L10 workflow

1. A Sales Executive asks for a proposal or quote.
2. The Retriever searches past wins and the rate card.
3. The Analyst builds a quote and checks discount and margin guardrails.
4. The Actioner proposes `send_proposal`.
5. LangGraph pauses at the approval interrupt.
6. A Sales Director approves or rejects the send.
7. The agent resumes and records the audit and trace.

## Tests

```bash
cd agent-service && python -m pytest tests -q
cd api && npm test
cd web && npm test
```

Project guide: [projects/sales-proposal/README.md](projects/sales-proposal/README.md)  
Architecture: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)  
Azure deployment: [docs/day5_deployment.md](docs/day5_deployment.md)  
Glossary: [docs/GLOSSARY.md](docs/GLOSSARY.md)
