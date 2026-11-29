# Akustik Ölçümleri Yorumlama

`voice_analyze.py` çıktısındaki alanların anlamı ve kaba eşikler. Eşikler yönlendirme içindir, teşhis değildir.
Konuşmacılar arasında büyük doğal fark vardır. Müzik veya gürültü HNR, jitter ve spektrumu bozar.

## Müzik ve Demucs
`muzik_suphesi: true` ise (fonasyon >0.85 veya yüksek gürültü tabanı + az duraklama) müzik sessizlikleri dolduruyor demektir.
Bu durumda tempo, duraklama, perde ve HNR yanlış çıkar. `fetch_audio.py` bunu otomatik yakalayıp Demucs ile ayırır.
Ayrılmış seste jitter/shimmer ~%10-20 yüksek çıkabilir. Doku etiketini bir kademe hafif yorumla.

## Perde (F0)
| Alan | Anlam |
|---|---|
| `f0_medyan_hz` | Konuşma perdesinin merkezi. En güvenilir perde ölçüsü |
| `f0_p5_hz` / `f0_p95_hz` | Alt ve üst uç. Aralık ne kadar kullanılıyor |
| `f0_std_st` | Perde hareketliliği (yarım ton). Monoton ↔ dramatik |
| `f0_aralik_st` | p5-p95 arası yarım ton |

Erkek bantları (F0 medyan): <95 çok kalın/bas · 95-115 kalın · 115-135 orta-kalın · 135-155 orta · >155 ince/genç.
Kadın bantları: <165 alçak/kalın · 165-190 orta-kalın · 190-215 orta · 215-240 ince · >240 çok ince/genç.

Hareketlilik (`f0_std_st`): <2 monoton/düz · 2-3.5 sakin, kontrollü · 3.5-5 canlı, anlatıcı · >5 çok hareketli/dramatik/çocuk kanalı.

Yaşla perde: kadınlarda yaşla düşer (menopoz sonrası belirgin). Erkeklerde 20-50 arası çok değişmez, 60+ hafif yükselebilir.
Yani F0 tek başına yaş söylemez.

## Doku: pürüz, nefes, yaşanmışlık
| Alan | Normal-temiz | Olgun/hafif pürüz | Belirgin pürüz/yıpranma |
|---|---|---|---|
| `jitter_local_yuzde` | <0.6 | 0.6-1.0 | >1.0 |
| `shimmer_local_yuzde` | <3.5 | 3.5-6 | >6 |
| `hnr_db` | >18 | 12-18 | <12 |
| `cpps_db` (varsa) | >8 net | 5-8 | <5 nefesli/pürüzlü |

- Düşük HNR + yüksek shimmer → boğuk, çatallı, "gravelly/raspy".
- Düşük HNR + normal jitter + yüksek "air" bandı → nefesli, "breathy/husky".
- Çok yüksek HNR (>22) + çok düşük jitter → çok pürüzsüz. Stüdyo spikeri veya TTS olabilir.
- `fry_orani` (perdenin medyanın çok altına düştüğü sesli kareler): >0.08 belirgin vocal fry, özellikle cümle sonlarında.

## Rezonans ve beden algısı (formantlar)
| Alan | Anlam |
|---|---|
| `f1..f4_medyan_hz` | Ağız ve gırtlak rezonansları |
| `formant_dagilimi_hz` | (F4-F1)/3. Küçüldükçe gırtlak uzun → iri, göğüslü ses |
| `girtlak_uzunlugu_cm` | Tahmini ses yolu uzunluğu. Yetişkin erkek ~16.5-18.5, kadın ~14-16, çocuk <13 |

Uzun ses yolu + düşük F0 → "chesty, resonant, big-framed". Kısa ses yolu + yüksek F0 → "light, small-framed".

## Spektral renk: sıcak ↔ parlak
| Alan | Anlam |
|---|---|
| `spektral_merkez_hz` | Spektrumun ağırlık merkezi. Yüksek = parlak/keskin |
| `alfa_orani_db` | 1-5 kHz enerji ÷ 50-1000 Hz enerji. Daha negatif = koyu/sıcak, daha az negatif = parlak/varlıklı |
| `hammarberg_db` | 0-2k tepe ile 2-5k tepe farkı. Büyük = yumuşak/koyu, küçük = gergin/parlak |
| `bant_payi` | low/mid/presence/air enerji payları. Yüksek air → nefes ve tıslama |

Kaba eşik (alfa, bu scriptin enerji oranı hesabıyla): < -16 koyu, sıcak, yuvarlak · -16..-9 dengeli · > -9 parlak, öne çıkan, keskin.
En anlamlı kullanım mutlak değer değil, `--compare` ile iki ses arasındaki farktır.
Mikrofon ve EQ bunu çok etkiler. Kesin bir "tını" değil, **yön** olarak kullan.

## Tempo ve duraklama
| Alan | Anlam |
|---|---|
| `hece_sn` | Toplam hece ÷ toplam süre (duraklamalar dahil) |
| `artikulasyon_hizi` | Hece ÷ konuşma süresi (duraklamalar hariç). Asıl ağız hızı |
| `duraklama_dk` | Dakikadaki ≥0.25 sn duraklama sayısı |
| `duraklama_ort_sn` | Ortalama duraklama süresi |
| `duraklama_cv` | Duraklama sürelerinin değişkenliği. <0.35 çok düzenli (TTS/okuma izi) |
| `fonasyon_orani` | Konuşulan süre ÷ toplam süre |

Artikülasyon hızı (hece/sn), Türkçe için (Türkçe heceleri kısa olduğundan İngilizceden ~0.5 daha yüksek okunur):
<4 yavaş, ağır · 4-5 sakin, ölçülü · 5-6 normal sohbet · 6-7 hızlı, enerjik · >7 çok hızlı (shorts, heyecan).
İngilizce için 0.5 düşür. Hece tespiti yaklaşıktır. Transkriptten çıkan kelime/dk daha güvenilirdir:
Türkçe anlatı ~110-150 kelime/dk sakin, 150-180 normal, 180+ hızlı. İngilizce ~130-160 normal.

## Tonlama ve cümle sonu
| Alan | Anlam |
|---|---|
| `cumle_sonu_dusus_st` | İfade sonu perdesinin ifade gövdesine göre ortalama değişimi. Negatif = düşüyor |
| `yukselen_bitis_orani` | +1 st üzeri yükselerek biten ifadelerin oranı |

≤ -2 st: güvenli, otoriter düşüş · -2..-0.5: doğal · > -0.5: askıda, merak uyandıran veya okuma havası ·
yükselen oranı >0.3: soru/upspeak, genç sohbet tarzı.

## Dinamik ve enerji
`yogunluk_std_db`: konuşma karelerinde ses yüksekliği dalgalanması. <4 düz/sıkıştırılmış · 4-7 doğal · >7 çok dinamik/dramatik.
`lufs` (info.json): yayın seviyesi, ses karakteri hakkında bilgi vermez.

## TTS / hazır AI ses sinyalleri (`tts_sinyalleri`)
Zayıf işaretlerdir, birlikte değerlendirilir: çok düzenli duraklamalar (cv <0.35), çok düşük jitter (<0.35%) ve
yüksek HNR, dijital sessizlik (gürültü tabanı < -80 dB), çok dar dinamik. Üç veya daha fazlası varsa
"muhtemelen AI/TTS ses" de. Gemini algısıyla teyit et.

## Yaş tahmini nasıl birleştirilir
1. Algısal yaş (Gemini veya başka kulak) temel alınır.
2. Ölçümler düzeltir: yüksek jitter/shimmer + düşük HNR + yavaş tempo → yukarı kaydır. Pürüzsüz, hızlı, yüksek
   hareketlilik → aşağı kaydır.
3. İçerik ve görüntü ipuçları (anlatılan hayat hikâyesi, avatar) varsa onlarla tutarlı hâle getir.
4. Sonucu 6-10 yıllık aralık olarak ver.

## Ölçümden tını kelimelerine (algısal kulak yokken)

Gemini çalışmadıysa tını, doku ve yaş kelimelerini bu tablodan seç. Birden çok satır uyuyorsa en güçlü sinyali
öne koy. Profil Kartında bu satırlar için kanıt sütununa ölçüm değerini yaz.

| Ölçüm deseni | İngilizce tını / doku kelimeleri | Türkçe karşılık |
|---|---|---|
| Erkek F0 <110 + gırtlak >17 cm | deep, resonant, chesty, big | derin, tok, göğüslü |
| Erkek F0 110-135 + gırtlak 15.5-17 | mid-low, warm, rounded | orta-kalın, sıcak, yuvarlak |
| Erkek F0 >140 veya gırtlak <15.5 | lighter, youthful, mouth-forward, crisp | hafif, genç, ağızdan, net |
| Kadın F0 <180 | low, smoky, velvety | alçak, dumanlı, kadifemsi |
| Kadın F0 180-215 | warm, clear, mellow | sıcak, berrak, yumuşak |
| Kadın F0 >220 | bright, light, airy | parlak, hafif, havadar |
| HNR >18, jitter <0.6, shimmer <3.5 | clean, smooth, polished | temiz, pürüzsüz |
| HNR 12-18, shimmer 3.5-6 | lived-in, slightly textured, mature | yaşanmış, hafif dokulu, olgun |
| HNR <12 + shimmer >6 (müzik yoksa) | gravelly, raspy, worn | pürüzlü, çatallı, yıpranmış |
| HNR düşük + air bandı >0.04 | breathy, husky, airy | nefesli, boğuk-yumuşak |
| fry_orani >0.08 | vocal fry at sentence ends, creaky | cümle sonunda gırtlak çıtırtısı |
| alfa < -16 veya hammarberg >22 | dark, warm, soft-edged | koyu, sıcak, yumuşak kenarlı |
| alfa > -9 | bright, present, crisp | parlak, öne çıkan, keskin |
| f0_std_st >4.5 + yogunluk_std >7 | expressive, dramatic, animated | hareketli, dramatik, canlı |
| f0_std_st <2.5 + yogunluk_std <5 | even, calm, steady | düz, sakin, dengeli |
| cumle_sonu ≤ -2 st | confident, grounded, authoritative | güvenli, ağırbaşlı, otoriter |
| yukselen_bitis_orani >0.3 | upbeat, conversational, youthful | neşeli, sohbet eden, genç |

**Yaş tahmini (algısal kulak yokken):** önce niş tablosundaki tipik yaş bandından başla (`kanal-tipleri.md`), sonra:
- yıpranma göstergeleri (HNR <12, shimmer >6, fry yüksek, yavaş tempo) → bandı 5-10 yıl yukarı kaydır;
- temiz ses + hızlı tempo + yüksek hareketlilik + yükselen bitişler → 5-10 yıl aşağı kaydır;
- transkriptte yaşa dair ipucu varsa ("emekli oldum", "üniversitedeyken") öncelik onundur.
Sonucu 8-10 yıllık aralık olarak ver ve "ölçümden çıkarım" diye işaretle.

**Ayrılmış seste dikkat:** Demucs ile ayrılmış seste jitter ve shimmer biraz şişer. HNR 10-12 aralığını
"belirgin pürüzlü" değil, "hafif dokulu/olgun" say.
