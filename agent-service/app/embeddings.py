"""Embeddings (Day 2, Demo 1b): text becomes a list of numbers; similar meanings sit close together.

Mock mode uses a small teaching vocabulary, so it works with no keys: words that mean the same thing
point the same way ("leave" and "holiday" share a dimension). Live mode calls a real embedding model.

JS view: the same cosine function is in api/scripts/embeddings_from_node.js.
"""
import hashlib
import math
import os

from . import config

EMBED_MODEL = os.getenv("EMBED_MODEL", "text-embedding-3-small")   # CHANGE: on Azure, your embedding deployment

# Teaching vocabulary for mock mode: each concept is one dimension.
CONCEPTS = {
    "time_off": ["leave", "leaves", "holiday", "holidays", "vacation", "off", "pto", "sick", "casual"],
    "amount": ["balance", "remaining", "left", "many", "much", "count", "days"],
    "it_problem": ["printer", "error", "crash", "crashes", "broken", "down", "login", "password"],
    "money": ["invoice", "payment", "cost", "price", "bill", "billed", "amount", "fee"],
    "policy": ["policy", "rule", "rules", "allowed", "eligible", "entitled"],
    "contract": ["contract", "clause", "agreement", "renewal", "penalty"],
}
EXTRA_DIMS = 16   # unknown words are hashed into these, with a small weight


def _words(text):
    return [w.strip("?,.!:;\"'()").lower() for w in text.split() if w.strip("?,.!:;\"'()")]


def mock_embed(text):
    names = list(CONCEPTS)
    vec = [0.0] * (len(names) + EXTRA_DIMS)
    for w in _words(text):
        hits = [i for i, n in enumerate(names) if w in CONCEPTS[n]]
        for i in hits:
            vec[i] += 1.0
        if not hits and len(w) > 2:
            h = int(hashlib.md5(w.encode()).hexdigest(), 16) % EXTRA_DIMS
            vec[len(names) + h] += 0.3
    norm = math.sqrt(sum(v * v for v in vec)) or 1.0
    return [v / norm for v in vec]


def embed(texts):
    """Returns one vector per text."""
    if config.MODE == "mock":
        return [mock_embed(t) for t in texts]
    from openai import AzureOpenAI, OpenAI
    if config.AZURE_OPENAI_ENDPOINT:
        client = AzureOpenAI(azure_endpoint=config.AZURE_OPENAI_ENDPOINT, api_key=config.AZURE_OPENAI_API_KEY,
                             api_version=config.AZURE_OPENAI_API_VERSION)
    else:
        client = OpenAI(base_url=config.LLM_BASE_URL, api_key=config.LLM_API_KEY)
    resp = client.embeddings.create(model=EMBED_MODEL, input=texts)
    return [d.embedding for d in resp.data]


def cosine(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a)) or 1.0
    nb = math.sqrt(sum(y * y for y in b)) or 1.0
    return dot / (na * nb)


def search(query, docs, k=2):
    """Rank docs ({id, title, text}) by meaning, not by shared words."""
    vecs = embed([query] + [d["title"] + ". " + d["text"] for d in docs])
    q, rest = vecs[0], vecs[1:]
    scored = sorted(zip(docs, (cosine(q, v) for v in rest)), key=lambda x: x[1], reverse=True)
    return [(d, round(s, 2)) for d, s in scored[:k]]
