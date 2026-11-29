"""Rakip videodan analiz için ses çıkarır.

Kullanım:
  python fetch_audio.py <link|dosya> --out <klasör> [--segments "00:45-01:40,06:10-06:50"]
                        [--clip-seconds 90] [--isolate auto|always|never]
Çıktı: full.wav (mono 24 kHz), clip.wav, clip.mp3, info.json
"""
import argparse, json, os, re, shutil, subprocess, sys
from pathlib import Path


def run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", **kw)
    if r.returncode != 0:
        sys.stderr.write(r.stderr[-3000:])
        raise SystemExit(f"Komut başarısız: {cmd[0]}")
    return r


def tool(name):
    p = shutil.which(name)
    if not p:
        raise SystemExit(f"'{name}' bulunamadı. check_setup.py çalıştır.")
    return p


def demucs_python():
    """Skill'in kendi Demucs ortamı, yoksa demucs kurulu mevcut Python."""
    base = Path(__file__).resolve().parent.parent / ".venv-demucs"
    for p in (base / "Scripts" / "python.exe", base / "bin" / "python"):
        if p.exists():
            return str(p)
    import importlib.util
    return sys.executable if importlib.util.find_spec("demucs") else None


def to_sec(t):
    parts = [float(x) for x in t.strip().split(":")]
    s = 0.0
    for p in parts:
        s = s * 60 + p
    return s


def duration(ffprobe, path):
    r = run([ffprobe, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)])
    return float(r.stdout.strip())


def lufs(ffmpeg, path):
    r = subprocess.run([ffmpeg, "-hide_banner", "-nostats", "-i", str(path), "-af", "ebur128", "-f", "null", "-"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    m = re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)
    return float(m[-1]) if m else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("source")
    ap.add_argument("--out", required=True)
    ap.add_argument("--segments", help='"mm:ss-mm:ss,..." analiz parçaları')
    ap.add_argument("--clip-seconds", type=float, default=90)
    ap.add_argument("--isolate", choices=["auto", "always", "never"], default="auto",
                    help="Demucs vokal ayırma: auto = sadece müzik algılanırsa (varsayılan)")
    a = ap.parse_args()

    ffmpeg, ffprobe = tool("ffmpeg"), tool("ffprobe")
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    src = a.source
    meta = {"kaynak": src}

    if re.match(r"https?://", src):
        ytdlp = tool("yt-dlp")
        tmpl = str(out / "source.%(ext)s")
        run([ytdlp, "-f", "bestaudio/best", "--no-playlist", "-o", tmpl,
             "--print-json", "--no-simulate", src])
        cands = [p for p in out.glob("source.*") if p.suffix not in (".json", ".part")]
        if not cands:
            raise SystemExit("İndirme sonrası dosya bulunamadı.")
        src_file = cands[0]
    else:
        src_file = Path(src)
        if not src_file.exists():
            raise SystemExit(f"Dosya yok: {src_file}")

    full = out / "full.wav"
    run([ffmpeg, "-y", "-hide_banner", "-loglevel", "error", "-i", str(src_file),
         "-vn", "-ac", "1", "-ar", "24000", str(full)])

    total = duration(ffprobe, full)
    meta["sure_sn"] = round(total, 1)

    if a.segments:
        segs = []
        for part in a.segments.split(","):
            s, e = part.split("-")
            segs.append((to_sec(s), to_sec(e)))
    else:
        start = min(max(total * 0.10, 15.0), max(0.0, total - a.clip_seconds))
        segs = [(start, min(total, start + a.clip_seconds))]
    meta["parcalar_sn"] = [[round(s, 1), round(e, 1)] for s, e in segs]

    # parçaları kes ve birleştir
    parts = []
    for i, (s, e) in enumerate(segs):
        p = out / f"_part{i}.wav"
        run([ffmpeg, "-y", "-hide_banner", "-loglevel", "error", "-ss", str(s), "-to", str(e),
             "-i", str(full), "-ac", "1", "-ar", "24000", str(p)])
        parts.append(p)
    clip = out / "clip.wav"
    if len(parts) == 1:
        shutil.move(parts[0], clip)
    else:
        lst = out / "_list.txt"
        lst.write_text("".join(f"file '{p.name}'\n" for p in parts), encoding="utf-8")
        run([ffmpeg, "-y", "-hide_banner", "-loglevel", "error", "-f", "concat", "-safe", "0",
             "-i", str(lst), "-c", "copy", str(clip)], cwd=str(out))
        for p in parts:
            p.unlink(missing_ok=True)
        lst.unlink(missing_ok=True)

    # --- müzik varsa sadece analiz parçasında vokal ayır (Demucs, yerel, anahtarsız) ---
    meta["muzik_suphesi"] = None
    meta["vokal_ayrildi"] = False
    if a.isolate != "never":
        need = a.isolate == "always"
        if not need:
            try:
                sys.path.insert(0, str(Path(__file__).parent))
                import voice_analyze
                need = voice_analyze.analyze(str(clip))["muzik_suphesi"]
                meta["muzik_suphesi"] = need
            except BaseException as e:  # analiz başarısızsa ayırmayı zorlama
                print(f"UYARI: müzik kontrolü yapılamadı ({e})", file=sys.stderr)
        if need:
            py = demucs_python()
            if not py:
                print("UYARI: müzik var ama Demucs kurulu değil (check_setup.py). Ayırmasız devam.", file=sys.stderr)
            else:
                print("Müzik algılandı: Demucs ile ses ayrılıyor (90 sn için CPU'da ~1-2 dk)...", file=sys.stderr)
                raw = out / "clip_muzikli.wav"
                shutil.move(clip, raw)
                try:
                    run([py, "-m", "demucs", "--two-stems=vocals", "-n", "htdemucs",
                         "-o", str(out / "demucs"), str(raw)])
                    voc = next((out / "demucs").rglob("vocals.wav"))
                    run([ffmpeg, "-y", "-hide_banner", "-loglevel", "error", "-i", str(voc),
                         "-ac", "1", "-ar", "24000", str(clip)])
                    meta["vokal_ayrildi"] = True
                except (SystemExit, StopIteration):
                    print("UYARI: Demucs başarısız. Müzikli parçayla devam.", file=sys.stderr)
                    shutil.copy(raw, clip)

    run([ffmpeg, "-y", "-hide_banner", "-loglevel", "error", "-i", str(clip),
         "-ac", "1", "-ar", "16000", "-b:a", "64k", str(out / "clip.mp3")])

    meta["clip_sure_sn"] = round(duration(ffprobe, clip), 1)
    meta["lufs_full"] = lufs(ffmpeg, full)
    (out / "info.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(meta, ensure_ascii=False, indent=2))
    print(f"\nHazır: {clip}  |  {out / 'clip.mp3'}")


if __name__ == "__main__":
    main()
