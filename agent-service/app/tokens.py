"""Token counting. Uses tiktoken when its encoding file can be downloaded; otherwise ~4 characters per token."""
from functools import lru_cache


@lru_cache(maxsize=1)
def _encoder():
    try:
        import tiktoken
        return tiktoken.get_encoding("cl100k_base")
    except Exception:  # offline or tiktoken missing: fall back to an estimate
        return None


def count_tokens(text: str) -> int:
    enc = _encoder()
    if enc is not None:
        return len(enc.encode(text or ""))
    return max(1, len(text or "") // 4)


def tokenizer_name() -> str:
    return "tiktoken cl100k_base" if _encoder() is not None else "estimate (4 chars per token)"
