# DSANexus: Data Structures & Algorithms RAG Engine

[![FastAPI](https://img.shields.io/badge/FastAPI-0.140.0-009688?style=flat&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Torch](https://img.shields.io/badge/PyTorch-2.6.0-EE4C2C?style=flat&logo=pytorch&logoColor=white)](https://pytorch.org/)
[![Pinecone](https://img.shields.io/badge/Pinecone-Vector%20DB-000000?style=flat&logo=pinecone&logoColor=white)](https://www.pinecone.io/)
[![Unsloth](https://img.shields.io/badge/Unsloth-Llama%203.2-yellow?style=flat)](https://github.com/unslothai/unsloth)

DSANexus is a production-grade, multi-source Retrieval-Augmented Generation (RAG) and reasoning engine tailored for Data Structures and Algorithms (DSA) academic coursework and capstone projects. It combines local GPU acceleration (via Unsloth and Llama 3.2), semantic search (Pinecone vector database), hybrid cross-encoder reranking, and Groq-powered multi-model validation.

---

## ⚠️ Critical Developer Warnings & Prerequisites

1. **Windows Subsystem for Linux (WSL2) Requirement:**
   * Because this project relies on **Unsloth, Triton, and local CUDA acceleration**, Windows users **must run the backend inside WSL2 (Ubuntu/Linux environment)** rather than native PowerShell or Command Prompt. 
   * *To set up WSL2:* Open PowerShell as Administrator, run `wsl --install`, restart your computer, open your Ubuntu terminal, and clone/run the repository from there.
2. **Hugging Face Token Format:**
   * Your Hugging Face token will typically start with `hf_oauth_...`. You **must copy the entire token string** from start to finish into your `.env` file. Do not truncate any prefixes.
3. **Hardware Constraints:**
   * The local inference engine is optimized for GPUs with at least 6GB–8GB VRAM (e.g., NVIDIA RTX 3050 or higher).

---

## Project Directory Structure

```text
DSANexus/
├── backend/
│   ├── engine.py           # Core RAG, Pinecone search, reranker, and local LLM pipeline
│   └── main.py             # FastAPI production application & session tracking endpoints
├── ai-ml/
│   ├── fine-tuning/        # Training notebooks and artifacts
│   └── rag-engine/         # Vector embedding and database indexing logic
├── .env                    # Local secrets (Ignored by Git)
├── .gitignore              # Monorepo exclusion rules
├── requirements.txt        # Cleaned core dependency manifest
└── README.md               # Project documentation

Step-by-Step Installation Guide
Step 1: Clone the Repository

Open your terminal (Linux or WSL2 Ubuntu) and clone the repository:
Bash

git clone [https://github.com/ROJIT270/DSANexus.git](https://github.com/ROJIT270/DSANexus.git)
cd DSANexus

Step 2: Set Up Python Virtual Environment

It is strongly recommended to use Python 3.12 inside a virtual environment:
Bash

python3.12 -m venv .venv
source .venv/bin/activate

Step 3: Install Dependencies

Upgrade pip and install the production-ready packages from requirements.txt:
Bash

pip install --upgrade pip
pip install -r requirements.txt

Step 4: Configure Environment Variables

Create a .env file in the root directory of the project:
Bash

touch .env

Open the .env file in your text editor (e.g., nano .env or code .env) and supply your API keys and tokens:
Code snippet

GROQ_API_KEY=your_groq_api_key_here
PINECONE_API_KEY=your_pinecone_api_key_here
HF_TOKEN=hf_oauth_your_actual_token_string_here

(Save and close the file).
Running the Application
1. Test the RAG Core Engine Standalone

You can verify that Pinecone, the cross-encoder reranker, and the local Unsloth Llama 3.2 model load properly by running the core engine directly:
Bash

cd backend
python engine.py

You should see model load reports and an interactive command-line prompt (You: ) to test queries.
2. Launch the FastAPI Production Server

To start the backend API server for frontend integration:
Bash

cd backend
python main.py

The server will start at http://0.0.0.0:8000. You can access the interactive API documentation (Swagger UI) by navigating to:
👉 http://localhost:8000/docs
API Endpoints Overview

    GET /health: Returns system health and status.

    POST /chat: Accepts a JSON payload (chat_id and user_query), queries Pinecone, cross-references sources, queries the LLM engine, and returns a verified JSON response.

    GET /chats: Lists all active conversation sessions.

    POST /chats/new: Initializes a fresh chat session with a unique UUID.

    GET /chats/{chat_id}: Retrieves message history for a specific session.

    GET /chats/{chat_id}/sources: Fetches tracked textbook citations and pages backing the chat session.
