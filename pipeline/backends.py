import abc
import ollama

class LLMBackend(abc.ABC):
    @abc.abstractmethod
    def generate(self, system_prompt: str, user_prompt: str, temperature: float = 0.7) -> str:
        pass

class OllamaBackend(LLMBackend):
    def __init__(self, host: str, model: str):
        self.model = model
        self.client = ollama.Client(host=host)

    def generate(self, system_prompt: str, user_prompt: str, temperature: float = 0.7) -> str:
        try:
            response = self.client.generate(
                model=self.model,
                system=system_prompt,
                prompt=user_prompt,
                stream=False,
                options={
                    "temperature": temperature,
                    "stop": ["```\n", "<|EOT|>"]
                }
            )
            return response.get("response", "").strip()
        except Exception as e:
            print(f"Ollama Library Error: {e}")
            return ""
