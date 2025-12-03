from flask import Flask, render_template, request, redirect, session, send_from_directory
from groq import Groq
import markdown2
from bs4 import BeautifulSoup
from werkzeug.utils import secure_filename
import os
import uuid

# ----------------------------------------
#  FLASK APP
# ----------------------------------------
app = Flask(__name__)

# Use environment variable for security
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "fallback-secret-key")


# Upload folder
UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER


# ----------------------------------------
#  GROQ CONFIG (SAFE)
# ----------------------------------------
GROQ_API_KEY = os.environ.get("GROQ_API_KEY")

# If no API key is set, stop the app (prevents deployment errors)
if not GROQ_API_KEY:
    raise RuntimeError("❌ ERROR: GROQ_API_KEY not set. Add it as an environment variable on Render.")

client = Groq(api_key=GROQ_API_KEY)

SYSTEM_PROMPT = (
    "You are Aero AI, a friendly, clear, well-structured assistant. "
    "Always format responses like ChatGPT with headings, bullet points, "
    "paragraph spacing and clean formatting."
)


# ----------------------------------------
#  MARKDOWN FORMATTER (ChatGPT-style)
# ----------------------------------------
def format_markdown(md_text: str) -> str:

    html = markdown2.markdown(md_text, extras=[
        "fenced-code-blocks",
        "break-on-newline",
        "tables",
        "strike",
        "underline"
    ])

    soup = BeautifulSoup(html, "html.parser")

    for p in soup.find_all("p"):
        p["style"] = "margin:10px 0; line-height:1.65; font-size:16px;"

    for ul in soup.find_all("ul"):
        ul["style"] = "margin-left:22px; margin-top:8px; margin-bottom:8px;"

    for h in soup.find_all(["h1", "h2", "h3"]):
        h["style"] = "margin-top:18px; margin-bottom:10px; font-weight:600;"

    return str(soup)


# ----------------------------------------
#  AI RESPONSE GENERATOR
# ----------------------------------------
def generate_response(history):

    messages = [{"role": "system", "content": SYSTEM_PROMPT}]

    for msg in history:
        messages.append({
            "role": "user" if msg["role"] == "user" else "assistant",
            "content": msg["text"]
        })

    try:
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=messages,
            temperature=0.6,
            max_tokens=1200
        )

        raw = response.choices[0].message.content
        return format_markdown(raw)

    except Exception as e:
        return f"(Error talking to AI: {e})"


# ----------------------------------------
#  MAIN ROUTE + FILE UPLOAD SUPPORT
# ----------------------------------------
@app.route("/", methods=["GET", "POST"])
def index():

    history = session.get("history", [])

    if request.method == "POST":
        user_text = request.form.get("user_input", "").strip()
        uploaded_file = request.files.get("file")

        # ------------ FILE UPLOAD ------------
        if uploaded_file and uploaded_file.filename:
            file_name = secure_filename(uploaded_file.filename)
            unique_name = f"{uuid.uuid4()}_{file_name}"
            file_path = os.path.join(app.config["UPLOAD_FOLDER"], unique_name)
            uploaded_file.save(file_path)

            history.append({
                "role": "user",
                "text": f"(User uploaded: {file_name})",
                "file": f"uploads/{unique_name}"
            })

        # ------------ USER TEXT ------------
        if user_text:
            history.append({"role": "user", "text": user_text})

        # ------------ AI RESPONSE ------------
        if user_text or uploaded_file:
            ai_reply = generate_response(history)
            history.append({"role": "ai", "text": ai_reply})

        session["history"] = history
        return redirect("/")

    return render_template("chat.html", chat=history)


# ----------------------------------------
#  SERVE UPLOADED FILES
# ----------------------------------------
@app.route("/uploads/<path:filename>")
def uploaded_file(filename):
    return send_from_directory(app.config["UPLOAD_FOLDER"], filename)


# ----------------------------------------
#  RESET CHAT
# ----------------------------------------
@app.route("/reset")
def reset():
    session.pop("history", None)
    return redirect("/")


# ----------------------------------------
#  RUN APP
# ----------------------------------------
if __name__ == "__main__":
    app.run()
