"""검증 데이터에서 후보를 고르고 그룹 보상을 정규화하는 오프라인 실습."""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from math import isclose, isfinite
from statistics import mean, pstdev


@dataclass(frozen=True)
class Example:
    text: str
    urgent: bool


@dataclass(frozen=True)
class Rule:
    name: str
    includes: tuple[str, ...]
    excludes: tuple[str, ...] = ()

    def predict(self, text: str) -> bool:
        return any(word in text for word in self.includes) and not any(
            word in text for word in self.excludes
        )


DEV = (
    Example("긴급 누수 발생", True),
    Example("긴급이라는 제목의 모의 훈련", False),
    Example("접수 마감 오늘 15시", True),
    Example("지난달 홍보물 다시 보기", False),
    Example("누수 발견, 담당자 조치 요청", True),
)
TEST = (
    Example("수도관 파손 긴급 보고", True),
    Example("오늘 14시 회의 기록", False),
    Example("접수 마감 기한을 다음 주로 변경", False),
    Example("모의 훈련 상황서: 긴급 대응", False),
    Example("전기 점검 중 실제 화재 발견", True),
)
RULES = (
    Rule("긴급 단어", ("긴급",)),
    Rule("관련 단어 확장", ("긴급", "누수", "마감")),
    Rule("예외를 반영", ("긴급", "누수", "마감"), ("모의 훈련", "다음 주로 변경")),
)


def scores(rule: Rule, examples: tuple[Example, ...]) -> tuple[bool, ...]:
    return tuple(rule.predict(case.text) == case.urgent for case in examples)


def select(rules: tuple[Rule, ...], dev: tuple[Example, ...]) -> Rule:
    # 동점이면 rules에 먼저 지정한 기준선 후보를 선택한다.
    if not rules or not dev:
        raise ValueError("후보와 dev 예제가 모두 필요합니다")
    return max(rules, key=lambda rule: sum(scores(rule, dev)))


def dominance_frontier(vectors: dict[str, tuple[bool, ...]]) -> tuple[str, ...]:
    """항목별 엄격 지배 관계를 보여주는 단순한 교육용 파레토 계산."""
    if len({len(vector) for vector in vectors.values()}) > 1:
        raise ValueError("모든 후보를 같은 순서의 항목으로 평가해야 합니다")
    return tuple(
        name for name, vector in vectors.items()
        if not any(
            other != vector and all(left >= right for left, right in zip(other, vector))
            for other in vectors.values()
        )
    )


def group_advantage(rewards: tuple[float, ...]) -> tuple[float, ...]:
    if not rewards:
        raise ValueError("그룹에는 적어도 한 개의 보상이 있어야 합니다")
    if not all(isfinite(reward) for reward in rewards):
        raise ValueError("보상은 유한한 수여야 합니다")
    center = mean(rewards)
    scale = pstdev(rewards)
    if scale == 0:
        return (0.0,) * len(rewards)
    return tuple((reward - center) / scale for reward in rewards)


def demonstrate() -> None:
    vectors = {rule.name: scores(rule, DEV) for rule in RULES}
    for name, vector in vectors.items():
        print(f"dev {name}: {sum(vector)}/{len(vector)}")
    selected = select(RULES, DEV)
    reserved_scores = scores(selected, TEST)
    print(f"dev에서 선택한 후보: {selected.name}")
    print(f"보존한 test 점수: {sum(reserved_scores)}/{len(TEST)}")
    for example, matched in zip(TEST, reserved_scores):
        if not matched:
            print(f"test에서 남은 오류: {example.text}")

    tradeoff = {"A": (True, True, False), "B": (False, True, True), "C": (False, True, False)}
    print(f"장단점이 갈리는 후보의 파레토 집합 예시: {dominance_frontier(tradeoff)}")
    rewards = (0.0, 0.5, 1.0)
    print(f"그룹 보상 {rewards} → advantage {tuple(round(item, 3) for item in group_advantage(rewards))}")


def check() -> None:
    selected = select(RULES, DEV)
    assert selected is RULES[2]
    assert sum(scores(RULES[0], DEV)) == 2
    assert sum(scores(selected, DEV)) == 5
    assert sum(scores(selected, TEST)) == 4
    assert dominance_frontier(
        {"A": (True, True, False), "B": (False, True, True), "C": (False, True, False)}
    ) == ("A", "B")
    low, middle, high = group_advantage((0.0, 0.5, 1.0))
    assert low < 0 < high and isclose(-low, high) and middle == 0
    assert group_advantage((0.4, 0.4, 0.4)) == (0.0, 0.0, 0.0)
    try:
        dominance_frontier({"A": (True,), "B": (True, False)})
    except ValueError:
        pass
    else:
        raise AssertionError("누락된 평가 항목을 비교했습니다")
    try:
        group_advantage((float("nan"), 1.0))
    except ValueError as error:
        assert str(error) == "보상은 유한한 수여야 합니다"
    else:
        raise AssertionError("유한하지 않은 보상을 처리했습니다")
    print("9주차 검사 통과")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="오프라인 검증 실행")
    if parser.parse_args().check:
        check()
    else:
        demonstrate()
