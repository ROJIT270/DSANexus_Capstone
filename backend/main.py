import json
from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, StreamingResponse
from pydantic import BaseModel, Field, field_validator
import uvicorn
import logging
import uuid
from collections import defaultdict, deque
from fastapi.staticfiles import StaticFiles

# Import engine functions, live session memory dictionary, and true stream generators
from engine import (
    generate_answer,
    get_optimized_context,
    generate_diagram_with_groq,
    chat_sessions,
    generate_answer_stream,
    generate_diagram_stream,
    client
)

# Import response cleaning utilities to prevent context bleed, meta-commentary, and streaming preamble leaks (TC028)
from response_utils import sanitize_history_content, stream_with_meta_filter

# --- LOGGING ---
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("dsanexus_api")

# --- DATABASE SETUP ---
from database.database import engine, Base
from router.auth import router as auth_router

try:
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables initialized successfully.")
except Exception as e:
    logger.error(f"Failed to initialize database tables: {e}")

app = FastAPI(
    title="DSANexus API",
    description="Production-grade backend API for the DSANexus RAG Capstone Engine",
    version="2.2.0"
)

from pathlib import Path

upload_dir = Path("uploads")
upload_dir.mkdir(parents=True, exist_ok=True)
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")
app.include_router(auth_router)

# --- CORS ---
app.add_middleware(
    CORSMiddleware,
    allow_origin_regex=r"https?://.*",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.options("/{full_path:path}")
async def options_handler(full_path: str):
    return JSONResponse(
        content={"status": "ok"},
        headers={
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Methods": "*",
            "Access-Control-Allow-Headers": "*",
        },
    )


# --- CUSTOM 422 HANDLER ---
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request, exc: RequestValidationError):
    errors = [
        {"field": ".".join(str(p) for p in err["loc"] if err["loc"] and p != "body"), "problem": err["msg"]}
        for err in exc.errors()
    ]
    logger.warning(f"422 on {request.method} {request.url.path}: {errors}")
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={"error": "Request validation failed", "fields": errors},
    )

# --- SESSION SOURCE, MEMORY & TITLE TRACKING ---
chat_sources = defaultdict(list)
chat_titles = defaultdict(lambda: "New Chat")

# Pre-seed the default chat session so it is immediately valid across endpoints (10 turns memory window)
chat_sessions["default_api_chat"] = deque(maxlen=10)
chat_sources["default_api_chat"] = []
chat_titles["default_api_chat"] = "DSA RAG Overview"


def generate_chat_title(user_query: str) -> str:
    """Generates a short, memorable 3-5 word title for a chat session."""
    if not user_query or not user_query.strip():
        return "New Chat"

    if client:
        try:
            completion = client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=[
                    {
                        "role": "system",
                        "content": "You are a chat title generator. Create a short, memorable 3 to 5 word title summarizing the main topic of the user's question. Do NOT use quotes, markdown, or punctuation. Return ONLY the title text."
                    },
                    {"role": "user", "content": user_query}
                ],
                max_tokens=15,
                temperature=0.4,
            )
            title = completion.choices[0].message.content.strip().strip('"').strip("'")
            if title:
                return title
        except Exception as e:
            logger.warning(f"Title generation via Groq failed: {e}")

    # Fallback title if Groq is unavailable
    words = user_query.strip().split()
    if len(words) <= 5:
        return " ".join(words).title()
    return " ".join(words[:5]).title() + "..."


def contextualize_query(chat_id: str, user_query: str) -> str:
    """
    If chat_id has past conversation history, resolve pronouns (e.g. 'it', 'this', 'its') 
    or incomplete references using previous turns to produce a standalone query for RAG retrieval.
    """
    history = list(chat_sessions.get(chat_id, []))
    if not history:
        return user_query

    # Use the last 4 messages (2 user-assistant turns) as context window
    recent_history = history[-4:]

    if client:
        try:
            messages = [
                {
                    "role": "system",
                    "content": (
                        "Given a conversation history and a follow-up question, rewrite the follow-up question to be a standalone, self-contained search query. "
                        "Replace pronouns like 'it', 'its', 'this', 'that', 'they' with the specific computer science algorithm, data structure, or topic being discussed in the history. "
                        "Do NOT answer the question. If the question is already standalone, return it unchanged. Output ONLY the rewritten standalone search question."
                    )
                }
            ]
            for h in recent_history:
                messages.append({"role": h["role"], "content": h["content"]})
            messages.append({"role": "user", "content": user_query})

            completion = client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=messages,
                max_tokens=60,
                temperature=0.1,
            )
            rephrased = completion.choices[0].message.content.strip()
            if rephrased:
                logger.info(f"Contextualized query [{chat_id}]: '{user_query}' -> '{rephrased}'")
                return rephrased
        except Exception as e:
            logger.warning(f"Query contextualization error: {e}")

    return user_query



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

DIAGRAM_KEYWORDS = ["draw", "visualize", "flowchart", "mermaid", "diagram", "sketch", "graph", "tree", "illustration"]


# --- HEALTH CHECK ---
@app.get("/health", summary="System health check")
def health_check():
    return {"status": "healthy", "service": "DSANexus API Engine"}


# --- CORE RAG ENDPOINT (NON-STREAMING BACKWARD COMPATIBILITY) ---
@app.post("/chat", summary="Process a user query through the RAG engine")
def chat_endpoint(request: ChatRequest):
    try:
        # Generate session title if it's currently a new chat
        if chat_titles[request.chat_id] in ("New Chat", f"Chat Session ({request.chat_id[:6]}...)"):
            chat_titles[request.chat_id] = generate_chat_title(request.user_query)

        is_diagram_request = any(word in request.user_query.lower() for word in DIAGRAM_KEYWORDS)

        # Contextualize query using session history (resolves pronouns like "it", "its", "this")
        search_query = contextualize_query(request.chat_id, request.user_query)
        data, score = get_optimized_context(search_query)
        context_text = data["text"] if data and isinstance(data, dict) and "text" in data else ""

        if is_diagram_request:
            response = generate_diagram_with_groq(request.user_query, context_text)
            source = "Groq Visualization Engine"
            page = "N/A"
        else:
            if not data or score < 0.65:
                return {
                    "reply": "I couldn't find relevant information in the DSA database to answer this query accurately.",
                    "source": "No Source",
                    "page": "N/A",
                    "confidence": float(score),
                }

            response = generate_answer(request.chat_id, request.user_query, data)
            source = data.get("source", "Unknown")
            page = data.get("page", "N/A")

        # Sanitize assistant response to eliminate meta-commentary leaks and context bleed
        response = sanitize_history_content(response, "assistant")

        if source not in ("No Source", "Groq Visualization Engine"):
            entry = {"source": source, "page": page}
            if entry not in chat_sources[request.chat_id]:
                chat_sources[request.chat_id].append(entry)

        chat_sessions[request.chat_id].append({"role": "user", "content": request.user_query})
        chat_sessions[request.chat_id].append({"role": "assistant", "content": response})

        return {
            "reply": response,
            "source": source,
            "page": page,
            "confidence": float(score),
            "chat_title": chat_titles[request.chat_id]
        }

    except Exception as e:
        logger.error(f"Error processing chat request [{request.chat_id}]: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An error occurred while generating the response: {e}",
        )


# --- ULTRA-LOW LATENCY STREAMING ENDPOINT ---
@app.post("/chat/stream", summary="Process query and stream response token-by-token")
async def chat_stream_endpoint(request: ChatRequest):
    async def event_generator():
        try:
            # Generate memorable session title if it's currently a new chat
            if chat_titles[request.chat_id] in ("New Chat", f"Chat Session ({request.chat_id[:6]}...)"):
                chat_titles[request.chat_id] = generate_chat_title(request.user_query)

            is_diagram_request = any(word in request.user_query.lower() for word in DIAGRAM_KEYWORDS)

            # 1. Contextualize query using session history (resolves pronouns like "it", "its", "this")
            search_query = contextualize_query(request.chat_id, request.user_query)
            data, score = get_optimized_context(search_query)
            context_text = data["text"] if data and isinstance(data, dict) and "text" in data else ""

            full_response_buffer = []
            if is_diagram_request:
                source = "Groq Visualization Engine"
                page = "N/A"
                
                meta_payload = json.dumps({
                    "type": "metadata",
                    "source": source,
                    "page": page,
                    "confidence": float(score),
                    "title": chat_titles[request.chat_id]
                })
                yield f"data: {meta_payload}\n\n"

                for token in stream_with_meta_filter(generate_diagram_stream(request.user_query, context_text)):
                    full_response_buffer.append(token)
                    yield f"data: {json.dumps({'token': token})}\n\n"
                response = "".join(full_response_buffer)
            else:
                if not data or score < 0.65:
                    meta_payload = json.dumps({
                        "type": "metadata",
                        "source": "No Source",
                        "page": "N/A",
                        "confidence": float(score),
                        "title": chat_titles[request.chat_id]
                    })
                    yield f"data: {meta_payload}\n\n"
                    
                    reply_text = "I couldn't find relevant information in the DSA database to answer this query accurately."
                    for word in reply_text.split(" "):
                        yield f"data: {json.dumps({'token': word + ' '})}\n\n"
                    yield "data: [DONE]\n\n"
                    return

                source = data.get("source", "Unknown")
                page = data.get("page", "N/A")
                
                meta_payload = json.dumps({
                    "type": "metadata",
                    "source": source,
                    "page": page,
                    "confidence": float(score),
                    "title": chat_titles[request.chat_id]
                })
                yield f"data: {meta_payload}\n\n"

                for token in stream_with_meta_filter(generate_answer_stream(request.chat_id, request.user_query, data)):
                    full_response_buffer.append(token)
                    yield f"data: {json.dumps({'token': token})}\n\n"
                response = "".join(full_response_buffer)

            # Sanitize the complete response buffer before state updates
            response = sanitize_history_content(response, "assistant")

            # 3. Track source & memory updates
            if source not in ("No Source", "Groq Visualization Engine"):
                entry = {"source": source, "page": page}
                if entry not in chat_sources[request.chat_id]:
                    chat_sources[request.chat_id].append(entry)

            chat_sessions[request.chat_id].append({"role": "user", "content": request.user_query})
            chat_sessions[request.chat_id].append({"role": "assistant", "content": response})

            yield "data: [DONE]\n\n"

        except Exception as e:
            logger.error(f"Error in chat stream [{request.chat_id}]: {e}")
            error_payload = json.dumps({"error": str(e)})
            yield f"data: {error_payload}\n\n"

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no"
        }
    )


# --- SESSION / SIDEBAR ENDPOINTS ---
@app.get("/chats", summary="List active chat sessions")
def get_all_chats():
    chats_list = [
        {"id": cid, "title": chat_titles.get(cid, "New Chat")}
        for cid in chat_sessions.keys()
    ]
    return {"chats": chats_list}


@app.post("/chats/new", summary="Start a fresh chat session")
def create_new_chat():
    new_id = str(uuid.uuid4())
    chat_sessions[new_id] = deque(maxlen=10)
    chat_sources[new_id] = []
    chat_titles[new_id] = "New Chat"
    return {"chat_id": new_id, "title": "New Chat", "message": "New chat session initialized successfully"}


@app.get("/chats/{chat_id}", summary="Get message history for a chat")
def get_chat_history(chat_id: str):
    history = list(chat_sessions.get(chat_id, []))
    return {"chat_id": chat_id, "messages": history}


@app.get("/chats/{chat_id}/sources", summary="Get tracked sources for a chat")
def get_sources(chat_id: str):
    return {"chat_id": chat_id, "sources": chat_sources.get(chat_id, [])}


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=False)