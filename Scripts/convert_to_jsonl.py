import json

def convert_line_by_line():
    input_path = "/home/voidbreathes/DSANexus/ai-ml/data/batch1.json"
    output_path = "/home/voidbreathes/DSANexus/ai-ml/data/batch1.jsonl"

    print(f"Processing line-by-line from: {input_path}")

    try:
        count = 0
        with open(input_path, 'r', encoding='utf-8') as f_in, \
             open(output_path, 'w', encoding='utf-8') as f_out:
            
            for line_num, line in enumerate(f_in, 1):
                clean_line = line.strip()
                
                # Skip empty lines
                if not clean_line:
                    continue
                
                # Handle potential trailing commas often found in JSON arrays
                if clean_line.endswith(','):
                    clean_line = clean_line[:-1]
                
                try:
                    # Validate the line as a JSON object
                    data = json.loads(clean_line)
                    # Write it back cleanly as JSONL
                    f_out.write(json.dumps(data) + '\n')
                    count += 1
                except json.JSONDecodeError:
                    # If it's a bracket that caused the error, skip it
                    if clean_line in ['[', ']']:
                        continue
                    print(f"Warning: Skipping malformed data on line {line_num}")
                    
        print(f"Success! {count} valid objects converted to: {output_path}")

    except Exception as e:
        print(f"A critical error occurred: {e}")

if __name__ == "__main__":
    convert_line_by_line()