# ElevenLabs Voice Design v3: Prompt Kuralları

Bu kurallar bir AI avatar ses kast promptundan türetildi ve **tüm kanal tiplerine** genellendi.
Fark şu: avatar promptu her zaman "masada bir arkadaşa konuşan gerçek insan" ister. Burada ise
**anlatım arketipi rakibin KORU listesinden gelir.** Rakip belgesel anlatıcısıysa bizim ses de anlatıcıdır,
ama yine de canlı ve insan gibi duyulur.

## 1. Voice Description (İngilizce, 700-950 karakter, kesin üst sınır 1000)

Yapı (birebir):
```
Native <language>, <regional dialect>. <Gender>, <age range>. Very good quality.
Persona: <2-5 words>. Emotion: <2-3 adjectives>.
<3-5 sentences: timbre, pitch, texture, pacing, delivery, humanness>
```

Kurallar:
- İlk cümle her zaman **hedef dili** ve bölgesel varyantı sabitler (hedef dil kullanıcı belirttiyse o, yoksa rakibin dili;
  lehçe tablosu `references/diller.md`). Tarifin geri kalanı yine İngilizce yazılır. Örnekler: "Native Turkish, Istanbul Turkish",
  "Native English, General American", "Native English, slight Southern US accent",
  "Native Spanish, Mexican Spanish".
- Yaş bir aralık veya on yıl olarak yazılır ("late 30s", "42-50"). Aralık özgünleştirilmiş yaştır, rakibinki değil.
- 3-4 somut tını kelimesi üst üste kullanılır: warm, gravelly, throaty, slightly nasal, worn, husky, thin, breathy,
  mellow, velvety, resonant, raspy, smoky, crisp, rounded, dark, bright, reedy. Genel övgü yasak
  ("beautiful", "amazing", "perfect").
- Perde kelimeyle anlatılır: "low-pitched", "mid-low", "medium pitch", "slightly high". Hz yazılmaz.
- Tempo açıkça anlatılır: "measured, unhurried pace with deliberate pauses before key reveals" veya
  "relaxed conversational pace that picks up when excited". Ölçülen hız bandına uymalı.
- Cümle sonları anlatılır: "sentences land with a confident downward fall", "trailing, half-suspended endings".
- **Ne OLMADIĞI yazılır** (arketipe göre seç):
  - Sohbet / avatar / vlog: "not a narrator, not an announcer, not polished voice-over"
  - Belgesel / hikâye anlatıcısı: "a storyteller, not a radio announcer, not a commercial voice, not theatrical"
  - Eğitim / finans: "not salesy, not hyped, not a news anchor"
  - Meditasyon / uyku: "not whispery ASMR, not sleepy-mumbling, not a therapist script reader"
- "accent" kelimesi YALNIZCA bölgesel ağız için ve "thick" veya "slight" ile kullanılır, asla "strong" ile değil.
  Konuşmanın melodisi için "intonation" denir.
- FX kelimeleri YASAK: reverb, echo, phone, tape, radio, robotic, filter. (Not: "not a radio announcer" ifadesi
  de "radio" içerir. Yerine "not a broadcast announcer" yaz.)
- Gerçek bir kişi, ünlü veya rakip kanal ASLA anılmaz ve taklit edilmez.
- Varsayılan kalite ifadesi "Very good quality". "Studio" veya "broadcast quality" yazılmaz, çünkü sesi spikere iter.
  "Poor" veya "low quality" de yazılmaz.

### İnsanlık katmanı (zorunlu, arketipe göre dozla)
Tam katman (sohbet, avatar, vlog, itiraf, hikâye): close-mic proximity; audible natural breaths between phrases;
soft lip and mouth sounds; a slightly moist, lived-in throat; light vocal fry at sentence ends; small natural pitch drift;
uneven conversational rhythm with short thinking pauses; relaxed, slightly imperfect articulation; like explaining
something to one friend across the table.

Hafif katman (belgesel, tarih, true crime, finans anlatımı): close-mic intimacy; natural breaths before long
phrases; subtle pitch drift; varied sentence rhythm; occasional thoughtful pauses; clean but not over-polished
articulation; feels like one person telling you a story, not reading a script.

Yumuşak katman (meditasyon, uyku, ASMR'ye yakın): very close mic; slow, audible exhales; soft mouth sounds;
long natural pauses; gentle, steady pitch with tiny drift.

Ölçümler insanlık katmanını yönlendirir: düşük HNR ve yüksek fry → "light gravel / vocal fry" vurgulanır.
Yüksek HNR → "smooth, clean" denir ama yine de nefes eklenir. Düzenli duraklama (TTS izi) → bizim seste
"uneven rhythm" özellikle vurgulanır, çünkü bu hem özgünleştirir hem insanlaştırır.

## 2. Text to Preview (HEDEF dilde, 750-1000 karakter, asla 500 altı)

Bu metin sesi şekillendiren performans senaryosudur. Bizim kanalın gerçek bir videosunun ilk 30-40 saniyesi
gibi yazılır: birinci şahıs, bizim nişimiz hakkında. **Rakibin metni kopyalanmaz**, sadece üslubu
(hitap, cümle uzunluğu, kanca tipi) transkriptten alınır.
- Yazı dili değil, konuşma dili: kısaltmalar, kısa ve uzun cümle karışık, bir iki yarım cümle.
- Hedef dil Türkçe veya İngilizce değilse aşağıdaki örnekler yerine `references/diller.md` tablosundaki o dilin
  dolgu sözcüklerini kullan ve metni o dilde sıfırdan yaz (çeviri değil).
- Doğal tutukluklar, az sayıda: "uh/ıı", "you know/hani", "I mean/yani", "well,/şey,", bir kendini düzeltme
  ("it was... no, actually it was" / "geçen yıldı... yok, aslında iki yıl önceydi"), bir tekrar eden kelime ("to, to" / "bu, bu").
  Rakip çok akıcı bir anlatıcıysa dozu azalt (1-2 tutukluk), ama tamamen silme.
- Ritim için noktalama: düşünme duraklaması için üç nokta, kesinti için tire, vurgu için TEK kelime BÜYÜK harf.
- Toplam 4-6 ses etiketi, gerçek bir insanın o sesi çıkaracağı yere: [inhales], [exhales], [sighs], [lip smacks],
  [clears throat], [light chuckle], [laughs]. Etiketler Türkçe metinde de İngilizce kalır. Sadece personanın
  duygusuna uyanları kullan.
- Duygu, Voice Description'daki Emotion satırıyla aynı olmalı. Persona bağırmıyorsa bağırma yok.
- Rakam, sembol, URL, marka adı yok (sayılar yazıyla).

## 3. Ayarlar (rapor dilinde, 2-3 satır)
- Guidance Scale %25-40 ve nedeni (düşük değer daha doğal performans verir). Bölgesel aksan kritikse ve ilk sonuçlar
  tutmazsa %40-45'e çık.
- Loudness varsayılan kalır. Persona çok yumuşak (meditasyon) veya çok yüksek sesliyse ayarla.
- Rakipte TTS sinyali güçlüyse (çok düzenli, pürüzsüz) Guidance'ı biraz düşür, ki bizimki daha insan duyulsun.

## 4. İki varyant
Aynı yapı ve uzunluk sınırı, aynı kişi, farklı gölge:
- **Varyant A:** daha sıcak, daha yumuşak, daha çok nefes.
- **Varyant B:** daha kuru, daha pürüzlü, daha yıpranmış.
Genç, çocuk veya enerjik sesler için B'yi "daha kuru, daha keskin, daha hızlı" olarak uyarla ve bunu söyle.

## 5. Seçim Kontrol Listesi (rapor dilinde, en fazla 6 madde)
3 önizlemeyi değerlendirirken: rakiple aynı "iş"i yapıyor mu (tempo, enerji, otorite); yaş ve cinsiyet uyumu
(varsa avatar görseliyle); duyulur nefes ve ağız sesleri; cümle sonları doğal düşüyor mu; spiker melodisi yok mu;
60 saniye sonra hâlâ hoş mu. Ayrıca skill'in doğrulama adımı: `voice_analyze.py --compare`.

## Başka TTS araçları
- **Fish Audio / Minimax / OpenAI gpt-4o-mini-tts "instructions":** Voice Description gövdesini kullan, ilk satırdaki
  "Very good quality" kısmını çıkar. Ses etiketleri desteklenmiyorsa Text to Preview'dan sil, yerine noktalama kullan.
- **Hazır ses kütüphanesi araması:** Profil Kartından 5-8 arama etiketi ver (örn. "deep, middle-aged, calm, narrator, Turkish").
