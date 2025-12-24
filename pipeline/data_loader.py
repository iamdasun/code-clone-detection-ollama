import pandas as pd
import os
import sys

# Add parent directory to path to allow imports from config
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

class DataLoader:
    def __init__(self, parquet_path=config.INPUT_FILE):
        self.parquet_path = parquet_path

    def load_data(self, languages=None, max_samples=10):
        """
        Loads the CodeNet parquet file and applies filtering efficiently.
        Iteratively reads row groups and stops once targets are reached.
        """
        if not os.path.exists(self.parquet_path):
            raise FileNotFoundError(f"Input file not found: {self.parquet_path}")

        print(f"Loading and filtering data from {self.parquet_path}...")
        
        import pyarrow.parquet as pq
        from tqdm import tqdm
        
        # Columns we actually need
        columns = ['submission_id', 'language', 'source_code', 'status', 'sample_input', 'sample_output']
        target_languages = languages or config.LANGUAGES
        
        pf = pq.ParquetFile(self.parquet_path)
        
        all_samples = []
        counts = {lang: 0 for lang in target_languages}
        
        def is_done():
            return all(counts[lang] >= max_samples for lang in target_languages)

        with tqdm(total=pf.num_row_groups, desc="Scanning Parquet Groups") as pbar:
            for i in range(pf.num_row_groups):
                if is_done():
                    print("\n[+] Target sample counts reached for all languages. Stopping load.")
                    break
                
                # Read row group, but only necessary columns
                group_df = pf.read_row_group(i, columns=columns).to_pandas()
                
                # Filter for Accepted status
                if 'status' in group_df.columns:
                    group_df = group_df[group_df['status'] == 'Accepted']
                
                # Filter for languages we care about
                if 'language' in group_df.columns:
                    # Filter group to only include target languages that still need samples
                    needed_langs = [l for l in target_languages if counts[l] < max_samples]
                    filtered_group = group_df[group_df['language'].isin(needed_langs)]
                    
                    for lang in needed_langs:
                        lang_samples = filtered_group[filtered_group['language'] == lang]
                        needed_count = max_samples - counts[lang]
                        
                        if not lang_samples.empty:
                            take = lang_samples.head(needed_count)
                            all_samples.append(take)
                            counts[lang] += len(take)
                
                pbar.update(1)
        
        if not all_samples:
             return pd.DataFrame(columns=columns)

        df = pd.concat(all_samples).reset_index(drop=True)
        
        print("\nSamples collected per language:")
        for lang, count in counts.items():
            print(f"  - {lang}: {count}")
            
        print(f"Total samples to process: {len(df)}")
        return df

if __name__ == "__main__":
    loader = DataLoader()
    try:
        df = loader.load_data()
        print(df.head())
    except Exception as e:
        print(f"Error: {e}")
