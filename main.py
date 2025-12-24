import sys
import os
import pandas as pd
import time
from tqdm import tqdm

import config
from pipeline.data_loader import DataLoader
from pipeline.generator import CloneGenerator
from pipeline.static_validator import StaticValidator
from pipeline.dynamic_validator import DynamicValidator
from pipeline.repair import RepairAgent
from pipeline.storage import ResultsStorage
from utils.code_utils import log, quick_check_code_quality
from utils.system_utils import check_and_install_dependencies
from utils.data_utils import download_from_gdrive
from colorama import Fore
from concurrent.futures import ThreadPoolExecutor, as_completed

def init_components():
    log("Initializing Pipeline...", Fore.CYAN)
    
    # Init components
    generator = CloneGenerator()
    static_validator = StaticValidator()
    dynamic_validator = DynamicValidator()
    repair_agent = RepairAgent(generator)
    storage = ResultsStorage()
    
    return generator, static_validator, dynamic_validator, repair_agent, storage

def process_sample(row, generator, static_validator, dynamic_validator, repair_agent, storage, group_id):
    language = row.get('language', 'Java')
    original_code = row.get('source_code', '')
    original_id = row.get('submission_id', 'unknown')
    
    # Extract test cases
    sample_input = row.get('sample_input', '')
    sample_output = row.get('sample_output', '')
    test_cases = []
    if sample_input and sample_output:
        test_cases.append({"input": sample_input, "output": sample_output})
    
    if not original_code:
        return

    for clone_type in config.CLONE_TYPES:
        num_clones = config.get_clones_per_type(clone_type)
        for iteration in range(num_clones):
            # Define descriptive label
            if num_clones > 1:
                clone_label = f"{clone_type}_{chr(65 + iteration)}"
            else:
                clone_label = clone_type

            # 1. Generate
            generated_code = generator.generate_clone(original_code, clone_type, language)
            if not generated_code:
                log(f"  [!] Failed to generate {clone_label} for {original_id}", Fore.RED)
                continue

            # Initial Quality Check
            is_good, reason = quick_check_code_quality(generated_code, language)
            if not is_good:
                log(f"  [-] Initial quality check failed for {clone_label}: {reason}", Fore.YELLOW)

            attempts = 0
            validated = False
            validation_msg = ""
            current_code = generated_code
            
            while attempts < config.MAX_REPAIR_ATTEMPTS:
                # 2. Static Validation
                is_valid_static = False
                static_msg = ""
                
                if clone_type == "TYPE_1":
                    is_valid_static = static_validator.validate_type_1(original_code, current_code, language)
                elif clone_type == "TYPE_2":
                    is_valid_static = static_validator.validate_type_2(original_code, current_code, language)
                elif clone_type == "TYPE_3":
                    is_valid_static = static_validator.validate_type_3(original_code, current_code, language, config.SIMILARITY_THRESHOLD_TYPE_3)
                    if not is_valid_static: static_msg = "Similarity too low"
                else: 
                     is_valid_static = True

                # 3. Dynamic Validation
                if is_valid_static or clone_type in ["TYPE_4", "NON_CLONE_EASY", "NON_CLONE_HARD"]:
                    if static_msg == "Similarity too low":
                         current_code = repair_agent.repair(current_code, clone_type, language, None, "Similarity too low")
                         attempts += 1
                         continue

                    success, error = dynamic_validator.validate(current_code, language, test_cases)
                    if success:
                        validated = True
                        log(f"  [+] {clone_label} ({group_id}) validated successfully!", Fore.GREEN)
                        break
                    else:
                        current_code = repair_agent.repair(current_code, clone_type, language, error)
                        validation_msg = error
                        attempts += 1
                else:
                    validation_msg = "Static Validation Failed"
                    break

            # 4. Store Result
            storage.add_result({
                "group_id": group_id,
                "clone_label": clone_label,
                "original_id": original_id,
                "original_code": original_code,
                "language": language,
                "clone_type": clone_type,
                "cloned_code": current_code,
                "validated": validated,
                "validation_msg": validation_msg,
                "model": config.MODEL_NAME,
                "iteration": iteration
            })

def main():
    # Check for system dependencies (compilers)
    check_and_install_dependencies()

    # Check for input dataset
    if not os.path.exists(config.INPUT_FILE):
        log(f"Dataset not found at {config.INPUT_FILE}. Checking for GDrive URL...", Fore.YELLOW)
        if config.GDRIVE_DATASET_URL:
            success = download_from_gdrive(config.GDRIVE_DATASET_URL, config.INPUT_FILE)
            if not success:
                log("Failed to download dataset. Exiting.", Fore.RED)
                return
        else:
            log("No GDRIVE_DATASET_URL provided and local file missing. Exiting.", Fore.RED)
            return

    # Init components
    generator, static_validator, dynamic_validator, repair_agent, storage = init_components()
            
    # Load Data
    loader = DataLoader() 
    try:
        df_to_process = loader.load_data(languages=config.LANGUAGES, max_samples=config.MAX_SAMPLES_PER_LANGUAGE)
    except FileNotFoundError:
        print(f"Dataset not found at {config.INPUT_FILE}. Please ensure it exists.")
        return

    if df_to_process.empty:
        log("No samples found matching criteria.", Fore.YELLOW)
        return
    
    log(f"Processing {len(df_to_process)} total samples...", Fore.CYAN)
    
    num_workers = config.MAX_WORKERS
    
    log(f"Starting Parallel Clone Generation Loop with {num_workers} workers...", Fore.GREEN)
    
    with ThreadPoolExecutor(max_workers=num_workers) as executor:
        futures = []
        for i, (index, row) in enumerate(df_to_process.iterrows()):
            group_id = f"G{i+1}"
            futures.append(executor.submit(
                process_sample, 
                row, 
                generator, 
                static_validator, 
                dynamic_validator, 
                repair_agent, 
                storage,
                group_id
            ))
            
        # Use tqdm to track completed tasks
        for _ in tqdm(as_completed(futures), total=len(futures)):
            pass
            
    storage.close()
    log("Pipeline Finished.", Fore.CYAN)

if __name__ == "__main__":
    main()
