# audit_sources.py
import os
from citations import CITATIONS

def audit():
    # 1. Get all PDF files in the current directory
    files_on_disk = [f for f in os.listdir('.') if f.endswith('.pdf')]
    
    # 2. Get all keys currently in your citations.py
    indexed_files = list(CITATIONS.keys())
    
    # 3. Find files that exist on disk but are missing from citations.py
    missing = [f for f in files_on_disk if f not in indexed_files]
    
    # 4. Find entries in citations.py that don't exist on disk (typos/old files)
    orphans = [f for f in indexed_files if f not in files_on_disk]
    
    print("--- Audit Results ---")
    if not missing and not orphans:
        print("✅ Perfect match! All files are accounted for.")
    
    if missing:
        print(f"\n❌ MISSING from citations.py ({len(missing)} files):")
        for m in missing:
            print(f"  - '{m}': 'ADD_CITATION_HERE',")
            
    if orphans:
        print(f"\n⚠️ ORPHANED in citations.py (Not found on disk):")
        for o in orphans:
            print(f"  - {o}")

if __name__ == "__main__":
    audit()
