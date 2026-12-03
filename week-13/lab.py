"""Audit a mock judge's order bias and aggregate repeated rollout outcomes."""

import argparse
from dataclasses import dataclass
from math import comb, isclose
from statistics import mean


@dataclass(frozen=True)
class Candidate:
    label: str
    content: str
    rubric_score: int


def mock_judge(first: Candidate, second: Candidate) -> str:
    # 동점에 가까운 답에서 첫 위치를 선호하는 현상을 재현하는 모의 채점기다.
    if first.rubric_score + 1 >= second.rubric_score:
        return first.label
    return second.label


def order_audit(left: Candidate, right: Candidate) -> tuple[str, str, bool]:
    if left.label == right.label:
        raise ValueError("Candidate labels must be distinct.")
    first_verdict = mock_judge(left, right)
    swapped_verdict = mock_judge(right, left)
    return first_verdict, swapped_verdict, first_verdict == swapped_verdict


def pass_metrics(n: int, c: int, k: int) -> tuple[float, float]:
    if not (0 <= c <= n and 1 <= k <= n):
        raise ValueError("Expected 0 <= c <= n and 1 <= k <= n.")
    total = comb(n, k)
    with_at_least_one_success = total - comb(n - c, k)
    return with_at_least_one_success / total, comb(c, k) / total


def agent_metrics(task_success_counts: tuple[int, ...], n: int, k: int) -> tuple[float, float, float]:
    scores = [pass_metrics(n, count, k) for count in task_success_counts]
    return (
        mean(count / n for count in task_success_counts),
        mean(at_least_one for at_least_one, _ in scores),
        mean(all_pass for _, all_pass in scores),
    )


SHORT = Candidate("A", "예약자가 없어 26일까지 연장했습니다.", 3)
LONG = Candidate("B", "연장했습니다. 처리 결과는 연장입니다. 만료일은 26일입니다.", 2)


def checks() -> None:
    assert order_audit(SHORT, LONG) == ("A", "B", False)
    assert pass_metrics(5, 2, 3) == (0.9, 0.0)
    assert pass_metrics(4, 4, 4) == (1.0, 1.0)
    assert pass_metrics(4, 0, 2) == (0.0, 0.0)
    assert all(isclose(value, 0.5) for value in pass_metrics(4, 2, 1))
    assert pass_metrics(10**18, 1, 1) == (1e-18, 1e-18)
    a_mean, a_any, a_all = agent_metrics((2, 2), 4, 2)
    b_mean, b_any, b_all = agent_metrics((4, 0), 4, 2)
    assert a_mean == b_mean == 0.5
    assert a_any > b_any and a_all < b_all


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Run the example checks.")
    args = parser.parse_args()
    if args.check:
        checks()
        print("week-13 checks passed")
        return

    first, swapped, stable = order_audit(SHORT, LONG)
    print(f"A/B 결과 {first}, B/A 결과 {swapped}, 원래 답변 기준 일치 {stable}")
    for label, counts in [("에이전트 A", (2, 2)), ("에이전트 B", (4, 0))]:
        average, at_least_one, all_pass = agent_metrics(counts, n=4, k=2)
        print(f"{label} 성공 횟수 {counts}: 평균 {average:.1%}, pass@2 {at_least_one:.1%}, pass^2 {all_pass:.1%}")


if __name__ == "__main__":
    main()
