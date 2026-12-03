"""사용자별 사건 기록에서 현재 유효한 선호를 읽는 오프라인 실습."""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from datetime import date
from enum import Enum


class Action(Enum):
    CONFIRM = "확인"
    CASUAL = "가벼운 언급"
    RETRACT = "철회"


@dataclass(frozen=True)
class Event:
    event_id: str
    owner: str
    key: str
    observed_on: date
    action: Action
    value: str | None = None

    def __post_init__(self) -> None:
        if self.action is Action.CONFIRM and (self.value is None or not self.value.strip()):
            raise ValueError("확인된 선호에는 값이 필요합니다")
        if self.action is Action.RETRACT and self.value is not None:
            raise ValueError("철회는 값을 담지 않습니다")


@dataclass(frozen=True)
class Memory:
    value: str
    source: str
    observed_on: date


class MemoryStore:
    """원본 일화와 현재 사실을 별도로 다루는 학습용 저장소."""

    def __init__(self) -> None:
        self._events: dict[str, Event] = {}

    def append(self, event: Event) -> None:
        if event.event_id in self._events:
            raise ValueError(f"이미 기록한 사건 ID: {event.event_id}")
        self._events[event.event_id] = event

    def episode(self, owner: str, event_id: str) -> Event | None:
        event = self._events.get(event_id)
        if event is not None and event.owner == owner:
            return event
        return None

    def retrieve(self, owner: str, key: str, as_of: date) -> Memory | None:
        eligible = [
            event for event in self._events.values()
            if event.owner == owner
            and event.key == key
            and event.observed_on <= as_of
            and event.action is not Action.CASUAL
        ]
        if not eligible:
            return None
        # 같은 날짜의 사건은 로컬 기록 순서에서 나중에 추가된 것을 우선한다.
        _, latest = max(
            enumerate(eligible),
            key=lambda indexed: (indexed[1].observed_on, indexed[0]),
        )
        if latest.value is None:
            return None
        return Memory(latest.value, latest.event_id, latest.observed_on)


SAMPLE = (
    Event("J-01", "지우", "study_time", date(2026, 10, 4), Action.CONFIRM, "저녁"),
    Event("J-02", "지우", "study_time", date(2026, 10, 9), Action.CONFIRM, "오전"),
    Event("J-03", "지우", "study_time", date(2026, 10, 10), Action.CASUAL, "새벽"),
    Event("M-01", "민서", "study_time", date(2026, 10, 11), Action.CONFIRM, "오후"),
)
RETRACTION = Event("J-04", "지우", "study_time", date(2026, 10, 12), Action.RETRACT)


def seeded_store() -> MemoryStore:
    store = MemoryStore()
    for event in SAMPLE:
        store.append(event)
    return store


def demonstrate() -> None:
    store = seeded_store()
    for event in SAMPLE:
        print(f"{event.event_id} | {event.owner} | {event.action.value} | {event.value}")
    before = store.retrieve("지우", "study_time", date(2026, 10, 11))
    print(f"철회 전 현재 선호와 출처: {before}")
    store.append(RETRACTION)
    after = store.retrieve("지우", "study_time", date(2026, 10, 12))
    print(f"철회 후 알려진 선호: {after}")
    print(f"권한이 있는 원래 기록 조회: {store.episode('지우', 'J-02')}")


def check() -> None:
    store = seeded_store()
    try:
        Event("J-00", "지우", "study_time", date(2026, 10, 1), Action.CONFIRM, "   ")
    except ValueError:
        pass
    else:
        raise AssertionError("빈 선호가 확인된 사실로 처리됐습니다")
    assert store.retrieve("지우", "study_time", date(2026, 10, 8)) == Memory(
        "저녁", "J-01", date(2026, 10, 4)
    )
    assert store.retrieve("지우", "study_time", date(2026, 10, 11)) == Memory(
        "오전", "J-02", date(2026, 10, 9)
    )
    assert store.retrieve("민서", "study_time", date(2026, 10, 12)) == Memory(
        "오후", "M-01", date(2026, 10, 11)
    )
    assert store.retrieve("지우", "favorite_food", date(2026, 10, 12)) is None
    assert store.episode("민서", "J-02") is None
    store.append(RETRACTION)
    assert store.retrieve("지우", "study_time", date(2026, 10, 12)) is None
    assert store.episode("지우", "J-02") == SAMPLE[1]
    store.append(
        Event("J-05", "지우", "study_time", date(2026, 10, 13), Action.CONFIRM, "점심")
    )
    assert store.retrieve("지우", "study_time", date(2026, 10, 13)) == Memory(
        "점심", "J-05", date(2026, 10, 13)
    )
    print("7주차 검사 통과")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="오프라인 검증 실행")
    if parser.parse_args().check:
        check()
    else:
        demonstrate()
