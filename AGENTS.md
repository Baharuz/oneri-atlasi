# Yapay Zeka Kodlama Asistanı Kuralları (Öneri Atlası)

Bu dosya, projede çalışan tüm yapay zeka kodlama asistanları (Codex CLI, Cursor, GitHub Copilot, Gemini, Antigravity vb.) için uyulması zorunlu mimari, kod kalitesi, güvenlik ve süreç kurallarını tanımlar.

## 1. Dizin ve Mimari Düzeni
- Tüm kaynak kodlar `src/` altında, tüm otomatik testler `tests/` altında yer almalıdır:
  - Backend (FastAPI + SQLAlchemy + Alembic): `src/backend/app/`, geçişler `src/backend/migrations/`, katalog verileri `src/backend/data/`.
  - Frontend (React + Vite + TypeScript): `src/frontend/src/`, özgün temsili SVG görseller `src/frontend/public/art/`.
  - Otomatik testler: `tests/backend/` (pytest) ve `tests/frontend/` (Vitest + Testing Library).
- Zorunlu ödev dokümanları `docs/01_PRD.md`, `docs/02_ARCHITECTURE.md`, `docs/03_AI_WORKFLOW.md` ve `docs/04_TEST_REPORT.md` dosyalarında tutulur; bu dosyalardaki zorunlu `##` başlıkları değiştirilmemelidir.

## 2. Kodlama ve Test Standartları
- Her yeni API uç noktası, iş kuralı veya hata düzeltmesi için ilgili birim/entegrasyon testi (`tests/backend/` veya `tests/frontend/`) mutlaka eklenmelidir.
- Veri şeması değişiklikleri mutlaka yeni bir Alembic migration dosyası (`src/backend/migrations/versions/`) ile yapılmalı; mevcut migration dosyaları geriye dönük değiştirilmemelidir.
- Katalogda doğrulanmamış bilgi (yıl, yazar/yönetmen, IMDb puanı, bölüm listesi, fragman linki) asla uydurulmamalı; kaynak bağlantısı olmayan alanlar boş bırakılmalıdır.
- Kullanıcı arayüzü metinleri ve hata mesajları Türkçe, sade ve tutarlı olmalıdır. Sayısal öneri skoru arayüzde hiçbir zaman "olasılık" veya "uyum yüzdesi" olarak gösterilmemelidir.

## 3. Güvenlik ve Gözlemlenebilirlik
- Gizli anahtarlar (`SESSION_SECRET`, `DATABASE_URL`, `TMDB_READ_TOKEN`, `RAWG_API_KEY`) asla kaynak koda gömülmemeli, `.env` üzerinden okunmalıdır.
- `.env` dosyası asla Git'e eklenmemelidir; yeni ortam değişkenleri mutlaka `.env.example` dosyasına örnek değeriyle eklenmelidir.
- Oturum çereziyle yapılan tüm yazma (`POST`, `PUT`, `DELETE`) isteklerinde CSRF token (`X-CSRF-Token`) ve `Origin` doğrulaması korunmalıdır.
- Kullanıcıya ait kayıtlar (`favorites`, `preferences`, `history`) her zaman oturumdaki `user.id` ile sınırlandırılmalıdır.
- `/health` ve `/api/health` uç noktaları ile yapılandırılmış hata loglaması korunmalıdır; loglara parola veya oturum çerezi yazılmamalıdır.

## 4. Git ve Doğrulama Akışı
- Değişiklikler doğrudan `main` dalına değil, `feature/<konu>` veya `fix/<konu>` dallarında geliştirilip Pull Request (PR) ile `main` dalına birleştirilmelidir.
- Commit veya PR öncesinde aşağıdaki kontroller çalıştırılmalıdır:
  - Backend linter: `ruff check src/backend tests/backend`
  - Backend testleri: `python -m pytest -q`
  - Frontend linter, test ve derleme: `cd src/frontend && npm run lint && npm test && npm run build`
  - Katalog bütünlüğü (katalog değiştiyse): `cd src/backend && python -m app.catalog_audit`
