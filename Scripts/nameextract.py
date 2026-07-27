import os
from dotenv import load_dotenv
from pinecone import Pinecone

load_dotenv()
pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))
index = pc.Index("dsanexus-kb")

# Query the index to get unique sources
# This assumes you have at least one record per file; fetching 1000 to be safe
results = index.query(vector=[0.1]*384, top_k=1000, include_metadata=True) 

sources = set()
for match in results['matches']:
    if 'source' in match['metadata']:
        sources.add(match['metadata']['source'])

print(f"Found {len(sources)} unique sources:\n")
for src in sorted(list(sources)):
    print(f"'{src}': 'NEW_CITATION_NAME',")
