# Özgünleştirme Kuralları

Hedef: Rakiple **aynı işi yapan** ama **aynı kişi olmayan** bir ses. İzleyici "bu kanalın sesi de bu tarz,
güven veriyor" demeli, "bu o ses" dememeli.

## Değişmez ilkeler
1. Rakibin adı, kanal adı, gerçek kişi veya ünlü promptta asla geçmez. "X gibi", "X tarzında" yazılmaz.
2. Rakibin metni Text to Preview'a kopyalanmaz. Sadece üslup (hitap, cümle uzunluğu, kanca biçimi) taşınır.
3. Ses klonlama (Instant/Professional Voice Clone) önerilmez. Bu skill yalnızca betimleyici tasarım yapar.

## KORU: işlevsel başarı eksenleri (yakın tut)
| Eksen | Tolerans |
|---|---|
| Dil ve bölgesel aksan | Aynı (kullanıcı farklı isterse o) |
| Anlatım arketipi | Aynı aile (örn. belgesel anlatıcı → hikâye anlatıcı olabilir, spiker olamaz) |
| Tempo bandı | ±%10 |
| Enerji / dinamik seviyesi | Aynı bant |
| Duygu | 2-3 sıfattan en az 2'si aynı veya eş anlamlı |
| Otorite ve sıcaklık dengesi | Aynı |
| Mikrofon yakınlığı | Aynı |
| Cümle sonu davranışı | Aynı yön (düşen/askıda) |

## DEĞİŞTİR: kimlik eksenleri (en az 3'ünde bilinçli fark)
| Eksen | Kaydırma önerisi |
|---|---|
| Yaş | Aynı kuşak içinde ±3-7 yıl (örn. rakip 40-45 → bizim 46-52 veya 34-40) |
| Perde | ±1-2 yarım ton, bant içinde kal (orta-kalın → kalın sınırına yaklaş) |
| Tını rengi | 3-4 kelimeden 1-2'sini kardeşiyle değiştir: warm→mellow, gravelly→raspy, husky→smoky, bright→crisp, dark→rounded |
| Doku | Pürüz kaynağını değiştir: rakipte fry ağırlıklı ise bizimkinde hafif nefes. Rakip pürüzsüzse hafif yaşanmışlık ekle |
| Persona etiketi | Farklı ama aynı otoritede: "seasoned investigator" → "quiet archivist"; "friendly mentor" → "patient workshop teacher" |
| İmza tonlama | Rakibin tekrar eden melodik kalıbı (her cümlede aynı yükseliş vb.) varsa bilinçli olarak bırak |
| Hitap / sözlü tik | Rakibin imza ifadesi ("dostlar", "bakın şimdi") kullanılmaz. Yerine nişe uygun başka bir hitap seçilir |

## Rakip zayıflıklarını düzelt (artı değer)
Profilde zayıf noktalar görürsen bizim seste bunları iyileştir ve Fark Tablosunda "iyileştirme" diye işaretle:
- Monoton (st std <2) → "subtle, natural pitch movement".
- TTS gibi düzenli duraklama → "uneven, human rhythm".
- Aşırı parlak, yorucu ton → "rounded, easy on the ear over long listening".
- Çok hızlı, nefessiz → "lets phrases breathe".

## Kontrol
Fark Tablosu çıktısı: `Özellik | Rakip | Bizim ses | Tür (KORU / DEĞİŞTİR / İYİLEŞTİR) | Neden`.
DEĞİŞTİR satırı 3'ten azsa prompt hazır değildir.
Doğrulama döngüsünde `--compare` sonucu "çok yakın" çıkarsa iki DEĞİŞTİR eksenini daha da aç.
