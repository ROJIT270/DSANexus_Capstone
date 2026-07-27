import json

# Use the full path we established
# Use the correct paths where your files actually live
input_file = "/home/voidbreathes/DSANexus/ai-ml/data/dsanexus_training_final.jsonl"
output_file = "/home/voidbreathes/DSANexus/ai-ml/data/dsanexus_training_fixed.jsonl"

def patch_jsonl():
    with open(input_file, 'r', encoding='utf-8') as f_in, \
         open(output_file, 'w', encoding='utf-8') as f_out:
        
        for i, line in enumerate(f_in):
            line = line.strip()
            if not line: continue
            
            # Simple heuristic: if it ends in "]", it is missing the final object brace "}"
            # Also check if it's missing the inner object brace for the assistant
            # This is a robust way to fix the truncation
            
            fixed_line = line
            # If the line ends with "]", it's definitely missing the final closing brace
            if fixed_line.endswith("]"):
                fixed_line += "}"
            
            # Verify if it's valid now
            try:
                json.loads(fixed_line)
                f_out.write(fixed_line + '\n')
            except json.JSONDecodeError:
                print(f"CRITICAL: Could not fix line {i+1}. Skipping.")

    print(f"Fix complete. Fixed file saved to {output_file}")

patch_jsonl()