---
name: youtube-voice-designer
description: YouTube Voice Designer. Rakip YouTube kanalının videosundaki sesi DİNLER ve ÖLÇER (yaş, cinsiyet, perde, tını, doku, tempo, duraklama, tonlama, aksan, enerji), başarılı özelliklerini çıkarır ve onları taşıyan ama birebir kopya olmayan, özgün bir yapay zeka ses promptu yazar (varsayılan ElevenLabs Voice Design v3; Voice Description + Text to Preview + ayarlar + 2 varyant + seçim listesi). Linkten sonra bir dil yazılırsa (örn. "<link> İspanyolca", "<link> German") prompt ve okutulacak metni o hedef dilde üretir; rakip hangi dilde olursa olsun çalışır. Sona "üret" yazılırsa (örn. "<link> Spanish üret") sesi kullanıcının ElevenLabs hesabında, tarayıcıdan Voice Design ekranını kullanarak kendisi üretir (API anahtarı gerekmez, ücretsiz planda çalışır). Kullanıcı bir rakip video linki/dosyası verip "bu sesi analiz et", "buna benzer ses", "kanalım için ses promptu", "ElevenLabs ses tasarımı", "voice design prompt", "rakibin sesi gibi ama özgün" dediğinde mutlaka kullan. Kullanıcı "skill" demese de, bir videonun anlatıcı sesine benzeyen AI ses oluşturmak istediğinde kullan. Her nişte çalışır (belgesel, true crime, finans, tarih, meditasyon, motivasyon, çocuk, teknoloji, hikâye, AI avatar konuşan kafa vb.).
---

# YouTube Voice Designer: Rakip Ses Analizi → Özgün AI Ses Promptu

Amaç: Rakip kanalın sesini gerçekten dinleyip ölçmek, o sesi başarılı yapan özellikleri
bulmak ve bu özellikleri koruyan ama kimliği değiştirilmiş **özgün** bir ses promptu üretmek.
Kopya değil, aynı işi gören kardeş ses.

Claude ses dosyasını doğrudan duyamaz. Bu skill ona üç "kulak" verir:

| Kulak | Ne yapar | Gerekli |
|---|---|---|
| **A. Akustik ölçüm** `scripts/voice_analyze.py` | Praat/Parselmouth ile perde (F0), tonlama hareketi, jitter/shimmer/HNR (pürüz, nefes), formantlar (gırtlak/göğüs büyüklüğü), hece hızı, duraklamalar, cümle sonu düşüşü, vokal fry, spektral sıcaklık/parlaklık, dinamik, TTS ipuçları | Yerel, ücretsiz (`praat-parselmouth`, `numpy`) |
| **B. Algısal dinleme** `scripts/gemini_listen.py` | Sesi Gemini'ye dinletip insan kulağıyla tarif ettirir: tını kelimeleri, aksan, duygu, anlatım tarzı, mikrofon mesafesi, AI mı insan mı | `GEMINI_API_KEY` (ses Google'a gider) |
| **C. Transkript** `scripts/get_transcript.py` | Kelime/dakika, hitap, cümle uzunluğu, soru oranı, dolgu kelimeleri | YouTube altyazısı (ücretsiz) veya `faster-whisper` (opsiyonel) |

A ve C her zaman çalıştırılır. B sadece `GEMINI_API_KEY` tanımlıysa çalışır. Anahtar yoksa B atlanır ve
algısal özellikler (tını kelimeleri, yaş, doku) `references/akustik-yorum.md` içindeki
**"Ölçümden tını kelimelerine"** tablosuyla ölçümlerden, transkriptten ve nişten çıkarılır.

## ⚠️ Çalışma modu: TAM OTOMATİK, kullanıcıya SORU SORMA
- Link veya dosya geldiği anda baştan sona çalış ve sonucu tek seferde ver. Seçmeli soru, onay sorusu veya
  "şunu mu varsayayım?" sorusu **yok**. Ara adımlarda durma.
- Eksik bilgi için makul bir varsayım yap ve raporun başında **"Varsayımlar"** satırında tek tek yaz
  (örn. "Kanal dili: rakiple aynı (Türkçe). Niş: rakiple aynı. Hedef TTS: ElevenLabs v3").
  Kullanıcı değiştirmek isterse sonradan söyler.
- Gemini anahtarı, Demucs veya whisper yoksa bunun için soru sorma, kurulum önerme. Olanla devam et ve sonunda
  tek satırla "daha da isabetli olması için: …" diye not düş.
- Ücretli olabilecek video izleme MCP araçlarını deneme. Yalnızca kullanıcı açıkça isterse kullan.
- Tek istisna: hiç link veya dosya verilmemişse, sadece onu iste.

**Yollar:** Bu dosyanın bulunduğu klasör skill klasörüdür (aşağıda `$S`). Komutları çalıştırırken `$S` yerine
o klasörün gerçek tam yolunu yaz (genelde `~/.claude/skills/youtube-voice-designer`). Çalışma dosyalarını skill klasörüne değil,
kullanıcının çalışma klasöründe veya geçici bir klasörde aç (aşağıda `<çalışma>`).
Python: Windows'ta `python` (olmazsa `py`), macOS/Linux'ta `python3`.

---

## 0. Girdiler ve varsayımlar (sormadan)

1. **Rakip ses kaynağı:** 1-3 video linki (YouTube/TikTok/IG) veya ses/video dosyası. Birden fazla video verilirse
   hepsini analiz et ve ortak profili kullan.
2. **HEDEF DİL (linkten sonra yazılan dil):** Kullanıcı linkten sonra bir dil yazabilir:
   `/youtube-voice-designer <link> İspanyolca`, `<link> Spanish`, `<link> es`, `<link> Meksika İspanyolcası`,
   `<link> Almanca, finans kanalı`. Linkten sonraki her dil adı, dil kodu veya lehçe ifadesi **hedef dildir**.
   - Hedef dil varsa: Voice Description'ın ilk satırı, Text to Preview, varyantlar ve hitap **o dile göre** üretilir.
     Rakibin dili sadece analiz için kullanılır. **`references/diller.md` dosyasını mutlaka oku**: dil çözümleme,
     varsayılan lehçeler, tempo çevirisi, dolgu sözcükleri ve hitap kuralları orada.
   - Hedef dil yoksa: hedef dil = rakibin dili (`get_transcript.py` bulur).
   - Lehçe yazılmadıysa tablodaki varsayılan lehçeyi kullan. Hiçbir durumda dil veya lehçe sorusu sorma.
3. **Kendi kanalın:** Mesajda niş, hedef kitle, avatar veya persona bilgisi varsa kullan. Yoksa **rakiple aynı niş** varsay.
4. **Hedef TTS:** varsayılan ElevenLabs Voice Design v3. Başka bir araç adı geçerse o aracın formatına uyarla
   (`references/elevenlabs-prompt-kurallari.md` sonundaki not).
5. **Bilinçli sapmalar:** "Daha genç olsun", "kadın olsun" gibi istekler varsa özgünleştirme kurallarından önce gelir.
6. **OTOMATİK ÜRETİM ("üret"):** Kullanıcı linkten/dilden sonra **"üret"** veya herhangi bir dilde karşılığını
   ("generate", "oluştur", "genera", "erstellen", "gerar", "générer"…) yazdıysa, prompt bittikten sonra sesi ElevenLabs
   ElevenLabs sitesinde tarayıcıdan kendin üret (adım 8b). Bu kelime yoksa **asla** tarayıcıda üretim yapma, kredi harcama.

Kurulum kontrolü: `python $S/scripts/check_setup.py`. Sadece **zorunlu** bir eksik varsa
`$S/install.ps1` (Windows) veya `$S/install.sh` (macOS/Linux) çalıştırıp devam et. Opsiyoneller için hiçbir şey yapma.

## 1. Sesi al ve temiz parça seç

```
python $S/scripts/fetch_audio.py "<link veya dosya>" --out <çalışma>/rakip1
```
- `full.wav` (mono 24 kHz), `clip.wav` + `clip.mp3` (analiz parçası) ve `info.json` (süre, LUFS) üretir.
- Varsayılan parça intro ve outro atlanarak seçilir: %10 noktasından başlayan 90 sn.
  Daha iyi parça biliyorsan şunu kullan: `--segments "00:45-01:40,06:10-06:50"`.
- **Arka plan müziği ölçümü bozar** (duraklamalar dolar, tempo, HNR ve perde kayar). Bu yüzden script
  parçayı önce kontrol eder. **Müzik algılarsa otomatik olarak Demucs ile sesi müzikten ayırır**
  (sadece analiz parçasında, yerel, anahtarsız, 90 sn için CPU'da ~1-2 dk). Müziksiz videolarda Demucs hiç çalışmaz.
  - `info.json` içinde `muzik_suphesi` ve `vokal_ayrildi` alanları ne olduğunu gösterir. Müzikli orijinal `clip_muzikli.wav` olarak saklanır.
  - Zorlamak veya kapatmak için: `--isolate always` / `--isolate never`.
  - Demucs opsiyoneldir ve skill klasöründeki ayrı `.venv-demucs` ortamına kurulur (~0.8 GB disk, anahtar gerekmez).
    Kurulu değilse script uyarır ve ayırmasız devam eder. Kurulum: `install.ps1 -Demucs` / `install.sh --demucs`.
    Müzikli videoda Demucs yoksa: transkriptteki zaman damgalarından müziğin zayıf olduğu konuşma bölümlerini seç
    (`--segments`), doku ölçümlerini zayıf say ve sonunda tek satırla Demucs notunu düş.
  - Ayırma sonrası jitter ve shimmer hafif yüksek çıkabilir (ayırma izleri). Dokuyu değerlendirirken bunu hesaba kat.
- Birden fazla videoyu ayrı klasörlere indir (`rakip1`, `rakip2`, …).

## 2. Ölç (Kulak A)

```
python $S/scripts/voice_analyze.py <çalışma>/rakip1/clip.wav --json <çalışma>/rakip1/olcum.json
```
Çıktı: ham ölçümler + Türkçe kaba yorum etiketleri (raporda rapor diline çevir) + güvenilirlik uyarıları.
Birden fazla video için: `voice_analyze.py a.wav b.wav --json ortak.json`. Ortalamayı ve videolar arası farkı verir.
Sayıların ne anlama geldiği ve eşikler `references/akustik-yorum.md` dosyasında. **Yorumlamadan önce oku.**

Kurallar:
- Ölçümler tek başına yaş ve cinsiyet kararı vermez. Algısal dinleme ve içerikle birleştir.
- `uyarilar` listesinde müzik veya gürültü şüphesi varsa HNR, jitter ve spektral yorumları zayıf kabul et.
- `tts_sinyalleri` rakibin muhtemelen hazır bir AI ses kullandığını gösterebilir. Bu iyi haber:
  aynı aileden bir ses Voice Design ile kolayca tutturulur.

**Çoklu konuşmacı (podcast, röportaj, diyalog, konuk):** `uyarilar` içinde **"ÇOKLU KONUŞMACI şüphesi"** varsa ölçüm
iki sesin karışımıdır, o haliyle kullanma. Soru sormadan şunu yap:
1. `python $S/scripts/voice_analyze.py <çalışma>/rakip1/full.wav --konusmaci` → `baskin_araliklar` (tam video zamanıyla)
   ve iki sesin perdesini verir.
2. Hangi sesin "kanalın sesi" olduğuna karar ver: varsayılan **baskın ses** (en çok konuşan). Transkript veya başlık
   açıkça başkasını gösteriyorsa (örn. sunucu değil konuk analiz edilmek isteniyorsa) onu seç ve aralıkları ters al.
3. `fetch_audio.py ... --segments "<baskin_araliklar>" --out <çalışma>/rakip1b` ile yeniden kes ve adım 2'yi tekrarla.
4. Raporun "Varsayımlar" satırına yaz: "Videoda 2 konuşmacı var (~X Hz ve ~Y Hz); baskın olan analiz edildi."
- Kontrol perdeye dayanır: perdeleri çok yakın iki kişiyi (örn. iki bas erkek ses) ayıramaz. Transkriptte diyalog
  (karşılıklı soru-cevap, "konuğumuz", isimle hitap) görüyorsan uyarı olmasa da bunu raporda belirt.
- Müzik varken bu kontrol güvenilmez, uyarı vermez. Demucs ile ayrılmış seste tekrar çalışır.

## 3. Dinle (Kulak B, sadece anahtar varsa)

```
python $S/scripts/gemini_listen.py <çalışma>/rakip1/clip.mp3 --json <çalışma>/rakip1/algi.json
```
- Sadece `GEMINI_API_KEY` (veya `GOOGLE_API_KEY`) tanımlıysa çalıştır. Tanımlı değilse bu adımı sessizce atla.
- Model: `--model` veya `GEMINI_MODEL`. Model adı hata verirse güncel bir flash modeliyle bir kez tekrar dene,
  yine olmazsa atla.
- Atlandıysa algıyı `references/akustik-yorum.md` → "Ölçümden tını kelimelerine" tablosuyla çıkar.
  Profil Kartında bu satırlar için kanıt sütununa "ölçümden çıkarım" yaz.

## 4. Transkript (Kulak C)

```
python $S/scripts/get_transcript.py "<link veya dosya>" --out <çalışma>/rakip1 --segments "<fetch_audio parçaları>"
```
- Linkte önce videonun altyazısını yt-dlp ile çeker (ücretsiz, hızlı). Altyazı yoksa veya kaynak yerel dosyaysa
  `faster-whisper` kuruluysa onu kullanır. İkisi de yoksa transkriptsiz devam et ve söyle.
- Dili kendisi bulur: önce YouTube'un orijinal otomatik altyazısı, sonra videonun dil bilgisi, sonra tek elle yüklenmiş altyazı.
  Hangisini kullandığını `Dil: xx (neden)` diye yazar. "tespit edilemedi" derse ve video İngilizce değilse,
  doğru dil koduyla tekrar çalıştır (`--lang tr`). Bu bulunan dil **kaynak dildir**. Kullanıcı linkten sonra bir hedef dil yazdıysa prompt o dilde üretilir.
- `--segments` verilirse kelime/dk o parçadan hesaplanır, verilmezse tüm videodan.
- Çıktı `transkript.json`: kelime/dk, ortalama cümle uzunluğu, soru oranı, hitap ve dolgu kelimeleri.
  `transkript.txt`'den kanca yapısını ve üslubu sen oku. Bunlar sesin değil **performansın** parçasıdır ve Text to Preview'u şekillendirir.
- Rakibin cümlelerini Text to Preview'a **kopyalama**. Kendi cümlelerinle aynı üslupta yaz ve bariz benzeyen satır bırakma.

## 5. Ses Profili Kartı (rapor dilinde, ÇOK detaylı)

A + B + C'yi birleştir. Çeliştikleri yerde hangisine güvendiğini yaz.
Aşağıdaki başlıkların hepsini doldur, her satırda **ölçüm/kanıt** ve **sonuç** olsun:

| Boyut | İçerik |
|---|---|
| Kimlik | Cinsiyet, algılanan yaş aralığı (örn. "38-46"), ana dil, bölgesel aksan/ağız |
| Perde | F0 medyanı (Hz) + bant etiketi (kalın / orta-kalın / orta / ince) |
| Tonlama | Hareketlilik (st std), aralık, cümle sonu davranışı (düşen/askıda/yükselen), vurgu yöntemi |
| Tını | 3-4 somut kelime (sıcak, boğuk, kadifemsi, ince, metalik, genizden, çatallı…) |
| Doku | Pürüz/nefes/fry (jitter, shimmer, HNR, fry oranı), "yaşanmışlık" izi |
| Rezonans | Göğüs / ağız / genizden. Formant ve gırtlak uzunluğu tahmini → beden algısı |
| Tempo | Hece/sn, kelime/dk, sabit mi değişken mi, heyecanda hızlanıyor mu |
| Duraklamalar | Dakikada duraklama sayısı, ortalama süre, düzenli mi (TTS izi) doğal mı |
| Enerji ve dinamik | Ses yüksekliği dalgalanması, ses gücü, sakin/canlı |
| Duygu | 2-3 sıfat |
| Anlatım arketipi | Belgesel anlatıcı / sohbet eden arkadaş / öğretmen / hikâye anlatıcı / haber spikeri / ASMR fısıltı… |
| Mikrofon ve oda | Yakın/uzak, kuru/oda sesli, sıkıştırma hissi |
| Kaynak | İnsan mı, hazır AI ses mi (sinyallerle) |
| Üslup (transkript) | Hitap, cümle uzunluğu, dolgu kelimeleri, kanca tipi |

## 6. Başarı analizi: neden işe yarıyor?

Bu nişte ve bu kitlede sesin **hangi özelliklerinin izlenmeyi taşıdığını** açıkla (5-8 madde, rapor dilinde).
Her özelliği iki gruptan birine koy. Bu ayrım skill'in kalbi:

- **KORU (işlevsel başarı özellikleri):** kitlenin beklediği ve izlenme süresini taşıyan şeyler.
  Örnek: tempo bandı, enerji seviyesi, duygu, anlatım arketipi, otorite seviyesi, dil ve aksan, mikrofon yakınlığı,
  cümle sonlarının güvenle düşmesi, duraklamaların gerilim yaratması.
- **DEĞİŞTİR (kimlik / imza özellikleri):** sesi "o kişi" yapan, kopyalanınca taklit sayılacak şeyler.
  Örnek: tam perde değeri, belirgin tını rengi, özel pürüz, kendine has tik veya tonlama kalıbı, persona etiketi.

Niş bazlı ipuçları: `references/kanal-tipleri.md`.

## 7. Özgünleştir

`references/ozgunlestirme.md` kurallarını uygula. Özet:
- KORU listesinin tamamını koru.
- DEĞİŞTİR listesinde **en az 3 eksende** bilinçli kaydırma yap: yaş ±3-7 yıl, perde ±1-2 yarım ton,
  1-2 tını kelimesini kardeş kelimeyle değiştir, doku vurgusunu değiştir, farklı persona etiketi seç.
- Rakibin adını, kanalını veya gerçek bir kişiyi prompt içinde **asla** anma. "X gibi" deme.
- Bir **Fark Tablosu** göster: `Özellik | Rakip | Bizim ses | Neden`. Hedef dil kaynaktan farklıysa
  ilk satır **Dil / lehçe** olsun (`Türkçe, İstanbul → İspanyolca, Meksika`).

## 8. Prompt üret (ElevenLabs Voice Design v3)

`references/elevenlabs-prompt-kurallari.md` dosyasını oku ve harfiyen uygula. Çıktı sırası:

0. **Varsayımlar ve kaynaklar** (1-2 satır: `Kaynak dil → Hedef dil (lehçe)`, niş varsayımı, hangi kulaklar çalıştı, müzik ayrıldı mı)
1. **Ses Profili Kartı** (adım 5, kısa tablo)
2. **Başarı analizi + KORU/DEĞİŞTİR** (adım 6)
3. **Fark Tablosu** (adım 7)
4. **Voice Description**: her zaman İngilizce yazılır, 700-950 karakter, kesin üst sınır 1000. İlk satır **hedef dili ve lehçeyi**
   sabitler (örn. `Native Spanish, Latin American Spanish (neutral Mexican).`) (kod bloğu + karakter sayısı)
5. **Text to Preview**: **hedef dilde**, ana dili konuşan birinin ağzından sıfırdan yazılır (çeviri değil). Hedef dilin
   dolgu sözcükleri, hitabı ve noktalaması kullanılır (`references/diller.md` bölüm 4). 750-1000 karakter, asla 500 altı
   (Japonca/Çince/Korece 250-450) (kod bloğu + karakter sayısı)
6. **Ayarlar**: rapor dilinde, 2-3 satır (Guidance Scale, Loudness). Hedef lehçe kritikse Guidance %35-45
7. **Varyant A** (daha sıcak, yumuşak, daha çok nefes) ve **Varyant B** (daha kuru, pürüzlü, yıpranmış). İlk satırları
   aynı hedef dil ve lehçeyle başlar. Ses tipine
   göre mantıklı değilse (örn. çocuk kanalı) varyant eksenlerini uyarla ve söyle (kod bloğu + karakter sayısı)
8. **Seçim Kontrol Listesi**: rapor dilinde, en fazla 6 madde

Karakter sayılarını **tahmin etme, ölç**: metinleri geçici dosyaya yaz →
`python $S/scripts/count_chars.py dosya1.txt dosya2.txt`. Sınır dışındaysa düzelt, tekrar ölç.

### Raporu dosyaya kaydet (her zaman)
Sohbette verdiğin raporun **tamamını** (0-8 arası her şey, kod blokları ve karakter sayılarıyla birlikte, rapor dilinde)
bir Markdown dosyasına da yaz. Kullanıcı sonradan promptu tekrar bulabilsin.
- Konum: `<çalışma>/rapor-<video-id>-<YYYYMMDD>.md` (video-id = YouTube kimliği veya dosya adı; birden fazla video
  için ilkinin kimliği + `-coklu`). Aynı isim varsa sonuna `-2`, `-3` ekle, üzerine yazma.
- `<çalışma>` geçici bir klasörse raporu kullanıcının o anki çalışma klasörüne kaydet ki silinmesin.
- Dosyanın en üstüne bir başlık bloğu koy: tarih, rakip link(ler), hedef dil, hedef TTS.
- Ses dosyalarını rapora gömme; sadece metin.
- Sohbetteki raporun **en son satırında** dosyanın tam yolunu ver (komut değil, sadece yol).
- Doğrulama (adım 9) yapıldığında sonucu ve varsa düzeltilmiş Voice Description'ı aynı dosyanın sonuna
  "Doğrulama" başlığıyla **ekle**.

## 8b. Otomatik üretim: tarayıcıda ElevenLabs (sadece kullanıcı "üret" dediyse)

Claude, kullanıcının **kendi tarayıcısında, kendi ElevenLabs oturumuyla** Voice Design ekranını onun yerine kullanır.
API anahtarı gerekmez, ücretsiz planda da çalışır, krediyi kullanıcının hesabından harcar. **API kullanma, API anahtarı isteme.**
Gerekli: bu oturumda bir tarayıcı aracı (Claude uygulamasının tarayıcı paneli `mcp__Claude_Browser__*` veya Chrome eklentisi
`mcp__claude-in-chrome__*`). Hiçbiri yoksa üretimi atla, raporu normal teslim et ve sonda tek cümle yaz: "Otomatik üretim
için Claude'un tarayıcı aracı gerekiyor (Claude masaüstü uygulaması veya Claude in Chrome); promptu Voice Design ekranına
elle yapıştırabilirsiniz." Kullanıcı "üret" diyerek
bunu istemiştir; ayrıca onay sorma.

1. Tarayıcıda `https://elevenlabs.io/app/create-voice?creationType=voiceDesign&action=create` aç (birkaç sn bekle;
   sayfa önce boş görünebilir). Giriş sayfası gelirse kullanıcıya tek cümle: "Tarayıcıda ElevenLabs'a giriş yapın, sonra
   'tamam' yazın." Şifre veya kod **asla** sen girme. Giriş sonrası aynı adresi tekrar aç.
2. **Voice Design** penceresinde (sayfa düzeni değişebilir, öğeleri koordinatla değil **etiketle** bul: `find` / `read_page`):
   - **Prompt** kutusu (placeholder "e.g. old British man…") hazır bir örnek metinle dolu gelebilir: önce kutuya tıkla,
     **ctrl+a** ve **Delete** ile tamamen temizle, sonra ana **Voice Description**'ı yaz. Yazdıktan sonra kutuda yalnız
     senin metnin olduğunu ekran görüntüsüyle doğrula.
   - Sağ panel kapalıysa **Settings** (veya **Show Settings**) düğmesiyle aç.
   - **Generate Preview Text** anahtarı açıksa **kapat**; Prompt'un altında **Preview Text** kutusu belirir.
   - **Preview Text** kutusunu da aynı şekilde temizleyip **Text to Preview**'u yaz.
   - Guidance Scale'e dokunma (varsayılan).
3. **Generate voice** düğmesinin yanında harcanacak kredi yazar (Text to Preview uzunluğu kadar, ~750-1000). Bas ve
   **Voice 1 / Voice 2 / Voice 3** çıkana kadar bekle (genelde 20-40 sn; "Generating voice…" sürdükçe 10 sn'lik
   aralıklarla tekrar bak, en fazla ~2 dk). Kredi yetersiz uyarısı çıkarsa dur ve kullanıcıya söyle.
4. **Sınır:** Site önizlemeleri dosya olarak vermez, bu yüzden bu modda önizlemeleri **ölçemezsin** ve "en iyiyi"
   ölçümle seçemezsin. Sayfadaki koda müdahale ederek (JavaScript, ağ trafiği, oturum çerezi/jetonu) ses çekmeye
   **çalışma**. Bunun yerine raporun sonuna **"Üretilen sesler"** bölümü ekle:
   - "ElevenLabs'ta 3 ses üretildi (≈N kredi). Tarayıcıdaki **Voice 1, 2, 3**'ü dinleyin."
   - Dinlerken nelere dikkat edeceğini, Ses Profili Kartı'ndaki KORU eksenlerinden 3-4 maddelik bir kontrol listesi olarak ver
     (örn. "cümle sonları düşüyor mu", "tempo acele etmeden ölçülü mü", "fazla tiyatral değil mi").
   - "Beğendiğinizin numarasını yazın (örn. 'kaydet 2'), sesinizi ElevenLabs hesabınıza kaydedeyim. Hiçbiri olmadıysa
     'yeniden' yazın, tarifi düzeltip bir kez daha üreteyim. Kaydedene kadar tarayıcı sekmesini kapatmayın; kapanırsa
     üretilen sesler kaybolur."
   - Ölçerek seçim istenirse: önizlemeyi Voice Design'da kaydetmesi ve kütüphanedeki örnek sesini indirip göndermesi
     gerekir; bunu sadece kullanıcı sorarsa anlat.
5. **"kaydet N"** gelirse: tarayıcıda **Voice N** düğmesine bas (seçili olduğunu doğrula), sonra **Select voice**'a bas.
   Açılan formda:
   - **Name**: nişe uygun, gerçek kişi veya rakip adı içermeyen kısa bir ad (örn. "Calm History Narrator").
   - **Label / Value** (Language) ve **Description** site tarafından önceden doldurulur; dokunma.
   - **Save voice**'a bas. "Try out your new voice" ekranı çıkarsa kayıt tamamdır.
   Sonra "Ses ElevenLabs'ta 'Ad' adıyla kaydedildi; **Voices → My Voices** altında bulabilirsiniz" de. Ücretsiz planda
   özel ses sınırı (3) dolmuşsa siteye ne dediğini aynen aktar.
6. **"yeniden"** gelirse: kullanıcının yorumuna göre tarifte 1-2 kelimeyi değiştir, aynı adımlarla **bir kez** daha üret,
   sonra dur. Her üretim kredi harcar; kullanıcı istemeden üçüncü kez üretme.
- Sayfa beklenmedik görünürse (düğme bulunamadı, tasarım değişti) bir kez yeniden yükle; yine olmazsa üretimi bırak,
  raporu eksiksiz teslim et ve promptun elle yapıştırılabileceğini söyle.
- Bu mod ElevenLabs sitesini otomatik kullanır; ElevenLabs kullanım koşulları otomatik erişimi kısıtlayabilir. Bunu
  README belirtir, raporda tekrar etme.

## 9. Doğrulama döngüsü (kullanıcı önizleme ürettikten sonra)

Bu adım **isteğe bağlıdır** ve kullanıcı komut çalıştırmaz, her şeyi sen yaparsın.

**Prompt teslim edilirken:** Raporun en sonuna komut değil, sadece şu tek cümleyi yaz (rapor diline çevir):
> "ElevenLabs'ın ürettiği önizlemeleri indirip buraya gönderirseniz, hangisinin rakibin başarılı özelliklerini
> taşıyıp özgün kaldığını ölçerek söylerim."

Kullanıcı "üret" demediyse bunun hemen altına tek satır daha ekle (rapor dilinde):
> "İsterseniz komutun sonuna **üret** yazın; sesi ElevenLabs hesabınızda tarayıcıdan kendim üretirim, siz sadece dinleyip seçersiniz."
"üret" ile otomatik üretim yapıldıysa bu iki cümle yerine adım 8b'deki "Üretilen sesler" bölümü ve "kaydet" cümlesi gelir.

**Kullanıcı önizleme dosyalarını gönderdiğinde** (mp3/wav, 1 veya daha fazla):
1. Rakibin ölçüm dosyasını bul (`<çalışma>/rakip1/olcum.json` veya birden fazla video için `ortak.json`).
   Bulamazsan (yeni oturum vb.) rakip linki konuşmada varsa adım 1-2'yi sessizce tekrar çalıştır. Link yoksa sadece linki iste.
2. Tüm önizlemeleri tek komutta karşılaştır:
   `python $S/scripts/voice_analyze.py on1.mp3 on2.mp3 on3.mp3 --compare <rakip olcum.json>`
   Hedef dil kaynaktan farklıysa `--diller <kaynak>:<hedef>` ekle (örn. `--diller tr:es`). Tempo farkını dillerin doğal
   hece hızına göre düzeltir, yoksa İspanyolca önizleme Türkçe rakipten "hızlı" görünür.
   Script her önizleme için farkları, kararı (**"aynı aile, özgün"** hedef / **"çok yakın"** / **"başarı ekseni kaçtı"**)
   ve en sonda **sıralama + en iyi aday** verir.
3. Kullanıcıya komut veya ham çıktı gösterme. Rapor dilinde kısa sonuç ver:
   - Tablo: `Önizleme | Karar | Perde farkı | Tempo farkı | Not`
   - **Önerilen:** hangisi ve tek cümle neden.
   - Hiçbiri hedefte değilse, promptta değiştirilecek 1-2 kelimeyi ver (örn. tempo kaçtıysa "measured" → "unhurried, deliberate")
     ve düzeltilmiş Voice Description'ı yeniden kod bloğunda ver.
4. Ölçümle kulağın çeliştiği durumda (kullanıcı başka birini beğendiyse) kullanıcının tercihine saygı göster,
   sadece o önizlemenin hangi eksende saptığını söyle.

---

## Çıktı dili ve biçimi
- Kopyalanacak her şey ayrı kod bloğunda ve altında karakter sayısı.
- **Rapor dili = kullanıcının sana yazdığı dil.** Kullanıcı Türkçe yazdıysa rapor Türkçe, İngilizce yazdıysa İngilizce,
  Almanca yazdıysa Almanca olur. Sadece bir link gönderdiyse ve başka hiçbir metin yoksa önceki mesajlarının dilini kullan;
  o da yoksa Türkçe. Rapor dili **hedef dilden bağımsızdır**: `<link> Spanish` yazan Türkçe kullanıcı raporu Türkçe,
  promptu İspanyolca alır. Bu dosyadaki Türkçe başlık ve kalıpları (Varsayımlar, Ses Profili Kartı, KORU/DEĞİŞTİR,
  Fark Tablosu, Seçim Kontrol Listesi…) rapor diline çevirerek kullan.
- Analiz ve açıklamalar kısa ve somut. Uzun teori yok.
- Ölçümle desteklenmeyen kesin ifadelerden kaçın ("kesin 42 yaşında" deme, "38-46 algılanıyor" de).
- Kullanıcıya terminal komutu gösterme veya ona komut çalıştırtma. Komutları her zaman sen çalıştır.
- Raporun en sonunda tek satırda kaydedilen rapor dosyasının yolunu ve çalışma klasörünü belirt (önizleme karşılaştırması için ölçümler orada saklanır).
