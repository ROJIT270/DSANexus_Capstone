from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, field_validator
import uvicorn
import logging
import uuid
from collections import defaultdict, deque

# Import engine functions and the live session memory dictionary
from engine import (
    generate_answer,
    get_optimized_context,
    generate_diagram_with_groq,
    chat_sessions
)

# --- LOGGING ---
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("dsanexus_api")

app = FastAPI(
    title="DSANexus API",
    description="Production-grade backend API for the DSANexus RAG Capstone Engine",
    version="2.1.0"
)

# --- CORS ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- CUSTOM 422 HANDLER ---
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request, exc: RequestValidationError):
    errors = [
        {"field": ".".join(str(p) for p in err["loc"] if p != "body"), "problem": err["msg"]}
        for err in exc.errors()
    ]
    logger.warning(f"422 on {request.method} {request.url.path}: {errors}")
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={"error": "Request validation failed", "fields": errors},
    )

# --- SESSION SOURCE & MEMORY TRACKING ---
chat_sources = defaultdict(list)

# Pre-seed the default chat session so it is immediately valid across endpoints
chat_sessions["default_api_chat"] = deque(maxlen=6)
chat_sources["default_api_chat"] = []

# --- REQUEST SCHEMA ---
class ChatRequest(BaseModel):
    chat_id: str = Field(default="default_api_chat", min_length=1)
    user_query: str = Field(..., min_length=1)

    @field_validator("user_query")
    @classmethod
    def validate_query(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Query cannot be empty or whitespace only.")
        return v.strip()

DIAGRAM_KEYWORDS = ["draw", "visualize", "flowchart", "mermaid", "diagram", "sketch"]


# --- HEALTH CHECK ---
@app.get("/health", summary="System health check")
def health_check():
    return {"status": "healthy", "service": "DSANexus API Engine"}


# --- CORE RAG ENDPOINT ---
@app.post("/chat", summary="Process a user query through the RAG engine")
def chat_endpoint(request: ChatRequest):
    try:
        # 1. Retrieve context (Pinecone + cross-encoder reranking)
        data, score = get_optimized_context(request.user_query)

        # Confidence gate — matches engine.py's own 0.65 threshold
        if not data or score < 0.65:
            return {
                "reply": "I couldn't find relevant information in the DSA database to answer this query accurately.",
                "source": "No Source",
                "page": "N/A",
                "confidence": float(score),
            }

        # 2. Diagram vs. text routing
        is_diagram_request = any(word in request.user_query.lower() for word in DIAGRAM_KEYWORDS)

        if is_diagram_request:
            response = generate_diagram_with_groq(request.user_query, data["text"])
            source = "Groq Visualization Engine"
            page = "N/A"
        else:
            response = generate_answer(request.chat_id, request.user_query, data)
            source = data.get("source", "Unknown")
            page = data.get("page", "N/A")

        # 3. Track real source/page metadata for this chat session
        if source not in ("No Source", "Groq Visualization Engine"):
            entry = {"source": source, "page": page}
            if entry not in chat_sources[request.chat_id]:
                chat_sources[request.chat_id].append(entry)

        # 4. Update rolling conversation memory
        chat_sessions[request.chat_id].append({"role": "user", "content": request.user_query})
        chat_sessions[request.chat_id].append({"role": "assistant", "content": response})

        return {
            "reply": response,
            "source": source,
            "page": page,
            "confidence": float(score),
        }

    except Exception as e:
        logger.error(f"Error processing chat request [{request.chat_id}]: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An error occurred while generating the response: {e}",
        )


# --- SESSION / SIDEBAR ENDPOINTS ---
@app.get("/chats", summary="List active chat sessions")
def get_all_chats():
    chats_list = [
        {"id": cid, "title": f"Chat Session ({cid[:6]}...)"}
        for cid in chat_sessions.keys()
    ]
    return {"chats": chats_list}


@app.post("/chats/new", summary="Start a fresh chat session")
def create_new_chat():
    new_id = str(uuid.uuid4())
    chat_sessions[new_id] = deque(maxlen=6)
    chat_sources[new_id] = []
    return {"chat_id": new_id, "message": "New chat session initialized successfully"}


@app.get("/chats/{chat_id}", summary="Get message history for a chat")
def get_chat_history(chat_id: str):
    history = list(chat_sessions.get(chat_id, []))
    return {"chat_id": chat_id, "messages": history}


@app.get("/chats/{chat_id}/sources", summary="Get tracked sources for a chat")
def get_sources(chat_id: str):
    return {"chat_id": chat_id, "sources": chat_sources.get(chat_id, [])}


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=False)
