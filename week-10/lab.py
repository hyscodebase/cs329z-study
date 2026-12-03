"""Build and replay study trajectories in a tiny library environment."""

import argparse
from dataclasses import dataclass, replace


@dataclass(frozen=True)
class Loan:
    due_day: int
    on_hold: bool


@dataclass(frozen=True)
class Action:
    kind: str
    value: str


@dataclass(frozen=True)
class Step:
    action: Action
    observation: str


INITIAL = {"L1": Loan(12, False), "L2": Loan(17, True)}
TARGET = "L1"
DEMO = [Action("view", "L1"), Action("renew", "L1"), Action("reply", "19일까지 연장했습니다.")]
CLAIM_ONLY = [Action("view", "L1"), Action("reply", "19일까지 연장했습니다.")]


def execute(state: dict[str, Loan], action: Action) -> str:
    if action.kind == "reply":
        return action.value
    if action.kind not in {"view", "renew"} or action.value not in state:
        return "지원하지 않는 기능 또는 대출 번호"

    loan = state[action.value]
    if action.kind == "view":
        return f"만료일 {loan.due_day}, 예약 대기 {loan.on_hold}"
    if loan.on_hold:
        return "예약 대기자가 있어 연장할 수 없음"

    state[action.value] = replace(loan, due_day=loan.due_day + 7)
    return f"연장 완료. 만료일 {state[action.value].due_day}"


def replay(initial: dict[str, Loan], actions: list[Action]) -> tuple[dict[str, Loan], list[Step]]:
    state = initial.copy()  # Loan은 불변 객체이므로 얕은 복사로 초기 상태를 보존한다.
    trace = [Step(action, execute(state, action)) for action in actions]
    return state, trace


def verify(initial: dict[str, Loan], final: dict[str, Loan], loan_id: str) -> bool:
    target = initial.get(loan_id)
    if target is None or target.on_hold:
        return False
    expected = {**initial, loan_id: replace(target, due_day=target.due_day + 7)}
    return final == expected


def checks() -> None:
    correct_state, _ = replay(INITIAL, DEMO)
    claim_only_state, _ = replay(INITIAL, CLAIM_ONLY)
    assert verify(INITIAL, correct_state, TARGET)
    assert not verify(INITIAL, claim_only_state, TARGET)
    assert INITIAL[TARGET].due_day == 12

    missing_state, missing_trace = replay(INITIAL, [Action("renew", "missing")])
    assert missing_state == INITIAL
    assert "대출 번호" in missing_trace[0].observation
    assert not verify(INITIAL, missing_state, "missing")

    blocked_state, blocked_trace = replay(INITIAL, [Action("renew", "L2")])
    assert blocked_state == INITIAL
    assert "예약 대기자" in blocked_trace[0].observation
    assert not verify(INITIAL, blocked_state, "L2")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Run the example checks.")
    args = parser.parse_args()
    if args.check:
        checks()
        print("week-10 checks passed")
        return

    for name, actions in [("시연", DEMO), ("완료 보고만", CLAIM_ONLY)]:
        final, trajectory = replay(INITIAL, actions)
        print(name)
        for step in trajectory:
            print(f"  {step.action.kind:<5} {step.action.value} → {step.observation}")
        print(f"  상태 검증: {verify(INITIAL, final, TARGET)}")


if __name__ == "__main__":
    main()
