import os
import torch
import json
import datasets
from unsloth import FastLanguageModel
from trl import SFTTrainer
from transformers import TrainingArguments
from datasets import Dataset

# !!! BYPASS STRATEGY: Disable caching to prevent Python 3.14/Pickle crashes
datasets.disable_caching()

# 1. Configuration
model_name = "unsloth/Llama-3.2-3B-Instruct"
dataset_path = "/home/voidbreathes/DSANexus/ai-ml/data/dsanexus_training_fixed.jsonl"
output_dir = "../models/dsanexus_finetuned"
max_seq_length = 2048

# 2. Load Model
model, tokenizer = FastLanguageModel.from_pretrained(
    model_name = model_name,
    max_seq_length = max_seq_length,
    load_in_4bit = True,
)

# 3. Add LoRA Adapters
model = FastLanguageModel.get_peft_model(
    model,
    r = 16,
    target_modules = ["q_proj", "k_proj", "v_proj", "o_proj"],
    lora_alpha = 16,
    lora_dropout = 0,
    bias = "none",
)

# 4. Load & Format Dataset
with open(dataset_path, 'r', encoding='utf-8') as f:
    data = [json.loads(line) for line in f]

# Convert manually to a HuggingFace Dataset object
dataset = Dataset.from_list(data)

def formatting_prompts_func(examples):
    convos = examples["messages"]
    texts = [tokenizer.apply_chat_template(convo, tokenize=False, add_generation_prompt=False) for convo in convos]
    return { "text" : texts }

# Using num_proc=1 ensures we don't spawn multi-processing which triggers the pickler
dataset = dataset.map(formatting_prompts_func, batched=True, num_proc=1)

# 5. Training Arguments
trainer = SFTTrainer(
    model = model,
    train_dataset = dataset,
    dataset_text_field = "text",
    max_seq_length = max_seq_length,
    tokenizer = tokenizer,
    packing = True,
    args = TrainingArguments(
        save_strategy = "no",             # <--- THE FIX: Stops automatic checkpoint saving
        per_device_train_batch_size = 1,
        gradient_accumulation_steps = 2,  # Optimized for your 6GB VRAM
        gradient_checkpointing = True,
        warmup_steps = 5,
        max_steps = 60,
        learning_rate = 2e-4,
        fp16 = not torch.cuda.is_bf16_supported(),
        bf16 = torch.cuda.is_bf16_supported(),
        logging_steps = 1,
        output_dir = output_dir,
    ),
)

# 6. Train
trainer.train()

# 7. Manual Save (Safe method)
model.save_pretrained(output_dir)
tokenizer.save_pretrained(output_dir)
print(f"Fine-tuning complete! Model saved manually to {output_dir}")
