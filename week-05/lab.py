"""Offline lab: typed routing, durable side effects, and traceable retries."""

import argparse
from dataclasses import dataclass
from enum import Enum


class Route(Enum):
    ANSWER = "answer"
    SCHEDULE = "schedule"


@dataclass(frozen=True)
class Message:
    message_id: str
    text: str
    slot: str = ""


@dataclass(frozen=True)
class Outcome:
    route: Route
    trace: tuple[str, ...]


class ResponseLost(Exception):
    """The activity wrote its result, but the workflow did not receive it."""


class Calendar:
    def __init__(self, lose_first_response: bool = False) -> None:
        self.events: dict[str, str] = {}
        self.lose_first_response = lose_first_response

    def create(self, key: str, slot: str) -> str:
        if key in self.events:
            if self.events[key] != slot:
                raise ValueError("idempotency key already used with a different slot")
            return "existing event returned"

        self.events[key] = slot
        if self.lose_first_response:
            self.lose_first_response = False
            raise ResponseLost
        return "event written"


def select_route(message: Message) -> Route:
    # A deterministic stand-in for a classifier with a two-value output contract.
    return Route.SCHEDULE if message.text.startswith("schedule:") else Route.ANSWER


def handle(message: Message, calendar: Calendar) -> Outcome:
    route = select_route(message)
    if route is Route.ANSWER:
        return Outcome(route, ("draft answer",))
    if not message.slot:
        return Outcome(route, ("missing slot; stopped before calendar activity",))

    key = f"schedule:{message.message_id}"
    trace = []
    for attempt in (1, 2):
        try:
            trace.append(f"attempt {attempt}: {calendar.create(key, message.slot)}")
            break
        except ResponseLost:
            trace.append(f"attempt {attempt}: response lost")
    return Outcome(route, tuple(trace))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()

    calendar = Calendar(lose_first_response=True)
    for message in (
        Message("m1", "Where is the reading list?"),
        Message("m2", "schedule: review slot", "Wednesday 14:00"),
        Message("m3", "schedule: unspecified"),
    ):
        result = handle(message, calendar)
        print(message.message_id, result.route.value, " | ".join(result.trace))
    print("Calendar entries:", calendar.events)

    if args.check:
        calendar = Calendar(lose_first_response=True)
        answer = handle(Message("x", "What is next?"), calendar)
        retry = handle(Message("x", "schedule: review", "Friday 16:00"), calendar)
        missing = handle(Message("y", "schedule: missing slot"), calendar)
        assert answer == Outcome(Route.ANSWER, ("draft answer",))
        assert retry.trace == ("attempt 1: response lost", "attempt 2: existing event returned")
        assert missing.trace == ("missing slot; stopped before calendar activity",)
        assert calendar.events == {"schedule:x": "Friday 16:00"}
        try:
            handle(Message("x", "schedule: conflict", "Friday 18:00"), calendar)
        except ValueError:
            assert calendar.events == {"schedule:x": "Friday 16:00"}
        else:
            raise AssertionError("a changed payload reused an existing key")
        print("week-05 checks passed")


if __name__ == "__main__":
    main()
