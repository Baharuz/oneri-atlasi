# Fragman kaynağı: ölçeklenebilir bulma, doğrulama ve yeniden kontrol mimarisi

- Tarih: 2026-12-02
- Hazırlayan: Sarılı (teammate), görev #01a237d4
- Kapsam: 500 eserlik katalogdan binlerce esere çıkarken fragmanların elle aranmadan bulunması
- Durum: araştırma + öneri. Katalog kodu/verisi **değiştirilmedi**, yeni test partisi **başlatılmadı** (Morlu'nun 10 filmi tekrar test edilmedi)

## 1. Yönetici özeti

1. **Tek başına ölçeklenen kaynak yok.** "Eser → YouTube video anahtarı" eşlemesi için tek pratik resmî kaynak **TMDB `/videos`**; YouTube araması ölçeklenmiyor (günde 100 arama), IMDb/TVmaze/OMDb hiç fragman vermiyor.
2. **Doğrulama ucuz ve resmî yapılabilir:** YouTube Data API `videos.list` **tek çağrıda çok sayıda ID** (pratikte 50; belgede sayı yazmıyor, ölçülmeli) alır ve çağrı başına **1 birim**; `status.embeddable` + `contentDetails.regionRestriction` ile "iframe'de gömülebilir mi / TR'de oynar mı" sorusu **video indirmeden** yanıtlanır.
3. **`embeddable=true` yeterli değil.** Google belgesi açıkça "yükleyici izin verse bile platform politikaları/telif talepleri yüzünden gömülü oynatıcıda engellenebilir" diyor; bu yüzden **son kapı resmî IFrame Player ile gerçek oynatma denemesi** olmalı.
4. **oEmbed kanal/dil kanıtı verir, oynatılabilirlik kanıtı vermez.** Bugün TR'de oynamayan bir video (`wd6LnQm9HPo`, Shutter Island / geo) oEmbed'de **HTTP 200** döndü. Yani oEmbed yalnız "kim yayınladı, başlık ne" için kullanılmalı.
5. **Üretimde yt-dlp kullanılmamalı.** YouTube Developer Policies "scrape etmeyin" diyor; mevcut `docs/tools/audit_trailers.py` araştırma/kanıt aracı olarak kalmalı, çalışma zamanı kapısı resmî API + resmî oynatıcıya taşınmalı.
6. **Eski filmlerde "resmî Türkçe fragman" çoğu zaman yok.** Arama sonuçları ağırlıklı olarak arşiv/dublaj kanalları (ör. "Eski Fragman Evreni", "Seslendirme Kadroları") çıkıyor; bunlar resmî dağıtımcı değil. Bu nedenle politika, görevdeki ikinci ölçüt olan "TR'de oynayan resmî orijinal fragman"ı birinci sınıf seçenek olarak kabul etmeli ve kaynağı **dürüstçe etiketlemeli**.

## 2. Kaynak karşılaştırması (2026-12-02 itibarıyla resmî belgeler)

| Kaynak | API durumu | Kimlik doğrulama | Kota / ücret | TR dil/bölge | Fragman türü | Gömme kanıtı | Attribution / lisans | Otomasyon sınırı |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **TMDB** `/3/movie/{id}/videos`, `/3/tv/{id}/videos` | Resmî, açık | Bearer API Read Token | **~40 istek/sn**, ücretsiz (ticari değilse) | Video nesnesinde `iso_639_1` + `iso_3166_1` (ör. `tr`/`TR`) | `type`: Trailer/Teaser/Clip/Featurette, `official` bayrağı | **Yok** (yalnız `key`+`site`) | Zorunlu: TMDB logosu + "This product uses the TMDB API but is not endorsed or certified by TMDB." | Ticari kullanım lisans gerektirir |
| **YouTube Data API v3** `videos.list` | Resmî | API key | **1 birim/çağrı**, çağrıda çok ID (pratikte 50), günlük 10.000 birim | `contentDetails.regionRestriction.allowed/blocked` | `snippet.categoryId`, başlık/açıklama | `status.embeddable` + belgedeki uyarı | YouTube marka kuralları | Resmî API dışı erişim yasak |
| **YouTube Data API v3** `search.list` | Resmî | API key | Ayrı kova: **günde 100 arama** | `regionCode`/`relevanceLanguage` parametreleri | Serbest metin arama | — | — | 5.000 eser için arama **yetersiz** |
| **YouTube oEmbed** `youtube.com/oembed` | Herkese açık, anahtarsız | — | Belgede kota yok | **Yok** | Başlık + `author_name`/`author_url` | **Yok** (geo videoda da 200) | — | Yalnız meta veri |
| **YouTube IFrame Player API** | Resmî gömme | — | Kota yok | Gerçek oynatma sonucu | — | **Asıl kanıt** | Oynatıcı değiştirilemez | Oynatıcı üzerinden test meşru; sayfa kazıma değil |
| **TVmaze** | Resmî, anahtarsız | — | **20 çağrı / 10 sn / IP** | Dizi dili alanı var | **Fragman alanı yok** (doğrulandı: `videos`/`trailer` anahtarı yok) | — | Attribution | Bölüm verisi için iyi, fragman için kullanılamaz |
| **IMDb** | Genel API **yok** | — | Datasets: **yalnız ticari olmayan** | — | Datasets'te fragman/URL alanı yok | — | Non-commercial lisans | Fragman için uygun değil |
| **OMDb** | Resmî | API key | Ücretsiz kademe | — | Fragman alanı yok | — | Attribution | Fragman için uygun değil |
| **Vimeo** | Resmî | **Token zorunlu** (anahtarsız istek 401 `invalid_token`) | Uygulama bazlı | Video dili meta verisi | Fragman olarak nadir | Vimeo player | Vimeo kuralları | Keşif için zayıf |
| **JustWatch** | **Belgelenmiş genel API yok** (GraphQL ucu POST bekliyor, GET → 400) | — | — | — | — | — | Belirsiz | Resmî olmayan istemciler kırılgan + ToS riski → **kullanılmamalı** |
| **Wikidata / Open Library / Steam** (repo'da zaten kullanılıyor) | Resmî | — | Cömert | — | Fragman alanı yok | — | CC0 | Yalnız kimlik/meta veri |

### Kanıt alıntıları (fetch: 2026-12-02)

- **YouTube kota:** "the default quota allocation is 10,000 units per day ... 100 `search.list` calls per day" — <https://developers.google.com/youtube/v3/determine_quota_cost>
- **`videos.list` = 1 birim:** "A call to this method has a quota cost of 1 unit" — <https://developers.google.com/youtube/v3/docs/videos/list>
- **`embeddable` uyarısı:** "Even if the uploader's settings allow embedding, videos may still be blocked from playback in embedded players due to platform policies or third-party claims" — <https://developers.google.com/youtube/v3/docs/videos>
- **`regionRestriction`:** "contains information about the countries where a video is (or is not) viewable" — aynı sayfa
- **Kazıma yasağı:** "You and your API Clients must not ... scrape YouTube Applications or Google Applications, or obtain scraped YouTube data" — <https://developers.google.com/youtube/terms/developer-policies>
- **TMDB video nesnesi:** `{"iso_639_1":"en","iso_3166_1":"US","name":...,"key":"O-b2VfmmbyA","site":"YouTube","type":"Trailer","official":false,"published_at":...}` — <https://developer.themoviedb.org/reference/movie-videos.md>
- **TMDB `official` güvenilmez:** resmî örnekte stüdyo yüklemesi `official:false` görünüyor (Fight Club) → kanal kontrolü şart
- **TMDB attribution:** "You shall use the TMDB logo ... 'This product uses the TMDB API but is not endorsed or certified by TMDB.'" + "free to use for non-commercial purposes" — <https://developer.themoviedb.org/docs/faq.md>
- **TMDB hız limiti:** ~40 istek/sn, 429'da geri çekilme — <https://developer.themoviedb.org/docs/rate-limiting.md>
- **TVmaze hız limiti:** "at least 20 calls every 10 seconds per IP" — <https://www.tvmaze.com/api>
- **IMDb datasets:** "provided for non-commercial use only" — <https://datasets.imdbws.com/>
- **Vimeo:** `GET https://api.vimeo.com/videos/76979871` → `401 Bearer error="invalid_token"`
- **oEmbed geo körlüğü:** `wd6LnQm9HPo` (TR'de oynamıyor) oEmbed'de 200 döndü

## 3. Önerilen mimari (3 katman + kapı)

```
[1] KESIF (ucuz, resmî)                [2] DOGRULAMA (resmî API)            [3] SON KAPI (resmî oynatıcı)
TMDB /videos  ->  aday video anahtarları   videos.list (50 ID/çağrı)          IFrame Player headless
  iso_639_1 / iso_3166_1 / type / official   embeddable, regionRestriction      gerçek oynatma + süre/başlık
        |                                          |                                   |
        +--> kalite kapısı (sıralama/eleme) <------+-----------------------------------+
                                   |
                       trailer_current (tek doğru kayıt) + trailer_checks (geçmiş)
```

### 3.1 Keşif (TMDB)
- `GET /3/movie/{id}/videos` ve `/3/tv/{id}/videos`, `language` parametresiyle; TR videoları için aday havuzu **`tr` + orijinal dil + dil-üstü (`official`)** olarak toplanır.
- Dizi tarafında TMDB'ye ek olarak mevcut TVmaze kimliği eşlemesi kalır (yeni bölüm tespiti için), fragman için kullanılmaz.
- Eşleme anahtarı: mevcut `catalog-details.json` içindeki TMDB/IMDb kimlikleri; kimlik yoksa TMDB `search/movie` (1 istek) ile tek seferlik eşleme ve sonucu kalıcı yazma.

### 3.2 Kalite kapısı (sıralama kuralları)
1. `site == "YouTube"` ve `key` 11 karakter.
2. `type == "Trailer"`; Trailer yoksa `Teaser`, o da yoksa `Clip` **önerilmez** (fragman yerine geçmez).
3. Sıralama: `TR+tr` → `tr` → `official=true` → orijinal dil; eşitlikte en yeni `published_at` (ama 10 yıldan eski yeniden yükleme öne geçmez).
4. **Resmî kanal kontrolü:** `videos.list` → `snippet.channelId` → `channels.list` ile kanal adı; dağıtımcı/stüdyo allowlist'i (ör. WarnerBrosTurkey, UIP, TME, Bir Film, CGV Mars) + `licensedContent=true`. TMDB `official` bayrağı **tek başına kullanılmaz**.
5. **Gürültü reddi:** reaction, parody, "full movie", fan-made, dublaj-mix, yabancı dil başlıkları (eski `find_tr_trailers.py` içindeki `NEGATIVE`/`tr_language` kuralları yeniden kullanılır).
6. **Eser kimliği:** aday başlığı eser adını içermeli; `seri_riski` (ek kelime) işaretli adaylar otomatik "kesin" sayılmaz, insan kuyruğuna düşer.
7. Eser başına **1 birincil + en fazla 2 alternatif**, aynı kanaldan ikinci aday alınmaz.

### 3.3 Oynatılabilirlik kapısı
- `status.embeddable == true` **ve** (`regionRestriction.allowed` içinde `TR` **veya** `blocked` içinde `TR` yok **veya** alan hiç yok).
- `embeddable` belgesindeki uyarı nedeniyle son onay **IFrame Player** ile: `enablejsapi=1`, `origin` verilir, 15 sn içinde `onStateChange ≥ 1` (playing) beklenir; başarısızsa sıradaki adaya geçilir, 3 aday da düşerse eser "fragman bulunamadı" kuyruğuna girer.
- Player testi yalnız **resmî gömme** üzerinden yapılır (sayfa kazıma, indirme, koruma aşma yok).

### 3.4 Şema önerisi (uygulanmadı, salt öneri)
`Content.trailer_url` tek alan yerine yanına provenance alanları veya ayrı tablo:

| Alan | Amaç |
| --- | --- |
| `trailer_url` | mevcut alan korunur |
| `trailer_source` | `tmdb` / `manual` / `youtube-search` |
| `trailer_video_id`, `trailer_channel_id`, `trailer_channel_name` | kimlik + kanıt |
| `trailer_lang`, `trailer_region` | `tr`, `TR` vb. |
| `trailer_kind` | `official-tr` / `official-original` / `archive` / `unknown` |
| `trailer_embed_ok`, `trailer_region_ok`, `trailer_verified_at` | son doğrulama |
| `trailer_status` | `ok` / `unavailable` / `geo` / `embed_disabled` / `pending` / `not_found` |
| `trailer_confidence` | `high` / `medium` / `review` |

Ayrıca `trailer_checks` geçmiş tablosu (content_id, video_id, status, kanıt JSON, checked_at) — yeniden kontrol ve regresyon tespiti için.

### 3.5 Yeniden kontrol takvimi ve kota matematiği
- **5.000 eser** × 3 aday = 15.000 video kimliği → `videos.list` 50'lik gruplar varsayımıyla **300 çağrı = 300 birim** (10.000 birimlik günlük kotanın %3'ü); grup boyu 50 çıkmazsa çağrı sayısı doğrusal artar, yine de günlük kotanın altında kalır. TMDB tarafı 5.000 istek, ~40 istek/sn ile **~2 dakika**. Arama kovası (100/gün) **hiç kullanılmaz**; yalnız istisnai elle aramalarda.
- Kademeli kontrol: yeni eserler günlük; mevcutlar 90 günde bir döngü (5.000/90 ≈ 56 eser/gün); oynatıcı (pahalı) testi yalnız durum değişen veya 60 gündür test edilmemiş kayıtlarda (~200/gün).
- 429/bot davranışında üstel geri çekilme + tek uçuş kilidi; 3 başarısız denemeden sonra kayıt `pending` kalır, **"bozuk" damgası vurulmaz** (önceki denetimdeki `blocked` dersi).
- Gözlem: aday/eser oranı, kapı red nedenleri dağılımı, `ok` oranı düşerse uyarı.

## 4. 2-3 örnek yapım üzerinde kaynak uygunluğu

Amaç yeni test değil; hangi kaynağın hangi soruyu yanıtladığını göstermek (fetch: 2026-12-02, oEmbed anahtarsız).

| Eser | Bugünkü durum | TMDB ne verir | `videos.list` ne verir | oEmbed (bugün ölçüldü) | Uygunluk |
| --- | --- | --- | --- | --- | --- |
| Shutter Island / Zindan Adası (2010) | mevcut URL `wd6LnQm9HPo` **TR'de geo** | TR/Rus/EN video adayları + `type`/`official` | adayların TR bölge + embed durumu | `eDIphEz4RbQ` → "Seslendirme Kadroları", başlık "Türkçe Dublajlı Fragman"; `WOyJ1yKd3es` → "Eski Fragman Evreni", "Türkçe Altyazılı 1. Fragman" | Sorun tespiti ✅, ama adaylar **arşiv kanalı**, resmî Türkçe fragman yok → `archive` etiketiyle ikinci sınıf öneri |
| Edge of Tomorrow / Yarının Sınırında (2014) | denetimde `unavailable` | TR video adayları | TR + embed doğrulaması | `rQMQvvJssWs` → **WarnerBrosTurkey**, "TÜRKÇE ALTYAZILI FRAGMAN" | **Resmî TR dağıtımcı** ✅ → `official-tr` sınıfı, birincil aday |
| 1917 (2019) | denetimde `unavailable` | TR video adayları | TR + embed doğrulaması | "Box Office Türkiye" kanalı (önceki turda doğrulandı) | Resmî dağıtımcı değil, sektörel yayın → `review` sınıfı |

Çıkarım: ölçüt "resmî Türkçe fragman" **önce** denenmeli, ancak eski yapımlarda karşılığı yok; bu durumda dürüst etiketleme (`archive`/`review`) + TR'de oynayan resmî orijinal fragman yedeği kullanılmalı.

## 5. Açık noktalar (anahtar/erişim gerektiren, henüz doğrulanmadı)

1. TMDB'de TR etiketli fragmanların gerçek kapsamı (anahtar yok; `TMDB_READ_TOKEN` eklenince 30 eserlik ölçümle netleşir).
2. `videos.list` yanıtında `contentDetails.regionRestriction` alanının günümüzde ne sıklıkla dolu geldiği (bazı videolarda boş dönebilir) ve tek çağrıda gerçek ID üst sınırı (pratikte 50) — 20 video ile ölçülmeli; boşsa karar oynatıcı testine dayanır.
3. Auto-dubbed ("Türkçe dublaj otomatik") videoların ayrımı: başlık/kanal dışında `defaultAudioLanguage` alanı kullanılabilir.
4. Ticari kullanım niyeti doğarsa TMDB ticari lisansı (sales@themoviedb.org) gerekir.

## 6. Sıradaki kısa görevler (öneri, onay bekliyor)

1. `TMDB_READ_TOKEN` ortam değişkeni + 30 eserlik kapsam ölçümü (TR video var mı, `official` dağılımı).
2. `videos.list` + `channels.list` doğrulama aracı (50 ID/çağrı, 429 geri çekilme) ve `regionRestriction` doluluk ölçümü.
3. `trailer_checks` + provenance alanları için migration taslağı (kod değişikliği onayla).
4. IFrame Player tabanlı son kapı (Playwright) + gecelik iş.
5. Onay sonrası 500 eserlik toplu tarama (kota planı yukarıda), sonuçların `ok/geo/unavailable/not_found` dağılımı.

> Not: Bu belge hiçbir katalog URL'sini, seed'i, veritabanını veya uygulama kodunu değiştirmez; Morlu'nun 10 filmi yeniden test edilmemiştir.
