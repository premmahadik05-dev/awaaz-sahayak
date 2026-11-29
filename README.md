# 🎙️ Awaaz Sahayak — बोलिए, योजना पाइए

![CI](https://github.com/<your-username>/awaaz-sahayak/actions/workflows/ci.yml/badge.svg)

A voice-first assistant that helps people who can't read forms find the government schemes they qualify for.
Speak your situation in **Hindi, Marathi, English, Gujarati, Bengali, Tamil or Telugu** ("मेरी फसल बारिश से बर्बाद हो गई, मैं 45 साल का किसान हूं"), and Awaaz Sahayak:

1. turns speech into text (browser Web Speech API: `hi-IN`, `mr-IN`, `en-IN`, `gu-IN`, `bn-IN`, `ta-IN`, `te-IN`);
2. extracts a profile: age, gender, farmer/artisan/senior/pregnant, state;
3. retrieves matching schemes from a curated knowledge base of 14 central and Maharashtra schemes, with keyword matching that tolerates inflected word forms in all seven languages;
4. filters by eligibility rules (age limits, gender, state);
5. **speaks back** the answer in the same language, with the documents needed and where to apply, and asks a follow-up question when age or occupation is missing.

Optional: set `LLM_API_KEY` to get a friendlier spoken answer from an LLM (any OpenAI-compatible API, Groq by default). The LLM may only rephrase the retrieved facts, and the app falls back to grounded templates if it fails. No key is needed to run the app.

## Features
| | Feature | Why it matters |
|---|---|---|
| 🗣️ | Voice in and out in **7 languages**: Hindi, Marathi, English, Gujarati, Bengali, Tamil, Telugu (incl. Hinglish) | Works for people who can't read or type |
| ✅ | **"Why you qualify"** chips on every scheme | Users and frontline workers can trust and verify the logic |
| 🚫 | Hard eligibility rules (age, gender, state) | Never suggests a scheme you can't get |
| 💬 | Asks a **follow-up by voice** when age or work is missing | No guessing |
| 📄 | **Document checklist** per scheme | One trip to the office is enough |
| 📞 | **One-tap helpline** calls (e.g. 14447, 14555) and 📍 nearest CSC | From answer to action in one tap |
| 📲 | **Share on WhatsApp**, copy, listen again | How India already shares information |
| 👍 | Anonymous **feedback** + live **impact dashboard** (`/stats`) | Measures whether answers help, without storing personal data |
| ⚡ | **Installable PWA**, app-shell caching, deep links (`/app?lang=mr&q=...`) | Fast on weak networks; links can be shared by NGOs and CSCs |
| 📱 | **Responsive** on phones, tablets and desktop; language remembered on the device | One app for field workers and offices |
| 🔒 | No login, nothing said is stored; LLM optional and grounded | Private and safe by design |

## Pages
| URL | What |
|---|---|
| `/` | Landing page |
| `/app` | Voice assistant (`?lang=hi\|mr\|en\|gu\|bn\|ta\|te&q=...` to pre-ask) |
| `/stats` | Live anonymous impact dashboard |
| `/docs` | Interactive API docs (OpenAPI) |

## Quick start (one command, no keys needed)
```bash
git clone <this repo> && cd awaaz-sahayak
docker compose up --build
# open http://localhost:8000 (landing) or http://localhost:8000/app (assistant) in Chrome
```
The app needs **no secret keys**. Optional: copy `.env.example` to `.env` and set `LLM_API_KEY` for friendlier LLM-phrased answers (any OpenAI-compatible API; Groq by default). Without it, answers come from grounded templates.

| Env var | Required | Default | Purpose |
|---|---|---|---|
| `PORT` | no | 8000 | Port the server listens on |
| `LLM_API_KEY` | no | empty | Enables optional LLM rephrasing |
| `LLM_BASE_URL` | no | Groq endpoint | OpenAI-compatible base URL |
| `LLM_MODEL` | no | llama-3.3-70b-versatile | Model name |
| `STATS_FILE` | no | empty | Path to persist anonymous counters |

## Run without Docker
```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```

## Try it
- Hindi: "मेरी फसल बारिश से बर्बाद हो गई, मैं 45 साल का किसान हूं" → crop insurance, PM-KISAN
- Marathi: "माझी आई 72 वर्षांची आहे, तिला ऑपरेशन करायचे आहे" → Ayushman Bharat (70+), old-age pension
- English: "I am a tailor, 35 years old, need a loan for tools" → PM Vishwakarma
- Gujarati: "હું સગર્ભા છું, ઉંમર 24" → PM Matru Vandana
- Bengali: "বৃষ্টিতে আমার ফসল নষ্ট হয়ে গেছে, আমি 45 বছরের কৃষক" → crop insurance, PM-KISAN
- Tamil: "என் அப்பாவுக்கு 72 வயது, அவருக்கு ஆபரேஷன் செய்ய வேண்டும்" → Ayushman Bharat (70+)
- Telugu: "నేను దర్జీని, వయసు 35, పనిముట్ల కోసం రుణం కావాలి" → PM Vishwakarma

## Deploy
**Render (free, Docker):** push this folder to GitHub → render.com → New → Web Service → pick the repo → Runtime: Docker → Create. The app reads `$PORT` automatically. Health check path: `/health`.
**Hugging Face Spaces:** New Space → SDK: Docker → upload the files → add `ENV PORT=7860` to the Dockerfile.

> Voice input needs **HTTPS + Chrome/Edge** (Android Chrome works best). Both Render and HF give HTTPS.

## API
| Method | Path | Body / Notes |
|---|---|---|
| POST | `/api/ask` | `{"text": "...", "lang": "hi\|mr\|en\|gu\|bn\|ta\|te"}` → profile, schemes (with `reasons`, `helpline`), spoken answer, follow-up |
| POST | `/api/feedback` | `{"helpful": true}`, anonymous |
| GET | `/api/stats` | anonymous counters for the dashboard |
| GET | `/api/schemes?lang=en` | the knowledge base |
| GET | `/health` | status |

## Tests
```bash
pip install -r requirements.txt -r requirements-dev.txt
pytest -q        # 33 behaviour tests: matching in 7 languages, eligibility rules, API
```
GitHub Actions runs the tests and a `docker compose up` health check on every push.

## Project structure
```
app/
  main.py          FastAPI routes (pages + API)
  engine.py        profile extraction, retrieval, eligibility rules, reasons, answer generation
  stats.py         anonymous counters (optional STATS_FILE to persist)
  schemes.json     knowledge base in en / hi / mr / gu / bn / ta / te: add schemes here
  static/
    landing.html   landing page
    index.html     voice assistant
    stats.html     impact dashboard
    manifest.webmanifest, sw.js, icons   installable PWA
tests/             pytest suite
.github/workflows/ci.yml
Dockerfile, docker-compose.yml
```

## Disclaimer
Scheme amounts and rules are summarised from official sources for guidance only. Users are told to confirm on the official portal or at a CSC centre before applying.
