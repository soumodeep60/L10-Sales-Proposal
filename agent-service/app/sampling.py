"""Day 2, Demo 1: sampling and tokens.

Run from agent-service/:   python -m app.sampling "Summarise our travel policy in one line"
Shows: the same prompt at different temperature / top-p settings, token counts, and a context-window overflow.
"""
import sys

from .llm import ContextOverflowError, LLMClient
from .tokens import count_tokens, tokenizer_name

SETTINGS = [  # CHANGE: try your own combinations
    {"temperature": 0.0, "top_p": 1.0},
    {"temperature": 0.7, "top_p": 1.0},
    {"temperature": 1.2, "top_p": 1.0},
    {"temperature": 1.2, "top_p": 0.3},
]
RUNS_PER_SETTING = 3


def main(prompt: str):
    model = LLMClient("slm")
    print(f"Tokenizer: {tokenizer_name()}  |  prompt tokens: {count_tokens(prompt)}\n")
    for s in SETTINGS:
        outputs = []
        for i in range(RUNS_PER_SETTING):
            r = model.chat([{"role": "user", "content": prompt}], max_tokens=60, sample_id=i, **s)
            outputs.append(r.text)
        distinct = len(set(outputs))
        print(f"temperature={s['temperature']}, top_p={s['top_p']}: {distinct} distinct output(s) in {RUNS_PER_SETTING} runs")
        for o in outputs:
            print(f"   - {o}")
    print("\nContext window demo:")
    long_prompt = prompt + " " + ("filler text " * 3000)
    try:
        model.chat([{"role": "user", "content": long_prompt}])
    except ContextOverflowError as e:
        print(f"   Blocked before the call: {e}")


if __name__ == "__main__":
    main(" ".join(sys.argv[1:]) or "Summarise our travel policy in one line")
