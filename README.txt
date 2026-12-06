SS AI PORTFOLIO — SETUP GUIDE

FILES
- index.html: responsive portfolio website and SS AI chat interface
- app.py: Flask backend for AI chat
- requirements.txt: Python packages
- .env.example: example environment variables (never put a real API key in GitHub)

RUN LOCALLY
1. Extract this ZIP.
2. Install Python 3.10+ and open a terminal in this folder.
3. Install packages: pip install -r requirements.txt
4. Run: python app.py
5. Open http://127.0.0.1:5000 in your browser.

IMPORTANT
- The portfolio website works as a static page, but the built-in portfolio knowledge-base assistant works without an API key. Optional generative AI can be enabled later with a valid API key.
- Voice input uses the browser Web Speech API and may work best in supported Chrome browsers with microphone permission.
- Spoken answers use browser speech synthesis. Voice availability varies by device/browser.
- The built-in knowledge-base assistant has no per-question API charge. Optional generative AI, if enabled later, can incur separate API charges.
- Never upload your real API key to GitHub or include it in index.html.
- Student Finance Governance Live Demo: https://student-finance-governance.onrender.com
- Student Finance Governance Source Code: https://github.com/tkietwarana09-spec/Student-Finance-Governance
- Test the live demo before presenting it; Render free services may sleep when idle.
- Project 2 is honestly marked planned/in progress.
- Replace any portfolio details only with accurate information.

DEPLOYMENT
Deploy the Flask app to a Python hosting service that supports environment variables. Set the start command to:
gunicorn app:app
Then add the deployed URL as the Live Demo link only after testing it.


INTERACTIVE FEATURES
- Direct 1-to-5-star selection; visitors can submit a rating with an optional message or choose Only Rating.
- A thank-you confirmation appears after a successful rating submission.
- Project detail popups show verified project descriptions, features, technologies, and links.
- Interactive skill cards describe the technologies being learned and used.
- Visitor counter shows total homepage loads (not unique people).
- Contact form saves visitor messages for the owner to review in the admin dashboard.
- SS AI answers portfolio questions using a built-in knowledge base in English, Marathi and Hindi; no paid API key is required.

ADMIN & DATA STORAGE
- Ratings, optional feedback messages, contact messages, and visit totals are stored in SQLite in ratings.db.
- To view them, set ADMIN_PASSWORD in the hosting environment and open /admin/ratings.
- Set FLASK_SECRET_KEY to a long private random value on the host.
- The admin dashboard is password protected; never share the password.
- If the hosting service uses an ephemeral filesystem, configure a persistent disk for ratings.db or data may be lost after restarts/deploys.
- The visitor counter measures homepage loads, not unique visitors; automated requests may also increase it.
- Do not collect or enter sensitive personal information in feedback/contact messages.

VOICE
- Listen attempts to select a matching-language voice with a female-sounding voice name when the browser provides one.
- Actual available voices depend on the visitor's device/browser; a female voice cannot be guaranteed on every device.

PROJECT CONTENT
- Project cards and AI facts still need the final confirmed project details before replacing or adding your next project.


PORTFOLIO PROJECT LINKS
- The Student Finance Governance card now opens the live Render demo and the new GitHub repository.
- GitHub profile links point to the new account: https://github.com/tkietwarana09-spec
- Project 2 remains marked planned / in progress until its implementation is ready.

RENDER DEPLOYMENT NOTES
- Deploy this portfolio as a Flask Web Service using:
  Build command: pip install -r requirements.txt
  Start command: gunicorn --bind 0.0.0.0:$PORT app:app
- Set FLASK_SECRET_KEY and ADMIN_PASSWORD as private environment variables.
- Set OPENAI_API_KEY only if you intend to enable live AI responses. Keep it out of GitHub and the browser.
- Configure persistent storage for ratings.db if the hosting platform's filesystem is ephemeral.
- Set OPENAI_API_KEY only if you intend to enable live AI responses. Keep it out of GitHub and the browser.
- Configure persistent storage for ratings.db if the hosting platform's filesystem is ephemeral.
