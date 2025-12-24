import requests
import json
import time
import re
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config
from utils import prompts
from utils.code_utils import sanitize_code_from_model
from pipeline.backends import OllamaBackend

class CloneGenerator:
    def __init__(self):
        self.backend_type = config.BACKEND_TYPE
        if self.backend_type == "ollama":
            self.backend = OllamaBackend(config.OLLAMA_HOST, config.OLLAMA_MODEL)
        else:
            # Fallback or other backends could be added here
            self.backend = OllamaBackend(config.OLLAMA_HOST, config.OLLAMA_MODEL)

    def generate_clone(self, code, clone_type, language="Java", validation_error=None, similarity_feedback=None):
        """
        Generates a code clone using Ollama.
        """
        prompt_type = clone_type
        # If we have specific feedback (repair or similarity), override the type logic locally for prompt generation
        # or handle it within prompts.py. A simple approach is to pass the 'logic' type to prompts.py
        
        system_prompt, user_content = prompts.get_prompt(prompt_type, code, language, validation_error)
        
        temperature = 0.2 if clone_type in ["TYPE_1", "TYPE_2"] else 0.7
        
        try:
            raw_output = self.backend.generate(system_prompt, user_content, temperature)
            return sanitize_code_from_model(raw_output, language)
        except Exception as e:
            print(f"Error generating clone via {self.backend_type}: {e}")
            return None

    # Removed _clean_output as it's replaced by sanitize_code_from_model

if __name__ == "__main__":
    # Test
    gen = CloneGenerator()
    code = "public class Main { public static void main(String[] args) { System.out.println(\"Hello\"); } }"
    print("Generating Type 1...")
    res = gen.generate_clone(code, "TYPE_1", "Java")
    print("Result:\n", res)
