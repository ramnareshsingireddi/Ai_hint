from flask import Flask, request, jsonify
from flask_cors import CORS
from groq import Groq
import os
import logging

app = Flask(__name__)
CORS(app)

# Initialize Groq API client
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

@app.route("/", methods=["GET"])
def home():
    return "AI Code Hint Backend is running with Groq API"

@app.route("/hint", methods=["POST"])
def get_hint():
    data = request.json or {}
    problem = data.get("problem", "")[:3000]
    code = data.get("code", "")[:1500]
    hint_number = data.get("hint_number", 1) 
    
    logging.info(f'Problem received: {problem[:100]}...')
    logging.info(f'Code received: {code[:100]}...')
    
    if hint_number == 1:
        system_instruction = "Give 1 high-level conceptual hint (max 50 words) in simple English. Do not reveal the answer or specific code."
    else:
        system_instruction = "Give 1 more specific hint (max 50 words) focusing on the logic or a potential edge case. Be more detailed than a general hint but do not provide the full solution."

    prompt = f"Problem: {problem}\nCandidate Code: {code}"

    try:
        res = client.chat.completions.create(
            model="llama-3.3-70b-versatile",  # Fast and efficient Groq model
            messages=[
                {"role": "system", "content": system_instruction},
                {"role": "user", "content": prompt}
            ],
            max_tokens=80, 
            temperature=0.4
        )
        return jsonify({"hint": res.choices[0].message.content.strip()})
    except Exception as e:
        logging.error(f"Error: {str(e)}")
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0",port=5000, debug=False)