# Belirsiz (blocked) Fragman Grubu — Gerçek Tarayıcı Denetimi Checkpoint'i (2026-12-03)

## Kapsam ve sayılar (film/dizi kesiti)

| Grup | Adet | Not |
|---|---|---|
| Film/dizi toplam | **250** | audit envanterinden |
| `ok` (zaten çalışıyor) | 102 | dokunulmadı |
| `unavailable`/`geo` | 53 | önceki partilerde çözüldü (52 değişti + Gravity Falls doğrulandı) |
| **`blocked` (bot/429 şüphesi)** | **95** | bozuk olduğu **varsayılmadı**; bu turun konusu |
| `no_id` | 0 | 125 `no_id` kaydın tamamı kitap (124) + oyun (1) → kapsam dışı |
| `age` | 0 | 6 `age` kaydın tamamı oyun → kapsam dışı |

Bu turda **45 / 95** blocked kayıt gerçek tarayıcıyla denetlendi (**14 film + 31 dizi**); **50 kayıt** kaldı.

## Denetim yöntemi (her kayıt için)

1. **yt-dlp** metadata (varsayılan `web` client; bot kontrolü gelirse `android` yedeği). Socket timeout 20 sn.
2. **oEmbed** → HTTP 200 beklenir.
3. **Chrome `--headless --dump-dom`** ile `youtube.com/embed/<id>?hl=tr` render → `<video>` + `video-stream` var, `ytp-error` yok.
4. **Gerçek akış**: en yüksek mp4 formatından ilk **256 KB** HTTP `Range` indirme (TR IP).

Timeout/sınır: yt-dlp 20 sn, Chrome 40 sn, akış 25 sn; 3 paralel işçi; CSV her kayıtta yeniden yazılır (resume).
**Timeout veya bot hatası "bozuk" sayılmadı.**

## Sonuç dağılımı (45 kayıt)

| Sınıf | Adet |
|---|---|
| calisiyor (yt-dlp ok + oEmbed 200 + embed render + 256 KB akış) | **45** |
| calisiyor_embed_kanitsiz | 0 |
| embed_engelli | 0 |
| geo | 0 |
| yas_kilitli | 0 |
| bozuk / bozuk_ozel | **0** |
| belirsiz_bot | 0 |

Yani **denetlenen 45 kaydın hepsi Türkiye'de oynuyor**; `blocked` grubu gerçekten de bozuk değilmiş.
Bu turda **hiçbir URL değiştirilmedi** (katalog dosyasında diff yok).

## Not / dikkat gerektiren 2 kayıt

- **Mr. Inbetween** → video "Mr Inbetween - Season 1 Official Trailer (2018)": doğru yapım, yalnız noktalama
  farkı (otomatik başlık karşılaştırmasının yanlış alarmı).
- **Aftersun** → video "Солнце моё - Русский трейлер (2023)": oynatım/embed/akış tamam, ancak fragman **Rusça**
  ve yıl 2023 (RU vizyon). Aynı filmin Rus distribütör fragmanı görünüyor; Türkçe/İngilizce sürüm tercih edilirse
  değiştirilebilir. Çalıştığı için bu turda **dokunulmadı**, not olarak bırakıldı.

## Kalan 50 kayıt (sonraki küçük partiler)

Film (10): Past Lives, Reservoir Dogs, Seven Samurai, The Banshees of Inisherin, The Dark Knight,
The Grandmaster, The King of Comedy, The Lives of Others, The Social Network, Zodiac.

Dizi (40): Orphan Black, Ozark, Parks and Recreation, Peaky Blinders, Rick and Morty, Schitt's Creek, Sense8,
Severance, Sherlock, Slow Horses, Star Trek: Deep Space Nine, Station Eleven, Succession, Sweet Home, Ted Lasso,
The 100, The Bear, The Diplomat, The Expanse, The Fall of the House of Usher, The Killing, The Last Man on Earth,
The Last of Us, The Man in the High Castle, The Mandalorian, The Marvelous Mrs. Maisel, The Night Manager,
The Night Of, The Office, The Shield, The Undoing, The Walking Dead, The West Wing, The Witcher, The X-Files,
Travelers, True Detective, Veep, Westworld, Yellowjackets.

## Dosyalar

- `trailer-blocked-audit-2026-12-03.csv` — 45 satır, kayıt başına kanıt (yt-dlp durumu, oEmbed, render, akış baytı).
- `trailer-film-dizi-status-2026-12-03.csv` — 250 film/dizi kaydının audit sonrası **güncel URL durumu**
  (audit video_id ↔ güncel video_id ↔ değişti mi ↔ manifest/DB tutarlı mı).
- Bahar'ın untracked belgesi korunuyor; kitap/oyun kapsam dışı.
