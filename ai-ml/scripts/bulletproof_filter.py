import json
import re
import os

def execute_strict_filtration(input_path):
    base_dir = os.path.dirname(input_path)
    
    # Absolute path outputs
    dsa_out_path = os.path.join(base_dir, "core_searching_dsa.jsonl")
    math_out_path = os.path.join(base_dir, "general_math_reasoning.jsonl")
    purge_out_path = os.path.join(base_dir, "purged_noise.jsonl")

    metrics = {"processed": 0, "dsa": 0, "math": 0, "purged": 0, "corrupted": 0}

    # 1. Strict Compound DSA Patterns (Bans single-word traps like 'linear' or 'high')
    dsa_patterns = [
        r'\b(binary|linear|ternary|jump|exponential|interpolation)\s+search\b',
        r'\bsearch\s+insert\s+position\b',
        r'\b(time|space)\s+complexity\s+of\s+o\([a-z0-9^ )(\\]+\)',
        r'\b(low|high|mid)\s*=\s*\w+',               # Pointer initializations
        r'while\s+low\s*<=\s*high',                  # Binary search loop construct
        r'mid\s*=\s*low\s*\+\s*\(high\s*-\s*low\)',  # Midpoint calculation pattern
        r'\b(search\s+space|target\s+element|sorted\s+array)\b'
    ]
    dsa_regex = re.compile('|'.join(dsa_patterns), re.IGNORECASE)

    # 2. Advanced Math/Calculus Identifiers
    math_patterns = [
        r'\b(differentiable|derivative|integral|calculus|matrix|matrices|vector\s+space|geometry|algebraic|combinatorics|probability)\b',
        r'f\'*\(x\)',                       # Matches functional derivatives f(x), f'(x), f''(x)
        r'\\(frac|sqrt|cdot|int|alpha|beta|times|approx|neq|le|ge)\b'  # Standard LaTeX markup
    ]
    math_regex = re.compile('|'.join(math_patterns), re.IGNORECASE)

    # 3. Explicit Riddle/Puzzle Triggers
    purge_patterns = [
        r'\b(riddle|joke|puzzle|word\s+play|riddles)\b',
        r'\b(halfway\s+there|halfway\s+gone)\b'
    ]
    purge_regex = re.compile('|'.join(purge_patterns), re.IGNORECASE)

    if not os.path.exists(input_path):
        raise FileNotFoundError(f"Source file not found at: {input_path}")

    print(f"[!] Executing strict data separation on: {input_path}")

    with open(input_path, 'r', encoding='utf-8') as infile, \
         open(dsa_out_path, 'w', encoding='utf-8') as out_dsa, \
         open(math_out_path, 'w', encoding='utf-8') as out_math, \
         open(purge_out_path, 'w', encoding='utf-8') as out_purge:

        for line_num, line in enumerate(infile, 1):
            line_str = line.strip()
            if not line_str:
                continue

            metrics["processed"] += 1

            try:
                data_obj = json.loads(line_str)
                
                # LAYER 1: META-DATA AUDIT (Immediate routing based on structural keys)
                domain_meta = str(data_obj.get("domain", "")).lower()
                source_meta = str(data_obj.get("source", "")).lower()
                
                if "puzzle" in domain_meta or "riddle" in source_meta:
                    out_purge.write(json.dumps(data_obj, ensure_ascii=False) + "\n")
                    metrics["purged"] += 1
                    continue

                # Consolidate internal text streams
                text_corpus = ""
                for msg in data_obj.get("messages", []):
                    text_corpus += " " + msg.get("content", "")
                
                # LAYER 2: CASCADE MATCHING
                # Check for verbal riddles missed by metadata
                if purge_regex.search(text_corpus):
                    out_purge.write(json.dumps(data_obj, ensure_ascii=False) + "\n")
                    metrics["purged"] += 1
                    
                # Check for strict searching DSA criteria
                elif dsa_regex.search(text_corpus):
                    # Internal secondary check: Ensure calculus functions didn't cheat the system
                    if "differentiable" in text_corpus.lower() or "f''(" in text_corpus.lower():
                        out_math.write(json.dumps(data_obj, ensure_ascii=False) + "\n")
                        metrics["math"] += 1
                    else:
                        out_dsa.write(json.dumps(data_obj, ensure_ascii=False) + "\n")
                        metrics["dsa"] += 1
                        
                # Check for math hallmarks
                elif math_regex.search(text_corpus):
                    out_math.write(json.dumps(data_obj, ensure_ascii=False) + "\n")
                    metrics["math"] += 1
                    
                # Default safety routing for non-DSA text profiles
                else:
                    out_math.write(json.dumps(data_obj, ensure_ascii=False) + "\n")
                    metrics["math"] += 1

            except json.JSONDecodeError:
                metrics["corrupted"] += 1
                continue

    print("\n================ HARDENED SEPARATION REPORT ================")
    print(f"Total Lines Scanned:          {metrics['processed']}")
    print(f"Verified Searching DSA Rows:  {metrics['dsa']} -> [core_searching_dsa.jsonl]")
    print(f"Math Foundations Rows:        {metrics['math']} -> [general_math_reasoning.jsonl]")
    print(f"Purged Non-Scientific Noise:  {metrics['purged']} -> [purged_noise.jsonl]")
    print(f"Malformed Content Drops:      {metrics['corrupted']}")
    print("============================================================")

if __name__ == "__main__":
    target = "/home/voidbreathes/DSANexus/ai-ml/data/searching_reasoning_train.jsonl"
    execute_strict_filtration(target)