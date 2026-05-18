import os
import re

# Navigate to your raw library directory
directory = "ai-ml/knowledge-base/raw-library/"

def sanitize_name(filename):
    # Separate name and extension
    name, ext = os.path.splitext(filename)
    
    # 1. Lowercase
    clean = name.lower()
    
    # 2. Replace newlines, tabs, spaces, dashes, and common symbols with underscores
    # This handles the '\n' and ': ' issues you mentioned
    clean = re.sub(r'[\s\-:,\(\)\'\n\t]+', '_', clean)
    
    # 3. Remove non-alphanumeric characters (keeps underscores and basic chars)
    # This handles the 'ü' in Schütze by stripping the accent
    clean = re.sub(r'[^a-z0-9_]', '', clean)
    
    # 4. Collapse multiple underscores into one and trim edges
    clean = re.sub(r'_+', '_', clean).strip('_')
    
    return f"{clean}{ext}"

def rename_files():
    if not os.path.exists(directory):
        print(f"Error: Directory {directory} not found.")
        return

    files = [f for f in os.listdir(directory) if f.endswith('.pdf')]
    print(f"Detected {len(files)} resources for renaming.\n")

    for old_name in files:
        new_name = sanitize_name(old_name)
        
        old_path = os.path.join(directory, old_name)
        new_path = os.path.join(directory, new_name)
        
        if old_path != new_path:
            try:
                os.rename(old_path, new_path)
                print(f"Renamed: {old_name} \n    -> {new_name}\n")
            except Exception as e:
                print(f"Failed to rename {old_name}: {e}")

if __name__ == "__main__":
    rename_files()
