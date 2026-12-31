"""Specialized NORTHBOUND multi-agent roles."""
ROLES=("Unreal Engine Engineer","Blender Specialist","C++ Developer","Python Developer",
"Blueprint Advisor","Environment Designer","Performance Engineer","Lighting Specialist",
"QA Engineer","Security Reviewer","Software Architect","Technical Director")
def agent_roles()->list[str]: return list(ROLES)
def assign_model(assignments:dict[str,str],role:str,model:str)->dict[str,str]:
    if role not in ROLES: raise ValueError(f"Unknown role: {role}")
    if not model.strip(): raise ValueError("Model is required")
    result=dict(assignments); result[role]=model.strip(); return result
