# Video walkthrough script (~2 minutes 10 seconds, limit is 3:00)

Record on your phone or with OBS. Show the live link in Chrome. Keep it unlisted/public on YouTube or Loom.

**0:00–0:15 — Hook (face or voice-over)**
"Crores of Indians are eligible for government schemes but never claim them, because the information is in forms, in English, and on websites they can't read. What if they could just *ask*, in their own language?"

**0:15–0:25 — Introduce (show the landing page, then click "हिंदी में बोलिए")**
"This is Awaaz Sahayak. You speak your situation, and it tells you which schemes you qualify for, what documents you need, and where to apply — out loud."

**0:25–1:05 — Live demo (3 queries)**
1. Language menu → Hindi → tap mic → say: *"मेरी फसल बारिश से बर्बाद हो गई, मैं 45 साल का किसान हूं"* → let it speak the crop-insurance and PM-KISAN answer.
2. Switch to Marathi → say: *"माझी आई 72 वर्षांची आहे, तिला ऑपरेशन करायचे आहे"* → show Ayushman Bharat (every 70+ citizen is covered) and old-age pension.
3. Hindi → say: *"हमारे घर में गैस नहीं है"* → it suggests Ujjwala and **asks a follow-up** about age → answer "मेरी उम्र 30 साल है" → the result is refined.
4. Open the language menu → தமிழ் (Tamil) → tap the first example → the same engine answers and speaks in Tamil. "Seven languages today: Hindi, Marathi, English, Gujarati, Bengali, Tamil, Telugu."

**1:05–1:15 — Trust features (point at the screen)**
Show the green "why you qualify" chips, tap 📞 Call 14447, show 📍 nearest CSC and 👍 feedback. "Every answer explains why you qualify, and one tap calls the official helpline."

**1:15–1:40 — How it works (show README diagram or the code briefly)**
"Speech becomes text in the browser in seven Indian languages: Hindi, Marathi, English, Gujarati, Bengali, Tamil and Telugu. The engine extracts age, gender and occupation, retrieves schemes from a knowledge base of official scheme facts, filters them by eligibility rules, and speaks the answer back. An optional LLM only rephrases retrieved facts, so it can't make up amounts. Everything runs in a single Docker container."

**1:40–2:00 — Impact & next steps (open /stats)**
"It works on any cheap Android phone with Chrome, needs no literacy, and can sit at CSC centres or with ASHA and Anganwadi workers. Next: all 22 languages via Bhashini, a missed-call IVR version for feature phones, and live data from myScheme."

**2:00–2:10 — Close**
"Awaaz Sahayak — बोलिए, योजना पाइए."
