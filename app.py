
import re
import json
import random
import joblib

from pathlib import Path
from flask import Flask, request, jsonify, render_template_string


# ==========================================
# 1. PROJECT CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent

MODEL_FILE = BASE_DIR / "models" / "intent_model.joblib"
DATA_FILE = BASE_DIR / "intents_merged_preview.json"

app = Flask(__name__)


# ==========================================
# 2. LOAD TRAINED MODEL
# ==========================================

if not MODEL_FILE.exists():
    raise FileNotFoundError(
        "Trained model not found. Run: python train_model.py"
    )

model = joblib.load(MODEL_FILE)


# ==========================================
# 3. LOAD INTENT RESPONSES
# ==========================================

if not DATA_FILE.exists():
    raise FileNotFoundError(
        "Merged dataset not found: intents_merged_preview.json"
    )

with open(DATA_FILE, "r", encoding="utf-8") as file:
    data = json.load(file)

responses = {
    intent["tag"]: intent["responses"]
    for intent in data["intents"]
}


# ==========================================
# 4. CHATBOT INTERFACE
# ==========================================

HTML_PAGE = """
<!DOCTYPE html>
<html>
<head>

    <title>AI Student Helpdesk</title>

    <meta name="viewport"
          content="width=device-width, initial-scale=1">

    <style>

        * {
            box-sizing: border-box;
        }

        body {
            margin: 0;
            font-family: Arial, sans-serif;
            background: #eef2f7;
        }

        .container {
            width: 90%;
            max-width: 750px;
            margin: 35px auto;
            background: white;
            border-radius: 14px;
            overflow: hidden;
            box-shadow: 0 5px 20px rgba(0,0,0,0.12);
        }

        .header {
            background: #173b72;
            color: white;
            padding: 22px;
            text-align: center;
        }

        .header h2 {
            margin: 0 0 8px;
        }

        .chat-area {
            height: 430px;
            overflow-y: auto;
            padding: 20px;
        }

        .message {
            padding: 12px 15px;
            margin: 12px 0;
            border-radius: 12px;
            max-width: 85%;
            line-height: 1.5;
            overflow-wrap: anywhere;
        }

        .bot {
            background: #e6edf8;
            color: #172b4d;
            margin-right: auto;
        }

        .user {
            background: #173b72;
            color: white;
            margin-left: auto;
        }

        .input-area {
            display: flex;
            gap: 10px;
            padding: 15px;
            border-top: 1px solid #ddd;
        }

        input {
            flex: 1;
            padding: 13px;
            border: 1px solid #ccc;
            border-radius: 8px;
            font-size: 15px;
            min-width: 0;
        }

        button {
            background: #173b72;
            color: white;
            border: none;
            border-radius: 8px;
            padding: 12px 20px;
            cursor: pointer;
        }

        button:hover {
            background: #24569e;
        }

        button:disabled {
            opacity: 0.6;
            cursor: not-allowed;
        }

        .suggestions {
            padding: 0 15px 15px;
            color: #555;
            font-size: 13px;
            line-height: 1.6;
        }

        @media(max-width: 500px) {
            .container {
                width: 96%;
                margin: 12px auto;
            }

            .chat-area {
                height: 65vh;
            }

            button {
                padding: 12px;
            }
        }

    </style>

</head>

<body>

<div class="container">

    <div class="header">

        <h2>AI Student Helpdesk</h2>

        <p>
            Ask questions about college student services
        </p>

    </div>


    <div class="chat-area" id="chatArea">

        <div class="message bot">

            Hello! Welcome to the Student Helpdesk.

            Ask me about admissions, courses, fees,
            scholarships, internships, placements
            and college facilities.

        </div>

    </div>


    <div class="input-area">

        <input
            type="text"
            id="userInput"
            placeholder="Type your question..."
            onkeydown="if(event.key === 'Enter') sendMessage()"
        >

        <button id="sendButton" onclick="sendMessage()">
            Send
        </button>

    </div>


    <div class="suggestions">

        Try:

        What courses are available?

        |

        How can I apply for a scholarship?

    </div>

</div>


<script>

async function sendMessage() {

    const input = document.getElementById("userInput");

    const button = document.getElementById("sendButton");

    const message = input.value.trim();

    if (!message) {
        return;
    }

    addMessage(message, "user");

    input.value = "";

    button.disabled = true;

    try {

        const response = await fetch("/chat", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                message: message
            })

        });


        const result = await response.json();

        if (!response.ok) {

            addMessage(
                result.error || "Something went wrong.",
                "bot"
            );

            return;

        }

        addMessage(result.response, "bot");


    } catch (error) {

        addMessage(
            "Unable to connect to the server. Please try again.",
            "bot"
        );

    } finally {

        button.disabled = false;

        input.focus();

    }

}


function addMessage(text, sender) {

    const chatArea = document.getElementById("chatArea");

    const messageDiv = document.createElement("div");

    messageDiv.className = "message " + sender;

    messageDiv.textContent = text;

    chatArea.appendChild(messageDiv);

    chatArea.scrollTop = chatArea.scrollHeight;

}

</script>

</body>

</html>
"""


# ==========================================
# 5. HOME ROUTE
# ==========================================

@app.route("/")
def home():

    return render_template_string(HTML_PAGE)


# ==========================================
# 6. CHAT ROUTE
# ==========================================

@app.route("/chat", methods=["POST"])
def chat():

    request_data = request.get_json(silent=True) or {}

    user_message = request_data.get("message", "")

    if not isinstance(user_message, str):

        return jsonify({
            "error": "Please enter a valid text question."
        }), 400

    user_message = user_message.strip()

    if not user_message:

        return jsonify({
            "error": "Please enter a question."
        }), 400


    # Get model decision scores
    scores = model.decision_function([user_message])[0]

    highest_score = float(max(scores))


    # Experimental rejection threshold
    CONFIDENCE_THRESHOLD = -0.30


    # Handle unrelated questions
    if highest_score < CONFIDENCE_THRESHOLD:

        return jsonify({

            "intent": "out_of_scope",

            "response": (
                "Sorry! I can help with student-related questions "
                "such as admissions, courses, fees, scholarships, "
                "internships, placements and college facilities. "
                "Please ask me something related to student services."
            )

        })


    # Predict student query intent
    predicted_intent = model.predict([user_message])[0]


    # Retrieve matching responses
    possible_responses = responses.get(predicted_intent)


    if not possible_responses:

        answer = (
            "Sorry, I could not understand your question. "
            "Please try asking in another way."
        )


    # Keyword-based response selection for facilities
    elif predicted_intent == "facilities" and len(possible_responses) >= 7:

        question = user_message.lower()
        words = set(re.findall(r"\b[a-z]+\b", question))

        if any(word in question for word in ["library", "books", "reading"]):

            answer = possible_responses[0]

        elif any(word in question for word in ["gym", "fitness"]):

            answer = possible_responses[1]

        elif any(word in words for word in ["laboratory", "laboratories", "lab", "labs"]):

            answer = possible_responses[2]

        elif any(word in question for word in ["hostel", "accommodation"]):

            answer = possible_responses[3]

        elif any(word in question for word in ["sports", "games", "competition"]):

            answer = possible_responses[4]

        elif any(word in question for word in ["transport", "bus", "vehicle"]):

            answer = possible_responses[6]

        else:

            answer = possible_responses[5]


    # Random response selection for other intents
    else:

        answer = random.choice(possible_responses)


    return jsonify({

        "intent": predicted_intent,

        "response": answer

    })


# ==========================================
# 7. HEALTH CHECK ROUTE
# ==========================================

@app.route("/health", methods=["GET"])
def health():

    return jsonify({

        "status": "running",

        "message": "AI Student Helpdesk is working successfully.",

        "total_intents": len(responses)

    })


# ==========================================
# 8. START FLASK APPLICATION
# ==========================================

if __name__ == "__main__":

    print("\n===================================")

    print("AI STUDENT HELPDESK")

    print("===================================")

    print("Model loaded successfully!")

    print("Dataset loaded successfully!")

    print("Total intents:", len(responses))

    print("\nOpen your browser:")

    print("http://127.0.0.1:5000")

    print("\n===================================\n")

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )
