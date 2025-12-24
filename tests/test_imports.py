import sys
import os

# Add project root to sys.path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

print("Testing imports...")
try:
    import config
    from pipeline.data_loader import DataLoader
    from pipeline.generator import CloneGenerator
    from pipeline.static_validator import StaticValidator
    from pipeline.dynamic_validator import DynamicValidator
    from pipeline.repair import RepairAgent
    from pipeline.storage import ResultsStorage
    from utils import prompts
    print("Imports Successful!")
except ImportError as e:
    print(f"Import Error: {e}")
    sys.exit(1)
except Exception as e:
    print(f"Error: {e}")
    sys.exit(1)
