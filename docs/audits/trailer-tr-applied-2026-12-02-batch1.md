# Fragman TR Düzeltme — Uygulanan Parti 1 (2026-12-02)

İlk doğrulanmış partinin katalog uygulaması. Kapsam: **yalnız film/dizi**; kitap/oyun kayıtlarına dokunulmadı.

## Yöntem ve kanıt seviyesi

1. `yt-dlp` metadata (başlık/kanal/süre/`playable_in_embed`) — ilk eleme.
2. **oEmbed API** (`playable_in_embed` 200 = gömme izni var, video herkese açık).
3. **Gerçek Chrome (headless) embed render**: `https://www.youtube.com/embed/<id>?hl=tr` sayfası Türkiye ağından açıldı,
   DOM'da `<video>` + `video-stream` elementleri oluştu ve **`ytp-error` katmanı yok** → `oynatici_render_edildi`.
4. Aynı yapım kontrolü: eserin tüm ayırt edici kelimeleri aday başlığında + seri/bölüm işareti (romulus, covenant, part, sequel…) yoksa red.

Sonuç: **28/28 aday `oynatici_render_edildi` + oEmbed 200**. Ham kanıt: `trailer-tr-playback-2026-12-02-batch1.csv`.

## Uygulanan değişiklik

- Kaynak dosya: `src/backend/data/catalog-details.json` — **28 kayıtta yalnız `trailer_url` değişti** (28 satır diff), diğer metadata aynen korundu.
- DB: `apply_details(db, overwrite=True)` ile uygulandı (manifest↔DB trailer_url farkı ön kontrolü 0 idi, yani elle düzenlenmiş veri yok).
- DB'de değişen kayıt: **28**; API smoke (`/api/contents`) 28 yeni URL'yi döndürüyor.
- Ayrıntı: `trailer-tr-applied-2026-12-02-batch1.csv` (eski/yeni URL, video_id, kanal, aday başlık, oembed, embed durumu, chrome sonucu, kanıt, doğrulama tarihi, sonuç).

## Öne çıkan eşleşmeler

- **Alien (1979)**: eski `is2EMy3u0xc` (oynatılamıyor) → **`x1oxAlet1NU`** "Alien / Yaratık (1979) Türkçe Altyazılı 1. Fragman" (gayriresmî arşiv kanalı; Alien: Romulus fragmanı **reddedildi**).
- **E.T. (1982)**, **Edge of Tomorrow / Yarının Sınırında**, **Gravity** → manuel incelemeden geçti, aynı yapım ve doğru yıl.
- Diğer 24 kayıt: Jurassic Park, Fargo, Knives Out, Life of Pi, Jojo Rabbit, Dunkirk, Her, Inception, Interstellar, Inside Out, Good Will Hunting, Gattaca, Minority Report, Lost in Translation, Eternal Sunshine, EEAAO ve devamı.

## Değiştirilmeyenler / açık kalanlar

- **Gravity Falls** — yalnız "Weirdmageddon Opening Theme Song" bulundu (dizi fragmanı değil) → **uygulanmadı**.
- **Fight Club** — aday "Fight Club / Dövüş Kulübü (1999) Türkçe Altyazılı" doğru görünüyor ancak aracın `seri_riski` bayrağı yanlış pozitif verdiği için bu partide Chrome kanıtı alınmadı → **açık**.
- 95 "bot/429 belirsiz" kayıt: bozuk sayılmadı, **dokunulmadı**.

## Sınırlar (tekrar)

- `oynatici_render_edildi` = oynatıcının embed içinde yüklendiği ve hata katmanı olmadığı kanıtıdır; **oynatma tuşuna basılıp video akışının ilerlediği** ayrıca (CDP/screenshot ile) doğrulanmadı.
- Resmiyet/dil sezgileri başlık+kanal adına dayanır; resmi dağıtımcı kanalı bulunamayanlarda arşiv/aggregator kanalları kullanıldı (raporda `kanal` alanında görünür).
- Chrome headless `--headless=new --dump-dom` boş DOM döndürdü; **classic `--headless`** ile çalışıldı (araç notu).

## Kalan iş

- **23 sorunlu** film/dizi (41 − 18) + 2 açık (Gravity Falls, Fight Club) + 95 belirsiz (yeniden doğrulama) → sonraki partiler.
- Katalog testleri/CI: mevcut 68 backend testi geçti; frontend etkilenmedi (veri değişikliği).
