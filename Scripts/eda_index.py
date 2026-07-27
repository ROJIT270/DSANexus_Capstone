from pinecone import Pinecone
import os
from dotenv import load_dotenv

# Load key from .env
load_dotenv()
pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))
index = pc.Index("dsanexus-kb")

def perform_eda():
    print("--- Pinecone Index EDA ---")
    
    # 1. Get Global Stats
    stats = index.describe_index_stats()
    print(f"Total Vector Count: {stats['total_vector_count']}")
    print(f"Dimension: {stats['dimension']}")
    print(f"Namespaces: {stats['namespaces']}")
    
    # 2. Sample Data Verification
    # Fetch a dummy vector (or query to see what comes back)
    # We query with a zero-vector just to get a sample of what's stored
    sample_query = index.query(
        vector=[0.0] * 384, 
        top_k=3, 
        include_metadata=True
    )
    
    print("\n--- Metadata Sample Check (Citations) ---")
    for i, match in enumerate(sample_query['matches']):
        meta = match['metadata']
        print(f"\n[Sample {i+1}]")
        print(f"Source: {meta.get('source', 'Unknown')}")
        print(f"Page: {meta.get('page', 'Unknown')}")
        print(f"Text Snippet: {meta.get('text', '')[:100]}...")

if __name__ == "__main__":
    perform_eda()