#!/usr/bin/env bash
# YouTube Voice Designer kurulumu (macOS / Linux)
#   ./install.sh              -> zorunlu paketler
#   ./install.sh --demucs     -> + muzik ayirma (~0.8 GB, opsiyonel)
#   ./install.sh --whisper    -> + yerel transkript (faster-whisper, opsiyonel)
#   ./install.sh --elevenlabs -> ElevenLabs API anahtarini ayri, gizli bir pencerede girer (opsiyonel)
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
PY="$(command -v python3 || command -v python)" || { echo "Python 3 bulunamadi."; exit 1; }
"$PY" -m pip install --upgrade -r "$HERE/scripts/requirements.txt"
command -v ffmpeg >/dev/null || echo "ffmpeg bulunamadi. macOS: brew install ffmpeg | Ubuntu: sudo apt install ffmpeg"
for a in "$@"; do
  case "$a" in
    --whisper) "$PY" -m pip install faster-whisper ;;
    --elevenlabs) "$PY" "$HERE/scripts/set_api_key.py" ;;
    --demucs)
      "$PY" -m venv "$HERE/.venv-demucs"
      "$HERE/.venv-demucs/bin/python" -m pip install --upgrade pip
      "$HERE/.venv-demucs/bin/python" -m pip install torch torchaudio
      "$HERE/.venv-demucs/bin/python" -m pip install demucs soundfile ;;
  esac
done
"$PY" "$HERE/scripts/check_setup.py"
