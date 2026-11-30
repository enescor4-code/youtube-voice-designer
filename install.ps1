# YouTube Voice Designer kurulumu (Windows PowerShell)
#   .\install.ps1            -> zorunlu paketler
#   .\install.ps1 -Demucs    -> + muzik ayirma (~0.8 GB, opsiyonel)
#   .\install.ps1 -Whisper   -> + yerel transkript (faster-whisper, opsiyonel)
#   .\install.ps1 -ElevenLabs -> ElevenLabs API anahtarini ayri, gizli bir pencerede girer (opsiyonel)
param([switch]$Demucs, [switch]$Whisper, [switch]$ElevenLabs)
$ErrorActionPreference = "Stop"
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$py = (Get-Command python -ErrorAction SilentlyContinue).Source
if (-not $py) { $py = (Get-Command py -ErrorAction SilentlyContinue).Source }
if (-not $py) { Write-Host "Python bulunamadi. https://www.python.org/downloads/ adresinden kurun (Add to PATH isaretli)."; exit 1 }
Write-Host "Python: $py"
& $py -m pip install --upgrade -r "$here\scripts\requirements.txt"
if (-not (Get-Command ffmpeg -ErrorAction SilentlyContinue)) {
  Write-Host "ffmpeg bulunamadi. Kurmak icin:  winget install Gyan.FFmpeg   (sonra terminali yeniden acin)"
}
if ($Whisper) { & $py -m pip install faster-whisper }
if ($Demucs) {
  $v = "$here\.venv-demucs"
  & $py -m venv $v
  & "$v\Scripts\python.exe" -m pip install --upgrade pip
  & "$v\Scripts\python.exe" -m pip install torch torchaudio --index-url https://download.pytorch.org/whl/cpu
  & "$v\Scripts\python.exe" -m pip install demucs soundfile
}
if ($ElevenLabs) { & $py "$here\scripts\set_api_key.py" }
& $py "$here\scripts\check_setup.py"
