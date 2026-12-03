"""Inspect toy decoding probabilities, prefix reuse, and structured outputs."""

import argparse
import json
import math

LOGITS = {"lookup": 2.0, "ask": 1.1, "finish": 0.3, "retry": -1.0}
KNOWN_IDS = {"A7", "B2"}


def normalize(weights: dict[str, float]) -> dict[str, float]:
    total = math.fsum(weights.values())
    if total <= 0:
        raise ValueError("total weight must be positive")
    return {key: value / total for key, value in weights.items()}


def distribution(logits: dict[str, float], temperature: float) -> dict[str, float]:
    if not math.isfinite(temperature) or temperature <= 0:
        raise ValueError("temperature must be positive and finite")
    if not logits or not all(math.isfinite(value) for value in logits.values()):
        raise ValueError("a non-empty set of finite logits is required")
    maximum = max(logits.values())
    return normalize({key: math.exp((value - maximum) / temperature) for key, value in logits.items()})


def top_k(probabilities: dict[str, float], k: int) -> dict[str, float]:
    if k < 1:
        raise ValueError("k must be positive")
    ranked = sorted(probabilities.items(), key=lambda item: item[1], reverse=True)
    return normalize(dict(ranked[:k]))


def top_p(probabilities: dict[str, float], p: float) -> dict[str, float]:
    if not 0 < p <= 1:
        raise ValueError("p must be in (0, 1]")
    ranked = sorted(
        ((key, value) for key, value in probabilities.items() if value > 0),
        key=lambda item: item[1],
        reverse=True,
    )
    if p == 1:
        return normalize(dict(ranked))
    selected: dict[str, float] = {}
    total = 0.0
    for key, probability in ranked:
        selected[key] = probability
        total += probability
        if total >= p:
            break
    return normalize(selected)


def reusable_prefix(previous: tuple[str, ...], edited: tuple[str, ...]) -> int:
    """Count matching positions in a toy cache prefix."""
    for position, (old, new) in enumerate(zip(previous, edited)):
        if old != new:
            return position
    return min(len(previous), len(edited))


def validate_lookup(raw: str) -> str:
    try:
        request = json.loads(raw)
    except json.JSONDecodeError:
        return "invalid JSON"
    if not isinstance(request, dict) or set(request) != {"intent", "item_id"}:
        return "invalid shape"
    if request["intent"] != "lookup" or not isinstance(request["item_id"], str):
        return "invalid shape"
    if request["item_id"] not in KNOWN_IDS:
        return "unknown item"
    return "accepted"


def check() -> None:
    cold = distribution(LOGITS, 0.25)
    warm = distribution(LOGITS, 1.75)
    assert math.isclose(sum(cold.values()), 1)
    assert cold["lookup"] > warm["lookup"]
    assert list(top_k(warm, 2)) == ["lookup", "ask"]
    assert len(top_p(cold, 0.80)) < len(top_p(warm, 0.80))
    assert list(top_p({"common": 1.0, "rare": 1e-18, "zero": 0.0}, 1.0)) == ["common", "rare"]
    assert reusable_prefix(("a", "b"), ("a", "b", "c")) == 2
    assert reusable_prefix(("a", "b"), ("c", "a", "b")) == 0
    assert validate_lookup('{"intent":"lookup","item_id":"A7"}') == "accepted"
    assert validate_lookup('{"intent":"lookup","item_id":"Z25"}') == "unknown item"
    assert validate_lookup('{"intent":"lookup","item_id":7}') == "invalid shape"
    assert validate_lookup('{"intent":') == "invalid JSON"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if args.check:
        check()
        print("week 02 checks passed")
        return

    for temperature in (0.25, 1.0, 1.75):
        probabilities = distribution(LOGITS, temperature)
        print(f"T={temperature}:", {key: round(value, 3) for key, value in probabilities.items()})
        print("  top-k:", list(top_k(probabilities, 2)))
        print("  top-p:", list(top_p(probabilities, 0.80)))

    prefix = ("system", "user", "previous_observation")
    print("append reusable pieces:", reusable_prefix(prefix, (*prefix, "new_observation")))
    print("prepend reusable pieces:", reusable_prefix(prefix, ("new_observation", *prefix)))
    for item_id in ("A7", "Z25"):
        payload = json.dumps({"intent": "lookup", "item_id": item_id})
        print(payload, "->", validate_lookup(payload))


if __name__ == "__main__":
    main()
