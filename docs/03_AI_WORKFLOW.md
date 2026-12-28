# Yapay Zeka Kullanım ve Hata Günlüğü — Öneri Atlası

## Kullanılan YZ Araçları

Projenin gereksinim incelemesinden kod geliştirmeye, test yazımına ve teslim uyumluluğuna kadar farklı aşamalarda aşağıdaki yapay zeka araçları aktif olarak kullanılmıştır:

| YZ Aracı | Kullanım Alanı | Katkı Sağladığı Görevler |
| :--- | :--- | :--- |
| **Codex CLI** | Kod geliştirme, refactoring ve test otomasyonu | FastAPI uç noktaları, Alembic geçişleri (`0001`–`0009`), öneri motoru ağırlıklandırması, React bileşenleri (`ProfilePreferences.tsx`, `RecommendationMode.tsx`), Vitest/pytest testleri |
| **Gemini** | Mimari ve gereksinim incelemesi | Ürün gereksinimleri taslağının eleştirel değerlendirmesi, PostgreSQL vs SQLite karar gerekçelerinin sorgulanması, API sözleşmesi ve kapsam sınırlarının netleştirilmesi |
| **Antigravity** | Eksik analizi, DevOps ve teslim standardı uyumu | Ödev rubriğine göre depo denetimi, zorunlu dokümantasyon (`01_PRD`–`04_TEST_REPORT`), `AGENTS.md`, `Dockerfile`/`docker-compose.yml`, `ci.yml`, linter ve hata loglaması kurulumu |

## Başarılı Prompt Örnekleri

### Örnek 1: Bağımsız Gereksinim ve Mimari İncelemesi (Gemini)
> **Prompt:** *"Ekteki ürün gereksinimleri ve mimari taslağını bağımsız bir incelemeci gibi değerlendir. Kod yazma veya dosya değiştirme. İlk sürümün iki kişiyle uygulanabilirliğini; önerilen React/FastAPI/PostgreSQL yapısının savunulabilirliğini; belirsiz veya çelişen gereksinimleri; veri/görsel kaynağı risklerini ve eksik kabul ölçütlerini değerlendir. Öncelik sırasına göre en fazla 5 somut düzeltme ve 3 zor jüri sorusu öner."*
>
> **Elde Edilen Sonuç:** İlk sürümde kapsam kaymasını önleyen net MVP sınırları çizildi, `localStorage` yerine PostgreSQL tabanlı kalıcı kaydetme kararı kesinleştirildi ve görsel/atıf risklerini ortadan kaldıran yerel özgün SVG + denetim yaklaşımına geçildi.

### Örnek 2: Hesap Hafızası ve Test Odaklı Özellik Geliştirme (Codex CLI)
> **Prompt:** *"Giriş yapmış kullanıcı için kaydedilen ve beğenilen eserler ile son 20 öneri isteğinden sınırlı ağırlıklı bir hesap hafızası ekle. Beğenilmeyen eserler olumlu hafızadan çıkarılsın ve öneri sonuçlarında görünmesin. Hesaplar arası izolasyonu, ağırlık sınırını ve geri alma (undo) akışını doğrulayan pytest ve Vitest testlerini de yaz."*
>
> **Elde Edilen Sonuç:** `src/backend/app/main.py` içinde `account_memory` fonksiyonu, `src/backend/app/recommend.py` içinde üst sınırlı (`1.25/0.75` ve `0.5/0.25`) hafıza katkısı ve bunu uçtan uca doğrulayan backend/frontend otomatik testleri tek seferde tutarlı şekilde üretildi.

### Örnek 3: Doğrulanmış Katalog Detayları ve Güvenli Dry-Run Manifest Aracı (Codex CLI)
> **Prompt:** *"Katalogdaki eserlere yıl, yaratıcı, IMDb anlık puanı, sezon/bölüm ve dış bağlantıları yalnızca kaynak URL'si içeren JSON manifest üzerinden ekleyen, varsayılan olarak dry-run çalışan ve doğrulama hatasında tüm yazımı geri alan (rollback) bir araç yaz; elle düzenlenmiş açıklamaları korusun."*
>
> **Elde Edilen Sonuç:** `src/backend/app/catalog_details.py` ve `src/backend/app/catalog_update.py` araçları atomik rollback, idempotent uygulama ve doğrulama testleriyle (`tests/backend/test_catalog_update.py`) birlikte oluşturuldu.

## YZ Hataları ve İnsan Müdahalesi

### Vaka 1: Kalıp (Şablon) Katalog Açıklamaları ve Doğrulanmamış Metadata Riski
- **YZ'nin Hatası:** Katalog 500 esere genişletilirken ilk denemelerde YZ, eser açıklamalarını etiketlerden mekanik olarak türetilen tekrarlı şablon cümlelerle üretmiş ve bazı eserler için kesin olmayan yayın yılı/yaratıcı bilgilerini tahmin etme eğilimi göstermiştir.
- **Tespit Yöntemi:** Katalog kayıtları insan gözüyle incelenmiş ve otomatik kalite denetimi (`src/backend/app/catalog_audit.py`) yazılmıştır.
- **İnsan Müdahalesi ve Çözüm:** Tüm 500 eser için esere özgü Türkçe açıklamalar elle ve kontrollü gözden geçirmeyle yenilendi (`2c308ea`). Ayrıca `catalog_details.py` kuralı getirildi: kaynak bağlantısı doğrulanmamış 491 eserin yıl/yaratıcı/IMDb alanlarının tahmin edilmeyip boş bırakılması ve arayüzde açıkça "doğrulanmadı" olarak gösterilmesi sağlandı.

### Vaka 2: Türkiye'den Erişilemeyen Fragman Bağlantısı ve Gizlilik İhlali Riski
- **YZ'nin Hatası:** *12 Monkeys* detay ekranına eklenen ilk fragman bağlantısının Türkiye ağlarından oynatılmasında erişim sorunu yaşanmış; ayrıca gömülü oynatıcının sayfa açılır açılmaz dış istek atma riski doğmuştur.
- **Tespit Yöntemi:** Gerçek tarayıcıda detay sayfası manuel olarak test edildiğinde fragman bağlantısının bölge erişimi ve yüklenme davranışı fark edildi.
- **İnsan Müdahalesi ve Çözüm:** Fragman kaynağı Türkiye'den erişilebilir resmî IGN/dış kaynak bağlantısıyla güncellendi (`43c5c73`, `74cc2dc`) ve oynatıcı yalnızca kullanıcı tıkladığında açılan gizlilik odaklı (`on-demand`) yapıya geçirildi; bu davranış `tests/frontend/main.test.tsx` içine otomatik test olarak eklendi.

### Vaka 3: Kategoriler Arası Tür Tercihi Ağırlık Hatası
- **YZ'nin Hatası:** Tema ve atmosfer tercihlerinin yanında seçilen tür (`genre`) özelliklerinin öneri skoruna katkı sağlarken yanlış ağırlık grubundan hesaplanması nedeniyle aynı ve farklı kategorilerdeki tür eşleşmelerinde beklenen sıralama farkı oluşmadı.
- **Tespit Yöntemi:** Gerçek eser çiftleriyle (*Dune → film*, *Arrival → oyun*, *Dark → kitap*) öneri kalitesi kontrolü yapılırken fark edildi.
- **İnsan Müdahalesi ve Çözüm:** `src/backend/app/recommend.py` içinde tür eşleşme ağırlığı düzeltildi (aynı kategori `3`, kategoriler arası `2,5`) ve gerilemeyi önlemek için `test_genre_feature_changes_score_for_same_and_cross_categories` birim testi eklendi (`3603d6f`).

### Konu sınıflandırması geliştirmesi

Kullanıcı isteği: "konuları ekleyip ona göre sınıflandırma ekleyelim". Codex ile konu alanı, migration, kontrollü sözlük, ayrı API ve arayüz akışı eklendi. Atmosfer/tür etiketinden zombi gibi somut konuların tahmin edilmesi yerine açık editoryal atamalar seçildi. İlk kapsam 69 eserle sınırlandı; katalogdaki tüm eserlerin sınıflandırıldığı iddia edilmedi. Eser seçmeden konu seçimi ve ilgisiz sonuçları dışlama otomatik testlerle doğrulandı.

### Konu önerilerini geliştirme

Katalogdaki mevcut Türkçe konu özetleri incelenerek sınıflandırma genişletildi. Salgın/zombi ve zaman yolculuğu/zaman döngüsü ayrımları korundu. Kaynak özetlerindeki konu bilgileriyle editoryal atamalar yapıldı; bilinmeyen eser bilgileri webden alınmış veya doğrulanmış gibi sunulmadı. Tüm eserlerin kapsandığı iddia edilmedi. Kontrollü metin çözümlemenin sınırlamaları görünür yapıldı; yanlış veya bilinmeyen taleplerin sessizce genel öneriye dönüşmemesi test edildi.

