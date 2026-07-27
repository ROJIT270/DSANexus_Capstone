import os
from huggingface_hub import HfApi, create_repo

# Automatically search the workspace for model configuration files
search_roots = ["ai-ml", ".", "backend"]
model_path = None

print("🔍 Scanning workspace for your fine-tuned model weights...")
for root_dir in search_roots:
    if os.path.exists(root_dir):
        for root, dirs, files in os.walk(root_dir):
            if "adapter_config.json" in files or ("config.json" in files and "model" in root.lower()):
                model_path = root
                break
        if model_path:
            break

if not model_path:
    model_path = "ai-ml"
    print(f"⚠️ No automatic config match found. Defaulting to directory: {model_path}")
else:
    print(f"✨ Found model directory at: {model_path}")

api = HfApi()
repo_id = "VoidBreathes/dsanexus-llama-finetuned"

# 1. Automatically create the repo if it doesn't exist yet
print(f"📦 Ensuring Hugging Face repository '{repo_id}' exists...")
create_repo(repo_id=repo_id, repo_type="model", exist_ok=True)

# 2. Upload the folder contents
print(f"🚀 Uploading folder '{model_path}' to Hugging Face repository '{repo_id}'...")
api.upload_folder(
    folder_path=model_path,
    repo_id=repo_id,
    repo_type="model",
)

print("✅ Model successfully uploaded to Hugging Face!")
