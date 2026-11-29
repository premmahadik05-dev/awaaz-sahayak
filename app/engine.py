"""Awaaz Sahayak matching engine.

Pipeline: spoken text -> profile extraction (age, gender, occupation, state, needs)
-> grounded retrieval over the scheme knowledge base -> eligibility filtering
-> spoken answer in the user's language (template, or an optional LLM that is
only allowed to use the retrieved scheme facts).
"""
from __future__ import annotations

import json
import math
import os
import re
import urllib.request
from pathlib import Path

KB_PATH = Path(__file__).with_name("schemes.json")
SCHEMES: list[dict] = json.loads(KB_PATH.read_text(encoding="utf-8"))

# Native digits for Devanagari, Gujarati, Bengali, Tamil and Telugu -> ASCII
DEVANAGARI_DIGITS = str.maketrans("०१२३४५६७८९૦૧૨૩૪૫૬૭૮૯০১২৩৪৫৬৭৮৯௦௧௨௩௪௫௬௭௮௯౦౧౨౩౪౫౬౭౮౯",
                                  "0123456789" * 5)
LANGS = ("hi", "mr", "en", "gu", "bn", "ta", "te")

# Cue words per profile attribute (English, romanised Hindi/Marathi and 6 Indian scripts)
CUES = {
    "farmer": ["ખેડૂત", "ખેતી", "কৃষক", "চাষি", "চাষ", "விவசாய", "రైతు", "వ్యవసాయ", "farmer", "farming", "kisan", "kheti", "shetkari", "crop", "किसान", "खेती", "शेतकरी", "शेती", "फसल", "पीक"],
    "female": ["મહિલા", "સ્ત્રી", "માતા", "પત્ની", "વિધવા", "মহিলা", "স্ত্রী", "বিধবা", " মা ", "பெண்", "அம்மா", "மனைவி", "విధవ", "మహిళ", "అమ్మ", "భార్య", "వితంతు", "woman", "women", "wife", "widow", "mother", "housewife", "pregnant", "mahila", "महिला", "औरत", "पत्नी",
               "विधवा", "गृहिणी", "गर्भवती", "गरोदर", "बायको", " आई ", " मां ", " माँ ", "लाडकी"],
    "male": ["પતિ", "પુરુષ", "পুরুষ", "স্বামী", " ஆண் ", "கணவர்", "భర్త", "పురుషుడ", " man ", "husband", "पति", "आदमी", "नवरा", "पुरुष"],
    "pregnant": ["સગર્ભા", "ગર્ભવતી", "গর্ভবতী", "கர்ப்பிணி", "கர்ப்ப", "గర్భిణీ", "గర్భవతి", "pregnant", "pregnancy", "garbhvati", "गर्भवती", "गरोदर", "प्रसूती", "प्रसव"],
    "senior": ["વૃદ્ધ", "ઘરડા", "বৃদ্ধ", "বয়স্ক", "முதிய", "முதியோர்", "వృద్ధ", "ముసలి", "old age", "elderly", "senior", "is old", "are old", "aged parent", "budhapa", "बुज़ुर्ग", "बुजुर्ग", "बूढ़", "वृद्ध", "म्हातार", "ज्येष्ठ"],
    "artisan": ["સુથાર", "દરજી", "કુંભાર", "વાળંદ", "લુહાર", "કારીગર", "ছুতোর", "দর্জি", "কুমোর", "নাপিত", "কামার", "কারিগর", "தச்சர்", "தையல்", "குயவர்", "கொல்லர்", "கைவினை", "వడ్రంగి", "దర్జీ", "కుమ్మరి", "కమ్మరి", "చేతివృత్తి", "carpenter", "tailor", "potter", "barber", "blacksmith", "cobbler", "mason", "weaver", "artisan",
                "बढ़ई", "दर्जी", "कुम्हार", "नाई", "लोहार", "कारीगर", "सुतार", "शिंपी", "कुंभार", "न्हावी", "कारागीर"],
    "poor": ["ગરીબ", "મજૂર", "રેશન", "গরিব", "দরিদ্র", "মজুর", "রেশন", "ஏழை", "கூலி", "ரேஷன்", "పేద", "కూలీ", "రేషన్", "poor", "bpl", "garib", "गरीब", "बीपीएल", " रेशन", " राशन", "ration card", "daily wage", "मजदूर", "मजूर", "labour"],
    "maharashtra": ["મહારાષ્ટ્ર", "মহারাষ্ট্র", "மகாராஷ்டிர", "మహారాష్ట్ర", "maharashtra", "महाराष्ट्र", "pune", "mumbai", "nashik", "nagpur", "पुणे", "मुंबई", "नाशिक", "नागपूर"],
    "girl_child": ["દીકરી", "মেয়ে", "কন্যা", "மகள்", "కూతురు", "ఆడపిల్ల", "daughter", "beti", "बेटी", "मुलगी", "ladki"],
}

AGE_PATTERNS = [
    r"(\d{1,3})\s*(?:years?|yrs?|saal|sal|varsh|वर्ष|साल|वर्षे|वर्षांचा|वर्षांची|वर्षाचा|वर्षाची|बरस|વર્ષ|বছর|வயது|ఏళ్ల|ఏళ్లు|సంవత్సరాల)",
    r"(?:age|umar|umr|वय|उम्र|उमर|ઉંમર|বয়স|வயது|వయసు|వయస్సు)\D{0,12}(\d{1,3})",
    r"(?:i am|i'm|im|main|mai|मैं|मी|હું|আমি|நான்|నేను|எனக்கு|నాకు)\s+(\d{1,3})(?!\d)",
]

LANG_TEXT = {
    "en": {
        "intro": "Based on what you told me, these schemes may help you.",
        "none": "I could not find a matching scheme yet. Tell me a little more: who is this for, their age, and what help is needed — money, health, house, farming or pension?",
        "ask_age": "To check eligibility better, please tell me the age of the person.",
        "ask_work": "What work do you do — farming, daily wages, a craft like tailoring, or something else?",
        "docs": "Documents needed",
        "apply": "How to apply",
        "disclaimer": "Please confirm the latest rules on the official site or at a CSC centre before applying.",
    },
    "hi": {
        "intro": "आपने जो बताया, उसके हिसाब से ये योजनाएं आपकी मदद कर सकती हैं।",
        "none": "अभी कोई मिलती योजना नहीं मिली। थोड़ा और बताइए: यह किसके लिए है, उनकी उम्र क्या है, और कैसी मदद चाहिए — पैसा, इलाज, घर, खेती या पेंशन?",
        "ask_age": "पात्रता सही से जांचने के लिए कृपया उम्र बताइए।",
        "ask_work": "आप क्या काम करते हैं — खेती, मज़दूरी, दर्जी जैसा कारीगरी का काम, या कुछ और?",
        "docs": "ज़रूरी कागज़",
        "apply": "आवेदन कैसे करें",
        "disclaimer": "आवेदन से पहले सरकारी वेबसाइट या CSC केंद्र पर ताज़ा नियम ज़रूर जांच लें।",
    },
    "mr": {
        "intro": "तुम्ही सांगितलेल्या माहितीनुसार, या योजना तुम्हाला मदत करू शकतात.",
        "none": "अजून जुळणारी योजना सापडली नाही. थोडे अधिक सांगा: हे कोणासाठी आहे, त्यांचे वय किती आहे, आणि कोणती मदत हवी आहे — पैसे, उपचार, घर, शेती की पेन्शन?",
        "ask_age": "पात्रता नीट तपासण्यासाठी कृपया वय सांगा.",
        "ask_work": "तुम्ही काय काम करता — शेती, मजुरी, शिंपी काम सारखे कारागिरी, की दुसरे काही?",
        "docs": "लागणारी कागदपत्रे",
        "apply": "अर्ज कसा करावा",
        "disclaimer": "अर्ज करण्यापूर्वी अधिकृत संकेतस्थळावर किंवा CSC केंद्रात नवीन नियम नक्की तपासा.",
    },
    "gu": {
        "intro": "તમે જે કહ્યું તે મુજબ, આ યોજનાઓ તમને મદદ કરી શકે છે.",
        "none": "હજી કોઈ મેળ ખાતી યોજના મળી નથી. થોડું વધુ કહો: આ કોના માટે છે, તેમની ઉંમર કેટલી છે, અને કેવી મદદ જોઈએ — પૈસા, સારવાર, ઘર, ખેતી કે પેન્શન?",
        "ask_age": "પાત્રતા બરાબર તપાસવા માટે કૃપા કરીને ઉંમર જણાવો.",
        "ask_work": "તમે શું કામ કરો છો — ખેતી, મજૂરી, દરજીકામ જેવું કારીગરીનું કામ, કે બીજું કંઈ?",
        "docs": "જરૂરી દસ્તાવેજો",
        "apply": "અરજી કેવી રીતે કરવી",
        "disclaimer": "અરજી કરતાં પહેલાં સત્તાવાર વેબસાઇટ અથવા CSC કેન્દ્ર પર નવા નિયમો જરૂર તપાસો.",
    },
    "bn": {
        "intro": "আপনি যা বললেন, সেই অনুযায়ী এই প্রকল্পগুলি আপনার কাজে আসতে পারে।",
        "none": "এখনও মিল থাকা কোনো প্রকল্প পাইনি। আরেকটু বলুন: এটি কার জন্য, তাঁর বয়স কত, আর কী সাহায্য দরকার — টাকা, চিকিৎসা, বাড়ি, চাষ না পেনশন?",
        "ask_age": "যোগ্যতা ঠিকভাবে যাচাই করতে অনুগ্রহ করে বয়স বলুন।",
        "ask_work": "আপনি কী কাজ করেন — চাষ, দিনমজুরি, দর্জির মতো কারিগরি কাজ, নাকি অন্য কিছু?",
        "docs": "প্রয়োজনীয় কাগজপত্র",
        "apply": "কীভাবে আবেদন করবেন",
        "disclaimer": "আবেদনের আগে সরকারি ওয়েবসাইটে বা CSC কেন্দ্রে সর্বশেষ নিয়ম অবশ্যই যাচাই করুন।",
    },
    "ta": {
        "intro": "நீங்கள் சொன்னதன் அடிப்படையில், இந்தத் திட்டங்கள் உங்களுக்கு உதவலாம்.",
        "none": "இன்னும் பொருந்தும் திட்டம் கிடைக்கவில்லை. இன்னும் கொஞ்சம் சொல்லுங்கள்: இது யாருக்கு, அவர்களின் வயது என்ன, என்ன உதவி தேவை — பணம், சிகிச்சை, வீடு, விவசாயம் அல்லது ஓய்வூதியம்?",
        "ask_age": "தகுதியைச் சரியாகப் பார்க்க, தயவுசெய்து வயதைச் சொல்லுங்கள்.",
        "ask_work": "நீங்கள் என்ன வேலை செய்கிறீர்கள் — விவசாயம், கூலி வேலை, தையல் போன்ற கைவினை, அல்லது வேறு ஏதாவது?",
        "docs": "தேவையான ஆவணங்கள்",
        "apply": "எப்படி விண்ணப்பிப்பது",
        "disclaimer": "விண்ணப்பிக்கும் முன் அதிகாரப்பூர்வ இணையதளத்தில் அல்லது CSC மையத்தில் சமீபத்திய விதிகளைச் சரிபார்க்கவும்.",
    },
    "te": {
        "intro": "మీరు చెప్పిన దాని ప్రకారం, ఈ పథకాలు మీకు ఉపయోగపడవచ్చు.",
        "none": "ఇంకా సరిపోయే పథకం దొరకలేదు. ఇంకొంచెం చెప్పండి: ఇది ఎవరి కోసం, వారి వయసు ఎంత, ఏ సహాయం కావాలి — డబ్బు, చికిత్స, ఇల్లు, వ్యవసాయం లేదా పెన్షన్?",
        "ask_age": "అర్హతను సరిగ్గా చూడటానికి దయచేసి వయసు చెప్పండి.",
        "ask_work": "మీరు ఏ పని చేస్తారు — వ్యవసాయం, కూలీ పని, దర్జీ వంటి చేతివృత్తి, లేదా ఇంకేదైనా?",
        "docs": "కావలసిన పత్రాలు",
        "apply": "ఎలా దరఖాస్తు చేయాలి",
        "disclaimer": "దరఖాస్తు చేసే ముందు అధికారిక వెబ్‌సైట్‌లో లేదా CSC కేంద్రంలో తాజా నియమాలను తప్పక తనిఖీ చేయండి.",
    },
}


def _has(text: str, words: list[str]) -> bool:
    return any(w in text for w in words)


def extract_profile(text: str, lang: str) -> dict:
    t = " " + text.lower().translate(DEVANAGARI_DIGITS) + " "
    age = None
    for pat in AGE_PATTERNS:
        m = re.search(pat, t)
        if m:
            val = int(m.group(1))
            if 0 < val < 120:
                age = val
                break
    is_male = bool(re.search(r"\b(man|male|husband|father of|boy)\b", t)) or _has(t, CUES["male"])
    is_self_male = bool(re.search(r"\b(i am a|i'm a)\s+(man|male)\b", t)) or _has(t, ["मैं पुरुष", "मी पुरुष", "હું પુરુષ", "আমি পুরুষ", "நான் ஆண்", "నేను పురుషుడ"])
    if is_self_male:
        gender = "male"
    else:
        gender = "female" if _has(t, CUES["female"]) else ("male" if is_male else None)
    profile = {
        "age": age,
        "gender": gender,
        "farmer": _has(t, CUES["farmer"]),
        "pregnant": _has(t, CUES["pregnant"]),
        "senior": _has(t, CUES["senior"]) or (age is not None and age >= 60),
        "artisan": _has(t, CUES["artisan"]),
        "poor": _has(t, CUES["poor"]),
        "girl_child": _has(t, CUES["girl_child"]),
        "state": "maharashtra" if (_has(t, CUES["maharashtra"]) or lang == "mr") else None,
    }
    if profile["pregnant"]:
        profile["gender"] = "female"
    if age is not None and age < 60:
        profile["senior"] = False  # "old age" talk from a young person is about planning, not senior schemes
    return profile


# --- retrieval: idf-weighted keyword matching that tolerates Hindi/Marathi inflections ---
def _tokens(s: str) -> list[str]:
    return [w for w in re.split(r"[\s,.?!।;:\"'()/–-]+", s.lower()) if len(w) >= 3]


_DOC_TOKENS = {s["id"]: set(_tokens(s["keywords"] + " " + s["name"]["en"])) for s in SCHEMES}
_DF: dict[str, int] = {}
for toks in _DOC_TOKENS.values():
    for w in toks:
        _DF[w] = _DF.get(w, 0) + 1
_N = len(SCHEMES)


def _lexical_score(scheme_id: str, query: str) -> float:
    q = query.lower()
    score = 0.0
    for w in _DOC_TOKENS[scheme_id]:
        if w in q:  # substring match handles किसानों / शेतकऱ्यांना style inflections
            score += math.log(1 + _N / _DF[w])
    return score


TAG_BOOST = {"farmer": "farmer", "pregnant": "pregnant", "senior": "senior", "artisan": "artisan",
             "poor": "poor", "girl_child": "girl_child"}


def eligible(s: dict, p: dict) -> bool:
    age = p["age"]
    if age is not None:
        if s["min_age"] and age < s["min_age"]:
            return False
        if s["max_age"] and age > s["max_age"]:
            return False
    if s["gender"] == "female" and p["gender"] == "male":
        return False
    if s["state"] and p["state"] and s["state"] != p["state"]:
        return False
    if s["state"] and not p["state"]:
        return False  # don't suggest state schemes when we don't know the state
    if "senior" in s["tags"] and not p["senior"]:
        return False
    return True


def match(text: str, lang: str = "hi", top_k: int = 3) -> dict:
    lang = lang if lang in LANG_TEXT else "hi"
    profile = extract_profile(text, lang)
    ranked = []
    for s in SCHEMES:
        if not eligible(s, profile):
            continue
        score = _lexical_score(s["id"], text)
        for flag, tag in TAG_BOOST.items():
            if profile.get(flag) and tag in s["tags"]:
                score += 2.5
        if profile["gender"] == "female" and "woman" in s["tags"]:
            score += 1.5
        if profile["age"] and profile["age"] >= 70 and s["id"] == "pmjay":
            score += 3.0  # every 70+ citizen is covered under Ayushman Vay Vandana
        if score > 0:
            ranked.append((score, s))
    ranked.sort(key=lambda x: -x[0])
    if ranked:  # drop weak matches so the spoken answer stays short and relevant
        best = ranked[0][0]
        ranked = [(sc, s) for sc, s in ranked if sc >= 0.4 * best]
    results = [s for _, s in ranked[:top_k]]

    follow_up = None
    if profile["age"] is None:
        follow_up = LANG_TEXT[lang]["ask_age"]
    elif not (profile["farmer"] or profile["artisan"] or profile["senior"] or profile["pregnant"]):
        follow_up = LANG_TEXT[lang]["ask_work"]

    answer = llm_answer(text, results, lang) or template_answer(results, lang)
    if follow_up and len(results) < 3:
        answer = f"{answer} {follow_up}"
    return {
        "profile": profile,
        "answer": answer,
        "follow_up": follow_up,
        "schemes": [
            {
                "id": s["id"], "name": s["name"][lang], "summary": s["summary"][lang],
                "documents": s["documents"][lang], "apply": s["apply"][lang], "url": s["url"],
                "reasons": reasons_for(s, profile, text, lang), "helpline": helpline_of(s),
            }
            for s in results
        ],
    }


REASON_TEXT = {
    "en": {"age": "Age {a} fits ({r})", "farmer": "You are a farmer", "female": "For women",
           "pregnant": "Pregnant / new mother", "senior": "Senior citizen", "senior70": "Every citizen 70+ is covered",
           "artisan": "Traditional artisan", "state": "Maharashtra resident", "need": "Matches what you asked for",
           "girl": "For a daughter", "any": "any age", "plus": "{x}+", "range": "{x}-{y}"},
    "hi": {"age": "उम्र {a} सही है ({r})", "farmer": "आप किसान हैं", "female": "महिलाओं के लिए",
           "pregnant": "गर्भवती / नई मां", "senior": "वरिष्ठ नागरिक", "senior70": "70+ हर नागरिक को लाभ",
           "artisan": "पारंपरिक कारीगर", "state": "महाराष्ट्र निवासी", "need": "आपकी ज़रूरत से मेल खाती है",
           "girl": "बेटी के लिए", "any": "कोई भी उम्र", "plus": "{x}+ साल", "range": "{x}-{y} साल"},
    "mr": {"age": "वय {a} योग्य ({r})", "farmer": "तुम्ही शेतकरी आहात", "female": "महिलांसाठी",
           "pregnant": "गरोदर / नवमाता", "senior": "ज्येष्ठ नागरिक", "senior70": "70+ प्रत्येक नागरिकाला लाभ",
           "artisan": "पारंपरिक कारागीर", "state": "महाराष्ट्र रहिवासी", "need": "तुमच्या गरजेशी जुळते",
           "girl": "मुलीसाठी", "any": "कोणतेही वय", "plus": "{x}+ वर्षे", "range": "{x}-{y} वर्षे"},
    "gu": {"age": "ઉંમર {a} યોગ્ય ({r})", "farmer": "તમે ખેડૂત છો", "female": "મહિલાઓ માટે",
           "pregnant": "સગર્ભા / નવી માતા", "senior": "વરિષ્ઠ નાગરિક", "senior70": "70+ દરેક નાગરિકને લાભ",
           "artisan": "પરંપરાગત કારીગર", "state": "મહારાષ્ટ્ર નિવાસી", "need": "તમારી જરૂરિયાત સાથે મેળ",
           "girl": "દીકરી માટે", "any": "કોઈપણ ઉંમર", "plus": "{x}+ વર્ષ", "range": "{x}-{y} વર્ષ"},
    "bn": {"age": "বয়স {a} মানানসই ({r})", "farmer": "আপনি কৃষক", "female": "মহিলাদের জন্য",
           "pregnant": "গর্ভবতী / নতুন মা", "senior": "প্রবীণ নাগরিক", "senior70": "70+ প্রত্যেক নাগরিক সুবিধা পান",
           "artisan": "ঐতিহ্যবাহী কারিগর", "state": "মহারাষ্ট্রের বাসিন্দা", "need": "আপনার প্রয়োজনের সঙ্গে মেলে",
           "girl": "কন্যার জন্য", "any": "যেকোনো বয়স", "plus": "{x}+ বছর", "range": "{x}-{y} বছর"},
    "ta": {"age": "வயது {a} பொருந்தும் ({r})", "farmer": "நீங்கள் விவசாயி", "female": "பெண்களுக்கு",
           "pregnant": "கர்ப்பிணி / புதிய தாய்", "senior": "மூத்த குடிமகன்", "senior70": "70+ ஒவ்வொரு குடிமகனுக்கும் பலன்",
           "artisan": "பாரம்பரியக் கைவினைஞர்", "state": "மகாராஷ்டிர வசிப்பவர்", "need": "உங்கள் தேவைக்குப் பொருந்தும்",
           "girl": "மகளுக்கு", "any": "எந்த வயதும்", "plus": "{x}+ வயது", "range": "{x}-{y} வயது"},
    "te": {"age": "వయసు {a} సరిపోతుంది ({r})", "farmer": "మీరు రైతు", "female": "మహిళలకు",
           "pregnant": "గర్భిణీ / కొత్త తల్లి", "senior": "సీనియర్ సిటిజన్", "senior70": "70+ ప్రతి పౌరుడికి ప్రయోజనం",
           "artisan": "సాంప్రదాయ చేతివృత్తి కళాకారుడు", "state": "మహారాష్ట్ర నివాసి", "need": "మీ అవసరానికి సరిపోతుంది",
           "girl": "కూతురి కోసం", "any": "ఏ వయసైనా", "plus": "{x}+ ఏళ్లు", "range": "{x}-{y} ఏళ్లు"},
}


def reasons_for(s: dict, p: dict, text: str, lang: str) -> list[str]:
    """Plain-language 'why you qualify' chips, so users can see the logic."""
    R = REASON_TEXT[lang]
    out = []
    if p["age"] is not None and (s["min_age"] or s["max_age"]):
        if s["min_age"] and s["max_age"]:
            rng = R["range"].format(x=s["min_age"], y=s["max_age"])
        else:
            rng = R["plus"].format(x=s["min_age"])
        out.append(R["age"].format(a=p["age"], r=rng))
    if s["id"] == "pmjay" and p["age"] and p["age"] >= 70:
        out.append(R["senior70"])
    for flag, key in (("farmer", "farmer"), ("pregnant", "pregnant"), ("artisan", "artisan"), ("senior", "senior"), ("girl_child", "girl")):
        tag = TAG_BOOST[flag]
        if p.get(flag) and tag in s["tags"]:
            out.append(R[key])
    if s["gender"] == "female" and p["gender"] == "female" and not p["pregnant"]:
        out.append(R["female"])
    if s["state"] and p["state"] == s["state"]:
        out.append(R["state"])
    if _lexical_score(s["id"], text) > 0 and len(out) < 3:
        out.append(R["need"])
    return out[:3]


HELPLINE_RE = re.compile(r"(?:helpline|हेल्पलाइन|હેલ્પલાઇન|হেল্পলাইন|உதவி எண்|హెల్ప్‌లైన్)\s*(\d{4,6})")


def helpline_of(s: dict) -> str | None:
    m = HELPLINE_RE.search(s["apply"]["en"])
    return m.group(1) if m else None


def template_answer(results: list[dict], lang: str) -> str:
    L = LANG_TEXT[lang]
    if not results:
        return L["none"]
    parts = [L["intro"]]
    for i, s in enumerate(results, 1):
        parts.append(f"{i}. {s['name'][lang]}: {s['summary'][lang]} {L['docs']}: {s['documents'][lang]}.")
    parts.append(L["disclaimer"])
    return " ".join(parts)


def llm_answer(text: str, results: list[dict], lang: str) -> str | None:
    """Optional: rephrase with an OpenAI-compatible LLM, grounded only in retrieved facts."""
    key = os.getenv("LLM_API_KEY")
    if not key or not results:
        return None
    base = os.getenv("LLM_BASE_URL", "https://api.groq.com/openai/v1")
    model = os.getenv("LLM_MODEL", "llama-3.3-70b-versatile")
    lang_name = {"en": "English", "hi": "simple Hindi", "mr": "simple Marathi", "gu": "simple Gujarati",
                 "bn": "simple Bengali", "ta": "simple Tamil", "te": "simple Telugu"}[lang]
    facts = json.dumps([{k: s[k] if k in ("url",) else s[k][lang] for k in ("name", "summary", "documents", "apply", "url")}
                        for s in results], ensure_ascii=False)
    prompt = (
        f"You are a kind voice helper for rural Indian citizens. Reply in {lang_name}, in under 90 words, "
        "as natural spoken sentences (no markdown, no lists, no URLs). Use ONLY the scheme facts given; "
        "never invent amounts or rules. End by telling them to confirm at a CSC centre.\n"
        f"User said: {text}\nScheme facts: {facts}"
    )
    body = json.dumps({"model": model, "messages": [{"role": "user", "content": prompt}], "temperature": 0.2}).encode()
    req = urllib.request.Request(f"{base}/chat/completions", data=body,
                                 headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=12) as r:
            return json.loads(r.read())["choices"][0]["message"]["content"].strip()
    except Exception:
        return None  # fall back to the grounded template
