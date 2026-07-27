import os
from dotenv import load_dotenv
from pinecone import Pinecone
from sentence_transformers import SentenceTransformer

# Load environment variables
load_dotenv()

# 1. Initialize Pinecone
api_key = os.getenv("PINECONE_API_KEY")
if not api_key:
    print("CRITICAL: PINECONE_API_KEY not found in .env")
    exit(1)

pc = Pinecone(api_key=api_key)
index_name = "dsanexus-kb"

try:
    index = pc.Index(index_name)
    print(f"Successfully connected to index: {index_name}")
except Exception as e:
    print(f"Error connecting to index: {e}")
    exit(1)

# 2. Check Index Statistics
stats = index.describe_index_stats()
print("\n--- PINECONE INDEX STATS ---")
print(f"Total Vector Count: {stats.get('total_vector_count', 'Unknown')}")
print(f"Dimension: {stats.get('dimension', 'Unknown')}")
print("----------------------------\n")

# 3. Initialize Embedder to test specific queries
print("Loading embedder for inspection query...")
embedder = SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')

# Test queries that previously gave weird or mixed-up results
test_queries = [
    "0/1 Knapsack problem recurrence relation",
    "Coin change problem dynamic programming",
    "Cuckoo Hashing worst case lookup"
]

for q in test_queries:
    print(f"\n==========================================")
    print(f"TEST QUERY: '{q}'")
    print(f"==========================================")
    
    query_vec = embedder.encode(q).tolist()
    results = index.query(vector=query_vec, top_k=2, include_metadata=True)
    
    if not results['matches']:
        print("No matches found in database for this query.")
        continue
        
    for i, match in enumerate(results['matches']):
        metadata = match.metadata or {}
        print(f"\n[Match {i+1}]")
        print(f"  - ID: {match.id}")
        print(f"  - Vector Score: {match.score:.4f}")
        print(f"  - Source File: {metadata.get('source', 'Unknown')}")
        print(f"  - Page Number: {metadata.get('page', 'N/A')}")
        print(f"  - Stored Text Snippet:\n")
        print(f"    {metadata.get('text', 'No text field found!')[:400]}...")  # Prints first 400 chars
        print("-" * 50)
