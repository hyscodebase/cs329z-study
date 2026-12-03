"""Filter example RL tasks and mark which SFT actions to learn from."""

import argparse
from dataclasses import dataclass
from statistics import mean, pstdev


@dataclass(frozen=True)
class TaskRecord:
    name: str
    initial_checks: tuple[bool, ...]
    reference_checks: tuple[bool, ...]
    rollout_rewards: tuple[int, ...]


@dataclass(frozen=True)
class RecordedStep:
    action: str
    teach: bool


TASKS = (
    TaskRecord("목표가 이미 달성됨", (True, True), (True, True), (1, 1, 1, 1)),
    TaskRecord("참고 풀이 채점이 불안정함", (False, False), (True, False), (1, 0, 1, 0)),
    TaskRecord("현재 정책에 쉬움", (False, False), (True, True), (1, 1, 1, 1)),
    TaskRecord("현재 정책에 어려움", (False, False), (True, True), (0, 0, 0, 0)),
    TaskRecord("혼합 신호가 있음", (False, False), (True, True), (1, 0, 1, 0)),
)
FAILED_TRACE = (
    RecordedStep("본인 대출 조회", True),
    RecordedStep("예약 있음 확인", True),
    RecordedStep("이미 확인한 상태 중복 조회", False),
    RecordedStep("예약이 있는데 연장 요청", False),
)


def classify(task: TaskRecord) -> str:
    if not task.initial_checks or not task.reference_checks:
        return "사전 검증 부족"
    if any(task.initial_checks):
        return "초기 상태 검증 실패"
    if not all(task.reference_checks):
        return "참고 풀이 검증 실패"
    if len(task.rollout_rewards) < 2:
        return "난이도 관측 부족"
    if len(set(task.rollout_rewards)) == 1:
        return "현재 정책에서 상대 신호 없음"
    return "현재 학습 후보"


def group_advantages(rewards: tuple[int, ...]) -> tuple[float, ...]:
    if not rewards:
        return ()
    average = mean(rewards)
    stddev = pstdev(rewards)
    if stddev == 0:
        return tuple(0.0 for _ in rewards)
    return tuple((reward - average) / stddev for reward in rewards)


def action_loss_mask(steps: tuple[RecordedStep, ...]) -> tuple[int, ...]:
    # 단계는 문맥에 남지만, 0인 단계는 따라 할 행동을 학습하는 손실에서 제외한다.
    return tuple(int(step.teach) for step in steps)


def checks() -> None:
    assert [classify(task) for task in TASKS] == [
        "초기 상태 검증 실패",
        "참고 풀이 검증 실패",
        "현재 정책에서 상대 신호 없음",
        "현재 정책에서 상대 신호 없음",
        "현재 학습 후보",
    ]
    assert classify(TaskRecord("검증 결과 누락", (), (True,), (0, 1))) == "사전 검증 부족"
    assert classify(TaskRecord("롤아웃 한 건", (False,), (True,), (1,))) == "난이도 관측 부족"
    assert group_advantages(()) == ()
    assert group_advantages((1, 0, 1, 0)) == (1.0, -1.0, 1.0, -1.0)
    assert group_advantages((1, 1)) == (0.0, 0.0)
    assert action_loss_mask(FAILED_TRACE) == (1, 1, 0, 0)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Run the example checks.")
    args = parser.parse_args()
    if args.check:
        checks()
        print("week-11 checks passed")
        return

    print("RL 과제 선별")
    for task in TASKS:
        verdict = classify(task)
        print(f"  {task.name}: {verdict}")
        if verdict == "현재 학습 후보":
            print(f"    보상: {task.rollout_rewards}")
            print(f"    그룹 상대값: {group_advantages(task.rollout_rewards)}")

    print("SFT 행동 마스킹")
    for step, mask in zip(FAILED_TRACE, action_loss_mask(FAILED_TRACE)):
        print(f"  {mask}  {step.action}")


if __name__ == "__main__":
    main()
