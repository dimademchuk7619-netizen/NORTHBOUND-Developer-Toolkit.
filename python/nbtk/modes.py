"""Intelligence strategies; they do not change model capabilities."""
MODES={
"INSTANT":{"request_budget":1,"iterations":1,"analysis":"single-pass"},
"THINKING":{"request_budget":2,"iterations":2,"analysis":"review"},
"DEEP THINKING":{"request_budget":4,"iterations":3,"analysis":"multi-pass"},
"EXPERT":{"request_budget":6,"iterations":4,"analysis":"expert-review"},
"MAX":{"request_budget":10,"iterations":6,"analysis":"maximum-pass"},
"AAA PRODUCTION":{"request_budget":16,"iterations":8,"analysis":"production-review"}}
def mode_strategy(mode:str)->dict[str,object]:
    if mode not in MODES: raise ValueError(f"Unknown mode: {mode}")
    return dict(MODES[mode])
