# Morlu 20 Dizi Denetimi (2026-12-03) — kanıt özeti

Kapsam: yalnız bu 20 dizi. Sarılı ile paralel çalışma nedeniyle **katalog/DB/git'e dokunulmadı**;
dosyalar bilinçli olarak commit edilmedi.

## Sonuç

- **Oynatım: 20/20** — her biri oEmbed 200 + Chrome `--headless` embed render (`oynatici_render`) + ilk **256 KB Range** akışı.
- Travelers ilk denemede `TimeoutError` verdi (aksak ağ); ikinci denemede `akis_indirildi 262144` → **çalışıyor**.
  Timeout bozuk sayılmadı.
- **Doğru yapım: 16/20.** 4 kayıt yanlış eseri gösteriyor (oynatıyor ama içerik yanlış):

| Kayıt | Mevcut video | Sorun |
|---|---|---|
| The Last Man on Earth (2015) | `nKEWIe2mbwM` — "Y: The Last Man" (Disney+ Singapore) | **Başka dizi** (2021, FX) |
| The Walking Dead (katalog 2003) | `cctvSNDaaYs` — "Dead City Season 3" (AMC) | **Spin-off** fragmanı, ana dizi değil |
| The X-Files (1993) | `vbmA8V65czY` — "I Want to Believe" (Hulu) | **2008 filmi**, dizi değil; ayrıca Rusça başlıklı yükleme |
| The Office (katalog 2001) | `rdqZFIOhes8` — "Hotstar Specials" (DisneyPlus Hotstar_IN) | **Hint yeniden çekimi** (2025); katalog yılı 2001 → UK orijinali kastedilmiş görünüyor |

## Doğrulanmış alternatif adaylar (uygulanmadı, yalnız kanıt)

| Kayıt | Aday video_id | Başlık / kanal | Süre | Kanıt |
|---|---|---|---|---|
| The Last Man on Earth | `d2m5dFTJGf4` | "The Last Man on Earth" — **FoxTV** (resmî) | 40s | oEmbed 200 + render + 256 KB |
| The Walking Dead | `m1lZWAwC5Bw` | "The Walking Dead Season 1 Official Trailer" — The Walking Dead Media (AMC) | 132s | oEmbed 200 + render + 256 KB |
| The X-Files | `KKziOmsJxzE` | "The X-Files Trailer (HD)" — TV Promos (**resmî değil, arşiv/derleme kanal**) | 148s | oEmbed 200 + render + 256 KB |
| The Office (UK önerilen) | `SGoS5BNdZrQ` | "The Office UK" — **BBC Player** (resmî) | 105s | oEmbed 200 + render + 256 KB |
| The Office (US alternatifi) | `tNcDHWpselE` | "The Office (US) | Trailer Oficial" — HBO Max Brasil (resmî) | 88s | oEmbed 200 + render + 256 KB |

## Veri kalitesi notları (dokunulmadı)

- The Walking Dead katalog yılı **2003** görünüyor (dizi 2010'da başladı) — yıl alanı hatalı olabilir.
- The Office için katalog yılı **2001** (UK orijinali); US sürümü 2005. Hangi sürümün istendiği netleşmeli.
- The Undoing (`if-VE8A4aK0`) ve The West Wing (`r60Nw2fWgvw`) doğru içerik ama **üçüncü taraf derleme kanallarında**;
  resmî kanal tercih edilirse ayrı arama gerekir.

## Dosyalar

- `trailer-series-morlu20-2026-12-03.csv` — 20 satır, tam kanıt alanları.
- `trailer-series-morlu20-alternatives-2026-12-03.csv` — 5 satır alternatif aday kanıtı.
- Her ikisi de **hazırlandığı tarihte commit edilmedi** (paralel çalışma kuralı); Bahar'ın untracked belgesi korundu.

## Tutarlılık notu (Sarılı, 2026-12-03 — #01a237e5 kapanışı)

Bu iki dosya, 40'lık konsolide raporun kanıt setine eklendiği için commit edildi. Uygulama sonuçlarıyla karşılaştırma:

- **Uygulanan 3 alternatif:** `d2m5dFTJGf4` (The Last Man on Earth / FoxTV), `KKziOmsJxzE` (The X-Files / TV Promos), `SGoS5BNdZrQ` (The Office / BBC). Katalogda The Office kaydı **2001, Ricky Gervais–Stephen Merchant, 2 sezon / 12 bölüm** olarak doğrulandı → UK sürümü.
- **Uygulanmayan 1 aday:** `m1lZWAwC5Bw` (The Walking Dead). Bu CSV'de `oembed+embed+akis tam` gerekçesiyle `guvenilir_aday` işaretli; ancak **kendi sayfamızdaki `youtube-nocookie` iframe testinde oynamadı** ("Bu video kullanılamıyor", oynatıcı hiç başlamadı; iki denemede aynı). Bu yüzden kayda uygulanmadı, yerine TR'de oynadığı doğrulanan `cu2ApTImBKc` (sezon 1 fragmanı, toplayıcı kanal) kondu. Fark yöntem farkından: oEmbed/render + 256 KB akış başarısı **site iframe'inde oynatmayı garanti etmiyor**.
- **Kullanılmayan satır:** `tNcDHWpselE` (The Office US / HBO Max Brasil) — katalog UK 2001 olduğu için gerekmedi.
- Diğer bulgular (The Walking Dead yılı 2003, The Undoing / The West Wing derleme kanalları, sezon fragmanı notları) `trailer-series-40-raporu-2026-12-03.md` ile uyumlu.
