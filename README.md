# Öneri Atlası

## Proje Özeti

Kitap, film, dizi ve oyun arasında ortak tema, tür ve atmosferlere göre **açıklanabilir gerekçelerle** öneri veren Türkçe web uygulamasıdır. React + Vite + TypeScript arayüzü, FastAPI + SQLAlchemy API'si, PostgreSQL 16 ve Alembic kullanır. Çekirdek çalışma için harici API anahtarı gerekmez.

## Canlı Erişim

- **Canlı Uygulama:** https://oneri-atlasi.onrender.com *(Render dağıtımı tamamlanınca doğrulanacak)*
- **Health Check:** https://oneri-atlasi.onrender.com/health

## Kurulum ve Çalıştırma (Docker — Tek Komut)

```bash
cp .env.example .env
docker compose up --build
```

Uygulama `http://localhost:8000` adresinde (health check: `http://localhost:8000/health`) veritabanı geçişleri (`alembic upgrade head`) ve 500 eserlik başlangıç kataloğu (`seed.py`) otomatik hazırlanarak ayağa kalkar. `docker-compose.yml` içindeki `app` servisi, `.env` dosyasındaki yerel geliştirme (`localhost:5432` ve `http://localhost:5173`) değerlerinden etkilenmemesi için `DOCKER_DATABASE_URL` (`db:5432`) ve `DOCKER_FRONTEND_ORIGIN` (`http://localhost:8000`) değişkenlerini kullanır.

## Yerel Geliştirme Kurulumu (Windows / PowerShell)

Önkoşullar: Python 3.11+, Node.js 20+, Docker Desktop (Linux container etkin).

```powershell
cd C:\YOL\oneri-atlasi
Copy-Item .env.example .env
docker compose up -d db
cd src\backend
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Get-Content ..\..\.env | ForEach-Object { if ($_ -match '^([^#=]+)=(.*)$') { [Environment]::SetEnvironmentVariable($matches[1],$matches[2],'Process') } }
alembic upgrade head
python seed.py
uvicorn app.main:app --reload --port 8000
```

Başka bir PowerShell penceresinde:

```powershell
cd C:\YOL\oneri-atlasi\src\frontend
npm install
npm run dev
```

Tarayıcıda `http://localhost:5173` adresini açın. Vite `/api` isteklerini `localhost:8000` adresine iletir. Test için kök dizinde `python -m pytest -q` ve `ruff check src/backend tests/backend`, ön yüz için `src/frontend` klasöründe `npm run lint`, `npm test` ve `npm run build` çalıştırın.

## Ortam değişkenleri

`.env.example` örneği yerel geliştirme içindir. `DATABASE_URL` PostgreSQL bağlantısını, `SESSION_SECRET` imzalı oturum çerezini, `FRONTEND_ORIGIN` izin verilen tarayıcı kaynağını belirler. Üretimde uzun ve rastgele `SESSION_SECRET`, HTTPS ile `COOKIE_SECURE=true` ve dağıtım topolojinize uygun `COOKIE_SAMESITE` kullanın. Çerezli yazma istekleri CSRF tokeni ve Origin doğrulaması gerektirir. `.env` Git'e alınmaz.

## Özellikler

- **Profilim** ekranında tema ve atmosfer tercihleri düzenlenip kalıcı kaydedilebilir. Hesaplı öneriler bu tercihlerden, kaydedilen/beğenilen eserlerin tema ve atmosferlerinden ve son 20 öneri isteğinin kaynak/tercihlerinden yararlanır. Hesap bilgisi sunucudaki oturumdan alınır; misafirler ve diğer hesaplar bu hafızayı kullanmaz. Anlık tercihler profilin üzerine yazılmaz.
- Hesapla giriş yapan kullanıcı kartlardaki **Beğen / Beğenme** düğmeleriyle geri bildirim verebilir. Beğenme, eseri mevcut önerilerden ve sonraki öneri isteklerinden çıkarır; son çıkarma işlemi **Geri al** ile geri çevrilebilir. Beğen düğmesine tekrar basmak beğeniyi kaldırır. Kaydedilenler listesi bu işlemle silinmez.
- Öneri modu seçilebilir: **Benzer** (varsayılan), **Keşfet** veya **Şaşırt**. Keşfet ve Şaşırt, eşleşen eserler arasında çeşitliliğe giderek daha fazla ağırlık verir; rastgele veya tamamen ilgisiz eser seçmez. Sonuç ekranı kullanılan modu gösterir.
- Eser seçildikten sonra “Bu eserde neyi sevdin?” alanında isteğe bağlı tema ve atmosfer tercihleri seçilebilir. Tercihler yalnızca o öneri isteğinde kullanılır; kaynak eser değişince temizlenir.
- Hesapsız: başlığa göre arama, 1–5 kaynak eseri ve hedef kategoriyi seçme, seçilen kategorilerde gerekçeli öneriler. Seçim ekranı 500 eseri 24'erli gruplar hâlinde gösterir; arama tüm kataloğu kapsar.
- Hesaplı: kayıt, giriş, çıkış, favori ekleme/çıkarma, kaydedilen eserler ve öneri geçmişi.
- Kaydetme işlemi kullanıcının hesabına yazılır; geçici ekran seçimi profil kaydını değiştirmez.
- API her kullanıcının özel kaydını oturumdaki kullanıcı kimliğiyle sınırlar. Şifreler Argon2 ile hashlenir.
- Katalogda her kategoriden 125, toplam 500 eser vardır. Açıklamalar eser özelinde Türkçe hazırlanmıştır. 500 eserin tamamı için internetten doğrulanmış resmî kapak/afiş görselleri (`Open Library`, `TVmaze`, `Steam`, `Wikipedia`) atıfları ve kaynak bağlantılarıyla eklenmiştir; yükleme hatası durumunda yerel `app.catalog_art` SVG'leri ve kategori simgesi yedek olarak korunur. Seed, elle düzenlenmiş açıklamaları ve kullanıcı kayıtlarını korur.
- Kaydedilenler ekranı doğrudan `GET /api/me/saved` sonucunu gösterir. Görseli olan eserlerde kart ve detay ekranı kaynak atfını bağlantısıyla birlikte gösterir.

## Katalog denetimi

Şema geçişleri `0003` ile kullanılmayan kategoriyi temizler; `0004_editorial_metadata` tempo ve hedef kitle etiketlerini ekler; `0005`–`0008` geçişleri doğrulanmış eser detaylarını, fragman ve dış bağlantı alanlarını ekler. Katalog tamamlanma hedefi kategori başına 125, toplam 500 eserdir. Hedefin karşılanıp karşılanmadığını, mükerrer başlıkları ve boş görsel/atıf/açıklama alanlarını denetlemek için `src/backend` dizininde:

```powershell
python -m app.catalog_audit
python -m app.catalog_audit --check-urls
```

İkinci komut yerel SVG dosyalarını ve dış kaynak bağlantılarının HTTP yanıtını denetler; proje içi GitHub kaynak bağlantıları yerel dosya/yol eşleşmesiyle doğrulanır. Görseller yalnızca bu proje için üretilmiştir; resmî eser görseli olarak sunulmamalıdır. Denetim kategori başına 125 kayıt bekler.

## Öneri algoritması

Kaynak içeriklerin tema etiketleri 2, atmosfer etiketleri 1, aynı kategorideki türleri 3 ve kategoriler arası ortak türleri 2,5 ağırlık alır. Profilde kayıtlı tema/atmosferler 1,5/1; anlık testte işaretlenen özellik/atmosferler 5/3 ağırlık alır. Adayın eşleşen etiket ağırlıkları toplanır. Beğenilmeyen ve seçilen kaynak içerikler çıkarılır. “Keşfet” ve “Şaşırt” seçenekleri yalnızca en az bir gerçek eşleşmesi olan adaylarda tekrar eden etiketlere çeşitlilik cezası uygular. Her kategorinin sonuçları ayrı sıralanır ve gerçek eşleşen en güçlü iki etiket gerekçede gösterilir. Sayısal skor arayüzde olasılık veya doğruluk yüzdesi olarak gösterilmez.

## Sağlayıcılar ve sınırlar

`CatalogProvider` arayüzü ileride katalog verisi getiren adaptörler içindir. TMDB ve RAWG için salt okunur aday toplama aracı bulunur; bunların kullanımı ilgili API anahtarlarını gerektirir. Öneri sıralamasını dış API'ler değil, uygulamanın kendi algoritması yapar. Görsel yüklenemezse yerel kategori simgesi gösterilir. Bazı dar tercih birleşimlerinde uygun sonuç bulunmayabilir; arayüz bunu belirtir. PostgreSQL kurulumu için Docker Desktop çalışır durumda olmalıdır.

### Hesap hafızasının ağırlığı
Kaydedilen ve beğenilen eserler tekilleştirilir; tema/atmosfer katkıları eser sayısına bölünerek toplam 1,25/0,75 ile sınırlanır. Son 20 isteğin kaynak eser ve açık tercihlerinin katkısı ortalama 0,5/0,25 olur. Beğenilmeyen eserler olumlu hafızaya katılmaz ve sonuçlardan çıkarılır. Sadece gösterilen sonuçlar hafızaya olumlu sinyal olarak eklenmez. Kaydı veya beğeniyi kaldırmak ilgili sinyali sonraki isteklerden çıkarır; bağımsız geçmiş istekleri ve diğer olumlu sinyaller geçerliliğini korur.

## Geçmiş ve eser bilgileri

Profilim'de her geçmiş kaydının kaynak adları ve öneri sayısı görünür. Sonuçları aç, saklanmış sırayı ve yeni kayıtlarda saklanmış gerekçeleri gösterir; yeni öneri üretmez. Katalogdan kaldırılmış sonuçlar belirtilir. Kaydedilenlerden açılan detayın geri düğmesi Kaydedilenlere döner.

`alembic upgrade head` ardından `python seed.py` çalıştırın. Kaynak bağlantıları `src/backend/data/catalog-details.json` içinde tutulan **500/500 eserin tamamının** ilk yayın/çıkış yılı, yazar/yönetmen/yaratıcı/geliştirici bilgisi ve doğrulanmış kapak/afiş görseli (Wikidata, Open Library, Steam, TVmaze, Wikipedia) işlenmiştir. Ayrıca 125/125 film, 125/125 dizi ve 96/125 oyun için resmî IMDb puanı, 125/125 dizi için TVmaze sezon/bölüm/yayın tarihi/oyuncu bilgisi ve YouTube oEmbed ile doğrulanmış **375 fragman** (125/125 film, 125/125 dizi, 124/125 oyun, 1 kitap) kataloğa eklenmiştir. Elle düzenlenmiş metadata seed ile korunur.

Yeni doğrulanmış veri için aynı JSON biçiminde manifest oluşturup `python -m app.catalog_details dosya.json` ile dry-run yapın; `--apply` kalıcı yazar. `--overwrite` mevcut elle düzenlenmiş bilgileri de değiştirir. Kaynak, kategori, başlık, yıl ve eser sahibi alanları doğrulanır. Komut kapsam raporunu da verir.

Arayüz otomatik testleri jsdom üzerinde çalışır; kamera/tarayıcı görsel testi değildir. Başlıca akışlar `tests/frontend/main.test.tsx` içindedir.

GitHub Actions (`.github/workflows/ci.yml`) her push/PR için Python Ruff linter, backend pytest testleri (`tests/backend/`), geçici PostgreSQL 16 üzerinde migration + seed + katalog denetimi ile frontend ESLint + TypeScript lint (`npm run lint`), Vitest akış testleri (`tests/frontend/`) ve üretim derlemesini çalıştırır.

## Proje Dokümantasyonu

- [Ürün Gereksinim Dokümanı (PRD)](docs/01_PRD.md)
- [Sistem Mimarisi, ERD ve ADR'ler](docs/02_ARCHITECTURE.md)
- [Yapay Zeka Kullanım ve Hata Günlüğü](docs/03_AI_WORKFLOW.md)
- [Test ve Kalite Güvencesi Raporu](docs/04_TEST_REPORT.md)
- [YZ Asistan Kuralları](AGENTS.md)
- [Teslim Özeti (SUBMISSION.json)](SUBMISSION.json)

### Etiket puanlaması kalite iyileştirmesi

Eşleşen etiketler katalogdaki sıklıklarına göre sınırlı IDF ağırlığı alır; çok etiketli adaylarda beş etiket üzerindeki toplam eşleşme puanı karekök uzunluk düzeltmesiyle dengelenir. Tekrarlı etiketler bir kez sayılır. Önce/sonra örnekleri ve bilinen kalite sınırları: [puanlama karşılaştırması](docs/oneri-puanlama-karsilastirma.md).

### Konuya göre keşfet

`src/backend` altında `alembic upgrade head` ve `python seed.py` çalıştırın (`0009`). Eser seçim ekranında **Konuya göre keşfet** alanından eser seçmeden konu seçilebilir; arama konu adlarını filtreler. Birden fazla seçim tüm konuları içeren eserleri getirir. Mevcut önerilerin altında ayrıca **Konusu benzer eserler** bulunur; detayda atanan konular gösterilir. Editoryal sınıflandırma 40 başlıkta 328/500 eseri kapsar. Konusu henüz atanmamış kayıtlar bu ayrı listelerde görünmez. Konu atamaları `src/backend/app/topics.py` dosyasındadır.

Konu aramasında “zombi olsun yeter” ve “uzay ama zombi olmasın” gibi kontrollü ifadeler de kullanılabilir. Tanınan ve yorumlanmayan sözcükler açıkça gösterilir; rastgele serbest metin anlamsal modeli kullanılmaz. Konuların tümü/en az biri eşleştirmesi, istenmeyen konuları dışlama ve kategori başına 8/16/24 sonuç desteklenir. Sıralama sınırlı konu nadirliği, konu örtüşme oranı ve küçük bir tema katkısı kullanır; görseller ve açıklamalarla kartlar gösterilir.

