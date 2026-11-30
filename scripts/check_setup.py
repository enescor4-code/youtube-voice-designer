"""YouTube Voice Designer bağımlılıklarını kontrol eder."""
import importlib.util, os, shutil, sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass
root = Path(__file__).resolve().parent.parent
inst = "install.ps1" if os.name == "nt" else "install.sh"
ok = True
print("Zorunlu:")
for name, hint in [("ffmpeg", "Windows: winget install Gyan.FFmpeg | macOS: brew install ffmpeg"),
                   ("ffprobe", "ffmpeg ile gelir"), ("yt-dlp", "python -m pip install yt-dlp")]:
    p = shutil.which(name); print(f"  [{'OK' if p else 'EKSİK'}] {name} {'' if p else '-> ' + hint}"); ok &= bool(p)
for mod, pkg in [("parselmouth", "praat-parselmouth"), ("numpy", "numpy")]:
    f = importlib.util.find_spec(mod) is not None
    print(f"  [{'OK' if f else 'EKSİK'}] {mod} {'' if f else '-> python -m pip install ' + pkg}"); ok &= f
print("Opsiyonel:")
dv = [root / ".venv-demucs" / "Scripts" / "python.exe", root / ".venv-demucs" / "bin" / "python"]
dm = any(p.exists() for p in dv) or importlib.util.find_spec("demucs") is not None
print(f"  [{'OK' if dm else '--'}] demucs: müzikli videolarda otomatik ses ayırma ({inst} -Demucs / --demucs)")
gk = bool(os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY"))
print(f"  [{'OK' if gk else '--'}] GEMINI_API_KEY: algısal dinleme (yoksa tını ve yaş ölçümlerden çıkarılır)")
kf = Path.home() / ".config" / "youtube-voice-designer" / "keys.env"
ek = bool(os.environ.get("ELEVENLABS_API_KEY")) or (kf.exists() and "ELEVENLABS_API_KEY=" in kf.read_text(encoding="utf-8"))
print(f"  [{'OK' if ek else '--'}] ElevenLabs API anahtarı: 'üret' ile sesi otomatik üretip seçme ({inst} -ElevenLabs / --elevenlabs)")
fw = importlib.util.find_spec("faster_whisper") is not None
print(f"  [{'OK' if fw else '--'}] faster-whisper: altyazısı olmayan videolar için transkript ({inst} -Whisper / --whisper)")
print("\nHazır." if ok else f"\nZorunlu eksikler var: {root / inst} çalıştır.")
