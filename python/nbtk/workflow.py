"""Planning, coding, checking and fixing workflow stages."""
STAGES=("PLAN","CODE","CHECK","FIX")
PROMPTS={
"PLAN":"Create a bounded implementation plan. Identify files, risks and validation.",
"CODE":"Implement the approved plan. Output a patch preview only; do not execute commands.",
"CHECK":"Review the code for correctness, security, regressions and tests.",
"FIX":"Propose minimal fixes for the identified issues. Output patch preview only."}
def stage_prompt(stage:str,task:str)->str:
    if stage not in STAGES: raise ValueError(f"Unknown stage: {stage}")
    return PROMPTS[stage]+"\n\nTask:\n"+task
