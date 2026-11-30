# YouTube Voice Designer 🎙️

**An original AI voice, built from a competitor channel's voice**

**A Claude skill that listens to a competitor's narrator, measures the voice and turns it into an original AI voice prompt.**

You give it a link to a competitor's YouTube video. The skill analyzes the voice in that video:
age, gender, pitch, timbre, texture, pace, pauses, intonation, accent and energy. Then it works out
**why the voice works** and writes an **original** ElevenLabs Voice Design prompt that carries those
successful traits without being a one-to-one copy.

It works in every niche: documentary, history, true crime, finance, meditation, motivation, kids,
tech, storytelling, AI avatar channels…

## ⚡ Quick start

1. **Install** the skill (see [Installation](#installation)), then restart Claude Code.
2. **Paste a competitor's YouTube link** into Claude Code:
   ```
   /youtube-voice-designer https://youtu.be/VIDEO_ID
   ```
3. **Want the voice in another language?** Add the language after the link:
   ```
   /youtube-voice-designer https://youtu.be/VIDEO_ID Spanish
   ```
4. **Copy the Voice Description and Text to Preview** it gives you into ElevenLabs Voice Design (or any other AI voice tool), see [Using the output](#using-the-output).
5. **Or let it make the voice for you:** add `generate` (or `üret`) at the end and it creates the previews in your own ElevenLabs account (via the API on paid plans, or via the ElevenLabs website in Claude's browser on the free plan), see [Automatic generation](#automatic-generation-with-elevenlabs-optional):
   ```
   /youtube-voice-designer https://youtu.be/VIDEO_ID Spanish generate
   ```

That's it. The skill asks no questions; it analyzes the voice and gives you the prompt directly.

---

## What does it produce?

1. **Voice Profile Card:** a detailed voice analysis across 14 dimensions. Every row gives the measurement and the conclusion.
2. **Success analysis:** traits to keep (the ones that carry the watch time) and traits to change (the ones that make the voice "that person").
3. **Difference Table:** the deliberate differences between the competitor's voice and yours.
4. **Voice Description:** in English, 700-950 characters, ready to paste into ElevenLabs.
5. **Text to Preview:** a performance script in your channel's language that shapes the voice.
6. **Settings** (Guidance Scale, Loudness).
7. **Two variants:** warmer / rougher.
8. **Selection checklist** and optional **validation:** send it your ElevenLabs previews and it measures them against the competitor and picks the best one.

## What is it for?

Finding the right narrator voice is one of the hardest parts of a faceless or AI-voiced channel. A voice that
works keeps people watching; a generic one makes them leave. This skill takes a voice that is already
proven in your niche, figures out **what makes it work** (pace, energy, pauses, intonation, warmth…) and gives you a
ready-to-use recipe for **your own, original voice** with the same strengths, without copying anyone.

## Using the output

### In ElevenLabs (default format)

1. In ElevenLabs, open **Voices → Create a Voice → Voice Design**.
2. Paste the **Voice Description** into the voice description box.
3. Paste the **Text to Preview** into the preview text box.
4. Set **Guidance Scale** and **Loudness** to the values the skill gives you, then click **Generate**.
5. Listen to the previews. Optionally download them and give them to Claude: it measures each one against the competitor and tells you which is closest to the target.
6. Save the one you like with **Save Voice** and use it for your videos (Text to Speech, Studio, dubbing, API…).
7. Not quite right? Try the two variants (warmer / rougher) the skill also writes.

### In any other AI voice tool

The output is not tied to ElevenLabs. The Voice Description is a plain-English, detailed description of a voice
(age, gender, pitch, timbre, texture, pace, pauses, intonation, accent, energy, delivery style), so you can use it in
**any AI tool that creates or steers a voice from a text description**, for example:

- **Voice design / voice creation tools** that build a new voice from a prompt: paste the Voice Description as the voice prompt.
- **Text-to-speech models that accept style or "instructions" text** (for example OpenAI's TTS instructions or Gemini's speech style prompts): paste the Voice Description as the style instruction and the Text to Preview (or your own script) as the text to read.
- **Tools without a description field**: use the Voice Profile Card as a checklist to pick the closest stock voice, then tune speed, pitch and stability to match the measurements.

If you work with a specific tool, just tell Claude its name (for example "write it for Hume" or "for OpenAI TTS") and it will adapt the format and length of the prompt to that tool.

## How does it "listen"?

Claude cannot hear an audio file directly. YouTube Voice Designer gives it three ears:

| Ear | How | Required? |
|---|---|---|
| Acoustic measurement | Praat/Parselmouth measures pitch, roughness, breathiness, resonance, pace, pauses and intonation | **Required** (free, runs locally) |
| Transcript | The video's subtitles (yt-dlp) or faster-whisper | Automatic (optional whisper when there are no subtitles) |
| Perceptual listening | The Gemini API describes the voice "by ear". Without a key, timbre and age are inferred from the measurements | Optional |

If the video has **background music**, the skill detects it automatically and (when Demucs is installed) separates the voice from the music before measuring.

If the video has **more than one speaker** (podcast, interview, guest), the skill detects it, finds the parts where the main voice speaks and analyzes only that voice.

The video can be in any language; the skill detects it on its own.

---

## Installation

**Requirements:** [Claude Code](https://claude.com/claude-code) (desktop app or terminal), Git, Python 3.10+, ffmpeg.

1. Put the skill into your Claude skills folder.

   **Windows (PowerShell):**
   ```powershell
   git clone https://github.com/enescor4-code/youtube-voice-designer "$HOME\.claude\skills\youtube-voice-designer"
   ```
   **macOS / Linux:**
   ```bash
   git clone https://github.com/enescor4-code/youtube-voice-designer ~/.claude/skills/youtube-voice-designer
   ```
   No Git? Download the ZIP from the green **Code** button and extract it so the folder ends up at
   `~/.claude/skills/youtube-voice-designer` (Windows: `C:\Users\<you>\.claude\skills\youtube-voice-designer`).

2. Run the installer inside that folder.

   **Windows (PowerShell):**
   ```powershell
   cd $HOME\.claude\skills\youtube-voice-designer
   powershell -ExecutionPolicy Bypass -File .\install.ps1
   ```
   **macOS / Linux:**
   ```bash
   cd ~/.claude/skills/youtube-voice-designer && bash install.sh
   ```
3. If ffmpeg is missing, the installer tells you how to get it (Windows: `winget install Gyan.FFmpeg`, macOS: `brew install ffmpeg`).
4. Restart Claude Code.

> You can also let Claude do the setup: just tell Claude Code "install the youtube-voice-designer skill from https://github.com/enescor4-code/youtube-voice-designer".

### Optional add-ons

| Add-on | What it does | Install | Size |
|---|---|---|---|
| **Demucs** | Separates the voice from background music, which makes the measurements much more accurate | `install.ps1 -Demucs` / `install.sh --demucs` | ~0.8 GB |
| **faster-whisper** | Transcripts for videos without subtitles and for local files | `install.ps1 -Whisper` / `install.sh --whisper` | ~0.5 GB (the model downloads on first use) |
| **ElevenLabs API key** (paid plan) | Lets the skill generate the voice previews in your ElevenLabs account and pick the best one (`generate`) | `install.ps1 -ElevenLabs` / `install.sh --elevenlabs`, or just use `generate` once: a key window opens | – |
| **Gemini API key** | Describes the voice with an AI ear (timbre, accent, age) | Get a free key at [aistudio.google.com/apikey](https://aistudio.google.com/apikey) and store it in the `GEMINI_API_KEY` environment variable | – |

Setting the Gemini key (Windows, permanent):
```powershell
setx GEMINI_API_KEY "your-key"
```
Never paste the key into the chat. After setting it, reopen the terminal and Claude.

Check your setup with `python scripts/check_setup.py`. It shows what is installed and what is missing.

---

## Usage

The skill runs from start to finish **without asking questions**. Anything it doesn't know (your channel's
language, your niche) it assumes is the same as the competitor's and lists at the top of the report.
If you want something different, just say so afterwards.

In Claude Code, simply write:

> Analyze the voice in this video and write a similar but original voice prompt for my channel: https://youtu.be/...
> My channel: history documentaries in English, audience aged 25-45.

### Automatic generation with ElevenLabs (optional)

Add `generate` (or `üret`, `genera`, `erstellen`…) at the end of the command:

```
/youtube-voice-designer https://youtu.be/... generate
/youtube-voice-designer https://youtu.be/... Spanish generate
```

The skill then writes the prompt **and** creates 3 previews in your own ElevenLabs account. It works in one of two ways:

| | **API mode** | **Browser mode** |
|---|---|---|
| When | You saved an API key **and** have a paid ElevenLabs plan (Starter+) | No API key, or free plan |
| How | Calls the ElevenLabs API directly | Opens ElevenLabs Voice Design in Claude's browser (built-in browser pane or Claude in Chrome), fills in the prompt and preview text and clicks Generate for you |
| Needs | API key (see below) | Claude with a browser tool, and you signed in to ElevenLabs in that browser |
| Picks the best preview | ✅ downloads all 3, measures them against the competitor and recommends one | ❌ the site doesn't give the audio files, so you listen to Voice 1-3 yourself (the skill gives you a short listening checklist) |
| Save to your library | say `save 2` | say `save 2` |

Both modes spend **your ElevenLabs credits** (about one credit per preview-text character, ~750-1000 per generation).

> ⚠️ Browser mode drives the ElevenLabs website automatically. ElevenLabs' terms of service may restrict automated use of their site; use it at your own risk. API mode is the officially supported way.

**API mode setup. Your API key never goes into the chat.**
1. Get a key at **elevenlabs.io → Developers → API Keys → Create API Key**. Turn on only these permissions: **Voice Generation: Access**, **Voices: Write** and **User: Read**. You can also set a credit limit. Copy the key that starts with `sk_`: it is shown only once, when the key is created.
2. The first time you use `generate`, a small separate window opens on your screen. Paste the key there.
   The key is hidden while typing, is never shown to Claude and is stored only on your computer
   (`~/.config/youtube-voice-designer/keys.env`). You are not asked again.
   You can also do this ahead of time with `install.ps1 -ElevenLabs` / `install.sh --elevenlabs`.
3. To remove the key: `python scripts/set_api_key.py --remove`.

Notes:
- **API mode requires a paid ElevenLabs plan** (Starter or higher): ElevenLabs does not allow creating voices through the API on the free plan. On the free plan the skill switches to browser mode (if Claude has a browser) or you paste the prompt into Voice Design by hand.
- Without the word `generate`, the skill never calls the API or touches the ElevenLabs website.
- One request = 3 previews. If none is on target, the skill fixes the prompt and tries **once** more, then stops.
- Never paste your key into the chat. If you did, delete it in ElevenLabs and create a new one.

### Generating a voice in another language

Write the target language after the link. Whatever language the competitor's video is in, the prompt and the script come in that language:

```
/youtube-voice-designer https://youtu.be/... Spanish
/youtube-voice-designer https://youtu.be/... Brazilian Portuguese
/youtube-voice-designer https://youtu.be/... German, finance channel
/youtube-voice-designer https://youtu.be/... fr
```

- The character of the voice (pitch, timbre, texture, intonation, energy, pauses) comes from the competitor.
  **Language, dialect, form of address and pace** are adapted to the target language. For example, Spanish is naturally
  spoken faster than Turkish, and the skill takes that into account.
- Language names work in English, in Turkish, in the language itself ("español", "Deutsch") or as codes (`es`, `pt-BR`).
- If you don't name a dialect, the default is used (Spanish → Latin American/Mexican, Portuguese → Brazilian, English → American).
- The script is not a translation. It is written from scratch like a native-speaking YouTuber would say it, with that language's natural filler words.
- If you don't name a language, the prompt comes in the competitor's language.
- 15 languages are in the built-in table: Turkish, English, Spanish, Portuguese, German, French, Italian, Arabic, Russian, Hindi,
  Indonesian, Polish, Japanese, Korean, Chinese. Other languages are supported the same way.

For better results:
- Give 2-3 different videos from the competitor, so the voice's stable traits are separated from one video's performance.
- Tell it your own channel's **language, niche and target audience**.
- If you want a deliberate difference, say so: "a bit younger", "make it a female voice", and so on.
- After generating the previews, download them and give them to Claude. It measures them and picks the best one.

> The report is written in the language you write to Claude in (English in, English out; Turkish in, Turkish out). The Voice Description is always in English, and the Text to Preview is in the target language.
>
> Every report is also saved as a Markdown file (`rapor-<video-id>-<date>.md`) in your working folder, so you can find the prompt again later.

---

## Folder structure

```
youtube-voice-designer/
├── SKILL.md                    Workflow Claude follows
├── README.md                   This file
├── LICENSE                     MIT license
├── install.ps1 / install.sh    Installers
├── scripts/
│   ├── fetch_audio.py          Video → audio, analysis clip, automatic music separation
│   ├── voice_analyze.py        Acoustic measurement and comparison (--compare)
│   ├── get_transcript.py       Subtitle / whisper transcript and speaking-style stats
│   ├── gemini_listen.py        Optional perceptual listening (Gemini)
│   ├── count_chars.py          Prompt character count and rule check
│   ├── elevenlabs_generate.py  Optional: generate previews / save voice via the ElevenLabs API
│   ├── set_api_key.py          Optional: asks for the ElevenLabs key in a separate hidden window
│   ├── check_setup.py          Setup check
│   └── requirements.txt
└── references/
    ├── akustik-yorum.md        What the measurements mean, thresholds
    ├── elevenlabs-prompt-kurallari.md   ElevenLabs prompt rules
    ├── ozgunlestirme.md        Rules for an original voice, not a copy
    ├── kanal-tipleri.md        Successful voice patterns for 15 niches
    ├── diller.md               Target language: dialects, pace conversion, fillers, forms of address
    └── dinleme-sorusu.md       Optional video-watching tool question
```

---

## Responsible use

- YouTube Voice Designer **does not clone voices**. It only writes a descriptive voice recipe (Voice Design).
  The competitor's name or any real person's name never appears in the prompts.
- The competitor's script is not copied. Only the speaking style is used as a reference.
- If you use Gemini, the analysis clip (60-90 s of audio) is sent to Google. With `generate`, the voice description and preview text are sent to ElevenLabs. Otherwise everything stays on your computer.
- Use downloaded videos for analysis only and follow the platforms' terms of service.

## License

[MIT](LICENSE). Free to use, modify and share; keep the copyright notice.

## Troubleshooting

| Problem | Fix |
|---|---|
| `ffmpeg not found` | Install ffmpeg and reopen the terminal |
| YouTube download error | Update it with `python -m pip install -U yt-dlp` |
| "not enough voiced segments" | Pick another time range in the video that has speech (`--segments`) |
| Odd measurements, music warning | Install Demucs or pick a section without music |
| `generate` says the key is invalid | Run `install.ps1 -ElevenLabs` (or `install.sh --elevenlabs`) and paste a new key |
| `generate` says credits are low | Top up or upgrade your ElevenLabs plan, or copy the prompt in by hand |
| Gemini model error | Set the `GEMINI_MODEL` environment variable to a current flash model name |
