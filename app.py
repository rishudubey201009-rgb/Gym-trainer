import os
import traceback
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from transformers import AutoModelForSeq2SeqLM, AutoTokenizer
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__, static_folder='static', static_url_path='')
CORS(app)
app.config['SEND_FILE_MAX_AGE_DEFAULT'] = 0

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
groq_client = Groq(api_key=GROQ_API_KEY) if GROQ_API_KEY else None

MODEL_PATH = "content/exercise-recommender-v2-final"

print("Loading local T5 model... This may take a moment.")
try:
    tokenizer = AutoTokenizer.from_pretrained(MODEL_PATH)
    model = AutoModelForSeq2SeqLM.from_pretrained(MODEL_PATH)
    print("Model loaded successfully!")
    LOCAL_MODEL_AVAILABLE = True
except Exception as e:
    print(f"Error loading model:")
    traceback.print_exc()
    LOCAL_MODEL_AVAILABLE = False

@app.route('/')
def serve_index():
    return send_from_directory('static', 'index.html')

@app.route('/<path:path>')
def serve_static(path):
    return send_from_directory('static', path)

def generate_local_model_response(prompt):
    if not LOCAL_MODEL_AVAILABLE:
        return "Local model is not available."
    try:
        inputs = tokenizer(prompt, return_tensors="pt", max_length=512, truncation=True)
        outputs = model.generate(
            **inputs, 
            max_length=200, 
            num_beams=4, 
            early_stopping=True,
            no_repeat_ngram_size=2,
            repetition_penalty=1.2
        )
        return tokenizer.decode(outputs[0], skip_special_tokens=True)
    except Exception as e:
        return f"Error communicating with local model: {str(e)}"

def generate_groq_response(prompt):
    if not groq_client:
        return "Groq API is not configured. Please check your .env file."
    try:
        completion = groq_client.chat.completions.create(
            messages=[
                {"role": "system", "content": "You are a professional Gym Trainer. Provide formatting in rich visual markdown or plain text with lists."},
                {"role": "user", "content": prompt}
            ],
            model="llama-3.1-8b-instant", # Updated supported model
            temperature=0.7,
        )
        return completion.choices[0].message.content
    except Exception as e:
        return f"Groq Error: {str(e)}"

@app.route('/generate', methods=['POST'])
def generate():
    data = request.json
    if not data:
        return jsonify({"error": "No JSON data provided"}), 400

    aim = data.get('aim', '')
    experience = data.get('experience', '')
    equipment = data.get('equipment', '')
    duration = data.get('duration', '')
    days = data.get('days', [])
    mode = data.get('mode', 'groq')

    user_details = f"Aim: {aim}, Experience: {experience}, Equipment: {equipment}, Duration: {duration}, Days: {', '.join(days)}"

    if mode == 'local':
        prompt = f"Recommend exercises for: {user_details}"
        result = generate_local_model_response(prompt)
    elif mode == 'hybrid':
        prompt_local = f"Suggest exercises for: {user_details}"
        local_exercises = generate_local_model_response(prompt_local)
        
        prompt_groq = (
            f"Based on these exercises recommended by my custom model:\n{local_exercises}\n\n"
            f"Create a beautiful, detailed workout plan. The user details are here:\n{user_details}"
        )
        result = generate_groq_response(prompt_groq)
    else:
        prompt_groq = f"Create a detailed workout plan based on the following details: {user_details}"
        result = generate_groq_response(prompt_groq)

    return jsonify({"plan": result, "mode": mode})

if __name__ == '__main__':
    app.run(debug=True, port=5001)
