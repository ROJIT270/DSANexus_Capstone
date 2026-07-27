import os
import re
import fitz  # PyMuPDF

INPUT_DIR = "ai-ml/knowledge-base/raw-library"
OUTPUT_DIR = "ai-ml/knowledge-base/denoised-text"

# Page-level rejection filters (Drops the entire page if found)
PAGE_REJECT_KEYWORDS = re.compile(
    r"\b(table\s+of\s+contents|contents|selected\s+references|bibliography|literature\s+cited|course\s+syllabus|instructor:|grading\s+policy|homework|office\s+hours|preface|foreword)\b", 
    re.IGNORECASE
)

# Back-of-the-book sequence killers
TERMINATION_KEYWORDS = re.compile(r"^(index|subject\s+index|author\s+index|index\s+of\s+terms)$", re.IGNORECASE)

# Text-level metadata scrapers
LEGAL_BOILERPLATE = re.compile(
    r"(all\s+rights\s+reserved|copyright\s+©|published\s+by|printed\s+in|isbn\s+[-0-9X]+|creative\s+commons|\bwww\.[a-z0-9\-]+\.[a-z]{2,}\b)", 
    re.IGNORECASE
)

def stitch_and_clean_prose(page_lines):
    """
    Stitches physically fractured layout lines back into continuous semantic 
    paragraphs. Clears out inline metadata and resolves word-hyphenation.
    """
    if not page_lines:
        return ""
        
    stitched_paragraphs = []
    current_line_accumulator = []
    
    for line in page_lines:
        clean_line = line.strip()
        if not clean_line:
            continue
            
        # Drop line immediately if it hits legal/publisher boilerplate
        if LEGAL_BOILERPLATE.search(clean_line):
            continue
            
        # Handle word breaks across physical page margins (de-hyphenation)
        if clean_line.endswith("-"):
            current_line_accumulator.append(clean_line[:-1])  # Strip hyphen, do not append space
            continue
            
        current_line_accumulator.append(clean_line)
        
        # Sentence boundary detection heuristic
        # Commit and close paragraph block only on explicit structural sentence end markers
        if clean_line.endswith(('.', '!', '?', ':', '}', '*/', '""', "''")):
            stitched_paragraphs.append(" ".join(current_line_accumulator))
            current_line_accumulator = []
        else:
            # Add a trailing space to maintain word bounds during join if sentence continues
            current_line_accumulator[-1] = current_line_accumulator[-1] + " "

    if current_line_accumulator:
        stitched_paragraphs.append("".join(current_line_accumulator).strip())
        
    return "\n\n".join(stitched_paragraphs)

def process_raw_pdf(pdf_path):
    """
    Performs layout-aware structural extraction, utilizing a state-machine threshold
    to strip non-educational artifacts and output a pure text corpus.
    """
    doc = fitz.open(pdf_path)
    total_pages = len(doc)
    text_corpus_buffer = []
    
    in_index_zone = False
    
    for page_num in range(total_pages):
        page = doc[page_num]
        raw_page_text = page.get_text("text")
        
        # 1. Evaluate Macro Content Filter
        if PAGE_REJECT_KEYWORDS.search(raw_page_text):
            if page_num < (0.25 * total_pages): # Focus on front matter sections
                continue
                
        # 2. Evaluate Back-of-the-Book Kill Switch
        if page_num > (0.75 * total_pages):
            lines = [l.strip() for l in raw_page_text.split("\n") if l.strip()]
            for line in lines:
                if TERMINATION_KEYWORDS.match(line):
                    in_index_zone = True
                    break
            if in_index_zone:
                break # Hard break: Terminate file parsing instantly

        # 3. Apply Geometric Margin Bounds
        page_height = page.rect.height
        header_threshold = 0.08 * page_height
        footer_threshold = 0.92 * page_height
        
        blocks = page.get_text("blocks")
        # Ensure block sequence is aligned correctly from top-left layout onwards
        blocks.sort(key=lambda b: (b[1], b[0]))
        
        filtered_page_lines = []
        for b in blocks:
            y0, y1, block_text = b[1], b[3], b[4]
            
            # Discard any block intersecting with header/footer dimensions
            if y0 < header_threshold or y1 > footer_threshold:
                continue
                
            block_lines = [line.strip() for line in block_text.split("\n") if line.strip()]
            for bl in block_lines:
                # Regex catch for floating index entries that bypass macro blocks ("Node, 14, 55, 102")
                if re.match(r"^[a-zA-Z\s\-]+,\s*[ivxIVX\d]+(?:\s*,\s*[ivxIVX\d]+)*$", bl):
                    continue
                filtered_page_lines.append(bl)
                
        # 4. Construct contiguous paragraph stream
        cleaned_page_block = stitch_and_clean_prose(filtered_page_lines)
        if cleaned_page_block.strip():
            text_corpus_buffer.append(cleaned_page_block)
            
    return "\n\n".join(text_corpus_buffer)

def main():
    if not os.path.exists(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR)
        
    pdf_files = [f for f in os.listdir(INPUT_DIR) if f.endswith('.pdf')]
    print(f"[INIT] Launching SFT Corpus Preprocessing Core.")
    print(f"[INIT] Found {len(pdf_files)} target PDF resources inside raw-library.")

    for file_name in pdf_files:
        input_path = os.path.join(INPUT_DIR, file_name)
        output_name = file_name.replace(".pdf", "_purified.txt")
        output_path = os.path.join(OUTPUT_DIR, output_name)
        
        try:
            purified_corpus = process_raw_pdf(input_path)
            with open(output_path, "w", encoding="utf-8") as target_file:
                target_file.write(purified_corpus)
            print(f"[CLEANED] Successfully synthesized fine-tuning asset: {output_name}")
            
        except Exception as e:
            print(f"[FAILURE] Error processing {file_name}: {str(e)}")

if __name__ == "__main__":
    main()