# Belirsiz Grup — 10 Film Denetimi (2026-12-03)

Kapsam: yalnız şu 10 film (dizi grubuna geçilmedi). Kitap/oyun kapsam dışı, Bahar'ın untracked belgesi korunuyor.

## Sonuç: 10/10 çalışıyor, 10/10 doğru yapım — hiçbir URL değişmedi

| # | Film | Yıl | video_id | Süre | Kanal | Sınıf | Doğru yapım |
|---|---|---|---|---|---|---|---|
| 1 | Past Lives | 2023 | `kA244xewjcI` | 145s | A24 (resmî) | calisiyor | ✔ |
| 2 | Reservoir Dogs | 1992 | `vayksn4Y93A` | 124s | Rotten Tomatoes Classic | calisiyor | ✔ |
| 3 | Seven Samurai | 1954 | `wJ1TOratCTo` | 239s | Rotten Tomatoes Classic | calisiyor | ✔ |
| 4 | The Banshees of Inisherin | 2022 | `uRu3zLOJN2c` | 140s | Searchlight Pictures (resmî) | calisiyor | ✔ |
| 5 | The Dark Knight | 2008 | `kmJLuwP3MbY` | 144s | Warner On Demand (resmî) | calisiyor | ✔ |
| 6 | The Grandmaster | 2013 | `uC5amKLgnFU` | 124s | Rotten Tomatoes | calisiyor | ✔ |
| 7 | The King of Comedy | 1982 | `tXYC0sAIvuo` | 80s | Trailer World (arşiv) | calisiyor | ✔ |
| 8 | The Lives of Others | 2006 | `n3_iLOp6IhM` | 109s | Sony Pictures Classics (resmî) | calisiyor | ✔ |
| 9 | The Social Network | 2010 | `lB95KLmpLR4` | 150s | Sony Pictures Entertainment (resmî) | calisiyor | ✔ |
| 10 | Zodiac | 2007 | `yNncHPl1UXg` | 143s | Rotten Tomatoes Classic | calisiyor | ✔ |

## Kanıt (her satır)

- yt-dlp: `ok:web` (bot kontrolü yok/atlatıldı), başlık + kanal + süre alındı.
- oEmbed: HTTP **200** (10/10).
- Chrome `--headless --dump-dom` embed render: **oynatici_render** (10/10; `<video>` + `video-stream`, `ytp-error` yok).
- Akış: ilk **262144 bayt** HTTP `Range` ile indirildi (10/10, TR IP).
- Doğru yapım kontrolü: filmin ayırt edici kelimeleri video başlığında (ör. `banshees`+`inisherin`, `social`+`network`);
  yıl etiketli 8/10 kayıtta yıl da eşleşiyor. Yanlış film / sequel / jenerik / tema şarkısı bulunmadı.

## Yapılmayanlar

- Hiçbir kayıt "bozuk" çıkmadı → alternatif arama ve URL değişikliği **gerekmedi** (katalog dosyasında diff yok).
- Timeout kaynaklı hiçbir kayıt bozuk sayılmadı (bu turda timeout da olmadı).
- Dizi grubuna (40 kayıt) geçilmedi; kullanıcının "devam" demesi bekleniyor.

## Kontroller

- API (`GET /api/contents`): 10/10 kayıtta aynı video_id dönüyor.
- Kod değişmediği için test koşusu gerekmedi.
- Ortam notu: API/DB kapalıydı; Docker Desktop + PostgreSQL (healthy) + uvicorn :8000 yeniden başlatıldı.

Dosya: `trailer-blocked-films10-2026-12-03.csv` (10 satır, tam kanıt alanlarıyla).
