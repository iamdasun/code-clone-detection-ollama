import pandas as pd
import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

import threading

class ResultsStorage:
    def __init__(self, output_dir=config.OUTPUT_DIR):
        self.output_dir = output_dir
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
        
        # Buffer results by clone_type: { "TYPE_1": [...], "TYPE_2": [...], ... }
        self.buffers = {}
        self.lock = threading.Lock()

    def add_result(self, result_dict):
        """
        result_dict structure includes 'clone_type' and 'language'
        """
        clone_type = result_dict.get("clone_type", "UNKNOWN")
        language = result_dict.get("language", "UNKNOWN")
        key = (clone_type, language)
        
        with self.lock:
            if key not in self.buffers:
                self.buffers[key] = []
            
            self.buffers[key].append(result_dict)

    def flush(self):
        """
        Saves each buffer to a specific file for its clone type and language.
        If the file exists, it appends the new results to it.
        """
        with self.lock:
            if not self.buffers:
                return
            
            for (clone_type, language), results in self.buffers.items():
                if not results:
                    continue
                
                file_path = os.path.join(self.output_dir, f"{clone_type}_{language}.parquet")
                new_df = pd.DataFrame(results)
                
                if os.path.exists(file_path):
                    # Read existing and append
                    try:
                        existing_df = pd.read_parquet(file_path)
                        df = pd.concat([existing_df, new_df], ignore_index=True)
                    except Exception as e:
                        print(f"Error reading existing parquet {file_path}: {e}")
                        df = new_df
                else:
                    df = new_df
                    
                df.to_parquet(file_path, index=False)
                print(f"Saved {len(new_df)} results to {clone_type}_{language}.parquet (Total: {len(df)})")
            
            # Clear all buffers after processing
            self.buffers = {}

    def close(self):
        self.flush()
