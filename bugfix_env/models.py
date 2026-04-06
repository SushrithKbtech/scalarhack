from __future__ import annotations

from typing import Any

from openenv.core.env_server.types import Action, Observation, State
from pydantic import BaseModel, Field


class BugFixObservation(Observation):
    buggy_code: str = Field(..., description="The original buggy Python source file")
    bug_report: str = Field(..., description="Natural language description of the bug")
    test_code: str = Field(..., description="Pytest suite used for grading")
    task_id: str = Field(..., description="Current task identifier")
    step_number: int = Field(..., ge=0, description="Current step number in the episode")
    previous_attempts: list[str] = Field(
        default_factory=list,
        description="Complete prior patched code attempts for this episode",
    )


class BugFixAction(Action):
    patched_code: str = Field(..., description="The full patched Python source file")
    explanation: str = Field(
        default="",
        description="Optional natural language explanation of the proposed fix",
    )


class BugFixReward(BaseModel):
    score: float = Field(..., ge=0.0, le=1.0, description="Normalized reward score")
    tests_passed: int = Field(..., ge=0, description="Number of passing tests")
    tests_total: int = Field(..., ge=0, description="Total number of tests discovered")
    feedback: str = Field(..., description="Human-readable grading feedback")


class BugFixState(State):
    task_id: str | None = Field(default=None, description="Current task identifier")
    max_steps: int = Field(default=0, ge=0, description="Maximum allowed steps")
    previous_attempts: list[str] = Field(
        default_factory=list,
        description="All prior patched code attempts in the current episode",
    )
    done: bool = Field(default=False, description="Whether the current episode is done")
    last_reward: BugFixReward | None = Field(
        default=None,
        description="Structured reward details from the latest attempt",
    )
    last_error: str | None = Field(
        default=None,
        description="Latest grader or environment error message",
    )


class StepResult(BaseModel):
    observation: BugFixObservation
    reward: float
    done: bool
    info: dict[str, Any] = Field(default_factory=dict)
