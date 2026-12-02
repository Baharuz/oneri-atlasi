# Fragman Nihai Durum ve 53 Kayıt Uzlaştırması (2026-12-02)

## 1) Envanter (500 kayıt — `trailer-audit-2026-12-02.csv`)

| Durum | Adet | Anlamı |
|---|---|---|
| ok | 164 | Oynatılabilir (dokunulmadı) |
| blocked | 149 | bot/429 belirsiz grubu — **bu görevde dokunulmadı** |
| no_id | 125 | Hiç trailer_url yok — dokunulmadı |
| unavailable | 55 | 51 film + 3 oyun + 1 dizi |
| geo | 1 | 1 film (Shutter Island) |
| age | 6 | Yaş kısıtlı — dokunulmadı |
| **Toplam** | **500** | |

Sorunlu havuz (`unavailable` + `geo`) = **56**. Kitaplar ve oyunlar kapsam dışı olduğundan
hedef kitle **56 − 3 oyun = 53** (52 film + 1 dizi).

## 2) Uzlaştırma sonucu (ID/title bazında, `trailer-53-reconciliation-2026-12-02.csv`)

| Sonuç | Adet | Açıklama |
|---|---|---|
| duzeltildi | **52** | Yeni URL uygulandı ve doğrulandı (52 film) |
| dogrulandi_url_ayni | **1** | Gravity Falls: URL zaten doğruydu, oynatımı doğrulandı |
| acik | 3 | Animal Crossing: New Horizons, Human: Fall Flat, Overcooked! 2 — **oyun**, kapsam dışı |
| **Toplam** | **56** | |

- Uygulama kırılımı: parti 1 = 28, parti 2 = 5 (+1 geri alındı), parti 3 = 6, parti 4 = 6, parti 5 = 7 → **52**.
- **Çift kayıt yok** (aynı başlık birden fazla CSV'de "uygulandı" olarak görünmüyor).
- **İzinsiz/izsiz düzeltme yok** (CSV'de kaydı olmayan ama URL'si değişmiş kayıt: 0).
- manifest 500 ↔ DB 500 tam eşleşme; `trailer_url` formatı bozuk kayıt: 0; boş `trailer_url`: 125 (no_id grubu).

### Önceki rapordaki sayım hatası
Bir önceki mesajda "28+5+6+7 = 46" yazdım; **parti 3'ün 6 kaydı toplamda düşmüş** oldu.
Doğrusu: **28 + 5 + 6 + 6 + 7 = 52**. 53 − 52 = 1 açık kayıt (Gravity Falls) — bu görevde kapatıldı.
Yani başlangıçtaki 53 sorunlu kaydın **tamamı** artık oynatılabilir durumda.

## 3) Gravity Falls (dizi) — doğrulama

| Alan | Değer |
|---|---|
| video_id | `yfUDIPUETUg` |
| Başlık | Gravity Falls Trailer - Disney Channel Official |
| Kanal | **Disney Channel Animation** (`channel_is_verified = True`) |
| Yükleme | 2012-05-09 (seri prömiyeri dönemi) |
| Süre | 90 sn |
| Açıklama | "Watch the trailer for Gravity Falls! Watch Gravity Falls on Disney Channel!" |
| oEmbed | 200 |
| Chrome embed render | `oynatici_render` (`<video>` + `video-stream`, `ytp-error` yok) |
| Akış kanıtı | `akis_indirildi` 262144 bayt (TR IP, Range) |
| Envanterdeki durum | `unavailable` ("This video is not available") — **yt-dlp kaynaklı geçici hata**, gerçek kullanılamazlık değil |

Karar: **URL değiştirilmedi** (zaten resmî kanalın fragmanıydı ve oynuyor). Manifest/DB'de değişiklik yok,
bu yüzden bu görevde katalog dosyasında tek satır bile değişmedi — yalnız kanıt ve uzlaştırma raporları eklendi.
Tema şarkısı / "Show Open" / "Opening Theme Song" / fan-made / 3. sezon fan fragmanı adayları filtreden elendi.

## 4) "Fragman yok" durumunda arayüz davranışı (mevcut kod, değişiklik gerekmedi)

- `src/frontend/src/main.tsx:15` → `youtubeVideoId(url)` yardımcısı güvenli parse eder (`undefined`/`null`/bozuk URL → null).
- `src/frontend/src/main.tsx:157` → detay sayfasındaki `cta` bloğu **`{youtubeTrailerId && <button ...>Fragmanı izle</button>}`**:
  trailer id yoksa düğme **hiç render edilmiyor**, dolayısıyla boş/hatalı oynatıcı gösterilmiyor.
- Sonuç: bir kayda gerçek fragman bulunamazsa veriyi `null` bırakmak yeterli ve dürüst davranış bu
  ("Fragmanı izle" düğmesi görünmez). Sahte/yanlış video koymaya gerek yok.

## 5) Dokunulmayan gruplar (sonraki görevler)

- `blocked` 149 kayıt (95'lik "bot/429 belirsiz" grubunun genişletilmiş hâli) — bu görevde hiç dokunulmadı.
- `no_id` 125 kayıt (hiç fragman URL'si yok).
- `age` 6 kayıt (yaş kısıtlı).
- Kitaplar ve oyunlar (3 unavailable oyun dahil) kapsam dışı.
- Bahar'ın untracked belgesi `docs/bahar-kullanici-akisi-ve-arayuz.md` korunuyor.
