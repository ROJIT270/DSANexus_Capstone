import os
import sys
import warnings
import logging
import re
from collections import defaultdict, deque
from dotenv import load_dotenv
from groq import Groq
from citations import CITATIONS, get_citation  # Master citation map and lookup import

# 1. SETUP & IMPORTS
warnings.filterwarnings("ignore", category=FutureWarning)
logging.getLogger("transformers").setLevel(logging.ERROR)

# Load Environment Variables
if not load_dotenv():
    print("WARNING: .env file not found. Check your file path.")

# Initialize Groq Client
groq_api_key = os.getenv("GROQ_API_KEY")
client = Groq(api_key=groq_api_key) if groq_api_key else None
if not client:
    print("CRITICAL: Groq API Key missing in .env")

# Multi-Chat Session Rolling Memory (Maintains conversation history with a minimal space footprint via deque window)
chat_sessions = defaultdict(lambda: deque(maxlen=6))

# Try importing libraries
try:
    import torch
    from unsloth import FastLanguageModel
    from pinecone import Pinecone
    from sentence_transformers import SentenceTransformer, CrossEncoder
except ImportError as e:
    print(f"CRITICAL ERROR: A required library is missing.\n{e}")
    sys.exit(1)

# CUDA Check
if not torch.cuda.is_available():
    print("CRITICAL ERROR: CUDA is not available. Unsloth requires a GPU.")
    sys.exit(1)

# Initialize Services
print("Initializing Pinecone...")
pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))
index = pc.Index("dsanexus-kb")

print("Loading Embedder...")
embedder = SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')

print("Loading Cross-Encoder Re-ranker...")
# Sigmoid activation normalizes raw scores to a 0.0 - 1.0 probability range
reranker = CrossEncoder("BAAI/bge-reranker-base", max_length=512, activation_fn=torch.nn.Sigmoid())

print("Loading Local LLM (Unsloth from Hugging Face)...")
try:
    model, tokenizer = FastLanguageModel.from_pretrained(
        model_name="VoidBreathes/dsanexus-llama-finetuned",
        max_seq_length=2048,
        load_in_4bit=True,
    )
    FastLanguageModel.for_inference(model)
except Exception as e:
    print(f"Error loading Model: {e}")
    sys.exit(1)

print("--- SYSTEM INITIALIZED AND READY ---")

# 2. CORE LOGIC FUNCTIONS

def resolve_citation(raw_source: str) -> str:
    """
    Resolve a Pinecone metadata 'source' value into a clean citation string.

    Your ingestion pipeline stores the 'source' field as an ALREADY-FORMATTED
    citation (e.g. "Trevisan, L. (2001). CS170: Efficient Algorithms and
    Intractable Problems"), not a raw filename. Previous versions of this
    function tried to match that polished string against the raw .pdf
    filenames used as CITATIONS dict keys, which can never succeed - hence
    everything fell back to "Academic Source Material".

    Logic:
      1. If raw_source looks like a formatted citation already (no .pdf
          extension, contains a comma or a 4-digit year in parentheses),
          trust it as-is.
      2. Otherwise, treat it as a raw filename and look it up in CITATIONS
          (exact match first, then fuzzy substring match, then get_citation()).
    """
    if not raw_source:
        return "Academic Source Material"

    looks_like_filename = raw_source.lower().endswith(('.pdf', '.txt', '.docx', '.md'))
    looks_like_citation = bool(re.search(r'\(\d{4}\)', raw_source)) or ',' in raw_source

    if looks_like_citation and not looks_like_filename:
        return raw_source.strip()

    # Fallback path: raw_source is (or resembles) a raw filename
    key_guess = raw_source.lower().strip()

    if key_guess in CITATIONS:
        return CITATIONS[key_guess]

    for key, title in CITATIONS.items():
        if key.lower() in key_guess or key_guess in key.lower():
            return title

    return get_citation(key_guess)


def extract_page(metadata: dict, text_content: str) -> str:
    """
    Pull a page number from metadata first, then fall back to scanning the
    ENTIRE text chunk (not just the first few lines) for a standalone
    numeric line, since page numbers can appear embedded anywhere in the
    chunk depending on how the PDF was parsed.
    """
    # 1. Direct metadata keys
    for k in ('page', 'page_number', 'page_num', 'pagenumber'):
        v = metadata.get(k)
        if v not in (None, ''):
            return str(v)

    # 2. Nested loc.pageNumber style metadata
    loc = metadata.get('loc')
    if isinstance(loc, dict) and loc.get('pageNumber') not in (None, ''):
        return str(loc['pageNumber'])

    # 3. Any other metadata key containing "page"
    for k, v in metadata.items():
        if 'page' in k.lower() and v not in (None, ''):
            return str(v)

    if not text_content:
        return 'N/A'

    # 4. Explicit "page X" / "p. X" markers anywhere in the chunk
    page_match = re.search(r'\b(?:page|p\.?)\s*(\d{1,4})\b', text_content, re.IGNORECASE)
    if page_match:
        return page_match.group(1)

    # 5. Standalone numeric line anywhere in the chunk (common PDF page-number artifact)
    for line in text_content.split('\n'):
        cleaned = re.sub(r'^[^\w\s]+|[^\w\s]+$', '', line.strip())
        if cleaned.isdigit() and 1 <= len(cleaned) <= 4:
            return cleaned

    return 'N/A'


def get_optimized_context(user_query):
    # Step 1: Rephrase query into technical index entry
    rephrase_prompt = f"Act as a CS professor. Rewrite this query into a technical, textbook-style index entry.\nQuery: {user_query}\nIndex Entry:"
    inputs = tokenizer([rephrase_prompt], return_tensors="pt").to("cuda")
    outputs = model.generate(**inputs, max_new_tokens=60)
    expanded = tokenizer.decode(outputs[0], skip_special_tokens=True).split("Index Entry:")[-1].strip()

    # Step 2: Initial vector retrieval (Wider net: top_k=20)
    query_vec = embedder.encode(expanded).tolist()
    results = index.query(vector=query_vec, top_k=20, include_metadata=True)

    if not results['matches']:
        return None, 0

    # Extract candidates
    candidates = []
    for match in results['matches']:
        metadata = match.metadata or {}

        raw_source = metadata.get('source') or metadata.get('file_name') or metadata.get('filename') or metadata.get('file') or ''
        clean_source = resolve_citation(raw_source)

        text_content = metadata.get('text', '') or metadata.get('content', '')
        page_val = extract_page(metadata, text_content)

        candidates.append({
            "id": match.id,
            "text": text_content,
            "source": clean_source,
            "page": page_val,
            "initial_score": match.score
        })

    # Step 3: Cross-Encoder Re-ranking
    pairs = [[expanded, c["text"]] for c in candidates]
    scores = reranker.predict(pairs)

    for i, c in enumerate(candidates):
        c["rerank_score"] = float(scores[i])

    # Sort descending by true semantic relevance
    ranked_candidates = sorted(candidates, key=lambda x: x["rerank_score"], reverse=True)

    # Keep top 3 cleanest, most relevant chunks
    top_chunks = ranked_candidates[:3]

    # Calculate weighted confidence score based on re-ranker output
    top_weights = [0.6, 0.3, 0.1]
    actual_top_k = min(len(top_chunks), len(top_weights))
    weighted_score = sum(top_chunks[i]['rerank_score'] * top_weights[i] for i in range(actual_top_k)) / sum(top_weights[:actual_top_k])

    # Confidence gate threshold (0.65)
    if weighted_score < 0.65:
        return None, weighted_score

    # Combine context text cleanly
    context_text = "\n\n---\n\n".join([c['text'] for c in top_chunks])

    # Page numbers only get embedded in a chunk's text when that chunk happens
    # to straddle a PDF page-break, so the single top-ranked chunk often won't
    # have one even when a sibling chunk (still highly relevant) does. Scan
    # across the top 3 in rank order and use the first real page value found.
    best_page = next((c['page'] for c in top_chunks if c['page'] != 'N/A'), 'N/A')

    return {
        "text": context_text,
        "source": top_chunks[0]['source'],
        "page": best_page
    }, weighted_score


def generate_local_draft(chat_id, user_query, context_text):
    """Generates the initial draft using your local Unsloth Llama 3.2 3B model with conversation history."""
    messages = [
        {
            "role": "system",
            "content": (
                "You are a rigorous Computer Science Professor. "
                "Answer the question accurately, formally, and directly using the provided context text and conversation history. "
                "Do not rely on outside assumptions, do not confuse algorithms (e.g., do not mistake Knapsack for Coin Change), "
                "and do not include conversational filler, meta-commentary, or notes about formatting."
            )
        }
    ]

    # Inject chat-specific rolling window history
    for item in chat_sessions[chat_id]:
        messages.append({"role": item["role"], "content": item["content"]})

    # Append current context and query
    messages.append({
        "role": "user",
        "content": f"Context:\n{context_text}\n\nQuestion: {user_query}"
    })

    encodeds = tokenizer.apply_chat_template(
        messages,
        return_tensors="pt",
        return_dict=True,
        add_generation_prompt=True
    ).to("cuda")

    outputs = model.generate(
        **encodeds,
        max_new_tokens=500,
        repetition_penalty=1.15,
        do_sample=True,
        temperature=0.05
    )

    generated_tokens = outputs[0][encodeds['input_ids'].shape[1]:]
    return tokenizer.decode(generated_tokens, skip_special_tokens=True).strip()


def generate_answer(chat_id_or_query, query_or_data, data=None):
    """Flexible signature supporting both CLI (chat_id, user_query, data) and FastAPI (user_query, data)."""
    if data is None:
        chat_id = "default_api_chat"
        user_query = chat_id_or_query
        data = query_or_data
    else:
        chat_id = chat_id_or_query
        user_query = query_or_data

    # Safeguard against empty or missing context data
    if not data or not data.get('text'):
        return "I could not find relevant information in the database to answer your query."

    context_text = data['text']

    # Step 1: Generate fast initial draft locally using Unsloth 3B model with chat history
    local_draft = generate_local_draft(chat_id, user_query, context_text)

    # If client is somehow uninitialized, fallback to the local draft
    if not client:
        return local_draft

    # Format history string for Groq validator prompt
    current_history = chat_sessions[chat_id]
    history_str = "\n".join([f"{item['role'].capitalize()}: {item['content']}" for item in current_history]) if current_history else "None (Start of chat)."

    # Step 2: Pass context, history, query, and local draft to Groq 70B for validation & refinement
    validation_prompt = f"""You are a rigorous Computer Science Professor acting as an expert quality-assurance validator for a Retrieval-Augmented Generation (RAG) system.

[Conversation History for this Chat]
{history_str}

[Provided Context]
{context_text}

[User Query]
{user_query}

[Initial Draft Answer]
{local_draft}

[Instructions]
1. Verify if the Initial Draft Answer correctly handles follow-up questions from this chat's history.
2. Verify if the Initial Draft Answer is factually accurate, mathematically sound (checking recurrence relations, indices, bounds, and formal proofs), and strictly grounded in the Provided Context.
3. If the Initial Draft Answer is completely correct and well-formatted, output it cleanly.
4. If the Initial Draft Answer contains hallucinations, calculation errors, or misses critical technical details, rewrite and correct it completely using the Provided Context.
5. Output ONLY the final, polished answer text. Do not include conversational filler, meta-commentary, or notes explaining what you fixed.
"""

    try:
        print("\n[Sending local draft and chat history to Groq 70B Validator & Refiner...]")
        completion = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": validation_prompt}],
            temperature=0.05
        )
        return completion.choices[0].message.content.strip()
    except Exception as e:
        print(f"\n[Groq Validation Error: {e}. Falling back to local draft.]")
        return local_draft


def generate_diagram_with_groq(user_query, context_text):
    print("\n[Routing to Groq Expert for visualization...]")
    prompt = f"""You are a CS diagramming expert. Create a Mermaid.js diagram for: {user_query}.
    Context: {context_text}
    Instructions:
    - Return ONLY the mermaid code block inside ```mermaid and ``` tags.
    - Do not add conversational text.
    """
    completion = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.1
    )
    return completion.choices[0].message.content


# 3. INTERFACE (For standalone CLI testing)
def chat():
    print("\n--- DSANexus Engine Active (Multi-Chat Memory Enabled) ---")
    chat_id = "default_cli_chat"
    # Strict intent keywords only
    DIAGRAM_KEYWORDS = ["draw", "visualize", "flowchart", "mermaid", "diagram", "sketch"]

    while True:
        try:
            user_query = input("\nYou: ")
            if user_query.lower() in ["quit", "exit"]: break

            data, score = get_optimized_context(user_query)

            # Decision Logic
            is_diagram_request = any(word in user_query.lower() for word in DIAGRAM_KEYWORDS)

            if is_diagram_request and data and score > 0.65:
                response_text = generate_diagram_with_groq(user_query, data['text'])
                print(f"\nModel:\n{response_text}")
            elif data:
                response_text = generate_answer(chat_id, user_query, data)
                print(f"\nModel:\n{response_text}")
                print(f"[Source: {data['source']}, Page: {data['page']}]")
            else:
                response_text = f"[Confidence Too Low]: {score:.2f}"
                print(f"\nModel:\n{response_text}")

            # Append turn to session rolling memory for this chat_id
            chat_sessions[chat_id].append({"role": "user", "content": user_query})
            chat_sessions[chat_id].append({"role": "assistant", "content": response_text})

        except KeyboardInterrupt:
            print("\nShutting down...")
            break


if __name__ == "__main__":
    chat()
