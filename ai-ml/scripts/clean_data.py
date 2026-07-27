import json

input_file = "/home/voidbreathes/DSANexus/ai-ml/data/dsanexus_training_final.jsonl"
output_file = "/home/voidbreathes/DSANexus/ai-ml/data/dsanexus_training_clean.jsonl"

def fix_jsonl():
    fixed_data = []
    with open(input_file, 'r', encoding='utf-8') as f:
        # Check if the file is one giant list instead of lines
        content = f.read().strip()
        
        # If it's a list (starts with '['), load as list and save line-by-line
        if content.startswith("["):
            print("Detected JSON list format. Converting to JSONL...")
            data = json.loads(content)
            fixed_data = data
        else:
            # If it's meant to be JSONL, we try to load line by line
            print("Attempting to parse as JSONL...")
            lines = content.splitlines()
            for i, line in enumerate(lines):
                line = line.strip()
                if not line: continue
                # Remove trailing comma if it exists (common merge error)
                if line.endswith(","):
                    line = line[:-1]
                try:
                    fixed_data.append(json.loads(line))
                except json.JSONDecodeError:
                    print(f"Error on line {i+1}: {line}")
                    return

    # Write the cleaned data to a new file
    with open(output_file, 'w', encoding='utf-8') as f:
        for entry in fixed_data:
            f.write(json.dumps(entry) + '\n')
    
    print(f"Success! Cleaned data saved to {output_file}")

fix_jsonl()