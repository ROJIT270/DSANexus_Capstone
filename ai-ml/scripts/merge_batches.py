import os
import random

def merge_datasets(source_dir, output_filename):
    # Ensure the output path points to the data directory
    output_path = os.path.join(source_dir, output_filename)
    
    # Generate list of batch files
    batch_files = [f"batch{i}.jsonl" for i in range(1, 11)]
    
    all_entries = []
    
    print(f"Reading files from: {source_dir}")
    
    for filename in batch_files:
        file_path = os.path.join(source_dir, filename)
        
        if os.path.exists(file_path):
            with open(file_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()
                all_entries.extend(lines)
                print(f"Successfully loaded {len(lines)} entries from {filename}")
        else:
            print(f"Warning: {filename} NOT FOUND in {source_dir}")

    if not all_entries:
        print("No data found to merge. Check your folder paths.")
        return

    # Shuffle the entries
    random.shuffle(all_entries)
    
    # Write to final file
    with open(output_path, 'w', encoding='utf-8') as f:
        f.writelines(all_entries)
        
    print("-" * 30)
    print(f"Process Complete.")
    print(f"Total entries consolidated: {len(all_entries)}")
    print(f"Final dataset saved at: {output_path}")

if __name__ == "__main__":
    # Get the directory where this script is located
    script_dir = os.path.dirname(os.path.abspath(__file__))
    
    # Go UP one level from 'scripts' to 'ai-ml', then into 'data'
    target_directory = os.path.abspath(os.path.join(script_dir, "..", "data"))
    
    merge_datasets(target_directory, "dsanexus_training_final.jsonl")