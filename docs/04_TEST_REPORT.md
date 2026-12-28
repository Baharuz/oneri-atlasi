# Test ve Kalite Güvencesi Raporu — Öneri Atlası

## Test Stratejisi

Projenin çekirdek iş mantığını, veri bütünlüğünü, güvenlik sınırlarını ve temel kullanıcı akışlarını güvence altına almak için çok katmanlı bir doğrulama stratejisi uygulanmıştır:

1. **Backend API ve İş Mantığı Testleri (`tests/backend/test_app.py`):**
   - Kimlik doğrulama, yinelenen e-posta reddi (`409 Conflict`), hatalı giriş reddi (`401`), CSRF/Origin koruması (`403`) ve hesaplar arası izolasyon.
   - Çoklu kaynak (1–5 eser) doğrulaması, tekrarlı kaynak/geçersiz kategori/geçersiz özellik reddi (`422`).
   - Aynı kategori ve kategoriler arası öneri sıralama kalitesi, tema/tür/atmosfer ağırlık etkisi, beğenmeme filtrelemesi ve geri alma (undo).
   - Hesap hafızasının üst sınırlandırılması ve geçmiş öneri kayıtlarının orijinal sırayla yeniden açılması.
   - Sağlık kontrolü (`/health` ve `/api/health`) ve detay uç noktası serileştirmesi.
2. **Katalog Bütünlüğü ve Güncelleme Testleri (`tests/backend/test_catalog_*.py`):**
   - 500 eserin kategori başına 125 kayıt kuralına uyumu, mükerrer başlık kontrolü, boş açıklama/görsel/kredi reddi ve SVG geçerliliği.
   - Manifest güncellemelerinde `dry-run`, idempotency, doğrulama hatasında atomik rollback ve elle düzenlenmiş verilerin korunması.
   - Harici sağlayıcı (TMDB/RAWG) anahtar yokluğunda sıfır ağ isteği ve hata mesajı temizleme kontrolleri.
3. **Frontend Akış Testleri (`tests/frontend/main.test.tsx`):**
   - Vitest + jsdom + React Testing Library ile gerçek React bileşenleri üzerinden: 5 eser seçme sınırı, kategori filtresinde seçim koruması, tercih/mod payload gönderimi, kart beğenmeme/geri alma, profil tercih kaydı, detay sayfası editoryal görünümü, IMDb/sezon gösterimi, isteğe bağlı fragman oynatıcı ve güvenli Türkiye dış bağlantıları.
4. **Statik Kod Analizi (Lint & Tip Kontrolü) ve PostgreSQL CI Doğrulaması:**
   - Backend için **Ruff** (`ruff check src/backend tests/backend`), Frontend için **ESLint + TypeScript** (`npm run lint`) ve üretim derlemesi (`npm run build`).
   - GitHub Actions CI hattında (`.github/workflows/ci.yml`) geçici **PostgreSQL 16** konteyneri üzerinde `alembic upgrade head`, `python seed.py` ve `python -m app.catalog_audit` doğrulaması.

## Çalıştırma Komutları

```bash
# Backend linter (kök dizinden)
ruff check src/backend tests/backend

# Backend birim ve entegrasyon testleri (kök dizinden — pyproject.toml testpaths kullanır)
python -m pytest -q

# Katalog bütünlük denetimi (PostgreSQL üzerinde)
cd src/backend && alembic upgrade head && python seed.py && python -m app.catalog_audit

# Frontend linter, birim/akış testleri ve üretim derlemesi
cd src/frontend && npm run lint && npm test && npm run build
```

## Test Sonuçları

| Kontrol Katmanı | Kapsam / Dosya | Durum |
| :--- | :--- | :---: |
| **Backend Linter (Ruff)** | `src/backend/app/`, `src/backend/seed.py`, `tests/backend/` | Geçti (0 hata) |
| **Backend Testleri (pytest)** | `tests/backend/` altındaki 9 test modülü | 70/70 Geçti (yerel, 28 Aralık 2026) |
| **PostgreSQL Migration + Seed + Audit** | `0001`–`0009` geçişleri, 500 eserlik seed ve katalog denetimi | Yeşil CI hattında PostgreSQL 16 ile doğrulandı |
| **Frontend Linter (`eslint src && tsc --noEmit`)** | `src/frontend/src/**/*.{ts,tsx}` | Geçti (0 hata, 0 uyarı) |
| **Frontend Testleri (Vitest + RTL)** | `tests/frontend/main.test.tsx` ve `topics.test.tsx` | 13/13 Geçti (yerel, 28 Aralık 2026) |
| **Frontend Derleme (`tsc -b && vite build`)** | TypeScript tip kontrolü ve üretim paketi | Geçti |
| **Docker Compose Smoke Testi** | `cp .env.example .env && docker compose up --build` (`/health`, SPA, `/api/contents`) | CI hattında otomatik doğrulanır |

*(Not: Bu raporun düzenlendiği anda son görülen yeşil CI koşusu `SUBMISSION.json` içindeki `ci_run_url` bağlantısından izlenebilir. Yeni PR ve birleştirme sonrasında bağlantı tekrar güncellenmelidir.)*

## Bilinen Kısıtlar

- **Backend birim testleri SQLite üzerinde çalışır:** `pytest` hızlı çalışması için bellek içi SQLite kullanır; PostgreSQL uyumluluğu ise CI hattındaki ayrı `PostgreSQL migration, seed and catalog audit` adımıyla doğrulanır.
- **Frontend testleri jsdom ortamındadır:** React bileşen akışları gerçek DOM ve sahte (mock) ağ yanıtlarıyla test edilir; piksel/görsel yerleşim ve gerçek tarayıcı (Playwright/Cypress) E2E testleri henüz otomatikleştirilmemiştir.
- **Katalog zenginleştirme kapsamı:** 500/500 eserin tamamı doğrulanmış yayın yılı, yaratıcı, kapak görseli ve kaynak bağlantısına; 346 eser (125 film, 125 dizi, 96 oyun) resmî IMDb puanına; 125/125 dizi TVmaze sezon/bölüm/durum/oyuncu bilgisine; 375 eser (125/125 film, 125/125 dizi, 124/125 oyun, 1 kitap) YouTube oEmbed doğrulamalı fragman bağlantısına sahiptir.
- **Ücretsiz bulut soğuk başlangıcı:** Uygulama ücretsiz barındırma katmanında uyku moduna geçtiğinde ilk `/health` veya sayfa isteği 30–60 saniye sürebilir.

### Konu sınıflandırması doğrulaması

Yerel doğrulama: 63 backend testi, Ruff, 11 frontend testi, ESLint/TypeScript ve üretim derlemesi başarılı. SQLite üzerinde `0001`–`0009` migration + seed + 500 eser katalog denetimi başarılı. Yeni geçiş PostgreSQL üzerinde bu turda ayrıca çalıştırılmadı; CI kontrolü gereklidir.

Zombi isteğinde yalnızca zombi konusu atanmış eserler, birden fazla konu için kesişim, geçersiz konu/kategori/kaynak reddi, kaynak ve beğenilmeyenleri dışlama, seed tekrarında ek editoryal atamaları koruma ve eser seçmeden arayüzden konu isteği test edildi. Outer Wilds → kitap konu önerileri Leviathan Uyanıyor ve Otostopçunun Galaksi Rehberi; yalnız genel keşif teması nedeniyle Simyacı bu ayrı listede görünmez. Gerçek tarayıcı görsel kontrolü bu turda yapılmadı.

### Geliştirilmiş konu keşfi doğrulaması

Temiz seed ile 40 konu ve 328/500 sınıflandırılmış eser doğrulandı. 172 eser henüz sınıflandırılmamıştır. 68 backend ve 13 frontend testi, Ruff, ESLint/TypeScript, üretim derlemesi ve 500 eser katalog denetimi başarılıdır. Konu nadirliği ve kapsam oranıyla sıralama, all/any seçimi, dışlama, Türkçe/ASCII eş anlamlılar, olumsuzluk, 300 karakter sınırı, bilinmeyen talepler, çelişen filtreler, CSRF ve eski sonuçları gizleme test edildi. Gerçek tarayıcı görsel kontrolü ve PostgreSQL üzerinde yeni bir koşu bu turda yapılmadı. Şema önceki `0009` ile aynıdır.

Örnek gözlemler:
- `zombi olsun yeter`: yalnız zombi konusu atanmış eserler. `Veba` gibi sadece salgın anlatan eserler dahil edilmez.
- `uzay ama zombi olmasın`: uzay yolculuğu zorunlu, zombi konusu dışlanır.
- Outer Wilds → kitap: 2001: Bir Uzay Destanı, Leviathan Uyanıyor, Mars Yıllıkları, Otostopçunun Galaksi Rehberi.
- Outer Wilds → oyun: Majora's Mask ve Oxenfree zaman döngüsü üzerinden öne çıkar. Bu benzerlik aynı oynanış veya aynı hikâye iddiası değildir.
- Stardew Valley → kitap/film/dizi: çiftçilik konusunda aday yoksa boş döner; yalnız sıcak atmosferi olan dizilerle doldurulmaz.
- The Last of Us → kitap: Körlük, Veba ve İstasyon On Bir yalnız ortak salgın konusu üzerinden gelebilir; zombi isteğinde gelemez. Gerekçe bu ayrımı gösterir.

Bu editoryal örnekler kullanıcı memnuniyeti ölçümü değildir; metin çözümleme tanımlı sözlük ve basit olumsuzluk kalıplarıyla sınırlıdır.

