"""
10 - DECODING PARAMETERS (temperature, top_p, max_tokens, seed, stop)

The prompt is only half the story; the SAMPLING parameters control how the
model turns its probabilities into text. Same prompt + different params =
different behavior.

THE KNOBS
  - temperature (0-2): randomness. 0 = (near) deterministic, pick the most
    likely token. Higher = more diverse/creative (and more error-prone).
  - top_p (0-1): nucleus sampling: only consider the smallest set of tokens
    whose probabilities sum to top_p. Usually tune temperature OR top_p, not both.
  - max_tokens: hard cap on reply length (controls cost + runaway output).
  - seed: with temperature 0 + a fixed seed, many backends give reproducible
    output, invaluable for tests/evals.
  - stop: strings that end generation early (e.g. stop at "\n\n").

RULES OF THUMB
  - Extraction / classification / code edits  -> temperature 0.
  - Brainstorming / copywriting / variety      -> temperature 0.7-1.0.
  - Always set max_tokens in production to bound cost & latency.

PROVIDER NOTE
  - temperature is OpenAI's (and local models') knob, range 0-2. Claude used to
    take 0-1, but since API version 2026-10-21 (anthropic 2.0's default) it
    rejects temperature, top_p and top_k on every model. `common.chat` doesn't
    send them to Claude, so on PROVIDER=claude both runs below use the default
    sampling and the file says so. On Claude, consistency comes from the prompt.
  - Reasoning models only take temperature/top_p with reasoning switched off.
    The repo's default, gpt-6-luna, reasons unless told not to, so the provider
    wrapper sends reasoning_effort="none" and the knobs work. If MODEL points at
    a model that can't switch reasoning off (gpt-6-astra, gpt-6.1-sol), the
    wrapper raises a clear error instead of dropping the knob.
  - `seed` is an OpenAI feature (reproducible sampling); Claude has no seed. The
    runnable calls here use only temperature + max_tokens.

Run:  secrun python fundamentals/10_parameters.py
"""

# --- make the repo-root 'common' package importable when run directly ---
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from common import chat, header, provider_name, rule

PROMPT = "Give me a name for a cozy neighborhood coffee shop. Reply with just the name."


def sample_at(temperature: float, n: int = 3) -> list[str]:
    return [
        chat(
            [{"role": "user", "content": PROMPT}],
            temperature=temperature,
            max_tokens=20,
        ).strip()
        for _ in range(n)
    ]


if __name__ == "__main__":
    header("DECODING PARAMETERS")
    if provider_name() == "claude":
        print(
            "\nNote: Claude rejects temperature since API version 2026-10-21, so it\n"
            "isn't sent. Both runs below use Claude's default sampling. Run with\n"
            "PROVIDER=openai to see the knob change the output."
        )

    rule()
    on_claude = provider_name() == "claude"
    unsent = "  [not sent on Claude: default sampling]" if on_claude else ""
    print(f"\ntemperature = 0  (deterministic -> expect repeats):{unsent}")
    for name in sample_at(0.0):
        print("  -", name)

    rule()
    print(f"\ntemperature = 1.0  (diverse -> expect variety):{unsent}")
    for name in sample_at(1.0):
        print("  -", name)

    rule()
    print("\nmax_tokens demo (cap length to ~12 tokens):")
    capped = chat(
        [{"role": "user", "content": "Explain photosynthesis."}],
        temperature=0.3,
        max_tokens=12,
    )
    print("  ", capped, "  <-- cut off by the token budget")

    rule()
    print(
        "\nTakeaway: pick temperature by task -- 0 for correctness/parsing,\n"
        "higher for creativity -- and always bound length with max_tokens."
    )
