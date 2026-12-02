# Fragman Parti 5 — Doğrulama ve Uygulama Checkpoint'i (2026-12-02)

Kapsam: kalan 7 film — The Martian (2015), The Matrix (1999), The Notebook (2004),
The Pursuit of Happyness (2006), The Revenant (2015), The Shawshank Redemption (1994), The Truman Show (1998).
Gravity Falls bu partide **ele alınmadı** (dizi, ayrı tutuluyor). 95 "bot/429" belirsiz kaydına ve kitaplara dokunulmadı.

## Yöntem (değişmedi)

1. `yt-dlp` `ytsearch5:` × 3 sorgu (TR fragman / official trailer / trailer HD).
2. Sahte pozitif reddi (kelime sınırlı): tema, opening credits, show open, jenerik, title sequence, intro, OST,
   soundtrack, music video, clip, sahne, behind the scenes, reaction, review, fan edit, breakdown, remaster,
   parody, full movie… + başlığa özel yanlış-yapım kelimeleri
   (Matrix için *reloaded / revolutions / resurrections / animatrix / matrix 2-3-4*; Pursuit of Happyness için
   *pursuit of happiness* yazımı vb.).
3. Aynı yapım: filmin ayırt edici kelimelerinin tamamı başlıkta (martian, matrix, notebook, pursuit+happyness,
   revenant, shawshank, truman).
4. Başlıkta farklı bir 4 haneli yıl varsa aday doğrudan elenir.
5. oEmbed 200 → 6. Chrome `--headless --virtual-time-budget=6000 --dump-dom` ile `youtube.com/embed/<id>?hl=tr`
   render (`<video>` + `video-stream`, `ytp-error` yok) → 7. ilk 256 KB HTTP Range indirme (TR IP erişim kanıtı).

## Uygulanan 7 kayıt (manifest + DB, `apply_details(overwrite=True)`)

| Başlık | Eski video_id | Yeni video_id | Kanal (oEmbed) | Süre | TR dil |
|---|---|---|---|---|---|
| The Martian (2015) | TeZDLAaDYos | `2p7bgMxewxA` | 20th Century Studios UK (**resmî distribütör**) | 208s | — |
| The Matrix (1999) | _XrKhqC5rQQ | `vKQi3bBA1y8` | Rotten Tomatoes Classic Trailers | 140s | — |
| The Notebook (2004) | gS5zxF7E6L8 | `Jhjyee87t9w` | Fragman's TV ("Not Defteri" TR fragman) | 138s | ✔ |
| The Pursuit of Happyness (2006) | SIZKoak6gp8 | `9CCDIgbWFj8` | Sinemadaniyisi Trailer ("Umudunu Kaybetme") | 155s | ✔ |
| The Revenant (2015) | bKWv056LqZs | `Wg72UQCJFEM` | Rotten Tomatoes Trailers | 151s | — |
| The Shawshank Redemption (1994) | ZWXKyDK8eZE | `NmzuHjWmXOc` | Rotten Tomatoes Classic Trailers | 161s | — |
| The Truman Show (1998) | LFTz6_lqWhg | `dlnmQbPGuls` | Rotten Tomatoes Classic Trailers (Movieclips arşivi) | 153s | — |

Her satır için kanıt: oEmbed 200 + Chrome embed render + `akis_indirildi` 262144 bayt.
Ayrıntı: `trailer-tr-part5-verify-2026-12-02.csv` ve `trailer-tr-part5-applied-2026-12-02.csv`.

## Doğrulama sonrası kontroller

- Manifest ↔ DB `trailer_url` farkı: **0** (uygulama öncesi ve sonrası).
- Manifest diff'i 7/7 satır, **yalnız trailer_url** (başka metadata değişmedi).
- API smoke (`GET /api/contents`): **7/7** yeni URL.
- `pytest -q`: **68 passed**. `vitest`: **13 passed**.

## Sınırlar / dürüst notlar

- 7 filmden yalnız The Martian gerçek distribütör kanalında (20th Century Studios UK); diğerleri
  güvenilir arşiv kanalları (Rotten Tomatoes / Movieclips) veya TR fragman kanalları.
- "resmi_kanal" bayrağı sezgisel (kanal adı/başlık anahtar kelimeleri) — distribütör doğrulaması değil.
- Akış kanıtı "ilk 256 KB indirildi" düzeyinde; `currentTime > 0` oynatma ispatı değil.
- The Truman Show kaydında arama sonucu kanalı ile oEmbed yazarı arasında marka farkı var
  (Movieclips Classic Trailers → Rotten Tomatoes Classic Trailers); video aynı, aynı ağ (Fandango).

## Kalan

Yalnız **Gravity Falls** (dizi): hâlâ kabul edilebilir fragman adayı yok (yalnız tema müziği / "Show Open").
Bu film partisinden ayrı değerlendirilecek.
