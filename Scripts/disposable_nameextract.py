import os

path = "/home/voidbreathes/DSANexus/ai-ml/knowledge-base/raw-library/"
files = os.listdir(path)

print(f"Found {len(files)} files:")
for file in sorted(files):
    print(f"- {file}")