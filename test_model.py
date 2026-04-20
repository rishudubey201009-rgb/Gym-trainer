import os
from transformers import AutoModelForSeq2SeqLM, AutoTokenizer

MODEL_PATH = "content/exercise-recommender-v2-final"
print("Loading model...")
tokenizer = AutoTokenizer.from_pretrained(MODEL_PATH)
model = AutoModelForSeq2SeqLM.from_pretrained(MODEL_PATH)
print("Model loaded.")

def test_prompt(prompt, **kwargs):
    inputs = tokenizer(prompt, return_tensors="pt", max_length=512, truncation=True)
    outputs = model.generate(**inputs, **kwargs)
    result = tokenizer.decode(outputs[0], skip_special_tokens=True)
    print(f"\nPROMPT: {prompt}")
    print(f"PARAMS: {kwargs}")
    print(f"OUTPUT: {result}")

test_prompt("Recommend exercises for: Aim: Fat Loss", max_length=200, do_sample=True, temperature=0.7)
test_prompt("generate workout: Aim: Fat Loss", max_length=200, do_sample=True, temperature=0.7)
test_prompt("Predict: Aim: Fat Loss", max_length=200, do_sample=True, temperature=0.7)
test_prompt("Summarize: Aim: Fat Loss", max_length=200, do_sample=True, temperature=0.7)
