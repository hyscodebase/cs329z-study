"""Validate structured read-only library tool calls and compare pass metrics."""

import argparse
import json
import math

BOOKS = {
    "B101": {"title": "Practical Agents", "copies": 3},
    "B205": {"title": "Search Systems", "copies": 0},
}

TOOLS = {
    "list_titles": {
        "description": "Find matching library titles.",
        "inputSchema": {
            "type": "object",
            "properties": {"query": {"type": "string"}},
            "required": ["query"],
            "additionalProperties": False,
        },
    },
    "book_details": {
        "description": "Read a public catalog record by book ID.",
        "inputSchema": {
            "type": "object",
            "properties": {"book_id": {"type": "string"}},
            "required": ["book_id"],
            "additionalProperties": False,
        },
    },
}


def list_tools() -> list[dict]:
    return [{"name": name, **schema} for name, schema in TOOLS.items()]


def list_titles(query: str) -> dict:
    if not query.strip():
        return {"ok": False, "error": "empty query"}
    matches = [
        {"book_id": book_id, "title": book["title"]}
        for book_id, book in BOOKS.items()
        if query.casefold() in book["title"].casefold()
    ]
    return {"ok": True, "matches": matches}


def book_details(book_id: str) -> dict:
    if book_id not in BOOKS:
        return {"ok": False, "error": "unknown book ID"}
    return {"ok": True, "book": {"book_id": book_id, **BOOKS[book_id]}}


HANDLERS = {"list_titles": list_titles, "book_details": book_details}


def call(raw: str) -> dict:
    try:
        request = json.loads(raw)
    except json.JSONDecodeError:
        return {"ok": False, "error": "invalid JSON"}
    if not isinstance(request, dict) or set(request) != {"name", "arguments"}:
        return {"ok": False, "error": "invalid call envelope"}

    name = request["name"]
    if not isinstance(name, str) or name not in TOOLS:
        return {"ok": False, "error": "unregistered tool"}

    arguments = request["arguments"]
    schema = TOOLS[name]["inputSchema"]
    # The lab handles only required string properties with no extra keys.
    if (
        not isinstance(arguments, dict)
        or set(arguments) != set(schema["required"])
        or any(not isinstance(value, str) for value in arguments.values())
    ):
        return {"ok": False, "error": "arguments do not match schema"}
    return HANDLERS[name](**arguments)


def pass_metrics(trials: int, successes: int, k: int) -> tuple[float, float]:
    if not 0 <= successes <= trials or not 1 <= k <= trials:
        raise ValueError("require 0 <= successes <= trials and 1 <= k <= trials")
    total = math.comb(trials, k)
    at_least_one = 1 - math.comb(trials - successes, k) / total
    all_pass = math.comb(successes, k) / total
    return at_least_one, all_pass


def payload(name: str, arguments: dict) -> str:
    return json.dumps({"name": name, "arguments": arguments})


def check() -> None:
    assert [tool["name"] for tool in list_tools()] == ["list_titles", "book_details"]
    assert call(payload("list_titles", {"query": "agents"}))["matches"][0]["book_id"] == "B101"
    assert call(payload("book_details", {"book_id": "B101"}))["book"]["copies"] == 3
    assert call(payload("book_details", {"book_id": "bad"}))["error"] == "unknown book ID"
    assert call(payload("book_details", {}))["error"] == "arguments do not match schema"
    assert call(payload("book_details", {"book_id": [], "other": 1}))["ok"] is False
    assert call(payload("get_weather", {}))["error"] == "unregistered tool"
    assert call("{")["error"] == "invalid JSON"
    assert pass_metrics(5, 4, 3) == (1.0, 0.4)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if args.check:
        check()
        print("week 04 checks passed")
        return

    print("tool discovery:", [tool["name"] for tool in list_tools()])
    for request in (
        payload("list_titles", {"query": "agents"}),
        payload("book_details", {"book_id": "B101"}),
        payload("book_details", {"book_id": "B999"}),
        payload("book_details", {"id": "B101"}),
    ):
        print(request, "->", call(request))

    for k in (1, 2, 3):
        pass_at, pass_all = pass_metrics(trials=5, successes=4, k=k)
        print(f"k={k}: pass@k={pass_at:.3f}, pass^k={pass_all:.3f}")


if __name__ == "__main__":
    main()
