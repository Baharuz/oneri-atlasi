# Sistem Mimarisi ve Tasarım — Öneri Atlası

## Sistem Mimarisi

Öneri Atlası; **React + Vite + TypeScript** tek sayfa ön yüzü (SPA), **FastAPI + SQLAlchemy** REST API katmanı ve **PostgreSQL 16** ilişkisel veritabanından oluşan modüler bir monolit mimarisidir. Üretim ortamında FastAPI (veya Docker Compose içindeki reverse proxy/static sunumu) hem `/api/*` uç noktalarını hem de derlenmiş ön yüz statik dosyalarını tek bir servis olarak sunabilir.

```mermaid
flowchart LR
    User["Tarayıcı / İstemci<br/>(React + Vite + TypeScript)"] -->|HTTP/HTTPS + Cookie + X-CSRF-Token| API["FastAPI Backend<br/>(Auth, Catalog, Recommend, History)"]
    API -->|SQLAlchemy 2.0 ORM| DB[("PostgreSQL 16<br/>(Alembic Migrations)")]
    API --> Engine["Açıklanabilir Öneri Motoru<br/>(src/backend/app/recommend.py)"]
    CLI["Katalog & Denetim Araçları<br/>(seed.py, catalog_art, catalog_audit, catalog_details)"] --> DB
    CLI -->|Özgün Temsili SVG| Assets["Statik Görseller<br/>(src/frontend/public/art/*.svg)"]
    User -->|GET /art/*.svg| Assets
```

### Temel Bileşenler
- **Ön Yüz (`src/frontend/src/`):** Kategori/başlık arama, 1–5 eser seçimi, tema/tür/atmosfer tercihi, öneri modları (`RecommendationMode.tsx`), profil tercihleri (`ProfilePreferences.tsx`), editoryal detay görünümü ve kaydedilenler/geçmiş ekranları.
- **API Katmanı (`src/backend/app/main.py`):** Oturum yönetimi (`itsdangerous` imzalı HttpOnly çerez + Argon2 şifre hashleme), CSRF + `Origin` doğrulaması, katalog/detay sorguları, hesap hafızalı öneri üretimi, `/health` sağlık kontrolü ve yapılandırılmış hata loglaması.
- **Öneri Motoru (`src/backend/app/recommend.py`):** Tema (2), atmosfer (1), aynı kategori tür (3), kategoriler arası tür (2,5), kalıcı profil tercihi (1,5/1), anlık seçim (5/3) ve sınırlı hesap hafızası ağırlıklarıyla açıklanabilir sıralama ve Türkçe gerekçe üretimi.
- **Veri ve Katalog Hattı (`src/backend/app/catalog*.py`, `src/backend/seed.py`):** 500 eserlik idempotent seed, 500 özgün temsili SVG üretimi, URL/bütünlük denetimi (`catalog_audit.py`) ve doğrulanmış metadata manifest uygulayıcısı (`catalog_details.py`).

## Veritabanı Şeması (ERD)

Şema değişiklikleri `src/backend/migrations/versions/` altında `0001_initial` → `0009_topics` zinciriyle Alembic üzerinden yönetilir.

```mermaid
erDiagram
    USERS {
        int id PK
        string email UK
        string password_hash
        json preferences
        datetime created_at
    }

    CONTENTS {
        int id PK
        string category
        string title
        text description
        json genres
        json themes
        json moods
        string pace
        string audience
        string language
        json creators
        int year
        string image_url
        string image_credit
        string image_source_url
        string source
        string source_id
        float imdb_rating
        date imdb_rating_captured_on
        int season_count
        int episode_count
        string trailer_url
        json external_links
    }

    TAGS {
        int id PK
        string kind
        string name
    }

    CONTENT_TAGS {
        int content_id PK, FK
        int tag_id PK, FK
    }

    INTERACTIONS {
        int id PK
        int user_id FK
        int content_id FK
        string kind
    }

    RECOMMENDATION_RUNS {
        int id PK
        int user_id FK
        json request_data
        json results
        datetime created_at
    }

    USERS ||--o{ INTERACTIONS : "creates (favorite/like/dislike)"
    CONTENTS ||--o{ INTERACTIONS : "receives"
    USERS ||--o{ RECOMMENDATION_RUNS : "runs"
    CONTENTS ||--o{ CONTENT_TAGS : "tagged_with"
    TAGS ||--o{ CONTENT_TAGS : "categorizes"
```

## API Özeti

| Metod | Uç Nokta | Yetki / Koruma | Açıklama |
| :--- | :--- | :--- | :--- |
| `GET` | `/health` ve `/api/health` | Herkese açık | Uygulama ve veritabanı bağlantısı sağlık kontrolü (`200 OK` / `503`) |
| `POST` | `/api/auth/register` | Herkese açık | Yeni kullanıcı kaydı (Argon2 hash), oturum ve CSRF çerezi oluşturur |
| `POST` | `/api/auth/login` | Herkese açık | Kullanıcı girişi, oturum ve CSRF çerezi oluşturur |
| `POST` | `/api/auth/logout` | Oturum + CSRF | Oturum ve CSRF çerezlerini temizler |
| `GET` | `/api/me` | Oturum | Kullanıcı profili, tercihleri, favori ID listesi ve beğeni/beğenmeme haritası |
| `GET` | `/api/me/saved` | Oturum | Kaydedilen eserlerin tam `Content[]` listesi |
| `PUT` | `/api/me/preferences` | Oturum + CSRF | Kalıcı profil tema/atmosfer/kaynak tercihlerini kaydeder |
| `GET` | `/api/contents` | Herkese açık | Kategori (`kitap`, `film`, `dizi`, `oyun`) ve başlık (`q`) filtresiyle katalog listesi |
| `GET` | `/api/contents/{id}` | Herkese açık | Eser detayı (doğrulanmış IMDb, sezon/bölüm listesi, fragman ve dış bağlantılar dahil) |
| `GET` | `/api/contents/{id}/recommendations` | Opsiyonel oturum | Tek eserden aynı kategori için gerekçeli öneriler (en çok 8) |
| `POST` | `/api/recommend` | Opsiyonel oturum + CSRF | 1–5 kaynak eser ve tercihlerle kategoriler arası öneri üretir; girişliyse geçmişe kaydeder |
| `PUT` / `DELETE` | `/api/me/contents/{id}/{kind}` | Oturum + CSRF | `favorite`, `like` veya `dislike` etkileşimini ekler veya kaldırır |
| `GET` | `/api/me/history` | Oturum | Son 20 öneri çalıştırmasını kaynak adları ve sonuç sayısıyla listeler |
| `GET` | `/api/me/history/{run_id}` | Oturum | Kaydedilmiş öneri oturumunu orijinal sıra ve gerekçeleriyle döner |

Hata kodları: `401` (yetkisiz/hatalı giriş), `403` (CSRF veya Origin doğrulama hatası), `404` (kayıt bulunamadı), `409` (mevcut e-posta ile kayıt), `422` (geçersiz girdi/kategori/tekrarlı kaynak).

## Mimari Kararlar (ADR)

### ADR-01: Kalıcı Veritabanı Olarak SQLite Yerine PostgreSQL 16 Seçimi
- **Bağlam:** Uygulama hem yerel geliştirmede hem de bulut ortamında eşzamanlı kullanıcı kayıtları, favoriler, geri bildirimler ve JSON tabanlı öneri geçmişi (`RecommendationRun`) tutmaktadır.
- **Karar:** Üretim ve geliştirme ortamında **PostgreSQL 16 + Alembic** kullanılmasına, hızlı birim testlerinde ise bellek içi SQLite (`sqlite+pysqlite:///:memory:`) kullanılmasına karar verildi.
- **Gerekçe:** PostgreSQL, MVCC tabanlı eşzamanlı yazma güvenliği, zengin JSON desteği ve bulut platformlarına (Render/Railway/Neon) doğrudan geçiş kolaylığı sunar. Alembic geçişleri şema evrimini (`0001`–`0009`) tekrarlanabilir ve güvenli hâle getirir.

### ADR-02: Mikroservis Yerine Tek Depo ve Tek FastAPI Uygulaması
- **Bağlam:** Küçük bir ekip tarafından 4–5 haftalık sürede katalog, kimlik doğrulama, öneri algoritması ve ön yüz akışlarının birlikte teslim edilmesi gerekmektedir.
- **Karar:** Ayrı mikroservisler veya mesaj kuyrukları yerine modüler tek FastAPI backend (`src/backend/app/`) ve tek React SPA (`src/frontend/src/`) yapısı benimsendi.
- **Gerekçe:** Dağıtım, hata ayıklama, CI/CD ve konteynerizasyon karmaşıklığını en aza indirir. Öneri motoru (`recommend.py`), katalog denetimi (`catalog_audit.py`) ve API katmanı (`main.py`) modüler ayrıldığı için ileride ölçekleme gerektiğinde bağımsızlaştırılabilir.

### ADR-03: Çalışma Anında LLM Yerine Açıklanabilir Etiket Eşleştirme Motoru
- **Bağlam:** Önerilerin maliyetsiz, deterministik, hızlı ve kullanıcıya "neden önerildiği" açıklanabilir olması hedeflenmektedir.
- **Karar:** Her kullanıcı isteğinde harici bir LLM API'sine çağrı yapmak yerine `src/backend/app/recommend.py` içinde ağırlıklı tema/tür/atmosfer eşleştirmesi ve çeşitlilik cezası (*Benzer / Keşfet / Şaşırt*) uygulandı.
- **Gerekçe:** Sıfır API maliyeti, milisaniyeler içinde deterministik yanıt, otomatik birim testlerle ölçülebilir sıralama kalitesi ve halüsinasyon riski olmadan gerçek ortak etiketlere dayalı Türkçe gerekçe üretimi sağlar.

### ADR-04: Kontrollü Yerel Katalog ve Özgün Temsili SVG Görseller
- **Bağlam:** Harici medya API'lerine çalışma anında bağımlılık hem hız sınırlarına (rate limit) hem de telif/kırık görsel bağlantılarına yol açmaktadır.
- **Karar:** 500 eserlik katalog yerel kontrollü veriden `seed.py` ile idempotent biçimde veritabanına yazılır; görseller `app.catalog_art` ile üretilen özgün temsili SVG dosyaları olarak sunulur ve doğrulanmış dış metadata yalnızca kaynak bağlantılı manifestlerle (`catalog_details.py`) eklenir.
- **Gerekçe:** Kırık dış görsel veya API kesintisi riskini ortadan kaldırır, telif/atıf kurallarına uyumu şeffaf kılar ve `python -m app.catalog_audit` ile otomatik denetlenebilir.

### Konu sınıflandırması

`contents.topics` JSON alanı `0009` geçişiyle eklenir. `app.topics.TOPICS` kontrollü editoryal konu sözlüğüdür; otomatik tür/atmosfer tahmininden ayrıdır. Seed, mevcut konu atamalarını koruyarak sözlükteki atamaları birleştirir. Yanlış atamalar hem sözlükte hem veritabanında düzeltilmelidir. Yeni migration sonrası seed zorunludur.

- `GET /api/topics`: konu adları ve sınıflandırılmış kayıt sayıları.
- `POST /api/topics/recommend`: `source_ids`, `topics`, `categories`. Açıkça seçilen konular AND filtresidir. Konu seçilmezse kaynakların ortak konu adayları aranır. Kaynaklar ve beğenilmeyenler dışlanır; gerekçede gerçek ortak konu gösterilir. Oturumlu isteklerde CSRF/Origin korunur.
- Bu ayrı keşif isteği öneri geçmişine yazılmaz; mevcut etiket öneri akışı ve geçmişi korunur.

İlk kapsam: zombi salgını, zaman döngüsü, zamanda yolculuk, uzay yolculuğu, dünya dışı yaşamla karşılaşma, yapay zekâ ve bilinç, baskıcı toplum, iktidar mücadelesi, suç soruşturması, çiftçilik, ıssız ortamda hayatta kalma, simülasyon, hafıza, yas, büyücülük eğitimi. Atama yokluğu konunun eserde kesinlikle bulunmadığı anlamına gelmez. Bu sınıflandırma editoryaldir; kullanıcı memnuniyeti veya tam katalog kapsaması iddia edilmez.

### Konu keşfi genişletmesi

40 kontrollü başlık, 328 eser. `topic_query.resolve_query` Türkçe karakterleri normalleştirir, en uzun eş anlamlıları önce eşleştirir ve konu sonrasındaki “olmasın/istemiyorum/olmayan/hariç” gibi olumsuzlukları dışlama olarak işler. Bu sınırlı çözümleyici genel amaçlı dil anlama değildir. Yorumlanmayan sözcükler `unparsed` ile döner.

- `GET /api/topics` ayrıca kategori bazında sayıları döndürür.
- `GET /api/topics/resolve?q=...` tanınan, dışlanan ve yorumlanmayan sözcükleri döndürür.
- `POST /api/topics/recommend` ayrıca `query` (en fazla 300 karakter), `excluded_topics` (en fazla 5), `match` (`all`/`any`), `limit` (1–24) kabul eder. Metin ve açık listeler birleştirilip doğrulanır. Aynı konu hem istenip hem dışlanamaz. Yalnız dışlama ile kaynaksız arama yapılmaz.

Eşleşme koşullarını geçen eserlerde nadir konuların ağırlığı sınırlanır. Kaynak/istek kapsamı ve ağırlıklı konu Jaccard örtüşmesi sıralamayı belirler; kaynak tema benzerliği en fazla 0,75 puan katkı verir. Konu eşleşmesi olmayan adaylar bu katkıyla önerilemez. Sonuçlarda gerçek `matched_topics` ve bunlardan oluşturulan gerekçe bulunur; skor olasılık değildir.

