# Ürün Gereksinim Dokümanı (PRD) — Öneri Atlası

## Problem

Kitap, film, dizi ve oyun tüketen kullanıcılar sevdikleri bir eserin ardından benzer tat, tema veya atmosfer sunan yeni eserler bulmakta zorlanmaktadır. Mevcut platformlar çoğunlukla tek bir medya türüne kapalıdır (ör. yalnızca film veya yalnızca kitap), önerilerin **neden** yapıldığını açıklamaz ve kullanıcıyı farklı medya türleri arasında köprü kurmadan tek tip popüler listelere yönlendirir.

**Öneri Atlası**, kullanıcıların sevdikleri 1–5 eserden yola çıkarak aynı kategoride veya kategoriler arasında (ör. *Dune* kitabından film/oyun, *Dark* dizisinden kitap) **açıklanabilir gerekçelerle** yeni eserler keşfetmesini sağlar.

## Hedef Kitle

- **Çoklu medya meraklıları (18–35 yaş):** Sevdiği bir filmin veya oyunun atmosferini başka bir kitap ya da dizide arayan okuyucu, izleyici ve oyuncular.
- **Ziyaretçi (Hesapsız) kullanıcılar:** Üyelik zorunluluğu olmadan hızlıca eser arayıp tema/atmosfer bazlı gerekçeli öneri almak isteyen kullanıcılar.
- **Kayıtlı kullanıcılar:** İlgisini çeken eserleri kalıcı olarak kaydetmek, beğeni/beğenmeme geri bildirimiyle önerilerini kişiselleştirmek ve geçmiş öneri oturumlarına geri dönmek isteyen kullanıcılar.

## Kullanıcı Hikayeleri

- **US-01 (Katalog ve Arama):** Bir ziyaretçi olarak kitap, film, dizi ve oyun kategorilerinde başlığa göre arama yapmak istiyorum; böylece sevdiğim eserleri 500 eserlik katalogda hızlıca bulabilirim.
- **US-02 (Çoklu Kaynak ve Tercih Seçimi):** Bir kullanıcı olarak farklı kategorilerden 1–5 arası kaynak eser seçip tema, tür, atmosfer ve öneri modunu (*Benzer*, *Keşfet*, *Şaşırt*) belirlemek istiyorum; böylece o anki ruh hâlime uygun öneriler alabilirim.
- **US-03 (Açıklanabilir ve Kategoriler Arası Öneri):** Bir kullanıcı olarak seçtiğim hedef kategorilerde (kitap, film, dizi, oyun) her önerinin hangi ortak tema/tür/atmosfer nedeniyle önerildiğini kısa bir Türkçe gerekçeyle görmek istiyorum; böylece öneriye güvenip seçim yapabilirim.
- **US-04 (Eser Detay Sayfası):** Bir kullanıcı olarak bir eserin kartından detay ekranına geçip açıklaması, etiketleri, doğrulanmış yıl/yaratıcı/IMDb puanı, sezon-bölüm bilgisi ve resmî fragmanı (varsa) incelemek istiyorum; böylece esere başlamadan önce bilgi sahibi olabilirim.
- **US-05 (Hesaplı Kaydetme ve Geri Bildirim):** Bir kayıtlı kullanıcı olarak ilgimi çeken eserleri kaydetmek, öneri kartlarında beğenme/beğenmeme (ve geri alma) işlemi yapmak istiyorum; böylece beğenmediklerim bir daha karşıma çıkmasın ve kaydettiklerime her cihazdan ulaşabileyim.
- **US-06 (Kalıcı Profil ve Geçmiş):** Bir kayıtlı kullanıcı olarak profil tercihlerimi kaydetmek ve geçmiş öneri sonuçlarımı saklandığı sıra ve gerekçelerle tekrar açmak istiyorum; böylece önceki keşiflerimi kaybetmem.

## MVP Kapsamı

4–5 haftalık dönem kapsamında canlıya alınacak çekirdek özellikler:

1. **500 Eserlik Doğrulanmış Türkçe Katalog:** Kitap, film, dizi ve oyun kategorilerinde 125'er eser, her esere özel Türkçe açıklama, tür/tema/atmosfer/tempo/hedef kitle etiketleri ve `app.catalog_art` ile üretilmiş özgün temsili SVG görseller.
2. **Misafir ve Hesaplı Akış:**
   - Hesapsız arama, kategori filtreleme, 1–5 kaynak eser seçimi, tema/tür/atmosfer filtresi, *Benzer / Keşfet / Şaşırt* öneri modları ve gerekçeli sonuçlar.
   - E-posta + şifre (Argon2 hash) ile kayıt, giriş, çıkış; HttpOnly imzalı oturum çerezi ve CSRF/Origin koruması.
3. **Kişiselleştirme ve Kalıcılık (PostgreSQL):**
   - Favorilere kaydetme/çıkarma (`GET /api/me/saved`), kart üzerinde beğen/beğenme ve geri alma.
   - Hesaba özel kalıcı profil tercihleri ve sınırlı ağırlıklı öneri hafızası (kaydedilen/beğenilen eserler + son 20 öneri isteği).
   - Geçmiş öneri kayıtlarını kaynak adlarıyla listeleme ve saklanan sıra/gerekçeyle yeniden açma.
4. **Editoryal Eser Detay Sayfası:** Kaynakla doğrulanmış yıl, yaratıcı, IMDb anlık puanı, sezon/bölüm bilgisi, Türkiye bağlantıları ve isteğe bağlı açılan gizlilik odaklı resmî fragman oynatıcısı (doğrulanmamış alanlar tahmin edilmez).
5. **Kalite, Gözlemlenebilirlik ve Dağıtım:** `/health` sağlık kontrolü, temel hata loglaması, Docker ile tek komutla ayağa kaldırma, GitHub Actions CI hattı (lint + backend/frontend testleri + PostgreSQL migration/seed/audit) ve canlı bulut dağıtımı.

## Kapsam Dışı

Bu sürümde bilinçli olarak kapsam dışında bırakılan özellikler:

- **Çalışma anında LLM veya harici öneri API çağrısı:** Öneri sıralaması maliyeti öngörülebilir ve açıklanabilir yerel etiket algoritmasıyla yapılır.
- **Müzik kategorisi:** İlk tasarımda değerlendirilmiş, `0003` geçişiyle bilinçli olarak kapsamdan çıkarılmıştır.
- **Sosyal ağ özellikleri:** Herkese açık kullanıcı profilleri, takip etme, yorum yapma, puanlama veya paylaşılabilir koleksiyon linkleri.
- **Ödeme, abonelik ve bildirim sistemleri:** E-posta doğrulama/şifre sıfırlama akışı, SMS/push bildirimleri.
- **Yerel mobil uygulama (iOS/Android):** Mobil erişim duyarlı (responsive) web arayüzü ile sağlanır.
- **Kendi görsel barındırma CDN'i:** Katalogdaki 500 eserin tamamı için doğrulanmış kapak/afiş görselleri (`Open Library`, `TVmaze`, `Steam`, `Wikipedia`) kaynak atıflarıyla HTTPS üzerinden sunulur; harici görsel erişilemezse yerel SVG ve kategori simgesi yedek olarak gösterilir.

### Konuya göre keşif

Eser seçmeden kontrollü konu listesinden seçim yapılabilir. Birden fazla konu birlikte seçilirse hepsi zorunludur; sonuç yoksa ilgisiz eserlerle doldurulmaz. Kaynak eserle öneri ekranının altında ayrıca konusu benzer eserler gösterilir. Güncel sınıflandırma 40 başlıkta 328/500 eseri kapsar. Tanımlı eş anlamlılar ve konu sonrası olumsuzluk ifadeleri işlenir; yorumlanmayan sözcükler kullanıcıya gösterilir. Rastgele serbest metinden anlamsal çıkarım yapılmaz. Tümü/en az biri eşleştirmesi ve istenmeyen konu dışlama seçilebilir.
