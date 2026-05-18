import os
import re
import fitz  # PyMuPDF

INPUT_DIR = "ai-ml/knowledge-base/raw-library"
OUTPUT_DIR = "ai-ml/knowledge-base/denoised-text"

# State-machine page triggers (Evaluated globally across the entire page body text)
TOC_KEYWORDS = re.compile(r"\b(table\s+of\s+contents|contents|conteudo|inhalt)\b", re.IGNORECASE)
INDEX_ZONE_KEYWORDS = re.compile(r"^(index|subject\s+index|author\s+index|alphabetical\s+index)$", re.IGNORECASE)
BIBLIOGRAPHY_KEYWORDS = re.compile(r"\b(bibliography|references|selected\s+references|literature\s+cited)\b", re.IGNORECASE)

# Inline token scrubbers
SPACED_DOT_LEADER = re.compile(r"(?:\.\s*){4,}")  # Catches "....", ". . . .", and ".   .   .   ."
INDEX_LINE_HEURISTIC = re.compile(r"[a-zA-Z\s\-–—]+,\s*[ivxIVX0-9]+(?:\s*,\s*[ivxIVX0-9]+)*")
LEGAL_BOILERPLATE = re.compile(r"(all\s+rights\s+reserved|copyright\s+©|published\s+by|printed\s+in|isbn\s+[-0-9X]+|creative\s+commons)", re.IGNORECASE)
RUNNING_METADATA = re.compile(r"(allan\s+b\.\s+downey|green\s+tea\s+press|erik\s+demaine|mit\s+6\.851|sariel\s+har-peled|luca\s+trevisan|shimon\s+even|crochemore\s+&\s+rytter)", re.IGNORECASE)

def clean_line(line):
    """
    Evaluates individual text strings to catch fragmented layout lines
    that bypass macro page-skipping filters.
    """
    clean_str = line.strip()
    if not clean_str:
        return None

    # Drop any line containing table of contents dot structures
    if SPACED_DOT_LEADER.search(clean_str):
        return None

    # Drop copyright, licensing agreements, and publisher metadata lines
    if LEGAL_BOILERPLATE.search(clean_str):
        return None

    # Drop leaking running author headers and book metadata titles
    if RUNNING_METADATA.search(clean_str):
        return None

    # Clear lingering bracketed citation sequences (e.g., [12], [4, 5], [AZ 99])
    clean_str = re.sub(r'\[[a-zA-Z0-9\s\,\-\–\—]+\]', '', clean_str)
    
    # Compress internal structural space anomalies
    clean_str = re.sub(r'[ \t]+', ' ', clean_str)
    
    return clean_str if clean_str.strip() else None

def process_pdf_to_corpus(pdf_path):
    """
    Processes the target PDF sequentially, utilizing a state machine to
    permanently terminate parsing when index or bibliography sections open.
    """
    doc = fitz.open(pdf_path)
    total_pages = len(doc)
    corpus_buffer = []
    
    # State flags tracking position relative to structural boundaries
    in_index_zone = False
    
    for page_num in range(total_pages):
        page = doc[page_num]
        raw_text = page.get_text("text")
        lines = raw_text.split("\n")
        
        # Heuristic check: Test if the page is explicitly a Table of Contents
        if TOC_KEYWORDS.search(raw_text) and page_num < (0.15 * total_pages):
            continue
            
        # State Check: Test if we have hit the back-of-the-book index markers
        # Usually occurs within the final 20% of the textbook architecture
        if page_num > (0.80 * total_pages):
            for line in lines:
                if INDEX_ZONE_KEYWORDS.match(line.strip()):
                    in_index_zone = True
                    break
            if in_index_zone:
                # Terminate loop across all remaining pages of this file
                break

        # Geometrically filter header and footer areas
        page_height = page.rect.height
        header_limit = 0.08 * page_height
        footer_limit = 0.92 * page_height
        
        blocks = page.get_text("blocks")
        page_lines_buffer = []
        
        for b in blocks:
            y0, y1, block_text = b[1], b[3], b[4]
            
            # Skip blocks leaking into geometric margins
            if y0 < header_limit or y1 > footer_limit:
                continue
                
            # Parse block text line by line
            block_lines = block_text.split("\n")
            for b_line in block_lines:
                sanitized = clean_line(b_line)
                if sanitized:
                    page_lines_buffer.append(sanitized)
                    
        # Reconstruct the page block structural sequence
        if page_lines_buffer:
            page_content = "\n".join(page_lines_buffer)
            # Filter dense index lines missed by state triggers
            # If over 25% of lines match index patterns, skip the page entirely
            matches = INDEX_LINE_HEURISTIC.findall(page_content)
            if len(matches) > (len(page_lines_buffer) * 0.25):
                continue
                
            corpus_buffer.append(page_content)
            
    return "\n\n".join(corpus_buffer)

def main():
    if not os.path.exists(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR)
        
    pdf_files = [f for f in os.listdir(INPUT_DIR) if f.endswith('.pdf')]
    print(f"[STATUS] Initializing SFT fine-tuning corpus purification engine.")
    print(f"[STATUS] Targeting {len(pdf_files)} high-priority textbook assets.")

    for file_name in pdf_files:
        input_path = os.path.join(INPUT_DIR, file_name)
        output_name = file_name.replace(".pdf", "_denoised.txt")
        output_path = os.path.join(OUTPUT_DIR, output_name)
        
        try:
            cleaned_corpus = process_pdf_to_corpus(input_path)
            with open(output_path, "w", encoding="utf-8") as out_file:
                out_file.write(cleaned_corpus)
            print(f"[PURIFIED] Core dataset built successfully: {output_name}")
            
        except Exception as e:
            print(f"[CRITICAL FAILURE] Corpus processing error on {file_name}: {str(e)}")

if __name__ == "__main__":
    main()