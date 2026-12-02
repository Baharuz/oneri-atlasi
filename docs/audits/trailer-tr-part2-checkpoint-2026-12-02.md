# Fragman TR — Parti 2 (kısmi checkpoint, 2026-12-02)

Hedef 12 açık eserden **6'sı işlendi** (ağ gecikmesi nedeniyle parti bölündü).

## Kanıt zinciri (parti 1'den daha sıkı)

1. yt-dlp arama (2-3 Türkçe/İngilizce sorgu, aday süzme: 30–900 sn, tema/opening/OST/reaction vb. kelimeler reddedildi).
2. Aynı yapım + yıl kontrolü (eserin tüm ayırt edici kelimeleri aday başlığında).
3. **oEmbed 200** (gömme izni + herkese açık).
4. **Gerçek Chrome embed render** (`<video>`+`video-stream`, `ytp-error` yok).
5. **Gerçek akış kanıtı**: seçilen video formatının ilk 256 KB'ı **HTTP Range ile bu ağdan indirildi** (`akis_indirildi`) — bölge/IP erişiminin doğrudan kanıtı.

## Uygulanan (5)

| Eser | Yıl | Eski | Yeni | Kanal |
| --- | --- | --- | --- | --- |
| Fight Club | 1999 | (eski bozuk) | `SHH9UZlKid0` | Eski Fragman Evreni (arşiv) |
| No Country for Old Men | 2007 | (eski bozuk) | `6CyC_BzMhfA` | TR altyazılı fragman kanalı |
| Parasite | 2019 | (eski bozuk) | `GXG_4THV2FU` | TR altyazılı fragman kanalı |
| Saving Private Ryan | 1998 | (eski bozuk) | `PrthROm6ocY` | TR fragman kanalı |
| Se7en | 1995 | (eski bozuk) | `JGiRn9wotUs` | TR altyazılı fragman kanalı |

(Tam eski/yeni URL, süre, oembed/render/akış kanıtı: `trailer-tr-part2-applied-2026-12-02.csv`.)

## Geri alınan (1)

- **Gravity Falls** → ilk aday "**Show Open**" (Disney dizi açılış jeneriği) idi. Akış testleri geçmesine rağmen **fragman değil** olduğu için uygulama geri alındı, eski URL korundu (`yfUDIPUETUg`). "Show open/title sequence" bu turda yasak listesine eklendi.

## Bu partide işlenmeyen (6)

Shoplifters, Shutter Island (geo), Spirited Away, The Departed, The Fifth Element, The Godfather — arama aşaması 100 sn/eser sürdüğü için tur kesildi; sonraki partide aynı boru hattıyla.

## Doğrulama

- `catalog-details.json`: yalnız `trailer_url` alanı değişti (5 kayıt; Gravity Falls geri alındı).
- DB: `apply_details(overwrite=True)`; ön kontrol manifest↔DB trailer_url farkı 0.
- API smoke: `/api/contents` yeni URL'leri döndürüyor (Fight Club, Parasite, Se7en doğrulandı; Gravity Falls eski URL'de).
- Backend testleri: **68/68 geçti**.

## Sınırlar

- "Resmi kanal" bayrağı sezgiseldir (kanal adında official/studio/fragman kelimeleri); TR altyazılı arşiv/aggregator kanalları kullanıldı, raporda `kanal` alanında görünür.
- Akış kanıtı ilk 256 KB'ın indirilebilmesidir; **oynatıcı içinde süre ilerlemesi** (currentTime>0) henüz ölçülmedi.
- 95 bot/429 belirsiz kayıt bu partide de **değiştirilmedi**.
