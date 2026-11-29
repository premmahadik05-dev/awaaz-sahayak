"""Behaviour tests for Awaaz Sahayak. Run: pytest -q"""
import pytest
from fastapi.testclient import TestClient

from app.engine import SCHEMES, extract_profile, match
from app.main import app

client = TestClient(app)


def ids(text, lang):
    return [s["id"] for s in match(text, lang)["schemes"]]


# ---------- matching in all seven languages ----------
@pytest.mark.parametrize("text,lang,expected", [
    ("मेरी फसल बारिश से बर्बाद हो गई, मैं 45 साल का किसान हूं", "hi", "pmfby"),
    ("meri crop kharab ho gayi, main kisan hoon 50 saal", "hi", "pmfby"),
    ("माझी आई 72 वर्षांची आहे, तिला ऑपरेशन करायचे आहे", "mr", "pmjay"),
    ("मी गरोदर आहे, वय 24", "mr", "pmmvy"),
    ("I am a tailor, 35 years old, need a loan for tools", "en", "pm-vishwakarma"),
    ("My daughter is 5, I want to save for her education", "en", "ssy"),
    ("हमारे घर में गैस नहीं है, चूल्हे पर खाना बनाती हूं", "hi", "ujjwala"),
    ("I'm 28 and do daily wage work, what about my old age?", "en", "apy"),
    ("મારો પાક વરસાદથી બગડી ગયો, હું 45 વર્ષનો ખેડૂત છું", "gu", "pmfby"),
    ("હું સગર્ભા છું, ઉંમર 24", "gu", "pmmvy"),
    ("বৃষ্টিতে আমার ফসল নষ্ট হয়ে গেছে, আমি 45 বছরের কৃষক", "bn", "pmfby"),
    ("আমার বাবার বয়স 72, ওঁর অপারেশন করাতে হবে", "bn", "pmjay"),
    ("என் அப்பாவுக்கு 72 வயது, அவருக்கு ஆபரேஷன் செய்ய வேண்டும்", "ta", "pmjay"),
    ("நான் கர்ப்பிணி, வயது 24", "ta", "pmmvy"),
    ("వర్షం వల్ల నా పంట నష్టపోయింది, నేను 45 ఏళ్ల రైతును", "te", "pmfby"),
    ("నేను దర్జీని, వయసు 35, పనిముట్ల కోసం రుణం కావాలి", "te", "pm-vishwakarma"),
])
def test_expected_scheme_is_matched(text, lang, expected):
    assert expected in ids(text, lang)


# ---------- eligibility rules are hard filters ----------
def test_young_person_never_gets_old_age_pension():
    assert "ignoaps" not in ids("I'm 28 and do daily wage work, what about my old age?", "en")


def test_age_limit_excludes_life_cover_after_50():
    assert "pmjjby" not in ids("I am 62 years old, I want life insurance", "en")


def test_men_do_not_get_women_only_schemes():
    out = ids("I am a man, 30 years old, we cook on a wood stove, need gas connection", "en")
    assert "ujjwala" not in out


def test_state_scheme_needs_matching_state():
    assert "ladki-bahin" not in ids("I am a woman, 30 years old, need monthly money", "en")


def test_every_70_plus_citizen_gets_ayushman():
    assert ids("my father is 75 years old and needs hospital treatment", "en")[0] == "pmjay"


# ---------- profile extraction ----------
def test_devanagari_digits_are_parsed():
    assert extract_profile("मैं ४५ साल का किसान हूं", "hi")["age"] == 45


def test_operation_is_not_mistaken_for_ration_card():
    assert extract_profile("तिला ऑपरेशन करायचे आहे", "mr")["poor"] is False


def test_follow_up_when_age_missing():
    r = match("मेरी फसल खराब हो गई", "hi")
    assert r["follow_up"]


def test_gibberish_returns_no_scheme_and_asks():
    r = match("hello", "en")
    assert r["schemes"] == [] and r["follow_up"]


# ---------- answers are grounded and explained ----------
def test_answer_uses_only_knowledge_base_amounts():
    r = match("मैं 45 साल का किसान हूं", "hi")
    assert "6,000" in r["answer"]  # PM-KISAN amount comes from schemes.json


def test_reasons_and_helpline_are_returned():
    s = match("मेरी फसल बारिश से बर्बाद हो गई, मैं 45 साल का किसान हूं", "hi")["schemes"][0]
    assert s["reasons"] and s["helpline"] == "14447"


def test_knowledge_base_is_complete_in_all_languages():
    for s in SCHEMES:
        for field in ("name", "summary", "documents", "apply"):
            assert set(s[field]) == {"en", "hi", "mr", "gu", "bn", "ta", "te"}, (s["id"], field)


# ---------- API ----------
def test_api_routes():
    assert client.get("/health").json()["status"] == "ok"
    for path in ("/", "/app", "/stats", "/manifest.webmanifest", "/sw.js"):
        assert client.get(path).status_code == 200, path
    r = client.post("/api/ask", json={"text": "मी शेतकरी आहे, वय 40", "lang": "mr"})
    assert r.status_code == 200 and r.json()["schemes"]
    assert client.post("/api/feedback", json={"helpful": True}).json()["ok"]
    st = client.get("/api/stats").json()
    assert st["queries"] >= 1 and st["feedback"]["up"] >= 1


def test_native_digits_in_new_scripts_are_parsed():
    assert extract_profile("ઉંમર ૪૫", "gu")["age"] == 45
    assert extract_profile("বয়স ৩০", "bn")["age"] == 30
    assert extract_profile("வயது ௬௫", "ta")["age"] == 65
    assert extract_profile("వయసు ౨౪", "te")["age"] == 24


def test_tamil_year_word_is_not_read_as_male():
    # "ஆண்டு" (year) contains "ஆண்" (man); only the standalone word should count
    assert extract_profile("நான் 3 ஆண்டுகளாக வேலை செய்கிறேன்", "ta")["gender"] is None


def test_api_answers_in_every_language():
    for lang in ("hi", "mr", "en", "gu", "bn", "ta", "te"):
        r = client.post("/api/ask", json={"text": "farmer 45", "lang": lang})
        assert r.status_code == 200, lang


def test_api_rejects_bad_language():
    assert client.post("/api/ask", json={"text": "hi", "lang": "fr"}).status_code == 422
