import json
import re
import os

def filter_jsonl_dataset(input_path):
    # Output file paths within the same directory architecture
    base_dir = os.path.dirname(input_path)
    core_dsa_path = os.path.join(base_dir, "core_searching_dsa.jsonl")
    math_base_path = os.path.join(base_dir, "general_math_reasoning.jsonl")
    purged_log_path = os.path.join(base_dir, "purged_noise.jsonl")

    # Counter metrics for the dataset audit
    stats = {
        "total_processed": 0,
        "core_dsa": 0,
        "math_reasoning": 0,
        "purged": 0,
        "corrupted_json": 0
    }

    # Compiled regular expressions for execution categorization
    dsa_keywords = re.compile(
        r'\b(search|binary|linear|ternary|jump|exponential|interpolation|array|pointer|index|low|high|mid|complexity|big-o|sorting|algorithm|searchinsert|complexity|indices)\b', 
        re.IGNORECASE
    )
    
    math_keywords = re.compile(
        r'\b(ball|balls|color|probability|combinatorics|permutation|combination|progression|algebra|equation|math|discrete|counting|geometry|vertex|edge|matrix)\b', 
        re.IGNORECASE
    )
    
    purge_keywords = re.compile(
        r'\b(riddle|joke|puzzle|word play|halfway there|halfway gone|riddles)\b', 
        re.IGNORECASE
    )

    if not os.path.exists(input_path):
        raise FileNotFoundError(f"The specified input path does not exist: {input_path}")

    print(f"Opening training corpus: {input_path}")
    
    # Open all file streams concurrently for execution streaming
    with open(input_path, 'r', encoding='utf-8') as infile, \
         open(core_dsa_path, 'w', encoding='utf-8') as out_dsa, \
         open(math_base_path, 'w', encoding='utf-8') as out_math, \
         open(purged_log_path, 'w', encoding='utf-8') as out_purge:
        
        for line_idx, line in enumerate(infile, 1):
            line_str = line.strip()
            if not line_str:
                continue
                
            stats["total_processed"] += 1
            
            try:
                # Direct parsing of the native JSON line object
                data_obj = json.loads(line_str)
                messages = data_obj.get("messages", [])
                
                # Consolidate interaction logs for exact keyword targeting
                user_content = ""
                assistant_content = ""
                
                for msg in messages:
                    role = msg.get("role")
                    content = msg.get("content", "")
                    if role == "user":
                        user_content += " " + content
                    elif role == "assistant":
                        assistant_content += " " + content
                
                combined_context = (user_content + assistant_content).lower()
                
                # Cascade logic matching
                if purge_keywords.search(combined_context) or ("halfway" in combined_context and "gone" in combined_context):
                    out_purge.write(json.dumps(data_obj, ensure_ascii=False) + "\n")
                    stats["purged"] += 1
                    
                elif dsa_keywords.search(combined_context):
                    out_dsa.write(json.dumps(data_obj, ensure_ascii=False) + "\n")
                    stats["core_dsa"] += 1
                    
                elif math_keywords.search(combined_context):
                    out_math.write(json.dumps(data_obj, ensure_ascii=False) + "\n")
                    stats["math_reasoning"] += 1
                    
                else:
                    # Fallback allocation to ensure potential edge cases are preserved in math tracking
                    out_math.write(json.dumps(data_obj, ensure_ascii=False) + "\n")
                    stats["math_reasoning"] += 1
                    
            except json.JSONDecodeError as e:
                print(f"Warning: Line {line_idx} contains malformed JSON text string. Skipping.")
                stats["corrupted_json"] += 1
                continue

    # Execution summary presentation
    print("\n================ PIPELINE DATA FILTRATION REPORT ================")
    print(f"Input Target File:          {input_path}")
    print(f"Total Parsed Lines:          {stats['total_processed']}")
    print(f"-> Core Searching DSA:      {stats['core_dsa']} written to {core_dsa_path}")
    print(f"-> Math Reasoning Base:     {stats['math_reasoning']} written to {math_base_path}")
    print(f"-> Purged Textual Noise:    {stats['purged']} written to {purged_log_path}")
    print(f"-> Corrupted JSON Rows:     {stats['corrupted_json']}")
    print("=================================================================")

if __name__ == "__main__":
    target_dataset = "/home/voidbreathes/DSANexus/ai-ml/data/searching_reasoning_train.jsonl"
    filter_jsonl_dataset(target_dataset)