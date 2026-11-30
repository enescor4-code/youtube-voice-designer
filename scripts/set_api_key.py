"""ElevenLabs API anahtarını kullanıcıdan AYRI BİR PENCEREDE alır ve kullanıcının bilgisayarına kaydeder.

Anahtar sohbete, ekrana veya bu scriptin çıktısına HİÇ yazılmaz. Script sadece sonucu söyler:
  KAYDEDILDI / GECERSIZ / IPTAL / HATA
Kayıt yeri: ~/.config/youtube-voice-designer/keys.env (sadece bu kullanıcı okuyabilir).
Kullanım: python set_api_key.py            (pencere açar, kullanıcı yapıştırana kadar bekler)
          python set_api_key.py --remove   (kayıtlı anahtarı siler)
"""
import json, os, shutil, subprocess, sys, tempfile, urllib.error, urllib.request
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8"); sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass

KEY_DIR = Path.home() / ".config" / "youtube-voice-designer"
KEY_FILE = KEY_DIR / "keys.env"
VAR = "ELEVENLABS_API_KEY"
TITLE = "YouTube Voice Designer"
PROMPT = ("ElevenLabs API anahtarınızı yapıştırın / Paste your ElevenLabs API key\n"
          "(elevenlabs.io → Developers → API Keys)")


def ask_tk():
    import tkinter as tk
    from tkinter import simpledialog
    root = tk.Tk(); root.withdraw()
    try:
        root.attributes("-topmost", True)
    except Exception:
        pass
    val = simpledialog.askstring(TITLE, PROMPT, show="*", parent=root)
    root.destroy()
    return val


def ask_windows_console():
    """tkinter yoksa: yeni bir PowerShell penceresi açar, gizli girişle anahtarı geçici dosyaya yazar."""
    fd, tmp = tempfile.mkstemp(suffix=".txt"); os.close(fd)
    ps = (f"$Host.UI.RawUI.WindowTitle='{TITLE}'; Write-Host 'ElevenLabs API key (gizli / hidden):'; "
          f"$s=Read-Host -AsSecureString; $b=[Runtime.InteropServices.Marshal]::SecureStringToBSTR($s); "
          f"$p=[Runtime.InteropServices.Marshal]::PtrToStringBSTR($b); "
          f"[IO.File]::WriteAllText('{tmp}', $p)")
    subprocess.run(["powershell", "-NoProfile", "-Command",
                    f"Start-Process powershell -Wait -ArgumentList '-NoProfile','-Command',\"{ps}\""])
    try:
        return Path(tmp).read_text(encoding="utf-8-sig").strip() or None
    finally:
        try:
            Path(tmp).unlink()
        except Exception:
            pass


def ask_mac():
    r = subprocess.run(["osascript", "-e",
                        f'display dialog "{PROMPT}" default answer "" with hidden answer with title "{TITLE}"',
                        "-e", "text returned of result"], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else None


def ask_linux():
    if shutil.which("zenity"):
        r = subprocess.run(["zenity", "--password", "--title", TITLE], capture_output=True, text=True)
        return r.stdout.strip() if r.returncode == 0 else None
    return None


def ask():
    try:
        return ask_tk()
    except Exception:
        pass
    if sys.platform == "win32":
        return ask_windows_console()
    if sys.platform == "darwin":
        return ask_mac()
    return ask_linux()


def validate(key):
    req = urllib.request.Request("https://api.elevenlabs.io/v1/user", headers={"xi-api-key": key})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            json.loads(r.read().decode("utf-8"))
        return True, ""
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", "replace").lower()
        if e.code in (401, 403) and "permission" in body:
            return True, "anahtar geçerli ama 'User: Read' izni kapalı; kalan kredi gösterilemez"
        if "api_key_id_used_as_api_key" in body:
            return False, ("anahtarın kimliği (ID) girildi, anahtarın kendisi değil. Gerçek anahtar 'sk_' ile başlar "
                           "ve sadece oluşturulduğu an gösterilir; kaybolduysa ElevenLabs'ta yeni anahtar oluşturun")
        if e.code in (400, 401, 403) and ("invalid_api_key" in body or e.code != 400):
            return False, "anahtar reddedildi (yanlış kopyalanmış veya silinmiş olabilir)"
        return True, f"doğrulanamadı (HTTP {e.code}), yine de kaydedildi"
    except Exception:
        return True, "internet yok, doğrulanamadı; yine de kaydedildi"


def save(key):
    KEY_DIR.mkdir(parents=True, exist_ok=True)
    lines = []
    if KEY_FILE.exists():
        lines = [l for l in KEY_FILE.read_text(encoding="utf-8").splitlines() if not l.startswith(VAR + "=")]
    lines.append(f"{VAR}={key}")
    KEY_FILE.write_text("\n".join(lines) + "\n", encoding="utf-8")
    try:
        os.chmod(KEY_FILE, 0o600)
    except Exception:
        pass


def main():
    if "--remove" in sys.argv:
        if KEY_FILE.exists():
            rest = [l for l in KEY_FILE.read_text(encoding="utf-8").splitlines() if not l.startswith(VAR + "=")]
            KEY_FILE.write_text("\n".join(rest) + ("\n" if rest else ""), encoding="utf-8")
        print("SILINDI")
        return
    key = ask()
    if not key:
        print("IPTAL: anahtar girilmedi")
        sys.exit(2)
    key = key.strip().strip('"').strip("'")
    if len(key) < 20 or " " in key:
        print("GECERSIZ: bu bir API anahtarına benzemiyor")
        sys.exit(3)
    if not key.startswith("sk_"):
        print("GECERSIZ: ElevenLabs API anahtarları 'sk_' ile başlar. Muhtemelen anahtarın kimliği (ID) kopyalandı; "
              "anahtar sadece oluşturulduğu an gösterilir, kaybolduysa yeni anahtar oluşturun")
        sys.exit(3)
    ok, note = validate(key)
    if not ok:
        print(f"GECERSIZ: {note}")
        sys.exit(3)
    save(key)
    print("KAYDEDILDI" + (f" ({note})" if note else ""))


if __name__ == "__main__":
    main()
