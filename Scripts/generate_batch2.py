import json
import random

def generate_varied_batch():
    # This is your "Knowledge Bank." 
    # Add more dictionaries here to increase variety!
    knowledge_bank = [
        {"user": "What is Linear Search?", "assistant": "Linear search is a fundamental algorithm that checks each element sequentially until the target is found. It operates in $O(n)$ time."},
        {"user": "Explain Sentinel Linear Search.", "assistant": "Sentinel Linear Search optimizes performance by placing the target at the array's end. This avoids the `i < n` check inside the loop, saving CPU cycles."},
        {"user": "Why use Linear Search for unsorted data?", "assistant": "Unsorted data doesn't support binary search without an $O(n \\log n)$ sort. Linear search works immediately in $O(n)$, making it faster for single lookups."},
        {"user": "What is the worst-case for Linear Search?", "assistant": "The worst-case occurs when the target is at the final position or not present, requiring $n$ comparisons: $O(n)$."},
        {"user": "Best-case complexity of Linear Search?", "assistant": "The best-case is $O(1)$, which happens if the target is located at the very first index of the array."},
        {"user": "Can Linear Search be used on a Linked List?", "assistant": "Yes, Linear Search is the standard approach for linked lists, performing at $O(n)$ time due to sequential pointer traversal."},
        {"user": "Is Linear Search space efficient?", "assistant": "Yes, it is an in-place algorithm that requires only $O(1)$ auxiliary space, as it does not need extra data structures."},
        {"user": "How does Linear Search compare to Binary Search?", "assistant": "Binary search requires sorted data ($O(n \\log n)$ to sort) but performs at $O(\\log n)$ per query. Linear search is $O(n)$ but works on unsorted data."}
    ]

    output_file = "batch2.jsonl"
    
    with open(output_file, 'w', encoding='utf-8') as f:
        for i in range(100):
            # Pick a random entry from our bank to ensure variety
            item = random.choice(knowledge_bank)
            
            entry = {
                "messages": [
                    {"role": "system", "content": "You are DSANexus, an academic and precise AI tutor specializing in Data Structures and Algorithms."},
                    {"role": "user", "content": item["user"]},
                    {"role": "assistant", "content": item["assistant"]}
                ]
            }
            f.write(json.dumps(entry) + '\n')
            
    print(f"Generated 100 entries with {len(knowledge_bank)} variations in {output_file}")

if __name__ == "__main__":
    generate_varied_batch()