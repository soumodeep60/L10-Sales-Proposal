# Day 2 glossary (read before the session, 10 minutes)

Each term has a one-line meaning and where you meet it in this repo.

| Term | Meaning | Where you meet it |
| --- | --- | --- |
| LLM | Large language model: predicts the next token from huge training text | GPT-4o, `LLM_MODEL` in `.env` |
| SLM | Small language model: a few billion parameters, fast and cheap for narrow tasks | Phi-3-mini, `SLM_MODEL` |
| Token | A piece of a word; models read, write and bill in tokens (~4 English characters) | `app/tokens.py`, token counts in React |
| Context window | The most tokens a model can read at once (Phi-3-mini-4k: 4,096; GPT-4o: 128,000) | `SLM_CONTEXT_WINDOW` |
| Embedding | Text turned into a list of numbers so similar meanings sit close together | `app/embeddings.py`, Demo 1b |
| Cosine similarity | How close two embeddings point: 1 = same meaning, 0 = unrelated | `cosine()` in Python and Node |
| Attention | How a model weighs earlier tokens when choosing the next one | Concept only |
| Temperature | How random the next-token choice is; 0 = same output every time | `app.sampling`, router uses 0 |
| Top-p | Keep only the likeliest tokens whose probabilities add up to p | `app.sampling` |
| Prompt | The instructions and question you send | `app/chain.py` answer step |
| System prompt | The standing instructions at the start of every request | `app/chain.py` |
| RAG | Retrieval-augmented generation: fetch relevant text, then answer from it | `retrieve` step, Day 3 tools |
| Pre-training | First training stage: predict the next token over huge text | Concept only |
| SFT | Supervised fine-tuning on good question and answer pairs | Concept only |
| RLHF / DPO | Training on which of two answers people preferred | Concept only |
| Fine-tuning | Further training of a model on your examples | Concept only |
| LoRA / QLoRA | Train a small add-on instead of the whole model; QLoRA on a compressed model | Concept; vLLM can serve LoRA adapters |
| Distillation | A big model teaches a small one a narrow job | Concept only |
| Quantization | Store weights in fewer bits (16 → 8 → 4): smaller, faster, small quality loss | Concept only |
| Router | Sends each request to the SLM or LLM based on SLM confidence | `app/router.py` |
| Confidence threshold | Minimum SLM confidence to keep a request on the SLM | `router.confidence_threshold` in `project.yaml` |
| Fallback | Sending a request to the LLM when the SLM isn't sure | `route.model_used = "llm"` |
| vLLM | A fast server for open models that speaks the OpenAI API | `SLM_BASE_URL=http://localhost:8000/v1` |
| PagedAttention | vLLM stores the model's working memory in pages so more requests fit on a GPU | Concept, Demo 2 |
| Continuous batching | New requests join the running batch instead of waiting | Demo 2 |
| Throughput / latency | Requests served per second / time one request takes | Demo 2 |
| OpenAI-compatible API | Any server you call with the OpenAI SDK by changing `baseURL` | `app/llm.py`, `api/scripts/vllm_from_node.js` |
| LCEL | LangChain Expression Language: join steps with `\|` | `app/chain.py` |
| Chain | A fixed series of steps; an agent (Day 3) chooses its next step | `app/chain.py` |
| SSE | Server-sent events: the server pushes one event per step to the browser | `/runs/{id}/stream`, React steps list |
| Mock mode | Runs everything without keys; latency and cost are simulated | `MODE=mock` |
