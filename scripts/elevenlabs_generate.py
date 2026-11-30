"""ElevenLabs Voice Design: önizleme üretir ve istenirse sesi hesaba kaydeder.

Anahtar: ELEVENLABS_API_KEY ortam değişkeni veya ~/.config/youtube-voice-designer/keys.env
(set_api_key.py ile kaydedilir). Anahtar asla ekrana yazılmaz.

  --check                                   Anahtar var mı? (VAR / YOK, + plan ve kalan karakter)
  --desc voice.txt --text preview.txt --out <klasör> [--model eleven_ttv_v3] [--seed N]
                                            3 önizleme üretir → onizleme_1.mp3 … + onizlemeler.json
                                            (KREDİ HARCAR)
  --save <generated_voice_id> --name "Ad" --desc voice.txt
                                            Seçilen önizlemeyi kullanıcının ses kütüphanesine kaydeder
  --dry-run                                 İstek gövdesini gösterir, hiçbir şey göndermez
"""
import argparse, base64, json, os, sys, time, urllib.error, urllib.request
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8"); sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass

API = "https://api.elevenlabs.io"
VAR = "ELEVENLABS_API_KEY"
KEY_FILE = Path.home() / ".config" / "youtube-voice-designer" / "keys.env"


def get_key():
    k = os.environ.get(VAR, "").strip()
    if k:
        return k
    if KEY_FILE.exists():
        for line in KEY_FILE.read_text(encoding="utf-8").splitlines():
            if line.startswith(VAR + "="):
                return line.split("=", 1)[1].strip() or None
    if sys.platform == "win32":  # setx ile kaydedilmiş ama bu oturuma henüz yüklenmemiş olabilir
        try:
            import winreg
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as h:
                return (winreg.QueryValueEx(h, VAR)[0] or "").strip() or None
        except Exception:
            pass
    return None


def call(method, path, key, body=None, query="", retries=2):
    data = json.dumps(body).encode("utf-8") if body is not None else None
    req = urllib.request.Request(API + path + query, data=data, method=method,
                                 headers={"xi-api-key": key, "Content-Type": "application/json"})
    for i in range(retries + 1):
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            msg = e.read().decode("utf-8", "replace")[:600]
            if e.code == 409 and i < retries:
                time.sleep(4); continue
            if "feature_not_available" in msg or "paid plan" in msg.lower():
                raise SystemExit("UCRETSIZ_PLAN: ElevenLabs API ile ses tasarlama sadece ücretli planlarda (Starter ve üstü) "
                                 "var. Promptu ElevenLabs sitesindeki Voice Design ekranına elle yapıştırarak ücretsiz "
                                 "planda da kullanabilirsiniz.")
            if "api_key_id_used_as_api_key" in msg or "invalid_api_key" in msg:
                raise SystemExit("HATA: kayıtlı anahtar geçersiz (anahtar yerine kimliği girilmiş olabilir; gerçek anahtar "
                                 "'sk_' ile başlar). set_api_key.py ile doğru anahtarı girin.")
            if e.code in (401, 403) and "permission" in msg.lower():
                raise SystemExit("HATA: anahtarın bu işlem için izni yok. ElevenLabs → Developers → API Keys → anahtarı "
                                 "düzenle: 'Voice Generation' = Access (ses tasarlama), 'Voices' = Write (sesi kaydetme) ve 'User' = Read açık olmalı. " + msg)
            if e.code in (401, 403):
                raise SystemExit("HATA: anahtar geçersiz veya bu işlem için yetkisi yok "
                                 "(set_api_key.py ile yeni anahtar girilebilir). " + msg)
            if e.code == 429 or "quota" in msg.lower() or "credit" in msg.lower():
                raise SystemExit("HATA: ElevenLabs kredisi/limiti yetersiz veya çok sık istek. " + msg)
            raise SystemExit(f"HATA: HTTP {e.code}: {msg}")
        except urllib.error.URLError as e:
            if i < retries:
                time.sleep(3); continue
            raise SystemExit(f"HATA: ElevenLabs'a ulaşılamadı ({e.reason})")


def read(p):
    return Path(p).read_text(encoding="utf-8-sig").strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--desc"); ap.add_argument("--text"); ap.add_argument("--out")
    ap.add_argument("--model", default="eleven_ttv_v3")
    ap.add_argument("--seed", type=int)
    ap.add_argument("--guidance", type=float, help="API guidance_scale (ham değer; verilmezse API varsayılanı)")
    ap.add_argument("--loudness", type=float, help="-1..1 (verilmezse API varsayılanı)")
    ap.add_argument("--save"); ap.add_argument("--name")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    key = get_key()
    if a.check:
        if not key:
            print("YOK"); return
        try:
            u = call("GET", "/v1/user", key)
        except SystemExit as ex:
            if "izni yok" in str(ex):
                print("VAR | plan/kredi bilgisi okunamadı ('User: Read' izni kapalı)"); return
            raise
        s = u.get("subscription", {}) or {}
        left = (s.get("character_limit") or 0) - (s.get("character_count") or 0)
        tier = s.get("tier", "?")
        note = " | UYARI: ücretsiz planda API ile ses tasarlanamaz (ücretli plan gerekir)" if tier == "free" else ""
        print(f"VAR | plan: {tier} | kalan karakter: {left}{note}")
        return

    if a.save:
        if not (a.name and a.desc):
            raise SystemExit("--save için --name ve --desc gerekli")
        body = {"voice_name": a.name, "voice_description": read(a.desc)[:1000], "generated_voice_id": a.save}
        if a.dry_run:
            print(json.dumps(body, ensure_ascii=False, indent=2)); return
        if not key:
            raise SystemExit("YOK: anahtar kayıtlı değil (set_api_key.py)")
        r = call("POST", "/v1/text-to-voice", key, body)
        print(f"KAYDEDILDI: voice_id={r.get('voice_id')} | ad: {r.get('name', a.name)}")
        return

    if not (a.desc and a.text and a.out):
        raise SystemExit("--desc, --text ve --out gerekli (veya --check / --save)")
    desc, text = read(a.desc), read(a.text)
    if len(text) < 100 or len(text) > 1000:
        raise SystemExit(f"Text to Preview 100-1000 karakter olmalı (şu an {len(text)})")
    if len(desc) > 1000:
        raise SystemExit(f"Voice Description en fazla 1000 karakter olmalı (şu an {len(desc)})")
    body = {"voice_description": desc, "text": text, "model_id": a.model, "auto_generate_text": False}
    if a.seed is not None: body["seed"] = a.seed
    if a.guidance is not None: body["guidance_scale"] = a.guidance
    if a.loudness is not None: body["loudness"] = a.loudness
    if a.dry_run:
        print(json.dumps({**body, "voice_description": f"<{len(desc)} karakter>", "text": f"<{len(text)} karakter>"},
                         ensure_ascii=False, indent=2)); return
    if not key:
        raise SystemExit("YOK: anahtar kayıtlı değil (set_api_key.py)")

    r = call("POST", "/v1/text-to-voice/design", key, body, query="?output_format=mp3_44100_128")
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    meta = []
    for i, p in enumerate(r.get("previews", []), 1):
        f = out / f"onizleme_{i}.mp3"
        f.write_bytes(base64.b64decode(p["audio_base_64"]))
        meta.append({"dosya": str(f), "generated_voice_id": p.get("generated_voice_id"),
                     "sure_sn": p.get("duration_secs"), "dil": p.get("language")})
        print(f"{f}  ({p.get('duration_secs', 0):.1f} sn)")
    (out / "onizlemeler.json").write_text(json.dumps({"model": a.model, "onizlemeler": meta}, ensure_ascii=False,
                                                      indent=2), encoding="utf-8")
    if not meta:
        raise SystemExit("HATA: ElevenLabs önizleme döndürmedi")
    print(f"{len(meta)} önizleme kaydedildi: {out}")


if __name__ == "__main__":
    main()
