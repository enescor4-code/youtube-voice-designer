"""Prompt metinlerinin karakter sayısını ölçer ve kuralları kontrol eder (her dilde).
Kullanım: python count_chars.py voice.txt preview.txt varA.txt ...
Dosya adında 'preview' geçiyorsa Text to Preview kuralları uygulanır:
  alfabetik diller 750-1000 (asla <500), Japonca/Çince/Korece 250-450.
Diğer dosyalar Voice Description kabul edilir: 700-950 (asla >1000), İngilizce, yasak kelime kontrolü.
"""
import re, sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass
BANNED = ["reverb", "echo", "phone", "tape", "radio", "robotic", "filter", "strong accent", "studio quality",
          "broadcast quality"]
CJK = re.compile(r"[぀-ヿ㐀-鿿가-힯]")


def caps_words(t):
    """Tamamı büyük harf olan, en az 3 harfli kelimeler (her alfabede)."""
    out = []
    for w in re.findall(r"[^\W\d_]{3,}", t):
        if w.isupper():
            out.append(w)
    return out


for f in sys.argv[1:]:
    t = Path(f).read_text(encoding="utf-8-sig").strip()
    n = len(t)
    if "preview" in Path(f).name.lower():
        body = re.sub(r"\[[a-z ]+\]", "", t)
        cjk = len(CJK.findall(body)) / max(1, len(body.replace(" ", ""))) > 0.3
        lo, hi, minimum = (250, 450, 200) if cjk else (750, 1000, 500)
        ok = "OK" if lo <= n <= hi else (f"ÇOK KISA (<{minimum}!)" if n < minimum else f"sınır dışı (hedef {lo}-{hi})")
        tags = len(re.findall(r"\[[a-z ]+\]", t))
        caps = caps_words(body) if not cjk else ["(CJK: vurgu için büyük harf yok)"]
        digits = bool(re.search(r"\d", t))
        print(f"{f}: {n} karakter, {ok} | ses etiketi: {tags} (hedef 4-6) | BÜYÜK kelime: {caps} "
              f"(hedef 1) | rakam: {'VAR!' if digits else 'yok'}")
    else:
        ok = "OK" if 700 <= n <= 950 else ("AŞTI (>1000!)" if n > 1000 else "sınır dışı (hedef 700-950)")
        bad = [b for b in BANNED if b in t.lower()]
        first = t.splitlines()[0] if t else ""
        lang_ok = first.lower().startswith("native ")
        print(f"{f}: {n} karakter, {ok} | yasak kelime: {bad or 'yok'} | ilk satır: "
              f"{'OK (' + first[:60] + ')' if lang_ok else 'HATALI, Native <dil>, <lehçe>. ile başlamalı'}")
