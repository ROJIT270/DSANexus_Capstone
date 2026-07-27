import os
from pinecone import Pinecone
from sentence_transformers import SentenceTransformer
from openai import OpenAI

# 1. Configuration & Initialization
# We point the client to your local Ollama server instead of OpenAI
client = OpenAI(
    base_url='http://localhost:11434/v1',
    api_key='ollama' 
)

pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))
index = pc.Index("dsanexus-kb")
model = SentenceTransformer('all-MiniLM-L6-v2')

# Persistent chat history
chat_history = [
    {"role": "system", "content": "You are a knowledgeable assistant for Data Structures and Algorithms. Use the provided context to answer questions. If the answer isn't in the context, be honest."}
]

def get_context(query, top_k=3):
    """Retrieve top 3 chunks using cosine similarity."""
    query_vector = model.encode(query).tolist()
    results = index.query(vector=query_vector, top_k=top_k, include_metadata=True)
    
    # Extract text from matches
    contexts = [match['metadata']['text'] for match in results['matches']]
    return "\n\n---\n\n".join(contexts)

def chat():
    print("--- Local DSA RAG System Ready (Type 'quit' to exit) ---")
    while True:
        user_input = input("\nYou: ")
        if user_input.lower() in ["quit", "exit"]:
            break
        
        # 1. Retrieve Context
        context = get_context(user_input)
        
        # 2. Append User Input to History
        chat_history.append({"role": "user", "content": f"Context: {context}\n\nQuestion: {user_input}"})
        
        # 3. Generate response using local Llama 3.1
        response = client.chat.completions.create(
            model="llama3.1",
            messages=chat_history
        )
        
        answer = response.choices[0].message.content
        print(f"\nAI: {answer}")
        
        # 4. Save response to history
        chat_history.append({"role": "assistant", "content": answer})

if __name__ == "__main__":
    chat()
