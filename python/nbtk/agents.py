"""Specialized NORTHBOUND multi-agent roles and model assignments."""

ROLES = (
    "Technical Director",
    "Software Architect",
    "Unreal Engine Engineer",
    "C++ Developer",
    "Blueprint Advisor",
    "Blender Specialist",
    "Python Developer",
    "Environment Artist",
    "Character Pipeline Specialist",
    "Animation Specialist",
    "Lighting Engineer",
    "Material Specialist",
    "Performance Engineer",
    "Gameplay Programmer",
    "UI/UX Developer",
    "QA Engineer",
    "Security Reviewer",
    "Code Reviewer",
    "Build Engineer",
    "Documentation Specialist",
)

_ALIASES = {
    "Environment Designer": "Environment Artist",
    "Lighting Specialist": "Lighting Engineer",
}


def agent_roles() -> list[str]:
    return list(ROLES)


def _canonical_role(role: str) -> str:
    canonical = _ALIASES.get(role, role)
    if canonical not in ROLES:
        raise ValueError(f"Unknown role: {role}")
    return canonical


def assign_model(assignments: dict[str, str], role: str, model: str) -> dict[str, str]:
    canonical = _canonical_role(role)
    if not model.strip():
        raise ValueError("Model is required")
    result = dict(assignments)
    result[canonical] = model.strip()
    return result


def coordinator_plan(
    task: str,
    role_sequence: list[str],
    assignments: dict[str, str],
) -> list[dict[str, str]]:
    """Build a bounded coordinator plan without invoking an AI provider."""
    if not task.strip():
        raise ValueError("Task is required")
    if not role_sequence:
        raise ValueError("At least one role is required")
    plan = []
    for role in role_sequence:
        canonical = _canonical_role(role)
        model = assignments.get(canonical, "").strip()
        if not model:
            raise ValueError(f"No model assigned to role: {canonical}")
        plan.append({"role": canonical, "model": model, "task": task.strip()})
    return plan
