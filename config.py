import os
from dotenv import load_dotenv

# Load environment variables from .env if it exists
load_dotenv()

# Paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = "/home/iamdasun/SLIIT/Research/code-clone-generation"
INPUT_FILE = os.path.join(DATA_DIR, "codenet_filtered.parquet")
OUTPUT_DIR = os.path.join(DATA_DIR, "output")
ARTIFACTS_DIR = os.path.join(DATA_DIR, "artifacts")
GDRIVE_DATASET_URL = os.getenv("GDRIVE_DATASET_URL", "")

# Models
BACKEND_TYPE = os.getenv("BACKEND_TYPE", "ollama")

# Ollama Config
OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "deepseek-coder:6.7b")

# Legacy or Shared
MODEL_NAME = OLLAMA_MODEL # Defaulting to OLLAMA for backward compat if needed

# Pipeline Settings
LANGUAGES = [lang.strip() for lang in os.getenv("LANGUAGES", "Java,C,C++,Python").split(",")]
CLONE_TYPES = [ct.strip() for ct in os.getenv("CLONE_TYPES", "TYPE_1,TYPE_2,TYPE_3,TYPE_4,NON_CLONE_EASY,NON_CLONE_HARD").split(",")]
MAX_WORKERS = int(os.getenv("MAX_WORKERS", "4"))

# Map CodeNet language strings to standard ones if needed
LANGUAGE_MAP = {
    "Java": "Java",
    "C": "C",
    "C++": "CPP",
    "Python": "Python"
}

# Clone Generation
CLONES_PER_TYPE_DEFAULT = int(os.getenv("CLONES_PER_TYPE", "1"))

def get_clones_per_type(clone_type):
    """
    Returns the number of clones to generate for a specific type.
    Looks for environment variables like TYPE_1_COUNT, TYPE_2_COUNT, etc.
    If not found, falls back to CLONES_PER_TYPE_DEFAULT.
    """
    env_key = f"{clone_type}_COUNT"
    return int(os.getenv(env_key, str(CLONES_PER_TYPE_DEFAULT)))

SIMILARITY_THRESHOLD_TYPE_3 = float(os.getenv("SIMILARITY_THRESHOLD_TYPE_3", "0.70"))
MAX_REPAIR_ATTEMPTS = int(os.getenv("MAX_REPAIR_ATTEMPTS", "3"))
MAX_SAMPLES_PER_LANGUAGE = int(os.getenv("MAX_SAMPLES_PER_LANGUAGE", "10"))

# Compilers / Runtimes
TIMEOUT_SECONDS = 5
COMPILER_TIMEOUT_SECONDS = 30

COMMANDS = {
    "Java": {
        "compile": "javac {src}",
        "run": "java -cp {cp} Main"
    },
    "C": {
        "compile": "gcc {src} -o {exe}",
        "run": "{exe}"
    },
    "C++": {
        "compile": "g++ {src} -o {exe}",
        "run": "{exe}"
    },
    "Python": {
        "compile": None,
        "run": "python3 {src}"
    }
}
