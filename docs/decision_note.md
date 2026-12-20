## Day 2 decision note: SLM vs LLM for Sales Proposal Builder

### 1. Results

The mock comparison covered 20 proposal and pricing questions.

| Model | Accuracy | Average latency | Cost for 20 questions |
|---|---:|---:|---:|
| SLM | 95% | 193 ms | USD 0.000336 |
| LLM | 100% | 641.4 ms | USD 0.006413 |
| Router | 100% | - | USD 0.002864 |

### 2. Router threshold

Chosen threshold: 0.75. This keeps 60% of requests on the cheaper SLM while routing uncertain or off-topic requests to the LLM.

### 3. Temperature and tokens

The router uses temperature 0 so classification remains deterministic. Lower temperature reduces variation; higher temperature could introduce inconsistent labels. Mock values are simulated until Azure AI Foundry live credentials are configured.

### 4. Decision

Routine proposal and pricing questions stay on the SLM when confidence is at least 0.75. Complex drafts, hard cases, and `other` requests fall back to the LLM. The main risk is that a narrow SLM may miss commercial nuance, so pricing is also validated deterministically by tools.
