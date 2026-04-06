from __future__ import annotations

from dataclasses import dataclass

from bugfix_env.tasks import easy, hard, medium


@dataclass(frozen=True)
class TaskDefinition:
    task_id: str
    buggy_code: str
    bug_report: str
    test_code: str
    max_steps: int
    step_multipliers: tuple[float, ...]


TASKS: dict[str, TaskDefinition] = {
    "easy": TaskDefinition(
        task_id="easy",
        buggy_code=easy.BUGGY_CODE,
        bug_report=easy.BUG_REPORT,
        test_code=easy.TEST_CODE,
        max_steps=easy.MAX_STEPS,
        step_multipliers=tuple(easy.STEP_MULTIPLIERS),
    ),
    "medium": TaskDefinition(
        task_id="medium",
        buggy_code=medium.BUGGY_CODE,
        bug_report=medium.BUG_REPORT,
        test_code=medium.TEST_CODE,
        max_steps=medium.MAX_STEPS,
        step_multipliers=tuple(medium.STEP_MULTIPLIERS),
    ),
    "hard": TaskDefinition(
        task_id="hard",
        buggy_code=hard.BUGGY_CODE,
        bug_report=hard.BUG_REPORT,
        test_code=hard.TEST_CODE,
        max_steps=hard.MAX_STEPS,
        step_multipliers=tuple(hard.STEP_MULTIPLIERS),
    ),
}

SUPPORTED_TASK_IDS = tuple(TASKS.keys())


def load_task(task_id: str) -> TaskDefinition:
    try:
        return TASKS[task_id]
    except KeyError as exc:
        valid = ", ".join(SUPPORTED_TASK_IDS)
        raise ValueError(f"Unknown task_id '{task_id}'. Expected one of: {valid}") from exc
