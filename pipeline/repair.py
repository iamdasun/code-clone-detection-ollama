import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config
from pipeline.generator import CloneGenerator

class RepairAgent:
    def __init__(self, generator: CloneGenerator):
        self.generator = generator

    def repair(self, code, clone_type, language, error_message, similarity_feedback=None):
        """
        Attempts to repair the code based on error message or similarity feedback.
        Returns (repaired_code: str)
        """
        # Determine strictness or strategy based on error type?
        # For now, blindly feed the error to the prompt.
        
        # We reuse the generator's generate_clone method but pass the error.
        # generate_clone calls prompts.get_prompt which handles REPAIR and SIMILARITY_INCREASE types.
        
        target_type = "REPAIR" if error_message else "SIMILARITY_INCREASE"
        feedback = error_message if error_message else similarity_feedback
        
        print(f"Repairing... ({target_type})")
        repaired_code = self.generator.generate_clone(
            code=code,
            clone_type=target_type,
            language=language,
            validation_error=feedback if target_type == "REPAIR" else None,
            similarity_feedback=feedback if target_type == "SIMILARITY_INCREASE" else None
        )
        
        return repaired_code
