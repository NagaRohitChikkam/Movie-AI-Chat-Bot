from flask import Flask, render_template, request, jsonify
import google.generativeai as genai
import json
import os
from datetime import datetime

app = Flask(__name__)

# Configure Gemini API
genai.configure(api_key="AIzaSyAxQIqJ3IkcRg2UNI3s-Jsn6GIqNWP8RsU")

# Gemini model
model = genai.GenerativeModel("gemini-2.5-flash")

HISTORY_FILE = "history.json"


# Create history file if it does not exist
def init_history():
    if not os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, "w") as f:
            json.dump([], f)


# Save chat history
def save_history(user_message, bot_reply):

    with open(HISTORY_FILE, "r") as f:
        data = json.load(f)

    entry = {
        "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "user": user_message,
        "bot": bot_reply
    }

    data.append(entry)

    with open(HISTORY_FILE, "w") as f:
        json.dump(data, f, indent=4)


# Get history
def get_history():
    with open(HISTORY_FILE, "r") as f:
        return json.load(f)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():

    data = request.json
    user_message = data.get("message", "")

    prompt = f"""
    You are a movie expert assistant.

    Only answer questions related to:
    Movies, Actors, Directors, Genres, Recommendations.

    If question is not related to movies reply:
    "I can only answer questions related to movies."

    User Question: {user_message}
    """

    try:
        response = model.generate_content(prompt)

        reply = response.text if response.text else "No response generated."

        # Save history
        save_history(user_message, reply)

        return jsonify({"reply": reply})

    except Exception as e:
        print("Error:", e)
        return jsonify({"reply": "Error generating response"})


# View history API
@app.route("/history")
def history():
    return jsonify(get_history())

@app.route("/clear_history")
def clear_history():

    with open(HISTORY_FILE, "w") as f:
        json.dump([], f)

    return jsonify({"message": "History cleared"})

@app.route("/view_history")
def view_history():
    history_data = get_history()
    return render_template("history.html", history=history_data) 

if __name__ == "__main__":
    init_history()
    app.run(debug=True)