# Fragman TR — Parti 3 (2026-12-02)

Kalan 6 başlık: tamamı doğrulandı ve uygulandı.

## Kanıt zinciri

yt-dlp arama (2 sorgu, süzme: 30–900 sn, tema/opening/**show open**/jenerik/OST/reaction reddi) → aynı yapım + yıl →
**oEmbed 200** → **gerçek Chrome embed render** (`<video>`+`video-stream`, `ytp-error` yok) →
**gerçek akış**: formatın ilk 256 KB'ı HTTP Range ile bu ağdan indirildi.

## Uygulanan (6/6)

| Eser | Yıl | Yeni | Kanal | Not |
| --- | --- | --- | --- | --- |
| Shoplifters | 2018 | `9382rwoMiRc` | Magnolia Pictures (resmi dağıtımcı) | başlıkta yıl yok, süre 136 sn |
| Shutter Island | 2010 | `eDIphEz4RbQ` | Seslendirme Kadroları | "Zindan Adası / Shutter Island (2010) Türkçe Dublajlı" |
| Spirited Away | 2001 | `AZL_zEeLg8o` | Japoin | Official Trailer - English Dub (aggregator kanal) |
| The Departed | 2006 | `iQpb1LoeVUc` | Movieclips | Official Trailer #1 (2006) HD (lisanslı arşiv) |
| The Fifth Element | 1997 | `5.Element` → `uRf89QWX2z8` | YSBRYN CHANNEL | "5.Element : Movie Trailer [1997]" (bilinmeyen reupload) |
| The Godfather | 1972 | `76h6LCVk_Gk` | Eski Fragman Evreni | "Baba (1972) Türkçe Altyazılı 1. Fragman" (arşiv) |

Eski/yeni URL tablosu: `trailer-tr-part3-applied-2026-12-02.csv`.

## Doğrulama

- `catalog-details.json`: yalnız `trailer_url` (6 kayıt). DB: `apply_details(overwrite=True)`; ön kontrol manifest↔DB farkı **0**.
- API smoke: `/api/contents` → **6/6** yeni URL canlı.
- Backend testleri: **68/68 geçti**.
- Kitap/oyun kayıtları ve 95 belirsiz (bot/429) grubu **değiştirilmedi**.

## Sınırlar

- Hiçbir aday **resmî Türkiye dağıtımcı kanalı** değil; en yakın resmî kaynak Magnolia (ABD) ve Movieclips (lisanslı arşiv). TR önceliği için ileride TRT/vizyon kanalları taranabilir.
- "Resmi kanal" bayrağı sezgiseldir; 3 kayıt aggregator/reupload kanalında (Japoin, YSBRYN, Seslendirme Kadroları) — raporda `kanal` alanında görünür.
- Akış kanıtı ilk 256 KB'ın indirilebilmesidir; oynatıcıda `currentTime>0` ilerlemesi ölçülmedi.
