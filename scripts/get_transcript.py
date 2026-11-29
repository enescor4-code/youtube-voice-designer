"""Rakip videonun transkriptini ve konuşma üslubu istatistiklerini çıkarır.

Kullanım:
  python get_transcript.py <link|dosya> --out <klasör> [--lang en] [--segments "01:05-02:35"]
Sıra: 1) YouTube/TikTok altyazısı (yt-dlp, ücretsiz, kurulum gerekmez)
      2) Yerel dosyada faster-whisper (kuruluysa: pip install faster-whisper)
Çıktı: transkript.txt, transkript.json (kelime/dk, cümle uzunluğu, soru oranı, hitap ve dolgu kelimeleri)
"""
import argparse, json, re, shutil, subprocess, sys
from collections import Counter
from pathlib import Path

FILLERS = {
    "en": ["uh", "um", "you know", "i mean", "like", "well", "so", "right", "basically", "actually"],
    "tr": ["yani", "hani", "şey", "işte", "aslında", "bakın", "arkadaşlar", "dostlar", "tamam mı", "ee"],
    "es": ["eh", "este", "o sea", "bueno", "pues", "sabes", "mira", "vamos", "en plan", "digamos"],
    "pt": ["tipo", "né", "então", "olha", "sabe", "assim", "enfim"],
    "de": ["äh", "ähm", "also", "naja", "halt", "quasi", "weißt du", "eigentlich"],
    "fr": ["euh", "bah", "ben", "en fait", "tu vois", "bon", "quoi", "genre"],
    "it": ["ehm", "cioè", "allora", "insomma", "sai", "dai", "beh", "praticamente"],
}
ADDRESS = {
    "en": ["you", "your", "you're", "we", "guys", "folks", "friends"],
    "tr": ["sen", "siz", "senin", "sizin", "arkadaşlar", "dostlar", "biz"],
    "es": ["tú", "tu", "usted", "ustedes", "vos", "amigos", "chicos", "nosotros"],
    "pt": ["você", "vocês", "tu", "galera", "pessoal", "nós"],
    "de": ["du", "dein", "sie", "ihr", "leute", "wir"],
    "fr": ["tu", "toi", "vous", "les amis", "nous", "on"],
    "it": ["tu", "voi", "lei", "ragazzi", "amici", "noi"],
}


def to_sec(t):
    s = 0.0
    for p in t.replace(",", ".").split(":"):
        s = s * 60 + float(p)
    return s


def parse_vtt(path):
    """YouTube otomatik altyazısındaki tekrar eden satırları temizleyip (zaman, metin) listesi döndürür."""
    items, last = [], None
    blocks = Path(path).read_text(encoding="utf-8", errors="replace").split("\n\n")
    for b in blocks:
        lines = b.strip().splitlines()
        tl = next((l for l in lines if "-->" in l), None)
        if not tl:
            continue
        start = to_sec(tl.split("-->")[0].strip())
        texts = [re.sub(r"<[^>]+>", "", l).strip() for l in lines[lines.index(tl) + 1:]]
        texts = [t for t in texts if t]
        if not texts:
            continue
        t = texts[-1]
        if t != last:
            items.append((start, t)); last = t
    return items


def detect_lang(info):
    """Videonun konuşma dilini bulur. Sıra: YouTube'un orijinal otomatik altyazısı ('xx-orig'),
    video dil bilgisi, tek elle yüklenmiş altyazı, son çare 'en'."""
    auto = info.get("automatic_captions") or {}
    orig = [k[:-5] for k in auto if k.endswith("-orig")]
    if orig:
        return orig[0], "orijinal otomatik altyazı"
    meta = (info.get("language") or "").strip()
    if meta and meta.upper() not in ("NA", "NONE", "UND"):
        return meta.split("-")[0], "video dil bilgisi"
    manual = [k for k in (info.get("subtitles") or {}) if k != "live_chat"]
    if len(manual) == 1:
        return manual[0].split("-")[0], "tek elle yüklenmiş altyazı"
    return "en", "tespit edilemedi, İngilizce varsayıldı"


def from_subs(url, out, lang):
    ytdlp = shutil.which("yt-dlp")
    if not ytdlp:
        return None
    if not lang:
        r = subprocess.run([ytdlp, "--skip-download", "-J", "--no-playlist", url],
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        try:
            info = json.loads(r.stdout)
        except json.JSONDecodeError:
            info = {}
        lang, why = detect_lang(info)
        print(f"Dil: {lang} ({why})", file=sys.stderr)
    base = out / "subs"
    # Sadece videonun kendi dili ("en.*" çeviri altyazılarını da çeker ve YouTube 429 verir)
    subprocess.run([ytdlp, "--skip-download", "--ignore-errors", "--write-subs", "--write-auto-subs",
                    "--sub-langs", f"{lang},{lang}-orig", "--sub-format", "vtt", "-o", str(base), url],
                   capture_output=True)
    vtts = sorted(out.glob("subs*.vtt"), key=lambda p: (p.name != f"subs.{lang}.vtt", p.name))
    if not vtts:
        return None
    return parse_vtt(vtts[0]), lang, "altyazı (yt-dlp)"


def from_whisper(path, lang):
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        return None
    model = WhisperModel("small", device="auto", compute_type="int8")
    segs, info = model.transcribe(str(path), language=lang, vad_filter=True)
    return [(s.start, s.text.strip()) for s in segs], (lang or info.language), "faster-whisper (small)"


def stats(items, lang, segs):
    if segs:
        keep = []
        for a, b in segs:
            keep += [(t, x) for t, x in items if a <= t < b]
        span = sum(b - a for a, b in segs)
        items_w = keep
    else:
        items_w = items
        span = (items[-1][0] - items[0][0]) if len(items) > 1 else 0
    text = " ".join(x for _, x in items_w)
    text = re.sub(r"\[[^\]]+\]", " ", text)  # [music] vb.
    words = re.findall(r"[\wçğıöşüÇĞİÖŞÜ']+", text.lower())
    sents = [s for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]
    lw = (lang or "en")[:2]
    joined = " " + " ".join(words) + " "
    fill = {f: joined.count(f" {f} ") for f in FILLERS.get(lw, FILLERS["en"])}
    addr = {f: joined.count(f" {f} ") for f in ADDRESS.get(lw, ADDRESS["en"])}
    return {
        "kelime": len(words),
        "sure_sn": round(span, 1),
        "kelime_dk": round(len(words) / (span / 60), 1) if span > 0 else None,
        "ort_cumle_kelime": round(len(words) / max(1, len(sents)), 1) if any(c in text for c in ".!?") else None,
        "soru_orani": round(sum(s.strip().endswith("?") for s in sents) / max(1, len(sents)), 2),
        "hitap": {k: v for k, v in addr.items() if v},
        "dolgu": {k: v for k, v in fill.items() if v},
        "en_sik_kelimeler": [w for w, _ in Counter(w for w in words if len(w) > 3).most_common(15)],
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("source")
    ap.add_argument("--out", required=True)
    ap.add_argument("--lang")
    ap.add_argument("--segments", help='"mm:ss-mm:ss,..." sadece bu aralıkların istatistiği')
    a = ap.parse_args()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    res = None
    if re.match(r"https?://", a.source):
        res = from_subs(a.source, out, a.lang)
    if res is None:
        p = Path(a.source)
        if not p.exists():
            p = out / "full.wav"  # fetch_audio çıktısı
        if p.exists():
            res = from_whisper(p, a.lang)
    if res is None:
        raise SystemExit("Transkript alınamadı: altyazı yok ve faster-whisper kurulu değil "
                         "(python -m pip install faster-whisper). Transkriptsiz devam edilebilir.")
    items, lang, how = res
    segs = None
    if a.segments:
        segs = [tuple(to_sec(x) for x in s.split("-")) for s in a.segments.split(",")]
    st = stats(items, lang, segs)
    st.update({"kaynak": how, "dil": lang})
    (out / "transkript.txt").write_text("\n".join(f"[{int(t // 60):02d}:{int(t % 60):02d}] {x}" for t, x in items),
                                        encoding="utf-8")
    (out / "transkript.json").write_text(json.dumps(st, ensure_ascii=False, indent=2), encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps(st, ensure_ascii=False, indent=2))
    print(f"\nTranskript: {out / 'transkript.txt'}")


if __name__ == "__main__":
    main()
