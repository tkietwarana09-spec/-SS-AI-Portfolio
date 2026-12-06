import os, json, sqlite3, secrets
from functools import wraps
from flask import Flask, request, jsonify, send_from_directory, session, redirect, url_for, render_template_string
from openai import OpenAI

app = Flask(__name__, static_folder=".")
app.secret_key = os.getenv("FLASK_SECRET_KEY") or secrets.token_hex(32)
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY")) if os.getenv("OPENAI_API_KEY") else None
MODEL = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")
DB_PATH = os.getenv("RATINGS_DB", "ratings.db")

CONTEXT = """
You are SS AI, the smart portfolio assistant for Somnath Anil Solase.
Only state verified facts from this portfolio:
- Somnath Anil Solase is a Second Year Computer Science Engineering student at TKIET, Warananagar, affiliated with Shivaji University.
- Expected graduation year: 2029.
- About: interested in web development and building useful applications.
- Career goal: become a Software Developer.
- Skills/technologies listed as learning or using: HTML, CSS, JavaScript, Python, Flask, Git & GitHub, JSON. Do not claim expert-level proficiency.
- Languages: Marathi, Hindi, English.
- Contact email: somsolase5@gmail.com.
- Student Finance Governance is a deployed Flask/Python web application for demonstrating student records, fee tracking, payment details and expense management. Live demo: https://student-finance-governance.onrender.com. Source code: https://github.com/tkietwarana09-spec/Student-Finance-Governance.
- Student Expense Management System is planned/in progress, not complete. Do not describe it as a finished project.
- No verified internships, awards, certifications, or grades are supplied. Never invent them.
Be friendly, concise, professional, and answer in the language requested: en=English, mr=Marathi, hi=Hindi.
After the answer, give exactly one useful follow-up question and up to 3 short suggested questions.
Return ONLY valid JSON with keys: answer, follow_up, suggestions, image_topic.
image_topic must be one of: "dashboard", "coding", "technology", "none".
Use dashboard for questions about the Student Finance Governance interface/features; coding for code/programming explanations; technology for technology/skills explanations; otherwise none.
"""

def db():
    con = sqlite3.connect(DB_PATH)
    con.execute("CREATE TABLE IF NOT EXISTS ratings (id INTEGER PRIMARY KEY AUTOINCREMENT, stars INTEGER NOT NULL CHECK(stars BETWEEN 1 AND 5), message TEXT NOT NULL DEFAULT '', created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)")
    # Upgrade an older ratings database safely.
    columns = {row[1] for row in con.execute("PRAGMA table_info(ratings)").fetchall()}
    if "message" not in columns:
        con.execute("ALTER TABLE ratings ADD COLUMN message TEXT NOT NULL DEFAULT ''")
    con.execute("CREATE TABLE IF NOT EXISTS visits (id INTEGER PRIMARY KEY CHECK(id=1), total INTEGER NOT NULL DEFAULT 0)")
    con.execute("INSERT OR IGNORE INTO visits (id,total) VALUES (1,0)")
    con.execute("CREATE TABLE IF NOT EXISTS contact_messages (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL DEFAULT '', message TEXT NOT NULL, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)")
    con.commit()
    return con

@app.route("/")
def home():
    con = db()
    con.execute("UPDATE visits SET total = total + 1 WHERE id=1")
    con.commit()
    con.close()
    return send_from_directory(".", "index.html")

@app.route("/api/stats")
def stats():
    con = db()
    total = con.execute("SELECT total FROM visits WHERE id=1").fetchone()[0]
    con.close()
    return jsonify({"visits": total})

@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}
    message = (data.get("message") or "").strip()
    language = data.get("language", "en")
    if not message:
        return jsonify({"error": "Please enter a question"}), 400

    # Free offline knowledge-base mode: no API key or paid service required.
    q = message.lower()
    if any(k in q for k in ["project", "प्रोजेक्ट", "परियोजना", "काम"]):
        if any(k in q for k in ["second", "expense", "दुसरा", "दूसरा", "खर्च"]):
            answer = {
                "en": "The Student Expense Management System is currently planned / in progress. It is not presented as a completed project.",
                "mr": "Student Expense Management System हा सध्या नियोजन / प्रगतीच्या टप्प्यात आहे. तो पूर्ण झालेला Project म्हणून दाखवलेला नाही.",
                "hi": "Student Expense Management System अभी योजना / विकास की स्थिति में है। इसे पूरा हुआ प्रोजेक्ट नहीं बताया गया है."
            }.get(language, "The Student Expense Management System is currently planned / in progress.")
        else:
            answer = {
                "en": "Student Finance Governance is my deployed Flask/Python web application. It demonstrates student records, fee tracking, payment details and expense management. You can try the live demo or view its source code.",
                "mr": "Student Finance Governance हे माझे Deploy केलेले Flask/Python Web Application आहे. यात Student Records, Fee Tracking, Payment Details आणि Expense Management दाखवले आहे. तुम्ही Live Demo पाहू शकता किंवा Source Code तपासू शकता.",
                "hi": "Student Finance Governance मेरा Deploy किया हुआ Flask/Python Web Application है। इसमें Student Records, Fee Tracking, Payment Details और Expense Management दिखाया गया है।"
            }.get(language, "Student Finance Governance is my deployed Flask/Python web application.")
    elif any(k in q for k in ["skill", "technology", "technologies", "टेक्नॉलॉजी", "कौशल्य", "तकनीक", "कौशल"]):
        answer = {
            "en": "The technologies I am learning and using include HTML, CSS, JavaScript, Python, Flask, Git & GitHub, and JSON. I am continuing to improve through practical projects.",
            "mr": "मी HTML, CSS, JavaScript, Python, Flask, Git & GitHub आणि JSON शिकत आहे व Projects मध्ये वापरत आहे. Practical Projects मधून कौशल्ये सुधारत आहे.",
            "hi": "मैं HTML, CSS, JavaScript, Python, Flask, Git & GitHub और JSON सीख रहा हूँ और प्रोजेक्ट्स में उपयोग कर रहा हूँ।"
        }.get(language, "I am learning HTML, CSS, JavaScript, Python, Flask, Git & GitHub, and JSON.")
    elif any(k in q for k in ["education", "college", "study", "शिक्षण", "कॉलेज", "पढ़ाई", "शिक्षा"]):
        answer = {
            "en": "I am a Second Year Computer Science Engineering student at TKIET, Warananagar, affiliated with Shivaji University. My expected graduation year is 2029.",
            "mr": "मी TKIET, Warananagar येथे Shivaji University शी संलग्न Computer Science Engineering च्या Second Year मध्ये शिकत आहे. माझे Expected Graduation Year 2029 आहे.",
            "hi": "मैं TKIET, Warananagar में Shivaji University से संबद्ध Computer Science Engineering का Second Year छात्र हूँ। मेरा Expected Graduation Year 2029 है."
        }.get(language, "I am a Second Year Computer Science Engineering student at TKIET, Warananagar. Expected graduation: 2029.")
    elif any(k in q for k in ["goal", "future", "career", "ध्येय", "भविष्य", "लक्ष्य"]):
        answer = {
            "en": "My career goal is to become a Software Developer and build useful, reliable applications.",
            "mr": "माझे Career Goal Software Developer बनणे आणि उपयुक्त, विश्वासार्ह Applications तयार करणे हे आहे.",
            "hi": "मेरा Career Goal Software Developer बनना और उपयोगी, भरोसेमंद Applications बनाना है."
        }.get(language, "My career goal is to become a Software Developer.")
    elif any(k in q for k in ["name", "who are you", "about", "नाव", "तू कोण", "तुम कौन", "परिचय"]):
        answer = {
            "en": "I am Somnath Anil Solase, a Second Year Computer Science Engineering student interested in web development and building useful applications.",
            "mr": "मी Somnath Anil Solase आहे. मी Computer Science Engineering च्या Second Year मध्ये शिकत असून Web Development आणि उपयुक्त Applications तयार करण्यात मला रस आहे.",
            "hi": "मैं Somnath Anil Solase हूँ। मैं Computer Science Engineering के Second Year में हूँ और Web Development तथा उपयोगी Applications बनाने में रुचि रखता हूँ."
        }.get(language, "I am Somnath Anil Solase, a Computer Science Engineering student.")
    elif any(k in q for k in ["email", "contact", "ईमेल", "संपर्क"]):
        answer = {
            "en": "You can contact me at somsolase5@gmail.com or use the contact form on this portfolio.",
            "mr": "तुम्ही somsolase5@gmail.com या Email वर किंवा Portfolio वरील Contact Form द्वारे संपर्क करू शकता.",
            "hi": "आप somsolase5@gmail.com पर या Portfolio के Contact Form से संपर्क कर सकते हैं."
        }.get(language, "Contact: somsolase5@gmail.com")
    else:
        answer = {
            "en": "I can answer questions about Somnath's education, skills, career goal, contact details, and projects. Try asking about Student Finance Governance or the technologies used.",
            "mr": "मी Somnath चे शिक्षण, Skills, Career Goal, Contact आणि Projects याबद्दल माहिती देऊ शकतो. Student Finance Governance किंवा वापरलेल्या Technologies बद्दल विचारा.",
            "hi": "मैं Somnath की पढ़ाई, Skills, Career Goal, Contact और Projects के बारे में बता सकता हूँ। Student Finance Governance या उपयोग की गई Technologies के बारे में पूछें."
        }.get(language, "I can answer questions about this portfolio.")
    result = {
        "answer": answer,
        "follow_up": {"en": "Would you like to know more about the technologies used?", "mr": "वापरलेल्या Technologies बद्दल अधिक जाणून घ्यायचे आहे का?", "hi": "क्या आप उपयोग की गई Technologies के बारे में और जानना चाहेंगे?"}.get(language, "Would you like to know more?"),
        "suggestions": ["Explain my project", "What technologies do I use?", "Tell me about my education"],
        "image_url": None
    }
    return jsonify(result)

@app.route("/api/rate", methods=["POST"])
def rate():
    data = request.get_json(silent=True) or {}
    try:
        stars = int(data.get("rating"))
    except (TypeError, ValueError):
        return jsonify({"error": "Choose a star rating"}), 400
    if stars < 1 or stars > 5:
        return jsonify({"error": "Rating must be between 1 and 5"}), 400
    message = (data.get("message") or "").strip()
    if len(message) > 500:
        return jsonify({"error": "Message must be 500 characters or fewer"}), 400
    con = db()
    con.execute("INSERT INTO ratings (stars, message) VALUES (?, ?)", (stars, message))
    con.commit()
    con.close()
    return jsonify({"message": "Rating saved"}), 201

@app.route("/api/contact", methods=["POST"])
def contact():
    data = request.get_json(silent=True) or {}
    name = (data.get("name") or "").strip()
    message = (data.get("message") or "").strip()
    if not message:
        return jsonify({"error": "Please enter a message"}), 400
    if len(name) > 60 or len(message) > 1000:
        return jsonify({"error": "Please keep your name and message within the limits"}), 400
    con = db()
    con.execute("INSERT INTO contact_messages (name, message) VALUES (?, ?)", (name, message))
    con.commit()
    con.close()
    return jsonify({"message": "Message received"}), 201

ADMIN_HTML = """
<!doctype html><html><head><meta name="viewport" content="width=device-width,initial-scale=1"><title>SS Portfolio Admin</title>
<style>body{font-family:Arial;background:#0b1020;color:#eef2ff;padding:24px;max-width:1000px;margin:auto}.box{background:#151f36;padding:20px;border-radius:14px;margin:14px 0;overflow:auto}.stats{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}.stat{background:#202e4c;padding:16px;border-radius:12px}input,button{padding:12px;border-radius:8px;border:0}button{background:#9db4ff;font-weight:bold;cursor:pointer}table{width:100%;border-collapse:collapse;min-width:500px}td,th{padding:10px;border-bottom:1px solid #34415e;text-align:left;font-size:13px;vertical-align:top}.muted{color:#9aabc9;font-size:12px}h1{font-size:25px}@media(max-width:600px){.stats{grid-template-columns:1fr}}</style></head>
<body><h1>SS Portfolio — Admin Dashboard</h1>
{% if not logged_in %}<div class="box"><p>Owner login</p><form method="post"><input type="password" name="password" placeholder="Admin password" required><button>Log in</button></form><p>{{ error }}</p></div>
{% else %}<div class="stats"><div class="stat"><div class="muted">Portfolio visits</div><h2>{{ visits }}</h2></div><div class="stat"><div class="muted">Total ratings</div><h2>{{ total }}</h2></div><div class="stat"><div class="muted">Average rating</div><h2>{{ average }}/5 ★</h2></div></div>
<div class="box"><h3>Star breakdown</h3><table><tr><th>Stars</th><th>Count</th></tr>{% for stars,count in breakdown %}<tr><td>{{ stars }} ★</td><td>{{ count }}</td></tr>{% endfor %}</table></div>
<div class="box"><h3>Recent ratings & feedback</h3><table><tr><th>Rating</th><th>Message</th><th>Date (UTC)</th></tr>{% for stars,message,date in recent %}<tr><td>{{ stars }} ★</td><td>{{ message or '—' }}</td><td>{{ date }}</td></tr>{% endfor %}</table></div>
<div class="box"><h3>Contact messages</h3><table><tr><th>Name</th><th>Message</th><th>Date (UTC)</th></tr>{% for name,message,date in contacts %}<tr><td>{{ name or 'Visitor' }}</td><td>{{ message }}</td><td>{{ date }}</td></tr>{% else %}<tr><td colspan="3">No messages yet.</td></tr>{% endfor %}</table></div>
<form method="post" action="/admin/logout"><button>Log out</button></form>{% endif %}</body></html>
"""

@app.route("/admin/ratings", methods=["GET", "POST"])
def admin_ratings():
    password = os.getenv("ADMIN_PASSWORD")
    if not password:
        return "Set ADMIN_PASSWORD in your hosting environment first.", 503
    if request.method == "POST":
        if secrets.compare_digest(request.form.get("password", ""), password):
            session["ratings_admin"] = True
            return redirect(url_for("admin_ratings"))
        return render_template_string(ADMIN_HTML, logged_in=False, error="Incorrect password.")
    if not session.get("ratings_admin"):
        return render_template_string(ADMIN_HTML, logged_in=False, error="")
    con = db()
    total, avg = con.execute("SELECT COUNT(*), ROUND(AVG(stars),2) FROM ratings").fetchone()
    breakdown = con.execute("SELECT stars, COUNT(*) FROM ratings GROUP BY stars ORDER BY stars DESC").fetchall()
    recent = con.execute("SELECT stars, message, created_at FROM ratings ORDER BY id DESC LIMIT 50").fetchall()
    contacts = con.execute("SELECT name, message, created_at FROM contact_messages ORDER BY id DESC LIMIT 50").fetchall()
    visits = con.execute("SELECT total FROM visits WHERE id=1").fetchone()[0]
    con.close()
    return render_template_string(ADMIN_HTML, logged_in=True, total=total, average=avg or 0, breakdown=breakdown, recent=recent, contacts=contacts, visits=visits)

@app.route("/admin/logout", methods=["POST"])
def admin_logout():
    session.pop("ratings_admin", None)
    return redirect(url_for("admin_ratings"))

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", 5000)), debug=False)
