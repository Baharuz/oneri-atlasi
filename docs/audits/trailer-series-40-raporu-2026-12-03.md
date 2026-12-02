# 40 dizi fragman denetimi — birleşik rapor ve uygulanan düzeltmeler

- Tarih: 2026-12-03
- Kapsam: 40 dizi (Sarılı 20 + Morlu 20), yalnız dizi fragmanları; kitap/oyun yok
- Yöntem: gerçek tarayıcı (sistem Chrome, headless) + **kendi sayfamızdaki** resmî `youtube-nocookie` iframe, Türkiye IP; kanal/başlık kanıtı YouTube oEmbed; `yt-dlp` yalnız meta veri okuma (indirme yok, koruma aşma yok)
- Ham veri: `trailer-series-sarili20-2026-12-03.csv`, `trailer-series-morlu20-2026-12-03.csv`, birleşik: `trailer-series-40-2026-12-03.csv`

## 1. Özet

| Sınıf | Adet |
| --- | --- |
| Doğru yapım · TR'de gömülü oynuyor · değişiklik yok | 29 |
| Doğru yapım · oynuyor ama kanal resmî değil (şimdilik değiştirilmedi) | 3 |
| Yanlış yapım (spin-off / başka film / remake) → **düzeltildi** | 7 |
| Mevcut URL oynamıyor, güvenilir fragman yok → **trailer_url = null** | 1 |
| **Toplam** | **40** |

Uygulanan düzeltme: **8 kayıt**. Diğer 32 kayda dokunulmadı.

## 2. Uygulanan 8 düzeltme

Hepsi düzeltmeden sonra aynı tarayıcı yöntemiyle (TR IP, kendi sayfamızdaki iframe) tekrar doğrulandı.

| # | Dizi | Eski video | Sorun | Yeni video | Kanal | Doğrulama |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Orphan Black | `nqVBOS1XuGU` | "Orphan Black: Echoes" (2024 spin-off) | `_Cqq9rAEync` | TEMPLE STREET (yapımcı şirket) | oynuyor |
| 2 | Peaky Blinders | `lcvUGs3xaDM` | "The Immortal Man" (2025 film) | `SRE5pZwNyrw` | BBC | oynuyor |
| 3 | Parks and Recreation | `gGQlfaiNISY` | 2020 reunion special teaser'ı | `5IZWeAwdJ-s` | Universal Pictures At Home | oynuyor |
| 4 | Star Trek: Deep Space Nine | `cKWBjDnbCPY` | Fan kanalı; embed'de "Bu video kullanılamıyor" | **null** | — | güvenilir fragman yok |
| 5 | The Last Man on Earth | `nKEWIe2mbwM` | "Y: The Last Man" (başka dizi) | `d2m5dFTJGf4` | FoxTV | oynuyor |
| 6 | The Walking Dead | `cctvSNDaaYs` | "Dead City" spin-off sezon 3 | `cu2ApTImBKc` | Series Trailer MP (toplayıcı) | oynuyor |
| 7 | The X-Files | `vbmA8V65czY` | 2008 filmi "I Want to Believe" | `KKziOmsJxzE` | TV Promos (toplayıcı) | oynuyor |
| 8 | The Office | `rdqZFIOhes8` | Hindistan remake'i (DisneyPlus Hotstar_IN) | `SGoS5BNdZrQ` | BBC | oynuyor |

"The Office" kaydının katalog yılı **2001**, yapımcıları **Ricky Gervais / Stephen Merchant**, 2 sezon, 12 bölüm → **UK 2001 sürümü** doğrulandı; BBC fragmanı uygulandı (sürüm belirsizliği yok).

## 3. Reddedilen aday: The Walking Dead `m1lZWAwC5Bw`

- `yt-dlp` bu videoyu "public + playable_in_embed=true" olarak bildirdi, ancak **gerçek iframe testinde oynamadı** ("Bu video kullanılamıyor", oynatıcı hiç başlamadı); tekrar denemede aynı sonuç.
- Bu yüzden uygulanmadı. Yerine, TR'de gömülü oynadığı doğrulanan **sezon 1 fragmanı** (`cu2ApTImBKc`, toplayıcı kanal) kondu.
- AMC'nin resmî "The Walking Dead" kanalında yalnız spin-off fragmanları var; **resmî dizi fragmanı YouTube'da bulunamadı**. Daha iyi bir resmî kaynak bulunursa bu kayıt güncellenmeli.
- Aynı şekilde The X-Files için de resmî (FOX/Disney) 1993 dizi fragmanı bulunamadı; en iyi oynayan seçenek toplayıcı kanal.
- TMDB anahtarı olmadığı için "resmî kaynak TMDB'de var mı" kontrolü yapılamadı.

## 4. DS9 için veri modeli düzeltmesi

`catalog_details.apply_details` manifest'te `null` olan alanları **atlıyordu**; bu yüzden "fragman yok" durumu veriye yazılamıyor, eski bozuk URL kalıyordu.

- Değişiklik: manifest satırında `trailer_url` **açıkça null** ise değer temizlenir (`src/backend/app/catalog_details.py`).
- Test: `tests/backend/test_catalog_details.py` — (a) null → temizler, (b) boş alan → doldurur.
- API/frontend güvenli: `trailer_url` alanı nullable, TS tarafı `string | null` kabul ediyor, fragman yoksa "Fragmanı izle" butonu çizilmiyor (kırık iframe yok).
- Uygulama sonrası `with_trailer` sayısı 375 → **374**.

## 5. Bilinçli olarak değiştirilmeyen kayıtlar

Çalıştıkları için dokunulmadı (kanal resmî değil, ileride toplu iyileştirme için not):

- Rick and Morty → IGN (sezon 4 fragmanı); daha iyi aday: Adult Swim `ySYnTO7leqI`
- The 100 → IGN (sezon 3); daha iyi aday: Warner Bros. UK `aDrsItJ_HU4`
- Station Eleven → "Trailer Feed" (toplayıcı); daha iyi aday: HBO Max Brasil `wr5282bXDfw`

Ayrıca birçok kayıt **sezon fragmanı** (Ozark S4P2, Severance S1, Ted Lasso S2, Slow Horses S4, Sweet Home 3, Succession S3, The Expanse S6, The 100 S3). Yapım ve oynatma doğru; "dizi genel fragmanı" standardı istenirse ayrı tur gerekir.

## 6. Kapsam dışı bırakılan veri hataları (doğrulanmadan değiştirilmedi)

- **The Walking Dead yılı 2003** kayıtlı; dizi 2010'da başladı → ayrı veri hatası, bu görevde değiştirilmedi.
- The X-Files kaydındaki fragman 2008 filmine aitti (fragman düzeltildi); film/dizi karışması başka kayıtlarda da olabilir, toplu tarama önerilir.

## 7. Doğrulama adımları

| Kontrol | Sonuç |
| --- | --- |
| DB ↔ manifest fark taraması (uygulama öncesi) | yalnız 7 `trailer_url` + 1 null |
| `python -m app.catalog_details --overwrite --apply` | uygulandı, `with_trailer` 375 → 374 |
| DB ↔ manifest fark taraması (sonrası) | **0 fark** |
| API smoke (`/api/contents/{id}`, 8 kayıt) | 8/8 DB ile aynı |
| Backend testleri | **70 passed** (2 yeni test dahil) |
| Frontend testleri | **13 passed** |
| Frontend build | başarılı |

## 8. Sınırlamalar

- TR bölgesi/iframe sonucu bu makinenin IP'sine bağlıdır; VPN/proxy kullanılmadı.
- Toplayıcı kanallar (Series Trailer MP, TV Promos, IGN, Trailer Feed) içerik doğru olsa da kalıcılık ve haklar açısından resmî kanal kadar güvenilir değildir; link rot riski vardır.
- Bu turda otomatik toplu doğrulama (TMDB + YouTube Data API) kullanılmadı (anahtar yok); öneri `trailer-sourcing-strategy-2026-12-02.md` belgesinde.
