# YouTube Voice Designer 🎙️

**Rakip kanalın sesinden özgün AI sesi**

**Rakip kanalın sesini dinleyen, ölçen ve ondan özgün bir AI ses promptu üreten Claude skill'i.**

Bir rakip YouTube videosunun linkini verirsiniz. Skill o videodaki sesi analiz eder:
yaş, cinsiyet, perde, tını, doku, tempo, duraklamalar, tonlama, aksan, enerji. Ardından sesin
**neden işe yaradığını** çıkarır ve bu başarılı özellikleri taşıyan ama birebir kopya olmayan,
**özgün** bir ElevenLabs Voice Design promptu yazar.

Her nişte çalışır: belgesel, tarih, true crime, finans, meditasyon, motivasyon, çocuk, teknoloji,
hikâye kanalları, AI avatar kanalları…

---

## Ne üretir?

1. **Ses Profili Kartı:** 14 boyutta detaylı ses analizi. Her satırda ölçüm ve sonuç birlikte verilir.
2. **Başarı analizi:** korunacak özellikler (izlenmeyi taşıyanlar) ve değiştirilecek özellikler (sesi "o kişi" yapanlar).
3. **Fark Tablosu:** rakip ses ile sizin sesiniz arasındaki bilinçli farklar.
4. **Voice Description:** İngilizce, 700-950 karakter, ElevenLabs'a kopyala-yapıştır.
5. **Text to Preview:** kanalınızın dilinde, sesi şekillendiren performans metni.
6. **Ayarlar** (Guidance Scale, Loudness).
7. **İki varyant:** daha sıcak / daha pürüzlü.
8. **Seçim kontrol listesi** ve isteğe bağlı **doğrulama:** ElevenLabs önizlemelerini verirseniz rakiple ölçüp karşılaştırır.

## Nasıl "dinliyor"?

Claude ses dosyasını doğrudan duyamaz. YouTube Voice Designer ona üç kulak verir:

| Kulak | Nasıl | Gerekli mi? |
|---|---|---|
| Akustik ölçüm | Praat/Parselmouth ile perde, pürüz, nefes, rezonans, tempo, duraklama, tonlama ölçümü | **Zorunlu** (ücretsiz, yerel) |
| Transkript | Videonun altyazısı (yt-dlp) veya faster-whisper | Otomatik (altyazı yoksa opsiyonel whisper) |
| Algısal dinleme | Gemini API sesi "kulakla" tarif eder. Anahtar yoksa tını ve yaş ölçümlerden çıkarılır | Opsiyonel |

Videoda **fon müziği** varsa skill bunu otomatik algılar ve (Demucs kuruluysa) sesi müzikten ayırıp öyle ölçer.

---

## Kurulum

**Gereken:** [Claude Code](https://claude.com/claude-code) (masaüstü uygulaması veya terminal), Python 3.10+, ffmpeg.

1. Zip'i açın ve `youtube-voice-designer` klasörünü Claude skills klasörünüze koyun:
   - **Windows:** `C:\Users\<kullanıcı>\.claude\skills\youtube-voice-designer`
   - **macOS / Linux:** `~/.claude/skills/youtube-voice-designer`
2. Klasörün içinde kurulum scriptini çalıştırın:

   **Windows (PowerShell):**
   ```powershell
   cd $HOME\.claude\skills\youtube-voice-designer
   powershell -ExecutionPolicy Bypass -File .\install.ps1
   ```
   **macOS / Linux:**
   ```bash
   cd ~/.claude/skills/youtube-voice-designer && bash install.sh
   ```
3. ffmpeg yoksa script nasıl kurulacağını söyler (Windows: `winget install Gyan.FFmpeg`, macOS: `brew install ffmpeg`).
4. Claude Code'u yeniden başlatın.

> İsterseniz kurulumu Claude'a da yaptırabilirsiniz: zip'i açtıktan sonra Claude Code'a "youtube-voice-designer skill'ini kur" demeniz yeterli.

### Opsiyonel eklentiler

| Eklenti | Ne işe yarar | Kurulum | Boyut |
|---|---|---|---|
| **Demucs** | Fon müziği olan videolarda sesi müzikten ayırır. Ölçümler çok daha doğru olur | `install.ps1 -Demucs` / `install.sh --demucs` | ~0.8 GB |
| **faster-whisper** | Altyazısı olmayan videolar ve yerel dosyalar için transkript | `install.ps1 -Whisper` / `install.sh --whisper` | ~0.5 GB (model ilk kullanımda iner) |
| **Gemini API anahtarı** | Sesi yapay zekâ kulağıyla tarif eder (tını, aksan, yaş) | [aistudio.google.com/apikey](https://aistudio.google.com/apikey) adresinden ücretsiz anahtar alıp `GEMINI_API_KEY` ortam değişkenine kaydedin | – |

Gemini anahtarı ayarlamak (Windows, kalıcı):
```powershell
setx GEMINI_API_KEY "anahtarınız"
```
Anahtarı asla sohbete yazmayın. Ayarladıktan sonra terminali ve Claude'u yeniden açın.

Kontrol: `python scripts/check_setup.py`. Neyin kurulu olduğunu ve neyin eksik olduğunu gösterir.

---

## Kullanım

Skill **soru sormadan** baştan sonuna çalışır. Bilmediği şeyleri (kanal dili, niş) rakiple aynı varsayar ve
raporun başında yazar. Değiştirmek isterseniz sonradan söylemeniz yeterli.

Claude Code'da şöyle yazmanız yeterli:

> Bu videodaki sesi analiz et ve kanalım için buna benzer ama özgün bir ses promptu yaz: https://youtu.be/...
> Kanalım: Türkçe tarih belgeseli, hedef kitle 25-45 yaş.

### Farklı dilde ses üretmek

Linkten sonra hedef dili yazmanız yeterli. Rakip video hangi dilde olursa olsun, prompt ve okutulacak metin o dilde gelir:

```
/youtube-voice-designer https://youtu.be/... İspanyolca
/youtube-voice-designer https://youtu.be/... Brezilya Portekizcesi
/youtube-voice-designer https://youtu.be/... German, finans kanalı
/youtube-voice-designer https://youtu.be/... fr
```

- Sesin karakteri (perde, tını, doku, tonlama, enerji, duraklamalar) rakipten alınır. **Dil, lehçe, hitap ve tempo**
  hedef dile göre ayarlanır. Örneğin İspanyolca doğal olarak Türkçeden daha hızlı konuşulur, skill bunu hesaba katar.
- Lehçe yazmazsanız varsayılan kullanılır (İspanyolca → Latin Amerika/Meksika, Portekizce → Brezilya, İngilizce → Amerikan).
- Okutulacak metin çeviri değildir. O dilin ana dili konuşan bir YouTuber'ı gibi, o dilin doğal dolgu sözcükleriyle sıfırdan yazılır.
- Dil yazmazsanız prompt rakibin dilinde gelir.
- 15 dil hazır tabloda: Türkçe, İngilizce, İspanyolca, Portekizce, Almanca, Fransızca, İtalyanca, Arapça, Rusça, Hintçe,
  Endonezce, Lehçe, Japonca, Korece, Çince. Diğer diller de aynı mantıkla desteklenir.

Daha iyi sonuç için:
- 2-3 farklı rakip videosu verin, çünkü sesin sabit özellikleri ile o videoya özel performans ayrılır.
- Kendi kanalınızın **dilini, nişini ve hedef kitlesini** söyleyin.
- Bilinçli bir fark istiyorsanız belirtin: "biraz daha genç olsun", "kadın sesi olsun" gibi.
- Önizlemeleri ürettikten sonra indirip Claude'a verin. Ölçerek en iyisini seçer.

---

## Klasör yapısı

```
youtube-voice-designer/
├── SKILL.md                    Claude'un izlediği iş akışı
├── README.md                   Bu dosya
├── install.ps1 / install.sh    Kurulum
├── scripts/
│   ├── fetch_audio.py          Video → ses, analiz parçası, otomatik müzik ayırma
│   ├── voice_analyze.py        Akustik ölçüm ve karşılaştırma (--compare)
│   ├── get_transcript.py       Altyazı / whisper transkripti ve üslup istatistikleri
│   ├── gemini_listen.py        Opsiyonel algısal dinleme (Gemini)
│   ├── count_chars.py          Prompt karakter sayısı ve kural kontrolü
│   ├── check_setup.py          Kurulum kontrolü
│   └── requirements.txt
└── references/
    ├── akustik-yorum.md        Ölçümlerin anlamı ve eşikler
    ├── elevenlabs-prompt-kurallari.md
    ├── ozgunlestirme.md        Kopya değil, özgün ses kuralları
    ├── kanal-tipleri.md        15 niş için başarılı ses kalıpları
    ├── diller.md               Hedef dil: lehçeler, tempo çevirisi, dolgu sözcükleri, hitap
    └── dinleme-sorusu.md       Opsiyonel video izleme aracı sorusu
```

---

## Sorumlu kullanım

- YouTube Voice Designer **ses klonlamaz**. Sadece betimleyici bir ses tarifi (Voice Design) yazar.
  Promptlarda rakibin veya gerçek bir kişinin adı asla geçmez.
- Rakibin metni kopyalanmaz. Sadece konuşma üslubu örnek alınır.
- Gemini kullanırsanız analiz parçası (60-90 sn ses) Google'a gönderilir. Kullanmazsanız her şey bilgisayarınızda kalır.
- İndirdiğiniz videoları yalnızca analiz için kullanın ve platformların kullanım koşullarına uyun.

## Sorun giderme

| Sorun | Çözüm |
|---|---|
| `ffmpeg bulunamadı` | ffmpeg'i kurun ve terminali yeniden açın |
| YouTube indirme hatası | `python -m pip install -U yt-dlp` ile güncelleyin |
| "yeterli sesli bölüm yok" | Videoda konuşma olan başka bir aralık seçin (`--segments`) |
| Ölçümler tuhaf, müzik uyarısı var | Demucs'u kurun veya müziksiz bir bölüm seçin |
| Gemini model hatası | `GEMINI_MODEL` ortam değişkenine güncel bir flash model adı yazın |
