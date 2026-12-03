"""Offline lab: compare a fixed lookup plan and an observation-driven lookup."""

import argparse
from dataclasses import dataclass


@dataclass(frozen=True)
class Observation:
    item: str | None = None
    moved_to: str | None = None
    catalog_note: str = ""


@dataclass(frozen=True)
class Result:
    state: str
    item: str | None
    observations: tuple[tuple[str, Observation], ...]

    @property
    def trace(self) -> tuple[str, ...]:
        """다음 판단에 필요한 필드만 보여주는 관측 표현."""
        return tuple(
            f"read {location}; item={observation.item or 'none'}; "
            f"next={observation.moved_to or 'none'}"
            for location, observation in self.observations
        )


CATALOG = {
    "shelf:new": Observation(item="Agent Notes", catalog_note="long reader metadata"),
    "shelf:old": Observation(moved_to="shelf:new", catalog_note="catalog migration record"),
    "shelf:loop1": Observation(moved_to="shelf:loop2"),
    "shelf:loop2": Observation(moved_to="shelf:loop1"),
}


def observe(location: str) -> Observation:
    return CATALOG.get(location, Observation())


def fixed_lookup(start: str) -> Result:
    observation = observe(start)
    state = "found" if observation.item else "not_found_at_planned_location"
    return Result(state, observation.item, ((start, observation),))


def lookup_with_observations(start: str, limit: int = 3) -> Result:
    if limit < 1:
        raise ValueError("limit must be at least one")

    observations = []
    location = start
    for _ in range(limit):
        observation = observe(location)
        observations.append((location, observation))
        if observation.item:
            return Result("found", observation.item, tuple(observations))
        if not observation.moved_to:
            return Result("missing", None, tuple(observations))
        location = observation.moved_to
    return Result("step_limit", None, tuple(observations))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()

    for location in ("shelf:new", "shelf:old", "shelf:loop1"):
        fixed = fixed_lookup(location)
        adaptive = lookup_with_observations(location)
        print(f"{location}: fixed={fixed.state}, adaptive={adaptive.state}, reads={len(adaptive.trace)}")
        for (shelf, observation), context_line in zip(adaptive.observations, adaptive.trace):
            print(f"  원본 {shelf}: {observation}")
            print(f"  선택한 관찰 필드: {context_line}")

    if args.check:
        assert fixed_lookup("shelf:new").item == "Agent Notes"
        assert fixed_lookup("shelf:old").item is None
        moved = lookup_with_observations("shelf:old")
        assert moved.state == "found" and len(moved.trace) == 2
        assert lookup_with_observations("shelf:old", limit=1).state == "step_limit"
        assert lookup_with_observations("shelf:nowhere").state == "missing"
        assert lookup_with_observations("shelf:loop1").state == "step_limit"
        assert moved.observations[0][1].catalog_note == "catalog migration record"
        assert "catalog migration record" not in " ".join(moved.trace)
        print("week-06 checks passed")


if __name__ == "__main__":
    main()
