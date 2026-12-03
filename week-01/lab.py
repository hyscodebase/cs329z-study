"""Compare fixed and observation-driven flows using a local library catalog."""

import argparse
from collections import deque
from dataclasses import dataclass


@dataclass(frozen=True)
class Book:
    title: str
    code: str
    on_shelf: bool
    alternate_branches: tuple[str, ...] = ()


CATALOG = {
    "central": (
        Book("Agents in Practice", "C-101", False, ("north",)),
        Book("Python Basics", "C-119", False, ("south",)),
    ),
    "north": (Book("Agents in Practice", "N-318", True),),
    "south": (Book("Python Basics", "S-119", True),),
}


def lookup(branch: str, title: str) -> tuple[Book, ...]:
    query = title.strip().casefold()
    if not query:
        return ()
    return tuple(book for book in CATALOG[branch] if query in book.title.casefold())


def fixed_workflow(title: str) -> tuple[str, list[str]]:
    books = lookup("central", title)
    trace = [f"lookup central: {books}"]
    for book in books:
        if book.on_shelf:
            return book.code, trace
    return "no available copy at central", trace


def observation_driven_flow(title: str, max_calls: int = 3) -> tuple[str, list[str]]:
    """A rule-based policy stands in for a model that selects the next action."""
    if max_calls < 0:
        raise ValueError("max_calls must be non-negative")

    pending = deque(["central"])
    scheduled = {"central"}
    trace: list[str] = []
    while pending and len(trace) < max_calls:
        branch = pending.popleft()
        books = lookup(branch, title)
        trace.append(f"lookup {branch}: {books}")
        for book in books:
            if book.on_shelf:
                return book.code, trace
            for alternate in book.alternate_branches:
                if alternate in CATALOG and alternate not in scheduled:
                    scheduled.add(alternate)
                    pending.append(alternate)
    if pending:
        return "call budget exhausted", trace
    return "no available copy in the reached branches", trace


def check() -> None:
    assert fixed_workflow("agents")[0] == "no available copy at central"
    answer, trace = observation_driven_flow("agents")
    assert answer == "N-318" and len(trace) == 2
    assert observation_driven_flow("python")[0] == "S-119"
    assert observation_driven_flow("  Python  ")[0] == "S-119"
    assert observation_driven_flow("agents", max_calls=1)[0] == "call budget exhausted"
    assert observation_driven_flow("agents", max_calls=0) == ("call budget exhausted", [])
    assert observation_driven_flow("missing")[0] == "no available copy in the reached branches"
    assert lookup("central", " ") == ()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--title", default="Agents in Practice")
    parser.add_argument("--max-calls", type=int, default=3)
    args = parser.parse_args()
    if args.check:
        check()
        print("week 01 checks passed")
        return
    if args.max_calls < 0:
        parser.error("--max-calls must be non-negative")
    if not args.title.strip():
        parser.error("--title must contain a search term")

    for name, result in (
        ("fixed", fixed_workflow(args.title)),
        ("observation-driven", observation_driven_flow(args.title, args.max_calls)),
    ):
        answer, trace = result
        print(f"{name}: {answer}")
        for item in trace:
            print(f"  TRACE {item}")


if __name__ == "__main__":
    main()
