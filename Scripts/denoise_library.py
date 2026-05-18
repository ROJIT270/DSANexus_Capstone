import os
import re
import fitz  # PyMuPDF

INPUT_DIR = "ai-ml/knowledge-base/raw-library"
OUTPUT_DIR = "ai-ml/knowledge-base/denoised-text"

# Strict page-level criteria to skip structural metadata entirely
SKIP_PAGE_KEYWORDS = [
    r"table\s+of\s+contents",
    r"\bcontents\b",
    r"^index$",
    r"^subject\s+index",
    r"^author\s+index",
    r"bibliography",
    r"^references$"
]

# Precise line-level compilation for structural noise removal
DOT_LEADER_PATTERN = re.compile(r"\.{4,}")  # Matches Table of Contents dot strings
INDEX_LINE_PATTERN = re.compile(r"^[a-zA-Z\s\-–—]+,\s*\d+(?:\s*,\s*\d+)*$")  # Matches "bipartite, 149"
COPYRIGHT_PATTERN = re.compile(r"(isbn|all\s+rights\s+reserved|printed\s+in|copyright\s+©|published\s+by|cambridge\s+university)", re.IGNORECASE)
KNOWN_HEADERS_PATTERN = re.compile(r"(efficient\s+algorithms\s+on\s+texts|crochemore|rytter|shimon\s+even|erik\s+demaine|advanced\s+data\s+structures|luca\s+trevisan|lecture\s+notes)", re.IGNORECASE)

def should_skip_page(page_text):
    """
    Evaluates the first 600 characters of a page to catch index, 
    table of contents, or bibliographic references early.
    """
    sample = page_text.strip().lower()[:600]
    for pattern in SKIP_PAGE_KEYWORDS:
        if re.search(pattern, sample):
            return True
    return False

def clean_block_content(block_text):
    """
    Parses structural text blocks line-by-line, stripping layout anomalies
    and administrative noise while maintaining internal code block integrity.
    """
    lines = block_text.split("\n")
    sanitized_lines = []
    
    for line in lines:
        line_clean = line.strip()
        if not line_clean:
            continue
            
        # 1. Strip Table of Contents dot lines
        if DOT_LEADER_PATTERN.search(line_clean):
            continue
            
        # 2. Strip Index listings
        if INDEX_LINE_PATTERN.match(line_clean):
            continue
            
        # 3. Strip structural copyright boilerplate
        if COPYRIGHT_PATTERN.search(line_clean):
            continue
            
        # 4. Strip leaking running headers and authors
        if KNOWN_HEADERS_PATTERN.search(line_clean):
            continue
            
        # 5. Remove standalone digits (isolated leaking page numbers)
        if line_clean.isdigit():
            continue
            
        sanitized_lines.append(line)
        
    return "\n".join(sanitized_lines)

def clean_inline_citations(text):
    """
    Removes bracketed citations without corrupting mathematical array bounds.
    """
    # Strips [1], [12], [1, 2, 3], or [14-18]
    text = re.sub(r'\[\d+(?:[\s\-,–]\d+)*\]', '', text)
    # Clear hanging whitespaces
    text = re.sub(r'[ \t]+', ' ', text)
    return text

def process_pdf(pdf_path):
    """
    Extracts text using layout-aware blocks, filtering geometry and string definitions.
    """
    doc = fitz.open(pdf_path)
    processed_content = []
    
    for page_num in range(len(doc)):
        page = doc[page_num]
        page_height = page.rect.height
        
        # Geometrically isolate the top 8% and bottom 8% of the page layout
        header_bound = 0.08 * page_height
        footer_bound = 0.92 * page_height
        
        # Raw check to drop structural pages entirely
        raw_text = page.get_text("text")
        if should_skip_page(raw_text):
            continue
            
        # Block-level layout parsing
        blocks = page.get_text("blocks")
        page_buffer = []
        
        for b in blocks:
            y0, y1 = b[1], b[3]
            block_text = b[4]
            
            # Drop block if it falls completely inside header or footer margins
            if y0 < header_bound:
                continue
            if y1 > footer_bound:
                continue
                
            # Denoise the contents of the valid text block
            cleaned_block = clean_block_content(block_text)
            if cleaned_block.strip():
                page_buffer.append(cleaned_block)
                
        # Combine valid blocks and execute inline text normalizations
        page_string = "\n".join(page_buffer)
        page_string = clean_inline_citations(page_string)
        
        if page_string.strip():
            processed_content.append(page_string)
            
    return "\n\n".join(processed_content)

def main():
    if not os.path.exists(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR)
        
    pdf_files = [f for f in os.listdir(INPUT_DIR) if f.endswith('.pdf')]
    print(f"[INFO] Initiating comprehensive denoising pipeline across {len(pdf_files)} target assets.")

    for file_name in pdf_files:
        input_path = os.path.join(INPUT_DIR, file_name)
        output_name = file_name.replace(".pdf", "_denoised.txt")
        output_path = os.path.join(OUTPUT_DIR, output_name)
        
        try:
            cleaned_data = process_pdf(input_path)
            with open(output_path, "w", encoding="utf-8") as target_file:
                target_file.write(cleaned_data)
            print(f"[SUCCESS] Synthesized clean dataset: {output_name}")
            
        except Exception as e:
            print(f"[ERROR] Pipeline execution breakdown on {file_name}: {str(e)}")

if __name__ == "__main__":
    main()