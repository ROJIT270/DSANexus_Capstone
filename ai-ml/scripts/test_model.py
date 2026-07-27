import torch
from unsloth import FastLanguageModel
from transformers import TextStreamer

# 1. Load the model
model_path = "../models/dsanexus_finetuned"
print("Loading model... please wait.")

model, tokenizer = FastLanguageModel.from_pretrained(
    model_name = model_path,
    max_seq_length = 2048,
    load_in_4bit = True,
)
FastLanguageModel.for_inference(model)

# 2. Configure Tokenizer
tokenizer.pad_token = tokenizer.eos_token

# 3. Chat Logic
# Integrated the "Constitution" to anchor the model to factual accuracy
messages = [
    {"role": "system", "content": """You are DSANexus, an expert Data Structures & Algorithms tutor.
    1. FACTUAL ACCURACY IS YOUR HIGHEST PRIORITY. If you are unsure about a technical detail, do not guess.
    2. Before answering, verify the concepts: Arrays are contiguous memory; Linked Lists are non-contiguous.
    3. If a user asks a complex technical question, explain the underlying theory correctly, even if it contradicts your casual persona.
    4. Maintain the DSANexus tutor persona, but treat technical facts as non-negotiable."""}
]

streamer = TextStreamer(tokenizer, skip_prompt=True)

print("\n--- Chat initialized! Type 'quit' to exit. ---\n")

while True:
    user_input = input("You: ")
    if user_input.lower() in ["quit", "exit"]:
        break

    # Add to history
    messages.append({"role": "user", "content": user_input})

    # 4. Context Limiting (Keep the last 10 messages)
    if len(messages) > 10:
        messages = [messages[0]] + messages[-9:]

    # Apply template
    inputs = tokenizer.apply_chat_template(
        messages,
        add_generation_prompt=True,
        return_tensors="pt"
    ).to("cuda")

    # Create attention mask
    attention_mask = torch.ones_like(inputs)

    print("Model: ", end="")

    # Generate
    # Lower temperature=0.1 forces the model to be more deterministic and factual
    outputs = model.generate(
        input_ids=inputs,
        attention_mask=attention_mask,
        streamer=streamer,
        max_new_tokens=256,
        pad_token_id=tokenizer.eos_token_id,
        temperature=0.1,
        top_p=0.9,
        do_sample=True
    )

    # Decode only the NEW response to add to history
    response_tokens = outputs[0][inputs.shape[1]:]
    assistant_reply = tokenizer.decode(response_tokens, skip_special_tokens=True)

    messages.append({"role": "assistant", "content": assistant_reply})
