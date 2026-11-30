# Hedef Dil Rehberi

Kullanıcı linkten sonra bir dil yazdıysa (örn. `<link> İspanyolca`) promptu ve Text to Preview'u **o dilde**
üret. Rakibin dili sadece analiz içindir. Yazılmadıysa hedef dil = rakibin dili.

## 1. Dil ifadesini çözümle
Kullanıcı dili her biçimde yazabilir. Hepsini aynı dile eşle:
- Türkçe adıyla: "İspanyolca", "ispanyolca", "Almanca", "Portekizce"
- İngilizce adıyla: "Spanish", "German"
- Kendi adıyla: "español", "Deutsch", "português"
- Kodla: `es`, `de`, `pt-BR`, `en-GB`
- Lehçeyle birlikte: "Meksika İspanyolcası", "İspanya İspanyolcası", "Brezilya Portekizcesi", "İngiliz İngilizcesi",
  "Mısır Arapçası", "Arjantin" → o lehçeyi kullan.

Lehçe belirtilmediyse aşağıdaki tablodaki **varsayılan lehçeyi** kullan ve raporun "Varsayımlar" satırına yaz
(örn. "Hedef dil: İspanyolca, varsayılan lehçe Latin Amerika / Meksika İspanyolcası").
Tanınmayan bir dil yazıldıysa bile soru sorma: en olası dili seç ve varsayım olarak belirt.

## 2. Dil tablosu

Kolonlar: **İlk satır** = Voice Description'ın ilk cümlesi · **WPM** = YouTube anlatımında tipik kelime/dk
(sakin–normal–hızlı) · **Hece/sn** = dilin ortalama konuşma hece hızı (yaklaşık, diller arası tempo çevirisi için) ·
**Doğal tutukluklar** = Text to Preview'da kullanılacak dolgu ve düşünme sesleri · **Hitap** = sen/siz karşılığı.

| Dil | Kod | İlk satır (varsayılan lehçe) | Diğer lehçeler | WPM | Hece/sn | Doğal tutukluklar | Hitap |
|---|---|---|---|---|---|---|---|
| Türkçe | tr | Native Turkish, Istanbul Turkish | Anatolian, Aegean, Black Sea | 110-140-170 | ~6.6 | ıı, yani, hani, şey, işte, aslında, bak | sen / siz |
| İngilizce | en | Native English, General American | British (Southern English), Australian, Irish, Scottish, Southern US | 130-155-180 | ~6.2 | uh, um, you know, I mean, well, like, so | you (neutral) |
| İspanyolca | es | Native Spanish, Latin American Spanish (neutral Mexican) | Castilian (Spain), Argentine Rioplatense, Colombian, Caribbean, Chilean | 140-165-195 | ~7.8 | eh, este, o sea, bueno, pues, ¿sabes?, mira, vamos | tú / usted (Arjantin: vos) |
| Portekizce | pt | Native Portuguese, Brazilian Portuguese (São Paulo) | European Portuguese (Lisbon), Carioca (Rio) | 140-160-190 | ~7.3 | é…, tipo, né?, então, olha, sabe? | você / o senhor (PT: tu) |
| Almanca | de | Native German, Standard German (Hochdeutsch) | Austrian, Swiss German accent, Bavarian | 110-130-160 | ~6.0 | äh, ähm, also, naja, weißt du, halt, quasi | du / Sie |
| Fransızca | fr | Native French, Parisian French | Québécois, Belgian, Southern French | 140-160-190 | ~7.2 | euh, bah, ben, en fait, tu vois, bon, quoi | tu / vous |
| İtalyanca | it | Native Italian, Standard Italian (Milan/Rome neutral) | Roman, Neapolitan, Sicilian | 140-160-190 | ~7.0 | ehm, cioè, allora, insomma, sai, dai, beh | tu / Lei |
| Arapça | ar | Native Arabic, Modern Standard Arabic | Egyptian, Levantine, Gulf | 110-130-155 | ~6.5 | يعني (ya'ni), طيب (tayyib), أممم, شوف | أنت (anta/anti) |
| Rusça | ru | Native Russian, Standard Moscow Russian | St. Petersburg, Southern Russian | 110-130-155 | ~6.5 | э-э, ну, вот, как бы, знаешь, короче | ты / вы |
| Hintçe | hi | Native Hindi, Standard Delhi Hindi | Mumbai Hindi, Hinglish | 120-145-170 | ~6.8 | matlab, yaani, haan, dekho, na, achha | tum / aap |
| Endonezce | id | Native Indonesian, Jakarta Indonesian | Javanese-accented, Malay-influenced | 120-140-165 | ~6.9 | eh, jadi, gitu, kayak, sih, nah, ya kan | kamu / Anda |
| Lehçe | pl | Native Polish, Standard Warsaw Polish | Silesian, Lesser Poland | 110-130-155 | ~6.3 | yyy, no, wiesz, jakby, znaczy, dobra | ty / Pan/Pani |
| Japonca | ja | Native Japanese, Standard Tokyo Japanese | Kansai (Osaka) | 300-350-400 *karakter/dk* | ~7.8 mora | えーと, あの, まあ, なんか, ね, そうそう | あなた (genelde kaçınılır), です/ます |
| Korece | ko | Native Korean, Standard Seoul Korean | Busan (Gyeongsang) | 250-300-350 *hece/dk* | ~7.0 | 음, 어, 그러니까, 뭐, 있잖아 | 반말 / 존댓말 |
| Çince | zh | Native Mandarin Chinese, Standard Beijing Mandarin | Taiwanese Mandarin | 200-240-280 *karakter/dk* | ~5.2 | 嗯, 那个, 就是, 然后, 对吧 | 你 / 您 |

Tabloda olmayan bir dil istenirse aynı kolonları kendin doldur. Hece/sn için bilmiyorsan 6.5 kullan.

## 3. Diller arası çeviri kuralları

**Neler aynen taşınır (dilden bağımsız):** perde bandı, tını ve doku kelimeleri, rezonans, tonlama hareketliliği,
cümle sonu davranışı, dinamik, enerji, duygu, anlatım arketipi, mikrofon yakınlığı, duraklama sıklığı ve süresi.

**Neler hedef dile çevrilir:**
1. **Tempo:** kelime/dk doğrudan taşınmaz. Rakibin temposunu **kendi dilinin bandına göre** konumlandır
   (örn. Türkçe 140 WPM = "normal"), sonra hedef dilde aynı konumu seç (İspanyolca "normal" = ~165 WPM).
   Voice Description'da tempoyu kelimeyle anlat ("measured", "brisk"), sayı yazma.
   Doğrulamada `voice_analyze.py --diller kaynak:hedef` kullan. Hece hızını dil farkına göre düzeltir.
2. **Aksan:** rakibin bölgesel aksanı taşınmaz. Hedef dilin seçilen lehçesi kullanılır. Rakip "hafif aksanlı"
   ise hedefte de "slight <lehçe> accent" denebilir, "kalın aksan" ise "thick" denir.
3. **Hitap:** rakibin hitap seviyesini eşle. Samimi "sen" → tú/du/tu/você. Resmi "siz" → usted/Sie/vous.
   Kanalın kitlesine göre: Latin Amerika YouTube'unda samimi "tú" daha yaygındır.
4. **Persona:** kültürel karşılığını seç. "Mahalle abisi" → İspanyolcada "friendly neighborhood guy".
   "Hoca" → "patient teacher". Kelimesi kelimesine çeviri yapma.
5. **Tutukluklar:** Text to Preview'da tablodaki **hedef dilin** dolgu sözcüklerini kullan, asla kaynağınkini değil.
6. **Noktalama:** hedef dilin kuralları geçerli. İspanyolcada ¿…? ve ¡…!, Fransızcada ? ve ! öncesinde boşluk,
   Almancada isimler büyük harfle başlar. Bu yüzden vurgu için seçilen TEK BÜYÜK kelime, normalde küçük yazılan bir kelime olsun.

## 4. Text to Preview hedef dilde nasıl yazılır
- **Çeviri değil, ana dilde yazım.** Metni hedef dilin ana dili konuşan bir YouTuber'ın ağzından, o kültürün
  doğal deyimleriyle sıfırdan yaz. Türkçe bir taslağı çevirme.
- Konu, kullanıcının nişi (yoksa rakibin nişi). Hedef dilin izleyicisine hitap eder.
- Ses etiketleri her dilde **İngilizce kalır**: [inhales], [exhales], [sighs], [light chuckle], [clears throat]...
- Kendini düzeltme ve tekrar eden kelime hedef dilde olur. İspanyolca örnekler: "era en marzo... no, en realidad era en abril",
  "lo, lo que pasa es que...".
- Rakam yok. Sayılar hedef dilde yazıyla ("treinta años", "dreißig Jahre").
- Uzunluk: alfabetik dillerde 750-1000 karakter. Japonca, Çince ve Korecede 250-450 karakter.
  `count_chars.py` dili otomatik algılar.

## 5. Raporda göster
- **Varsayımlar** satırına şunu yaz: `Kaynak dil: Türkçe → Hedef dil: İspanyolca (Latin Amerika / Meksika)`.
- **Fark Tablosu**na bir **"Dil / lehçe"** satırı ekle (Tür: HEDEF DİL).
- **Ayarlar**da: lehçe kritikse (örn. İspanya ile Meksika ayrımı önemliyse) Guidance Scale'i %35-45'e çıkarmayı öner.
  Hedef dil varsayılan lehçesindeyse %25-35 yeterli.
- Analiz ve açıklamalar **rapor dilinde** (kullanıcının sana yazdığı dil, bkz. SKILL.md "Çıktı dili") kalır. Sadece kopyalanacak bloklar hedef dildedir.
  Voice Description her zaman İngilizce yazılır (ElevenLabs en iyi İngilizce tarifle çalışır), ilk satırı hedef dili sabitler.
