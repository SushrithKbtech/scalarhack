from __future__ import annotations

from typing import Any
from uuid import uuid4

from bugfix_env.grader import run_tests
from bugfix_env.models import (
    BugFixAction,
    BugFixObservation,
    BugFixReward,
    BugFixState,
    StepResult,
)
from bugfix_env.tasks import TaskDefinition, load_task


class BugFixEnv:
    def __init__(self):
        self.current_task: TaskDefinition | None = None
        self.task_id: str | None = None
        self.step_count = 0
        self.previous_attempts: list[str] = []
        self.done = False
        self._episode_id: str | None = None
        self._last_reward: BugFixReward | None = None
        self._last_error: str | None = None

    def reset(
        self,
        task_id: str = "easy",
        seed: int | None = None,
        episode_id: str | None = None,
    ) -> BugFixObservation:
        del seed
        self.current_task = load_task(task_id)
        self.task_id = self.current_task.task_id
        self.step_count = 0
        self.previous_attempts = []
        self.done = False
        self._episode_id = episode_id or str(uuid4())
        self._last_reward = None
        self._last_error = None
        return self._build_observation()

    async def reset_async(
        self,
        task_id: str = "easy",
        seed: int | None = None,
        episode_id: str | None = None,
    ) -> BugFixObservation:
        return self.reset(task_id=task_id, seed=seed, episode_id=episode_id)

    def step(self, action: BugFixAction) -> StepResult:
        if self.current_task is None or self.task_id is None:
            raise RuntimeError("Environment is not initialized. Call reset() first.")
        if self.done:
            raise RuntimeError("Episode already finished. Call reset() to start a new task.")

        attempt_number = self.step_count + 1
        grader_result = run_tests(
            patched_code=action.patched_code,
            test_code=self.current_task.test_code,
        )
        reward_model = self._build_reward(attempt_number, grader_result)

        self.previous_attempts.append(action.patched_code)
        self.step_count = attempt_number
        self._last_reward = reward_model
        self._last_error = grader_result["error"]

        all_tests_passed = (
            grader_result["error"] is None
            and reward_model.tests_total > 0
            and reward_model.tests_passed == reward_model.tests_total
        )
        self.done = all_tests_passed or self.step_count >= self.current_task.max_steps

        observation = self._build_observation(reward=reward_model.score, done=self.done)
        info = self._build_info(action=action, reward_model=reward_model, grader_result=grader_result)

        return StepResult(
            observation=observation,
            reward=reward_model.score,
            done=self.done,
            info=info,
        )

    async def step_async(self, action: BugFixAction) -> StepResult:
        return self.step(action)

    def state(self) -> dict[str, Any]:
        return BugFixState(
            episode_id=self._episode_id,
            step_count=self.step_count,
            task_id=self.task_id,
            max_steps=self.current_task.max_steps if self.current_task else 0,
            previous_attempts=list(self.previous_attempts),
            done=self.done,
            last_reward=self._last_reward,
            last_error=self._last_error,
        ).model_dump()

    def close(self):
        self.current_task = None
        self.task_id = None
        self.step_count = 0
        self.previous_attempts = []
        self.done = False
        self._episode_id = None
        self._last_reward = None
        self._last_error = None

    def _build_observation(
        self,
        *,
        reward: float | None = None,
        done: bool = False,
    ) -> BugFixObservation:
        if self.current_task is None or self.task_id is None:
            raise RuntimeError("No active task. Call reset() first.")

        return BugFixObservation(
            buggy_code=self.current_task.buggy_code,
            bug_report=self.current_task.bug_report,
            test_code=self.current_task.test_code,
            task_id=self.task_id,
            step_number=self.step_count,
            previous_attempts=list(self.previous_attempts),
            reward=reward,
            done=done,
            metadata={"episode_id": self._episode_id},
        )

    def _build_reward(
        self,
        attempt_number: int,
        grader_result: dict[str, Any],
    ) -> BugFixReward:
        tests_passed = int(grader_result.get("passed", 0) or 0)
        tests_total = int(grader_result.get("total", 0) or 0)
        error = grader_result.get("error")
        multiplier = self._step_multiplier(attempt_number)

        if error or tests_total <= 0:
            score = 0.0
            if error:
                feedback = error
            else:
                feedback = "No tests were collected."
        else:
            score = (tests_passed / tests_total) * multiplier
            feedback = (
                f"Passed {tests_passed}/{tests_total} tests "
                f"with step multiplier {multiplier:.2f}."
            )
            if tests_passed != tests_total:
                feedback = f"{feedback} Fix the remaining failing tests."

        return BugFixReward(
            score=max(0.01, min(score, 0.99)),
            tests_passed=tests_passed,
            tests_total=tests_total,
            feedback=feedback,
        )

    def _step_multiplier(self, attempt_number: int) -> float:
        if self.current_task is None:
            raise RuntimeError("No active task. Call reset() first.")
        index = min(max(attempt_number - 1, 0), len(self.current_task.step_multipliers) - 1)
        return float(self.current_task.step_multipliers[index])

    def _build_info(
        self,
        *,
        action: BugFixAction,
        reward_model: BugFixReward,
        grader_result: dict[str, Any],
    ) -> dict[str, Any]:
        return {
            "score": reward_model.score,
            "tests_passed": reward_model.tests_passed,
            "tests_total": reward_model.tests_total,
            "feedback": reward_model.feedback,
            "error": grader_result.get("error"),
            "explanation": action.explanation,
            "grader_output": grader_result.get("output", ""),
        }
