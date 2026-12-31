"""Planning, coding, checking and fixing workflow stages."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from typing import Any

from .agents import agent_roles

STAGES=("PLAN","CODE","CHECK","FIX")
PROMPTS={
"PLAN":"Create a bounded implementation plan. Identify files, risks and validation.",
"CODE":"Implement the approved plan. Output a patch preview only; do not execute commands.",
"CHECK":"Review the code for correctness, security, regressions and tests.",
"FIX":"Propose minimal fixes for the identified issues. Output patch preview only."}
def stage_prompt(stage:str,task:str)->str:
    if stage not in STAGES: raise ValueError(f"Unknown stage: {stage}")
    return PROMPTS[stage]+"\n\nTask:\n"+task

WORKFLOW_STEPS = (
    "ANALYZE",
    "INDEX",
    "PLAN",
    "PROPOSE",
    "REVIEW",
    "DIFF",
    "CONFIRM",
    "BACKUP",
    "APPLY",
    "TEST",
    "ERROR_ANALYSIS",
    "RETRY",
    "REPORT",
)


@dataclass(frozen=True)
class WorkflowLimits:
    iterations: int = 3
    request_budget: int = 12
    time_minutes: int = 30

    def __post_init__(self) -> None:
        if self.iterations < 1 or self.request_budget < 1 or self.time_minutes < 1:
            raise ValueError("Workflow limits must be positive")


@dataclass
class ControlledWorkflow:
    task: str
    limits: WorkflowLimits = field(default_factory=WorkflowLimits)
    step_index: int = 0
    iteration: int = 0
    requests: int = 0
    started_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    confirmed: bool = False
    backup_created: bool = False
    applied: bool = False
    history: list[dict[str, Any]] = field(default_factory=list)

    def current_step(self) -> str:
        return WORKFLOW_STEPS[self.step_index]

    def _deadline(self) -> datetime:
        return self.started_at + timedelta(minutes=self.limits.time_minutes)

    def _check_limits(self) -> None:
        if datetime.now(timezone.utc) >= self._deadline():
            raise TimeoutError("Workflow time limit exceeded")
        if self.iteration >= self.limits.iterations:
            raise RuntimeError("Workflow iteration limit exceeded")
        if self.requests >= self.limits.request_budget:
            raise RuntimeError("Workflow request budget exceeded")

    def request(self) -> None:
        self._check_limits()
        self.requests += 1

    def confirm(self) -> None:
        self.confirmed = True

    def handoff(self, source_role: str, target_role: str,
                assignments: dict[str, str], confirmed: bool) -> dict[str, Any]:
        """Transfer a task to another specialized role under the workflow limits."""
        if not confirmed or not self.confirmed:
            raise PermissionError("Explicit confirmation required for agent handoff")
        roles = agent_roles()
        if source_role not in roles or target_role not in roles:
            raise ValueError("Unknown specialized agent role")
        source_model = assignments.get(source_role, "").strip()
        target_model = assignments.get(target_role, "").strip()
        if not source_model or not target_model:
            raise ValueError("Both source and target roles require model assignments")
        self.request()
        entry = {
            "source_role": source_role,
            "source_model": source_model,
            "target_role": target_role,
            "target_model": target_model,
            "task": self.task,
            "requests": self.requests,
        }
        self.history.append({"step": "HANDOFF", "iteration": self.iteration,
                             "result": entry})
        return entry

    def backup(self, confirmed: bool) -> None:
        if not confirmed or not self.confirmed:
            raise PermissionError("Explicit confirmation required for backup")
        self.backup_created = True

    def apply(self, confirmed: bool) -> None:
        if not confirmed or not self.confirmed:
            raise PermissionError("Explicit confirmation required for applying changes")
        if not self.backup_created:
            raise RuntimeError("Backup required before applying changes")
        self.applied = True

    def test(self, allowed_tests: list[str], confirmed: bool) -> list[str]:
        if not confirmed or not self.confirmed:
            raise PermissionError("Explicit confirmation required for tests")
        if any(not name.strip() for name in allowed_tests):
            raise ValueError("Allowed test names must be non-empty")
        return list(allowed_tests)

    def advance(self, result: str = "") -> str:
        self._check_limits()
        self.history.append({
            "step": self.current_step(),
            "iteration": self.iteration,
            "result": result,
        })
        if self.current_step() == "RETRY":
            self.iteration += 1
        if self.step_index < len(WORKFLOW_STEPS) - 1:
            self.step_index += 1
        return self.current_step()

    def report(self) -> dict[str, Any]:
        return {
            "task": self.task,
            "current_step": self.current_step(),
            "iteration": self.iteration,
            "requests": self.requests,
            "limits": {
                "iterations": self.limits.iterations,
                "request_budget": self.limits.request_budget,
                "time_minutes": self.limits.time_minutes,
            },
            "confirmed": self.confirmed,
            "backup_created": self.backup_created,
            "applied": self.applied,
            "history": list(self.history),
        }
