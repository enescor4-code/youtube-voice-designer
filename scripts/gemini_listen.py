"""Sesi Gemini'ye dinletip algısal ses tarifini alır (Claude'un 'kulağı').

Kullanım:
  set GEMINI_API_KEY=...   (PowerShell: $env:GEMINI_API_KEY="...")
  python gemini_listen.py clip.mp3 [--json algi.json] [--model gemini-2.5-flash] [--lang tr]
Not: Ses dosyası Google Gemini API'ye gönderilir. Bağımlılık yok (sadece standart kütüphane).
"""
import argparse, base64, json, os, sys, urllib.request, urllib.error
from pathlib import Path

PROMPT = """You are an expert voice casting director and phonetician. Listen ONLY to the main speaking voice
(ignore music and sound effects). Return STRICT JSON with these keys:
{
 "perceived_gender": "", "perceived_age_range": "e.g. 38-46", "age_confidence": "low|medium|high",
 "language": "", "regional_accent": "", "accent_thickness": "none|slight|moderate|thick",
 "pitch_level": "low|mid-low|medium|mid-high|high", "pitch_movement": "monotone|controlled|expressive|very dramatic",
 "timbre_words": ["4-6 concrete words"], "texture": "breathiness, rasp, vocal fry, smoothness, lived-in quality",
 "resonance": "chest|mouth|nasal|mixed + perceived body size",
 "pace": "slow|measured|conversational|fast|very fast", "pace_variation": "",
 "pause_style": "", "sentence_endings": "falling-confident|natural|suspended|rising",
 "emphasis_style": "how key words are stressed",
 "energy": "low|calm|medium|lively|high", "emotion": ["2-3 adjectives"],
 "delivery_archetype": "e.g. documentary narrator, friendly explainer, storyteller, news-like, ASMR, talking-head vlogger",
 "authority_vs_warmth": "",
 "mic_and_room": "close/dry vs distant/roomy, compression feel",
 "background_music": "none|low|medium|high",
 "human_or_synthetic": "human|likely synthetic TTS|unclear", "synthetic_evidence": "",
 "what_makes_it_work": ["3 qualities that make this voice effective for this kind of video"],
 "signature_traits": ["2-3 traits that make it uniquely identifiable"],
 "weaknesses": ["anything tiring, flat or unnatural"],
 "one_paragraph_description": "a 3-4 sentence casting description, no real person names"
}
Be concrete. Never name or guess a real person."""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("audio")
    ap.add_argument("--json")
    ap.add_argument("--model", default=os.environ.get("GEMINI_MODEL", "gemini-2.5-flash"))
    a = ap.parse_args()
    key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if not key:
        raise SystemExit("GEMINI_API_KEY yok. https://aistudio.google.com/apikey adresinden alıp ortam değişkeni olarak ayarla.")
    p = Path(a.audio)
    data = p.read_bytes()
    if len(data) > 18 * 1024 * 1024:
        raise SystemExit("Dosya 18 MB'tan büyük. Daha kısa clip.mp3 kullan.")
    mime = {".mp3": "audio/mp3", ".wav": "audio/wav", ".m4a": "audio/aac", ".flac": "audio/flac",
            ".ogg": "audio/ogg"}.get(p.suffix.lower(), "audio/mp3")
    body = {
        "contents": [{"parts": [{"inline_data": {"mime_type": mime, "data": base64.b64encode(data).decode()}},
                                {"text": PROMPT}]}],
        "generationConfig": {"temperature": 0.2, "responseMimeType": "application/json"},
    }
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{a.model}:generateContent"
    req = urllib.request.Request(url, data=json.dumps(body).encode(), method="POST",
                                 headers={"Content-Type": "application/json", "x-goog-api-key": key})
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            resp = json.loads(r.read())
    except urllib.error.HTTPError as e:
        raise SystemExit(f"Gemini hata {e.code}: {e.read().decode(errors='replace')[:800]}")
    text = "".join(pt.get("text", "") for pt in resp["candidates"][0]["content"]["parts"])
    try:
        out = json.loads(text)
    except json.JSONDecodeError:
        out = {"ham_cevap": text}
    out["_model"] = a.model
    sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=2))
    if a.json:
        Path(a.json).write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
