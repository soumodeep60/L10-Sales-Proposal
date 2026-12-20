"""One client for every model. vLLM, Ollama, OpenAI and Azure OpenAI all speak the OpenAI API,
so switching models means changing the base URL and model name in .env, nothing else.

JS view: the same idea as `new OpenAI({ baseURL })` in Node (see api/scripts/vllm_from_node.js).
"""
import hashlib
import json
import random
import re
import time
from dataclasses import dataclass, asdict

import yaml

from . import config
from .tokens import count_tokens


class ContextOverflowError(ValueError):
    """Raised when a prompt is longer than the model's context window."""


@dataclass
class LLMResult:
    text: str
    model: str
    kind: str              # "slm" or "llm"
    tokens_in: int
    tokens_out: int
    latency_ms: float
    cost_usd: float
    simulated: bool        # True in mock mode: latency and cost are simulated, not measured

    def to_dict(self):
        return asdict(self)


def _prices():
    data = yaml.safe_load(config.MODELS_FILE.read_text(encoding="utf-8"))
    return data["prices_per_1k_tokens"]


class LLMClient:
    def __init__(self, kind: str, mode: str = None):
        assert kind in ("slm", "llm")
        self.kind = kind
        self.mode = mode or config.MODE
        if kind == "llm":
            self.base_url, self.api_key, self.model = config.LLM_BASE_URL, config.LLM_API_KEY, config.LLM_MODEL
            self.context_window = 128_000
        else:
            self.base_url, self.api_key, self.model = config.SLM_BASE_URL, config.SLM_API_KEY, config.SLM_MODEL
            self.context_window = config.SLM_CONTEXT_WINDOW
        self._client = None

    # ---------- the OpenAI-compatible client (live mode) ----------
    def client(self):
        if self._client is None:
            from openai import AzureOpenAI, OpenAI
            foundry = config.AZURE_FOUNDRY_ENDPOINT
            if (self.kind == "llm" and foundry
                    and ("services.ai.azure.com" in foundry or "/openai/v1" in foundry)):
                self._client = OpenAI(base_url=foundry, api_key=config.AZURE_FOUNDRY_API_KEY)
            elif self.kind == "llm" and config.AZURE_OPENAI_ENDPOINT:
                self._client = AzureOpenAI(azure_endpoint=config.AZURE_OPENAI_ENDPOINT,
                                           api_key=config.AZURE_OPENAI_API_KEY,
                                           api_version=config.AZURE_OPENAI_API_VERSION)
            else:
                self._client = OpenAI(base_url=self.base_url, api_key=self.api_key or "not-needed")
        return self._client

    def _cost(self, tokens_in, tokens_out):
        p = _prices()[self.kind]
        return round(tokens_in / 1000 * p["input"] + tokens_out / 1000 * p["output"], 6)

    def chat(self, messages, temperature=0.2, top_p=1.0, max_tokens=300, sample_id=0) -> LLMResult:
        prompt_text = "\n".join(m["content"] for m in messages)
        tokens_in = count_tokens(prompt_text)
        if tokens_in > self.context_window:
            raise ContextOverflowError(
                f"{self.kind.upper()} context window is {self.context_window} tokens; this prompt has {tokens_in}.")
        start = time.perf_counter()
        if self.mode == "mock":
            text = self._mock_reply(messages, temperature, top_p, max_tokens, sample_id)
            tokens_out = count_tokens(text)
            latency = self._mock_latency(tokens_in, tokens_out)
            return LLMResult(text, f"mock-{self.model}", self.kind, tokens_in, tokens_out, latency,
                             self._cost(tokens_in, tokens_out), True)
        resp = self.client().chat.completions.create(model=self.model, messages=messages,
                                                     temperature=temperature, top_p=top_p, max_tokens=max_tokens)
        latency = round((time.perf_counter() - start) * 1000, 1)
        text = resp.choices[0].message.content or ""
        usage = getattr(resp, "usage", None)
        t_in = usage.prompt_tokens if usage else tokens_in
        t_out = usage.completion_tokens if usage else count_tokens(text)
        return LLMResult(text, self.model, self.kind, t_in, t_out, latency, self._cost(t_in, t_out), False)

    # ---------- classification (used by the router) ----------
    def classify(self, question: str, labels: dict, expected: str = None) -> dict:
        """Returns {"label", "confidence", "result"}. Labels come from your project.yaml."""
        if self.mode == "mock":
            if self.kind == "llm" and expected:
                # Mock mode simulates a strong LLM with the labelled answer so you can test the plumbing.
                # Run MODE=live for real LLM accuracy.
                label, conf = expected, 0.95
            else:
                label, conf = keyword_classify(question, labels)
            text = json.dumps({"label": label, "confidence": conf})
            t_in, t_out = count_tokens(question) + 60, count_tokens(text)
            res = LLMResult(text, f"mock-{self.model}", self.kind, t_in, t_out,
                            self._mock_latency(t_in, t_out), self._cost(t_in, t_out), True)
            return {"label": label, "confidence": conf, "result": res}
        names = ", ".join(labels.keys())
        messages = [
            {"role": "system", "content": f"Classify the user request into exactly one label: {names}. "
                                          'Reply with JSON only: {"label": "<label>", "confidence": <0 to 1>}.'},
            {"role": "user", "content": question},
        ]
        res = self.chat(messages, temperature=0, max_tokens=40)
        label, conf = parse_label(res.text, list(labels.keys()))
        return {"label": label, "confidence": conf, "result": res}

    # ---------- mock behaviour ----------
    def _mock_latency(self, tokens_in, tokens_out):
        # Simulated: an SLM on a local GPU is faster per token than a hosted large model.
        base, per_token = (120, 4) if self.kind == "slm" else (450, 12)
        return float(base + per_token * tokens_out + tokens_in * 0.2)

    def _mock_reply(self, messages, temperature, top_p, max_tokens, sample_id):
        user = messages[-1]["content"]
        seed = int(hashlib.md5(user.encode()).hexdigest(), 16) % 10_000
        context = re.findall(r"\[(.+?)\]", user)
        source = f" (source: {context[0]})" if context else ""
        openings = ["Here is the answer", "In short", "Based on the documents", "Summary", "Quick answer"]
        endings = ["", " Check the source before acting.", " Ask a manager if unsure.", " This is a draft answer."]
        if temperature == 0:
            idx_o, idx_e = 0, 0                      # temperature 0: same output every time
        else:
            rng = random.Random(seed + sample_id * 7919 + int(temperature * 100) + int(top_p * 10))
            spread = max(1, round(len(openings) * min(1.0, temperature) * top_p))
            idx_o, idx_e = rng.randrange(spread), rng.randrange(len(endings))
        first_fact = ""
        facts = re.findall(r"\]:\s*(.+?)(?:\n|$)", user)
        if facts:
            first_fact = " " + facts[0].split(". ")[0].rstrip(".") + "."
        else:
            first_fact = f" a short reply to '{user.strip()[:60]}'."
        text = f"[{self.kind.upper()} mock] {openings[idx_o]}:{first_fact}{source}{endings[idx_e]}"
        words = text.split()
        if len(words) > max_tokens:                  # roughly honour max_tokens
            text = " ".join(words[:max_tokens]) + " ..."
        return text


def keyword_classify(question: str, labels: dict):
    """Mock SLM: scores each label by keyword hits. Ambiguous questions get low confidence."""
    q = question.lower()
    scores = {name: sum(1 for kw in kws if kw.lower() in q) for name, kws in labels.items() if kws}
    total = sum(scores.values())
    if total == 0:
        fallback = "other" if "other" in labels else list(labels)[-1]
        return fallback, 0.6
    best = max(scores, key=scores.get)
    return best, round(scores[best] / total, 2)


def parse_label(text: str, names: list):
    try:
        data = json.loads(re.search(r"\{.*\}", text, re.S).group(0))
        label = str(data.get("label", "")).strip()
        conf = float(data.get("confidence", 0.5))
    except Exception:
        label = next((n for n in names if n in text), names[-1])
        conf = 0.5
    if label not in names:
        label, conf = names[-1], min(conf, 0.5)
    return label, max(0.0, min(1.0, conf))
