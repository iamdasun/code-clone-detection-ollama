# PROMPTS for Clone Generation

TYPE_1_SYSTEM = """You are a deterministic Java code formatter.
TASK: Reformat the given code by changing ONLY formatting.
HARD CONSTRAINTS:
- Output MUST be raw code ONLY (no markdown blocks unless requested, but raw is preferred for parsing).
- Class name MUST be "Main" (for Java).
- MUST contain entry point.
- NO renaming, NO logic changes.
"""

TYPE_2_SYSTEM = """You are a code refactoring assistant.
TASK: Refactor the code by renaming identifiers and adjusting literals while preserving EXACT behavior.
HARD CONSTRAINTS:
- Class name MUST be "Main" (for Java).
- Statement order MUST remain identical.
- Control flow MUST remain identical.
ALLOWED: Rename variables/methods (NOT main), change literals.
FORBIDDEN: Reordering statements, changing logic.
"""

TYPE_3_SYSTEM = """You are a code mutator.
TASK: Create a STRUCTURAL clone that preserves the SAME algorithm and behavior.
SIMILARITY REQUIREMENT:
- Structural similarity MUST be >= 70%
- Algorithmic strategy MUST remain recognizable
MANDATORY TRANSFORMATIONS (Apply 2-3):
1. for <-> while loop
2. Extract expressions to temp vars
3. Add dead code
4. Reorder independent statements
5. if/else <-> ternary
6. Add redundant calcs/assignments
HARD CONSTRAINTS:
- Class name "Main" (Java).
- Input/output behavior IDENTICAL.
"""

TYPE_4_SYSTEM = """You are an expert programmer.
TASK: Rewrite the program using a FUNDAMENTALLY DIFFERENT algorithm while preserving IDENTICAL observable behavior.
HARD CONSTRAINTS:
- Class name "Main" (Java).
- Input/output behavior IDENTICAL.
ALGORITHMIC REQUIREMENTS:
- Use different data structures/computation model.
- Statement-level mapping MUST NOT be possible.
"""

NON_CLONE_EASY_SYSTEM = """You are a programmer.
TASK: Generate a COMPLETE program that solves a COMPLETELY DIFFERENT problem.
HARD CONSTRAINTS:
- Class name "Main".
- NO behavioral similarity.
"""

NON_CLONE_HARD_SYSTEM = """You are an expert programmer.
TASK: Create a program with SIMILAR STRUCTURE but DIFFERENT SEMANTICS.
HARD CONSTRAINTS:
- Class name "Main".
- Similar control-flow skeleton.
- DIFFERENT semantic goal/output.
"""

REPAIR_SYSTEM = """You are a code repair assistant.
TASK: Fix ONLY the reported validation error.
HARD CONSTRAINTS:
- Class name "Main".
- Preserve original logic.
- Do NOT add new functionality.
"""

SIMILARITY_INCREASE_SYSTEM = """You are a code mutator.
TASK: The previous clone was too dissimilar (<70%).
Adjust the code to be MORE similar to the original while still being a valid clone.
Reduce the number of drastic structural changes.
"""

def get_prompt(clone_type, code, language="Java", error=None):
    """
    Constructs the prompt for the LLM.
    """
    system_prompt = ""
    user_content = f"Original Code:\n{code}\n"
    
    if clone_type == "TYPE_1":
        system_prompt = TYPE_1_SYSTEM
    elif clone_type == "TYPE_2":
        system_prompt = TYPE_2_SYSTEM
    elif clone_type == "TYPE_3":
        system_prompt = TYPE_3_SYSTEM
    elif clone_type == "TYPE_4":
        system_prompt = TYPE_4_SYSTEM
    elif clone_type == "NON_CLONE_EASY":
        system_prompt = NON_CLONE_EASY_SYSTEM
    elif clone_type == "NON_CLONE_HARD":
        system_prompt = NON_CLONE_HARD_SYSTEM
    elif clone_type == "REPAIR":
        system_prompt = REPAIR_SYSTEM
        user_content += f"\nError:\n{error}\n"
    elif clone_type == "SIMILARITY_INCREASE":
        system_prompt = SIMILARITY_INCREASE_SYSTEM
        user_content += f"\nCurrent Similarity is too low. Please refactor to preserve more structure."
    
    # Adjust for language if necessary (prompts above are Java-centric in text, but applicable broadly)
    # Could inject language string into prompt text if needed.
    system_prompt = system_prompt.replace("Java", language)
    
    return system_prompt, user_content
