"""Domain prompts for Unreal C++, Blueprint and Blender Python."""
DOMAIN_PROMPTS={
"Unreal C++":"Analyze Unreal Engine C++ code. Respect UObject/UCLASS/UFUNCTION lifecycle, "
"reflection, includes, threading and gameplay ownership.",
"Blueprint":"Analyze Unreal Blueprint logic. Consider graph execution, event/tick costs, "
"references, replication and conversion to C++ when justified.",
"Blender Python":"Analyze Blender Python add-ons/scripts. Consider bpy context, mode, "
"operator undo, collections, depsgraph updates and Blender version compatibility."
}
def domain_prompt(domain:str,task:str)->str:
    if domain not in DOMAIN_PROMPTS: raise ValueError(f"Unknown domain: {domain}")
    return DOMAIN_PROMPTS[domain]+"\n\nTask:\n"+task
