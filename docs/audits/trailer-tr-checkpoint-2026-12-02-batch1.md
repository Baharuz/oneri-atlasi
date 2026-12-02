# Fragman Türkiye Alternatifleri — Checkpoint 1 (2026-12-02)

Sarılı'nın yarım bıraktığı "film/dizi fragman alternatifi bul" işinin ilk geniş partisi.
**Salt veri/araştırma turudur: katalog veya DB'deki fragman URL'lerine dokunulmadı.**

- Araç: `docs/tools/find_tr_trailers.py` (+ `audit_trailers.check_verified`, yt-dlp 2026.11.23)
- Yeni çıktı: `trailer-tr-verified-2026-12-02-batch1.csv` (30 satır, doğrulanmış/karar verilmiş adaylar)
- Parti araması: `trailer-tr-alternatives-2026-12-02-batch2-{inventory,candidates,md}`
- Önceki adaylar (35) yeniden metadata ile doğrulandı, "en iyi aynı yapım" seçimi titizleştirildi.

## Sayılar

| Grup | Eser | Doğrulanmış alternatif | Manuel teyit | Reddedildi |
| --- | --- | --- | --- | --- |
| Önceki 12 eser (aday yeniden değerlendirme) | 12 | 9 | 3 | 0 (yanlış-yapım adayları reddedildi) |
| Bu turda yeni (41 sorunlu eserden 18'i) | 18 | 16 | 0 | 2 |
| **Toplam** | **30** | **25** | **3** | **2** |

Envanter durumu (film/dizi 250): 102 sağlam · 53 oynatılamıyor (52 generic unavailable + 1 geo) · 95 bot/429 nedeniyle belirsiz.
**Kalan gerçek sorun: 41 − 18 = 23 eser** (+3 manuel teyit, +2 reddedilen). Belirsiz 95'lik grup bu turda değiştirilmedi.

## Doğrulama standardı

1. `yt-dlp` metadata: başlık, kanal, süre, `playable_in_embed`, `availability`.
2. Aynı yapım kontrolü: eser adının ayırt edici kelimeleri aday başlığında **tamamı** bulunmalı;
   eserde olmayan seri/bölüm işaretleri (romulus, covenant, part, sequel, ii, remake…) → **reddedildi**.
3. Sıralama önceliği: resmi Türkçe/TR kanal → resmi orijinal → TR altyazılı gömülebilir.
4. Her satırda kanal, video_id, süre, dil sezgisi, embed/availability, kanıt metni, doğrulama zamanı.

## Öne çıkan düzeltmeler (önceki turdaki hatalar)

- **Alien (1979)**: "Alien: Romulus" fragmanı (2024) yanlış yapımdı → **`x1oxAlet1NU` "Alien / Yaratık (1979) Türkçe Altyazılı 1. Fragman"** seçildi (kanal: Eski Fragman Evreni, gömülebilir).
- **Jurassic Park**, **Fargo**, **Knives Out**, **Life of Pi**, **Jojo Rabbit**, **Dunkirk** → TR altyazılı gömülebilir adaylar doğrulandı.
- **Gravity Falls** → yalnız "Weirdmageddon Opening Theme Song" bulundu: dizi fragmanı değil, **reddedildi**.
- **Fight Club** → araç `seri_riski` bayrağı yanlış pozitif (TR adı "Dövüş Kulübü" ek kelime sayıldı); aday `Fight Club / Dövüş Kulübü (1999) Türkçe Altyazılı` — manuel teyit.
- **E.T.** ve **Edge of Tomorrow** → ek kelime (1982 / TR adı "Yarının Sınırında") nedeniyle manuel teyit listesinde.

## Sınırlar (açıkça)

- **`yt-dlp` metadata + `playable_in_embed` gerçek tarayıcı oynatma garantisi değildir.** Bot/yaş/oturum duvarı, zamanla değişen kısıtlar ve iframe içinde oynatma davranışı ayrıca doğrulanmalıdır (bir sonraki partide headless tarayıcı ile "iframe içinde oynadı" kanıtı eklenmeli).
- TR erişimi için coğrafi konumdan bağımsız tek kanıt `availability`/`playable_in_embed` alanlarıdır; gerçek TR IP testi yapılmadı.
- Dil sezgisi başlık/kanal adına dayanır (`tr_dil` = "evet" ⇒ "Türkçe Altyazılı/Dublajlı" gibi ifadeler); resmi ses dili doğrulanmadı.
- Kanal resmiyeti `official_guess` sezgiseldir (kanal adı/doğrulama işareti tahmini), elle onay gerekir.
- 95 "belirsiz (bot/429)" eser bozuk varsayılmadı; bu turda değişiklik gerektirmedikleri için ayrı bırakıldı.
- `trailer-tr-alternatives-2026-12-02-batch2-candidates.csv` içinde **`content_id` alanı boş** geldi (geçici audit CSV'si PowerShell `Export-Csv` ile BOM'lu yazıldığı için araç alanı okuyamadı). Bu partide eser eşleştirmesi **başlık** üzerinden yapıldı; sonraki partide geçici CSV BOM'suz (utf-8, BOM yok) üretilmeli.

## Sonraki parti için hazır iş listesi

1. Kalan 23 sorunlu eser (batch2'nin almadığı) → aynı araçla `--audit` filtrelenmiş CSV + `--limit 20`.
2. 3 manuel teyit (E.T., Edge of Tomorrow, Alien) + Fight Club → insan/ifade kontrolü.
3. 2 reddedilen (Gravity Falls, Fight Club) için alternatif sorgu seti (ör. "dizi fragmanı", "resmi fragman" varyantları).
4. 95 belirsiz (bot/429) eser için daha yavaş/döner rotasyonlu yeniden deneme turu.
5. Oynatılabilirlik kanıtı: headless tarayıcı ile iframe smoke testi (katalog değişikliğinden önce zorunlu).
