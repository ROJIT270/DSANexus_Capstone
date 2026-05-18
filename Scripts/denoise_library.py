import os
import re
import fitz  # PyMuPDF

# Input and output directory definitions
INPUT_DIR = "ai-ml/knowledge-base/raw-library"
OUTPUT_DIR = "ai-ml/knowledge-base/denoised-text"

# Keywords to skip entire pages (Front/Back matter)
SKIP_KEYWORDS = [
    r"^table\s+of\s+contents", 
    r"^index$", 
    r"^preface", 
    r"^bibliography$",
    r"^references$"
]

def clean_inline_noise(text):
    """
    Strips inline academic citations and cleans whitespace.
    """
    # Remove standard bracketed citations like [1], [12], [1, 2, 3], or [14-18]
    text = re.sub(r'\[\d+(?:[\s\-,–]\d+)*\]', '', text)
    
    # Remove URL footprints often found in lecture footers
    text = re.sub(r'https?://\S+|www\.\S+', '', text)
    
    # Normalize multiple whitespaces resulting from stripping operations
    text = re.sub(r'[ \t]+', ' ', text)
    return text

def is_front_or_back_matter(page_text):
    """
    Checks if the page text indicates it belongs to front/back matter indices.
    """
    sample = page_text.strip().lower()[:300]  # Check first 300 characters
    for pattern in SKIP_KEYWORDS:
        if re.search(pattern, sample):
            return True
    return False

def denoise_pdf(pdf_path):
    """
    Extracts text while filtering geometric boundaries and logical noise.
    """
    doc = fitz.open(pdf_path)
    cleaned_chapters = []
    
    for page_num in range(len(doc)):
        page = doc[page_num]
        page_width = page.rect.width
        page_height = page.rect.height
        
        # Define strict geometric thresholds for headers and footers
        # Top 5% and bottom 5% are isolated as margin spaces
        header_threshold = 0.05 * page_height
        footer_threshold = 0.95 * page_height
        
        # First-pass raw extraction to check for administrative pages
        raw_text = page.get_text("text")
        if is_front_or_back_matter(raw_text):
            continue  # Skip processing for index / TOC pages
            
        # Layout-aware extraction using blocks
        # Block structure: (x0, y0, x1, y1, "text", block_no, block_type)
        blocks = page.get_text("blocks")
        page_content = []
        
        for b in blocks:
            y0, y1 = b[1], b[3]
            block_text = b[4]
            
            # Geometric filtering logic
            if y0 < header_threshold:
                continue  # Content is in the header zone
            if y1 > footer_threshold:
                continue  # Content is in the footer zone
                
            page_content.append(block_text)
            
        # Reconstruct page text and apply inline regex filters
        page_string = "\n".join(page_content)
        page_string = clean_inline_noise(page_string)
        
        if page_string.strip():
            cleaned_chapters.append(f"--- PAGE {page_num + 1} ---\n{page_string}")
            
    return "\n\n".join(cleaned_chapters)

def main():
    if not os.path.exists(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR)
        
    if not os.path.exists(INPUT_DIR):
        print(f"Error: Source directory {INPUT_DIR} does not exist.")
        return

    pdf_files = [f for f in os.listdir(INPUT_DIR) if f.endswith('.pdf')]
    print(f"Beginning structural noise isolation on {len(pdf_files)} resources...")

    for file_name in pdf_files:
        input_path = os.path.join(INPUT_DIR, file_name)
        output_file_name = file_name.replace(".pdf", "_denoised.txt")
        output_path = os.path.join(OUTPUT_DIR, output_file_name)
        
        try:
            denoised_text = denoise_pdf(input_path)
            
            with open(output_path, "w", encoding="utf-8") as out_file:
                out_file.write(denoised_text)
            print(f"Successfully processed: {file_name}")
            
        except Exception as e:
            print(f"Execution failed on file {file_name}: {str(e)}")

if __name__ == "__main__":
    main()