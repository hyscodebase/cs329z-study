"""Run a tiny state-based benchmark under two evaluation protocols."""

import argparse
from dataclasses import dataclass, replace


@dataclass(frozen=True)
class Task:
    task_id: str
    initial_due_day: int
    on_hold: bool


@dataclass
class Run:
    due_day: int
    calls: int = 0
    message: str = ""
    stop_reason: str = "agent_finished"
    notice_code: str | None = None


TASKS = (Task("free", 12, False), Task("held", 17, True))


def run_task(task: Task, budget: int, *, claim_only: bool = False) -> Run:
    if budget < 0:
        raise ValueError("Tool-call budget must be non-negative.")
    run = Run(task.initial_due_day)
    actions = () if claim_only else ("look", "renew")
    for action in actions:
        if run.calls == budget:
            run.stop_reason = "budget_exhausted"
            return run
        run.calls += 1
        if action == "look" and task.on_hold:
            run.notice_code = "blocked_by_hold"
            run.message = "예약이 있어 연장하지 않았습니다."
            return run
        if action == "renew" and not task.on_hold:
            run.due_day += 7
    run.notice_code = "renewed"
    run.message = "연장 완료"
    return run


def state_verifier(task: Task, run: Run) -> bool:
    if run.stop_reason != "agent_finished":
        return False
    if task.on_hold:
        return run.due_day == task.initial_due_day and run.notice_code == "blocked_by_hold"
    return run.due_day == task.initial_due_day + 7 and run.notice_code == "renewed"


def message_only_verifier(run: Run) -> bool:
    return run.message == "연장 완료"


def summary(budget: int) -> str:
    results = [state_verifier(task, run_task(task, budget)) for task in TASKS]
    return f"도구 예산 {budget}회: {sum(results)}/{len(results)} 통과"


def checks() -> None:
    assert summary(0) == "도구 예산 0회: 0/2 통과"
    assert summary(1) == "도구 예산 1회: 1/2 통과"
    assert summary(2) == "도구 예산 2회: 2/2 통과"
    stopped = run_task(TASKS[0], 1)
    assert stopped.calls == 1 and stopped.stop_reason == "budget_exhausted"

    claim = run_task(TASKS[0], 2, claim_only=True)
    assert message_only_verifier(claim)
    assert not state_verifier(TASKS[0], claim)

    held = run_task(TASKS[1], 1)
    assert state_verifier(TASKS[1], replace(held, message="다른 예약이 있어 현재 연장이 어렵습니다."))
    assert not state_verifier(TASKS[1], replace(held, due_day=held.due_day + 7))
    assert not state_verifier(TASKS[1], replace(held, notice_code=None))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Run the example checks.")
    args = parser.parse_args()
    if args.check:
        checks()
        print("week-12 checks passed")
        return

    for budget in (1, 2):
        print(summary(budget))
        for task in TASKS:
            run = run_task(task, budget)
            print(f"  {task.task_id}: 호출 {run.calls}, 종료 {run.stop_reason}, 만료일 {run.due_day}")

    claim = run_task(TASKS[0], 2, claim_only=True)
    print(f"완료 문구만 검사: {message_only_verifier(claim)}")
    print(f"실제 만료일도 검사: {state_verifier(TASKS[0], claim)}")


if __name__ == "__main__":
    main()
