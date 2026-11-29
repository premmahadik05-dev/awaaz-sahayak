Awaaz Sahayak
बोलिए, योजना पाइए — Speak your situation and discover government schemes you may be eligible for.

Awaaz Sahayak is a voice-first government-scheme assistant designed to make scheme information easier to access for people who may find forms and text-heavy websites difficult to use.

Users can describe their situation in Hindi, Marathi, English, Gujarati, Bengali, Tamil, or Telugu. The application converts speech to text in the browser, identifies relevant details, searches a curated knowledge base of 14 government schemes, checks eligibility conditions, and presents the result in the selected language.
Important: Awaaz Sahayak is an informational guide, not a government authority or a guarantee of eligibility. Scheme rules can change. Always confirm current details with the official scheme portal or a Common Service Centre (CSC) before applying.

✨ Features
- Voice-first interaction: Speech input and spoken responses using the browser's Web Speech APIs.
- Seven languages: Hindi, Marathi, English, Gujarati, Bengali, Tamil, and Telugu.
- Scheme matching: Searches a curated knowledge base of 14 central and Maharashtra schemes.
- Eligibility checks: Applies available age, gender, occupation, and state conditions before showing results.
- Transparent explanations: Shows simple reasons explaining why a scheme matched the user's situation.
- Follow-up questions: Asks for missing details, such as age or occupation, rather than silently assuming them.
- Application guidance: Displays scheme summaries, required documents, application information, official links, and available helpline numbers.
- Optional LLM support: Can use an OpenAI-compatible API to rephrase retrieved information. The application falls back to template-based responses if no key is configured or the LLM request fails.
- Anonymous impact dashboard: Displays aggregate usage and feedback counts at /stats.
- Installable PWA: Includes a web app manifest, icons, and service-worker app-shell caching.
- Responsive interface: Designed for mobile, tablet, and desktop screens.
- API documentation: FastAPI's interactive documentation is available at /docs.
🧰 Technology Stack
Layer	Technology
Backend	Python, FastAPI
Server	Uvicorn
Frontend	HTML, CSS, JavaScript
Voice input/output	Browser Web Speech APIs
Scheme knowledge base	JSON
Optional AI response phrasing	OpenAI-compatible Chat Completions API
Testing	pytest, HTTPX
Containerization	Docker, Docker Compose
CI	GitHub Actions


🗂️ Project Structure
awaaz-sahayak/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI pages and API routes
│   ├── engine.py               # Profile extraction, matching, eligibility, answers
│   ├── schemes.json            # 14-scheme multilingual knowledge base
│   ├── stats.py                # Anonymous aggregate counters
│   └── static/
│       ├── landing.html        # Landing page
│       ├── index.html          # Voice assistant interface
│       ├── stats.html          # Impact dashboard
│       ├── manifest.webmanifest
│       ├── sw.js               # Service worker
│       └── icons
├── tests/
│   └── test_engine.py          # Behaviour and API tests
├── .github/
│   └── workflows/
│       └── ci.yml              # Automated test and container checks
├── .env.example
├── .dockerignore
├── .gitignore
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── requirements-dev.txt
└── README.md
🚀 Getting Started
Prerequisites
Choose one of the following:
- Docker option: Docker and Docker Compose.
- Local Python option: Python 3.11 or later and pip.
Option 1: Run with Docker (recommended)
git clone https://github.com/<your-username>/awaaz-sahayak.git
cd awaaz-sahayak
docker compose up --build
Open these pages in your browser:
- Landing page: http://localhost:8000
- Voice assistant: http://localhost:8000/app
- Impact dashboard: http://localhost:8000/stats
- API documentation: http://localhost:8000/docs
- Health check: http://localhost:8000/health
To stop the application:
docker compose down
Option 2: Run with Python
git clone https://github.com/<your-username>/awaaz-sahayak.git
cd awaaz-sahayak

python -m venv .venv
Activate the virtual environment:
# Windows PowerShell
.venv\Scripts\Activate.ps1

# macOS / Linux
source .venv/bin/activate
Install dependencies and start the server:
pip install -r requirements.txt
uvicorn app.main:app --reload
Then visit http://localhost:8000.
⚙️ Configuration
The application works without an AI API key. LLM-based phrasing is optional.

To configure it, copy .env.example to .env and provide the values:
LLM_API_KEY=
LLM_BASE_URL=https://api.groq.com/openai/v1
LLM_MODEL=llama-3.3-70b-versatile
Variable	Required	Default	Description
PORT	No	8000	Port used by the Uvicorn server.
LLM_API_KEY	No	Empty	Enables optional LLM-based answer phrasing.
LLM_BASE_URL	No	https://api.groq.com/openai/v1	Base URL for an OpenAI-compatible API.
LLM_MODEL	No	llama-3.3-70b-versatile	Model identifier sent to the API.
STATS_FILE	No	Empty	Optional JSON file path for persisting aggregate statistics.


Keep API keys private. Do not commit .env or secrets to GitHub.
🗣️ Example Queries
Try speaking or typing a sentence like one of these:
Language	Example
Hindi	मैं 45 साल का किसान हूं और बारिश से मेरी फसल खराब हो गई है।
Marathi	मी 45 वर्षांचा शेतकरी आहे. पावसामुळे माझे पीक खराब झाले.
English	I am a 35-year-old tailor and need a loan for tools.
Gujarati	હું 24 વર્ષની સગર્ભા મહિલા છું.
Bengali	আমি ৪৫ বছরের কৃষক, বৃষ্টিতে আমার ফসল নষ্ট হয়েছে।
Tamil	எனக்கு 72 வயது, மருத்துவ சிகிச்சை தேவை.
Telugu	నేను 35 ఏళ్ల దర్జీని, పనిముట్ల కోసం రుణం కావాలి.


The assistant returns matching schemes when available, along with eligibility reasons and application information. It may ask a follow-up question when important profile information is missing.
🏛️ Scheme Knowledge Base
The project includes 14 scheme entries:
1. PM-KISAN
2. Pradhan Mantri Fasal Bima Yojana (PMFBY)
3. Kisan Credit Card (KCC)
4. Ayushman Bharat / PM-JAY
5. Pradhan Mantri Ujjwala Yojana
6. Pradhan Mantri Awaas Yojana – Gramin (PMAY-G)
7. Pradhan Mantri Jeevan Jyoti Bima Yojana (PMJJBY)
8. Pradhan Mantri Suraksha Bima Yojana (PMSBY)
9. Atal Pension Yojana (APY)
10. Indira Gandhi National Old Age Pension Scheme (IGNOAPS)
11. Pradhan Mantri Matru Vandana Yojana (PMMVY)
12. Sukanya Samriddhi Yojana (SSY)
13. PM Vishwakarma
14. Maharashtra's Mukhyamantri Majhi Ladki Bahin Yojana
Scheme content and translations are maintained in app/schemes.json. Review and update this file when scheme rules, benefits, official URLs, or document requirements change.
🔌 API Endpoints
Method	Endpoint	Description
GET	/health	Health status and basic application information.
POST	/api/ask	Matches a user's situation to relevant schemes.
POST	/api/feedback	Records anonymous helpful/not-helpful feedback.
GET	/api/stats	Returns aggregate usage statistics.
GET	/api/schemes?lang=en	Returns scheme information in the requested supported language.
GET	/docs	Interactive Swagger API documentation.


Example: Ask for schemes
curl -X POST "http://localhost:8000/api/ask" \
  -H "Content-Type: application/json" \
  -d '{"text":"I am a 45-year-old farmer from Maharashtra","lang":"en"}'
Supported lang values:
hi, mr, en, gu, bn, ta, te
Example feedback request:
curl -X POST "http://localhost:8000/api/feedback" \
  -H "Content-Type: application/json" \
  -d '{"helpful":true}'
🧪 Running Tests
Install development dependencies:
pip install -r requirements.txt -r requirements-dev.txt
Run the test suite:
pytest -q
The current test suite contains 33 tests covering multilingual matching, profile extraction, eligibility behaviour, follow-up questions, knowledge-base translations, and API routes.

GitHub Actions runs the configured checks when code is pushed or a pull request is opened.
☁️ Deployment
The project includes a Dockerfile and docker-compose.yml, so it can be deployed on a hosting platform that supports Docker containers.

A typical deployment process is:
1. Push the project to a GitHub repository.
2. Create a new web service on your Docker-compatible hosting provider.
3. Connect the GitHub repository and select Docker as the runtime.
4. Configure any optional environment variables.
5. Deploy the service.
6. Configure the health-check path as /health, if supported.
The application reads the PORT environment variable and defaults to port 8000.
Voice feature note
Browser speech recognition support varies by browser and device. Voice input generally works best in supported versions of Chrome or Edge and usually requires a secure HTTPS origin when deployed. If speech recognition is unavailable, users can still type their query.
🔐 Privacy and Responsible Use
- The application does not require user accounts or login.
- The backend's statistics module records aggregate counters and feedback, not the submitted query text or profile details.
- If STATS_FILE is configured, aggregate counters can be saved to the specified JSON file.
- If an LLM API key is configured, the user's text and retrieved scheme facts are sent to the configured LLM provider to generate a rephrased answer. Review that provider's privacy terms before enabling this option.
- Eligibility matching is based on the rules represented in the local knowledge base and should not be treated as an official eligibility decision.
🤝 Contributing
Contributions and suggestions are welcome.
1. Fork the repository.
2. Create a branch for your change: git checkout -b feature/your-change.
3. Make your changes and add or update tests where appropriate.
4. Run pytest -q.
5. Commit and push your branch.
6. Open a pull request describing your changes.
When adding or editing schemes, update all supported language fields in app/schemes.json and verify official information before submitting the change.
📄 License
No license file is currently included in this repository. Add a LICENSE file before distributing the project under an open-source license.
Built to make government scheme information easier to access through voice.
