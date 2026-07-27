import os
import re
import fitz 
from pinecone import Pinecone
from sentence_transformers import SentenceTransformer
from langchain_text_splitters import RecursiveCharacterTextSplitter
from citations import CITATIONS, get_citation

# 1. Initialization
pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))
index = pc.Index("dsanexus-kb")
model = SentenceTransformer('all-MiniLM-L6-v2')

# Define exactly which files failed
FAILED_FILES = [
    "design_and_analysis_of_algorithms_a_contemporary_perspective_1_sandeep_sen_and_amit_kumar_department_of_computer_science_and_engineering.pdf",
    "algorithms_jeff.pdf",
    "text_algorithms_maximcrochemore.pdf",
    "class_notes_for_randomized_algorithms_sariel_har_peled.pdf",
    "elementary_algorithms_larry_liu_xinyu_1_april_1_2016.pdf",
    "an_introduction_to_information_retrieval_christopher_d_manning_prabhakar_raghavan_hinrich_schtze.pdf",
    "planning_algorithms_steven_m_lavalle_university_of_illinois.pdf",
    "shaffer_dsa.pdf",
    "algorithmsonstrings_gusfield.pdf",
    "foundations_of_computer_science_c_edition.pdf",
    "programmingabstractionsincpp.pdf",
    "deberg_computational_geometry_algorithms_and_applications_2e.pdf"
]

def chunk_list(lst, n):
    """Splits a list into smaller batches to avoid hitting Pinecone size limits."""
    for i in range(0, len(lst), n):
        yield lst[i:i + n]

def sanitize_text(text):
    patterns = [r'Q\.\s*\d+.*', r'Question\s*\d+.*', r'^[A-D][\.\)]\s.*', r'Answer\s*Key.*', r'\(Figure\s*\d+.*?\)', r'\d+\s+of\s+\d+']
    for p in patterns:
        text = re.sub(p, '', text, flags=re.MULTILINE | re.IGNORECASE)
    text = re.sub(r'\n{3,}', '\n\n', text)
    return text.strip()

def run_retry_ingestion(pdf_folder):
    splitter = RecursiveCharacterTextSplitter(chunk_size=800, chunk_overlap=150)
    print(f"--- Retrying Ingestion for {len(FAILED_FILES)} files ---")

    for filename in FAILED_FILES:
        try:
            print(f"Processing: {filename}...")
            doc = fitz.open(os.path.join(pdf_folder, filename))
            full_text = "".join([page.get_text() for page in doc])
            
            clean_text = sanitize_text(full_text)
            chunks = splitter.split_text(clean_text)
            citation_name = get_citation(filename)
            vectors = []
            
            for i, chunk in enumerate(chunks):
                vec = model.encode(chunk).tolist()
                vectors.append({
                    "id": f"{filename}_{i}",
                    "values": vec,
                    "metadata": {"text": chunk, "source": citation_name, "type": "text"}
                })
            
            # Batch upsert with 100 vectors per call to avoid 400 Bad Request
            for batch in chunk_list(vectors, 100):
                index.upsert(vectors=batch)
            
            print(f"✅ Successfully ingested {filename} ({len(chunks)} chunks)")

        except Exception as e:
            print(f"❌ FAILED AGAIN: {filename}. Error: {e}")

if __name__ == "__main__":
    run_retry_ingestion("/home/voidbreathes/DSANexus/ai-ml/knowledge-base/raw-library/")
