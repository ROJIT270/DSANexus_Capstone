import os
import re
import json
from datasets import load_dataset

def main():
    print("[INFO] Loading llamafactory/OpenThoughts-114k...")
    try:
        dataset = load_dataset("llamafactory/OpenThoughts-114k", split="train")
    except Exception as e:
        print(f"[ERROR] Failed to load dataset: {e}")
        return

    # Diagnostic block to print the true structural keys of the row to the terminal
    print("\n[DIAGNOSTIC] Inspecting the dataset schema...")
    first_row = dataset[0]
    print(f"Available keys in row schema: {list(first_row.keys())}")
    
    # Flexible regular expression patterns to match concepts regardless of whitespace variations
    search_keywords = re.compile(
        r"(binary\s*search|linear\s*search|interpolation\s*search|exponential\s*search|"
        r"ternary\s*search|divide\s*and\s*conquer|loop\s*invariant|boundary\s*condition|"
        r"pointer\s*update|array\s*index|mid\s*point|midpoint|index\s*calculation|worst\s*case|big\s*o)",
        re.IGNORECASE
    )

    output_dir = "ai-ml/data"
    output_file = os.path.join(output_dir, "searching_reasoning_train.jsonl")
    os.makedirs(output_dir, exist_ok=True)

    print("\n[INFO] Filtering rows using column-agnostic serialization...")
    
    saved_count = 0
    discarded_len_count = 0

    with open(output_file, "w", encoding="utf-8") as f:
        for row in dataset:
            # Serialize the entire row dictionary to ensure keyword tracking across all potential fields
            row_text = json.dumps(row)
            
            # Scan the entire record for algorithm markers
            if bool(search_keywords.search(row_text)):
                # Context limit optimization gate to protect the RTX 3050 from VRAM allocation crashes.
                # ~9000 characters approximates the 2048 token training boundary ceiling.
                if len(row_text) > 9000:
                    discarded_len_count += 1
                    continue
                
                # Save the complete matched record block
                f.write(row_text + "\n")
                saved_count += 1

    print("\n====== EXTRACTION METRICS ======")
    print(f"Target Destination: {output_file}")
    print(f"Successfully Filtered Rows: {saved_count}")
    print(f"Skipped Due to Context Constraints (>2048 tokens): {discarded_len_count}")
    print("================================\n")

if __name__ == "__main__":
    main()