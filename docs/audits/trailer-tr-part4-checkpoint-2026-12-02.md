# Fragman Parti 4 — Doğrulama ve Uygulama Checkpoint'i (2026-12-02)

Kapsam: kalan 14 sorunlu başlıktan 6 film — The Godfather Part II (1974), The Green Mile (1999),
The Holdovers (2023), The Lighthouse (2019), The Lobster (2015),
The Lord of the Rings: The Fellowship of the Ring (2001).
95 "bot/429" belirsiz kaydına ve kitaplara dokunulmadı.

## Yöntem (her aday için sırayla)

1. **Aday arama** — `yt-dlp` `ytsearch5:` ile 3 sorgu (TR fragman / official trailer / trailer HD).
2. **Sahte pozitif filtresi** — süre 30–900 sn; başlıkta tema/theme, opening credits, show open, jenerik,
   title sequence, intro, OST, soundtrack, music video, clip, sahne, behind the scenes, reaction, review,
   fan edit, breakdown, remaster, parody, full movie gibi ifadelerin **kelime sınırlı** reddi
   (+ başlığa özel sequel/yanlış-yapım kelimeleri: "part iii", "coda", "two towers", "return of the king",
   "rings of power", "hobbit", "lighthouse keeper" …).
3. **Aynı yapım** — filmin ayırt edici kelimelerinin **tamamı** başlıkta olmalı
   (ör. Green+Mile, Holdovers, Fellowship; Godfather için ayrıca `II / Part 2` zorunlu → 1972 filmi elenir).
4. **Yıl** — başlıkta 4 haneli başka bir yıl varsa aday **doğrudan elenir** (remake/başka yapım koruması).
5. **oEmbed 200** — `youtube.com/oembed` yanıtı; gömülebilirliğin ilk kanıtı (401 = kısıtlı → red).
6. **Chrome embed render** — `chrome --headless --virtual-time-budget=6000 --dump-dom` ile
   `youtube.com/embed/<id>?hl=tr`; DOM'da `<video>` + `video-stream` var ve `ytp-error` yok → oynatıcı çizildi.
7. **Gerçek akış (Range) kanıtı** — `playable_in_embed` yeterli sayılmadı; en yüksek mp4 formatının
   ilk 256 KB'ı HTTP `Range` ile indirildi (Türkiye IP'sinden erişim kanıtı).

Yalnız **3/3 kanıtı tam** olan aday uygulandı: oEmbed 200 + Chrome embed render + 262144 bayt akış.

## Uygulanan 6 kayıt (manifest + DB, `apply_details(overwrite=True)`)

| Başlık | Eski | Yeni (video_id) | Kanal | Süre | Kanıt |
|---|---|---|---|---|---|
| The Godfather Part II (1974) | `BZJ9_hcDM2c` | `Lxp4c0hqu9w` | KinoCheck Archive | 201s | oEmbed 200 + render + 256 KB |
| The Green Mile (1999) | `WKKiIRbwLQY` | `Ki4haFrqSrw` | Rotten Tomatoes Classic Trailers | 139s | oEmbed 200 + render + 256 KB |
| The Holdovers (2023) | `YTLQW_Ic5K4` | `EyFdVoPR_h4` | Film Threat Trailers | 170s | oEmbed 200 + render + 256 KB |
| The Lighthouse (2019) | `aDyxvmHjCok` | `f3v2w6yo_GA` | Eski Fragman Evreni (TR altyazılı) | 91s | oEmbed 200 + render + 256 KB |
| The Lobster (2015) | `Zpkekh50sHE` | `TR_NcqD-Gfs` | Zero Media (intl. trailer #1) | 135s | oEmbed 200 + render + 256 KB |
| LOTR: Fellowship of the Ring (2001) | `ct8VQ7sNhlQ` | `V75dMMIW2B4` | Movieclips | 176s | oEmbed 200 + render + 256 KB |

Ayrıntılı satırlar: `trailer-tr-part4-verify-2026-12-02.csv` (aday/kanıt) ve
`trailer-tr-part4-applied-2026-12-02.csv` (eski→yeni URL, kanal, doğrulama seviyesi, tarih, sonuç).

## Elenen aday örneği

- **The Lighthouse** ilk aday `gJyk4te5K2M` (resmî/festival fragmanı görünümünde) → **oEmbed 401**:
  gömme kısıtlı, TR'de iframe'de oynamıyor. Bu yüzden TR altyazılı 2. adaya geçildi. Filtrenin değeri burada görülüyor:
  "en çok izlenen aday" değil, **gerçekten oynayan** aday seçildi.

## Doğrulama sonrası kontroller

- Manifest ↔ DB `trailer_url` farkı: **0** (uygulama öncesi ve sonrası).
- Manifest diff'i yalnız `trailer_url` satırları: 6 ekleme / 6 silme, başka metadata değişmedi.
- API smoke (`GET /api/contents`): **6/6** yeni URL döndü.
- `pytest -q`: **68 passed**. Frontend `vitest`: **13 passed**.

## Sınırlar / dürüst notlar

- "Resmî kanal" bayrağı sezgisel (kanal adı + başlık anahtar kelimeleri); distribütör doğrulaması değil.
  Bu partide TR distribütör kanalı (TRT/vizyon) bulunmadı; en yakın kaynaklar Rotten Tomatoes / Movieclips /
  KinoCheck arşivleri ve TR altyazılı bir topluluk kanalı.
- Akış kanıtı "ilk 256 KB indirildi" düzeyinde; `currentTime > 0` oynatma ispatı değil (CDP/screenshot turu ayrı iş).
- The Holdovers'ın seçilen fragmanı Film Threat kanalında; içerik resmî fragman ama kanal bağımsız.

## Kalan 8 sorunlu başlık (parti 5)

The Martian, The Matrix, The Notebook, The Pursuit of Happyness, The Revenant,
The Shawshank Redemption, The Truman Show, Gravity Falls (dizi — henüz kabul edilebilir aday yok).
