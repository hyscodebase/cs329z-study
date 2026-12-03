"""소유권과 선행 작업을 원장으로 관리하는 다중 작업자 오프라인 실습."""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from graphlib import TopologicalSorter


@dataclass(frozen=True)
class Assignment:
    name: str
    requires: tuple[str, ...] = ()


@dataclass(frozen=True)
class Artifact:
    statement: str
    source: str


class Ledger:
    """단일 프로세스의 순차 원장으로 조정의 핵심을 나타낸다."""

    def __init__(self, assignments: tuple[Assignment, ...]) -> None:
        self.assignments = {task.name: task for task in assignments}
        if len(self.assignments) != len(assignments):
            raise ValueError("같은 이름의 작업은 한 번만 정의해야 합니다")
        dependencies = {task.name: task.requires for task in assignments}
        unknown = {name for required in dependencies.values() for name in required}
        unknown.difference_update(self.assignments)
        if unknown:
            raise ValueError(f"정의되지 않은 선행 작업: {', '.join(sorted(unknown))}")
        TopologicalSorter(dependencies).prepare()
        self.owners: dict[str, str] = {}
        self.completed: dict[str, Artifact] = {}

    def claim(self, task: str, worker: str) -> bool:
        assignment = self.assignments[task]
        if task in self.owners or task in self.completed:
            return False
        if any(dependency not in self.completed for dependency in assignment.requires):
            return False
        self.owners[task] = worker
        return True

    def finish(self, task: str, worker: str, artifact: Artifact) -> bool:
        if self.owners.get(task) != worker or task in self.completed or not artifact.source:
            return False
        self.completed[task] = artifact
        return True

    def release(self, task: str, worker: str) -> bool:
        if self.owners.get(task) != worker or task in self.completed:
            return False
        del self.owners[task]
        return True

    def report(self) -> Artifact:
        dependencies = self.assignments["보고서"].requires
        if any(task not in self.completed for task in dependencies):
            raise ValueError("보고서에 필요한 선행 작업이 아직 완료되지 않았습니다")
        artifacts = [self.completed[task] for task in dependencies]
        return Artifact(
            statement=" / ".join(artifact.statement for artifact in artifacts),
            source=" + ".join(artifact.source for artifact in artifacts),
        )


TASKS = (Assignment("일정"), Assignment("장소"), Assignment("보고서", ("일정", "장소")))
SCHEDULE = Artifact("행사는 11월 5일 개최", "동아리 내부 공지 A")
VENUE = Artifact("장소는 학생회관 201호", "시설 예약 확인 B")


def demonstrate() -> None:
    independent_attempts = (("가", "일정"), ("나", "일정"), ("다", "장소"))
    print(f"공용 원장이 없을 때 알려진 요청: {independent_attempts}")
    print("독립 작업 3건 중 일정 확인이 2번 배정되어 있습니다.")

    ledger = Ledger(TASKS)
    print(f"일정 선점 가: {ledger.claim('일정', '가')}")
    print(f"일정 중복 선점 나: {ledger.claim('일정', '나')}")
    print(f"미완료 상태에서 보고서 선점 다: {ledger.claim('보고서', '다')}")
    ledger.finish("일정", "가", SCHEDULE)
    ledger.claim("장소", "나")
    ledger.finish("장소", "나", VENUE)
    ledger.claim("보고서", "다")
    report = ledger.report()
    ledger.finish("보고서", "다", report)
    print(f"최종 산출물: {report.statement}")
    print(f"근거: {report.source}")


def check() -> None:
    invalid_workflows = (
        (Assignment("일정"), Assignment("일정")),
        (Assignment("일정", ("미정의",)),),
        (Assignment("일정", ("장소",)), Assignment("장소", ("일정",))),
    )
    for invalid in invalid_workflows:
        try:
            Ledger(invalid)
        except ValueError:
            continue
        raise AssertionError(f"잘못된 작업 구성이 기록됐습니다: {invalid!r}")

    ledger = Ledger(TASKS)
    assert ledger.claim("일정", "가")
    assert not ledger.claim("일정", "나")
    assert not ledger.claim("보고서", "다")
    try:
        ledger.report()
    except ValueError:
        pass
    else:
        raise AssertionError("선행 작업 없이 보고서를 합쳤습니다")
    assert not ledger.finish("일정", "나", SCHEDULE)
    assert not ledger.finish("일정", "가", Artifact("근거 미검증", ""))
    assert not ledger.release("일정", "나")
    assert ledger.release("일정", "가")
    assert ledger.claim("일정", "나")
    assert not ledger.finish("일정", "가", SCHEDULE)
    assert ledger.finish("일정", "나", SCHEDULE)
    assert not ledger.finish("일정", "나", SCHEDULE)
    assert ledger.claim("장소", "가")
    assert ledger.finish("장소", "가", VENUE)
    assert ledger.claim("보고서", "다")
    report = ledger.report()
    assert report.source == "동아리 내부 공지 A + 시설 예약 확인 B"
    assert ledger.finish("보고서", "다", report)
    assert not ledger.claim("보고서", "나")
    print("8주차 검사 통과")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="오프라인 검증 실행")
    if parser.parse_args().check:
        check()
    else:
        demonstrate()
