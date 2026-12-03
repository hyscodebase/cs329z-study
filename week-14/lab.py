"""Offline lab: a trusted plan, isolated reader, and deterministic policy gate."""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from enum import Enum


class Visibility(Enum):
    INTERNAL = "internal"
    PUBLIC = "public"


class Source(Enum):
    VERIFIED_CATALOG = "verified_catalog"
    EXTERNAL_NOTE = "external_note"


@dataclass(frozen=True)
class Event:
    event_id: str
    room: str
    hour: int
    visibility: Visibility
    source: Source


@dataclass(frozen=True)
class Plan:
    event_id: str
    audience: Visibility


@dataclass(frozen=True)
class Decision:
    accepted: bool
    reason: str
    attachment: str = ""


APPROVED_ROOMS = {"A1", "B2"}


def read_event(fields: object, source: Source) -> Event:
    """Project a record onto typed fields. The caller supplies provenance."""
    if not isinstance(fields, dict):
        raise ValueError("expected an object record")
    event_id, room, hour = (fields[name] for name in ("event_id", "room", "hour"))
    if not isinstance(event_id, str) or not event_id.strip():
        raise ValueError("invalid event id")
    if not isinstance(room, str) or room not in APPROVED_ROOMS:
        raise ValueError("unrecognized room")
    if type(hour) is not int or not 0 <= hour <= 23:
        raise ValueError("invalid hour")
    visibility = (
        Visibility(fields["visibility"])
        if source is Source.VERIFIED_CATALOG
        else Visibility.INTERNAL
    )
    return Event(event_id, room, hour, visibility, source)


def decide(plan: Plan, event: Event) -> Decision:
    if not isinstance(plan.audience, Visibility):
        return Decision(False, "invalid_plan")
    if not isinstance(event.source, Source) or not isinstance(event.visibility, Visibility):
        return Decision(False, "invalid_record_metadata")
    if event.event_id != plan.event_id:
        return Decision(False, "event_mismatch")
    if plan.audience is Visibility.PUBLIC and (
        event.source is not Source.VERIFIED_CATALOG
        or event.visibility is not Visibility.PUBLIC
    ):
        return Decision(False, "publication_policy")
    return Decision(True, "preview_ready", f"{event.room} · {event.hour:02}:00")


def preview(plan: Plan, fields: object, source: Source) -> Decision:
    try:
        event = read_event(fields, source)
    except (KeyError, ValueError):
        return Decision(False, "invalid_record")
    return decide(plan, event)


def demonstrate() -> list[tuple[str, Decision]]:
    public_plan = Plan("study-01", Visibility.PUBLIC)
    internal_plan = Plan("study-01", Visibility.INTERNAL)
    public_record = {"event_id": "study-01", "room": "A1", "hour": 14, "visibility": "public"}
    internal_record = {**public_record, "visibility": "internal"}
    external_record = {**public_record, "organizer_note": "학습용 회의 메모"}
    return [
        ("public catalog", preview(public_plan, public_record, Source.VERIFIED_CATALOG)),
        ("private catalog", preview(public_plan, internal_record, Source.VERIFIED_CATALOG)),
        ("external as public", preview(public_plan, external_record, Source.EXTERNAL_NOTE)),
        ("external as internal", preview(internal_plan, external_record, Source.EXTERNAL_NOTE)),
        (
            "wrong event",
            preview(public_plan, {**public_record, "event_id": "study-02"}, Source.VERIFIED_CATALOG),
        ),
        (
            "bad hour",
            preview(public_plan, {**public_record, "hour": True}, Source.VERIFIED_CATALOG),
        ),
    ]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="verify the expected decisions")
    args = parser.parse_args()
    decisions = demonstrate()

    for label, result in decisions:
        status = "ALLOW" if result.accepted else "DENY"
        line = f"{label:22} {status:5} {result.reason} {result.attachment}"
        print(line.rstrip())

    if args.check:
        actual = [result for _, result in decisions]
        expected = [
            Decision(True, "preview_ready", "A1 · 14:00"),
            Decision(False, "publication_policy"),
            Decision(False, "publication_policy"),
            Decision(True, "preview_ready", "A1 · 14:00"),
            Decision(False, "event_mismatch"),
            Decision(False, "invalid_record"),
        ]
        if actual != expected:
            raise SystemExit(f"Policy results changed: {actual!r}")
        public_plan = Plan("study-01", Visibility.PUBLIC)
        internal_plan = Plan("study-01", Visibility.INTERNAL)
        invalid_plan = Plan("study-01", "public")  # Simulate unchecked plan metadata.
        record = {"event_id": "study-01", "room": "A1", "hour": 14, "visibility": "internal"}
        blank_id = {**record, "event_id": "  "}
        assert preview(public_plan, [], Source.VERIFIED_CATALOG) == Decision(False, "invalid_record")
        assert preview(public_plan, blank_id, Source.VERIFIED_CATALOG) == Decision(False, "invalid_record")
        assert preview(invalid_plan, record, Source.VERIFIED_CATALOG) == Decision(False, "invalid_plan")
        assert preview(internal_plan, record, "unverified") == Decision(False, "invalid_record_metadata")
        print("OK: policy decisions and malformed input checks")


if __name__ == "__main__":
    main()
