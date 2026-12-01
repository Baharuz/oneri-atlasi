# Fragman erisilebilirlik denetimi

- Tarih: 2026-12-02T01:46:41+03:00
- Yontem: yt-dlp (varsayilan web istemcisi), Turkiye IP; kanit: playable_in_embed + availability + hata metni
- Kaynak: http://127.0.0.1:8000/api/contents

## Ozet

| Durum | Benzersiz video | Katalog kaydi |
| --- | --- | --- |
| ok (Oynatilabiliyor (iframe/embed)) | 163 | 164 |
| unavailable (Erisilemez - sebep belirsiz (kaldirilmis/ozel/bolge olabilir)) | 55 | 55 |
| geo (Bolge engeli (Turkiye)) | 1 | 1 |
| age (Yas/oturum dogrulamasi) | 6 | 6 |
| blocked (YouTube dogrulama/limit engeli (belirsiz)) | 148 | 149 |
| no_id (Gecerli YouTube ID yok) | 0 | 125 |

- Fragmani olmayan kayit: 125 (bu denetimin konusu degil; arayuzde fragman dugmesi cikmaz).
- Bu URL ile oynatilamiyor: 62 kayit (62 benzersiz video).
  - Acik kaldirma kaniti (`deleted`): 0 kayit.
  - Sebebi belirsiz erisilemez (`unavailable`): 55 kayit; YouTube yalnizca "This video is not available" dedi, silinme kanitlanmadi.
- Dogrulanamayan (YouTube bot/dogrulama engeli): 149 kayit (148 benzersiz video).

## Bu URL ile oynatilamayan kayitlar

Durumlar kanita gore ayrilir: `deleted` yalnizca acik kaldirma/hesap kapatma mesaji varsa;
generic "erisilemez" yanitlari `unavailable` (sebep belirsiz) olarak isaretlenir.

| ID | Eser | Kategori | Durum | Video ID | URL |
| --- | --- | --- | --- | --- | --- |
| 263 | 12 Years a Slave | film | unavailable | rjDxJoFJC5M | https://www.youtube.com/watch?v=rjDxJoFJC5M |
| 267 | 1917 | film | unavailable | RE_RDJaYCl4 | https://www.youtube.com/watch?v=RE_RDJaYCl4 |
| 196 | 2001: A Space Odyssey | film | unavailable | peMX_zlIIA4 | https://www.youtube.com/watch?v=peMX_zlIIA4 |
| 198 | Alien | film | unavailable | is2EMy3u0xc | https://www.youtube.com/watch?v=is2EMy3u0xc |
| 406 | Animal Crossing: New Horizons | oyun | unavailable | lUpsYvY6hLM | https://www.youtube.com/watch?v=lUpsYvY6hLM |
| 16 | Arrival | film | unavailable | 4NNeksFtulA | https://www.youtube.com/watch?v=4NNeksFtulA |
| 278 | Black Swan | film | unavailable | 4IoDtGr-5GY | https://www.youtube.com/watch?v=4IoDtGr-5GY |
| 260 | Cast Away | film | unavailable | CDPhHq77530 | https://www.youtube.com/watch?v=CDPhHq77530 |
| 212 | Contact | film | unavailable | 7OLgyZckPJc | https://www.youtube.com/watch?v=7OLgyZckPJc |
| 57 | Detroit: Become Human | oyun | age | 8a-EObAhYrg | https://www.youtube.com/watch?v=8a-EObAhYrg |
| 287 | Drive My Car | film | unavailable | ul0rNCs0ZVQ | https://www.youtube.com/watch?v=ul0rNCs0ZVQ |
| 266 | Dunkirk | film | unavailable | yb8hSeg8cNU | https://www.youtube.com/watch?v=yb8hSeg8cNU |
| 202 | E.T. the Extra-Terrestrial | film | unavailable | 8NtOYUIe5X0 | https://www.youtube.com/watch?v=8NtOYUIe5X0 |
| 208 | Edge of Tomorrow | film | unavailable | w3PJFznigng | https://www.youtube.com/watch?v=w3PJFznigng |
| 187 | Eternal Sunshine of the Spotless Mind | film | unavailable | EBA2CUZHSUY | https://www.youtube.com/watch?v=EBA2CUZHSUY |
| 190 | Everything Everywhere All at Once | film | unavailable | Do-CfOPfkUs | https://www.youtube.com/watch?v=Do-CfOPfkUs |
| 247 | Fargo | film | unavailable | CTbvPKg_eLU | https://www.youtube.com/watch?v=CTbvPKg_eLU |
| 256 | Fight Club | film | unavailable | oHlZeNj0Edw | https://www.youtube.com/watch?v=oHlZeNj0Edw |
| 211 | Gattaca | film | unavailable | giZ4oregUMw | https://www.youtube.com/watch?v=giZ4oregUMw |
| 219 | Good Will Hunting | film | unavailable | L5B9oxHWX9U | https://www.youtube.com/watch?v=L5B9oxHWX9U |
| 207 | Gravity | film | unavailable | WEw3j7jWtm0 | https://www.youtube.com/watch?v=WEw3j7jWtm0 |
| 387 | Gravity Falls | dizi | unavailable | yfUDIPUETUg | https://www.youtube.com/watch?v=yfUDIPUETUg |
| 494 | Green Hell | oyun | age | fvXKRzTf_V4 | https://www.youtube.com/watch?v=fvXKRzTf_V4 |
| 29 | Her | film | unavailable | JVS9Q3_oJ9c | https://www.youtube.com/watch?v=JVS9Q3_oJ9c |
| 508 | Human: Fall Flat | oyun | unavailable | tOk4z8VNqHU | https://www.youtube.com/watch?v=tOk4z8VNqHU |
| 19 | Inception | film | unavailable | bewVnEugEqE | https://www.youtube.com/watch?v=bewVnEugEqE |
| 193 | Inside Out | film | unavailable | seMwpP0yeu4 | https://www.youtube.com/watch?v=seMwpP0yeu4 |
| 17 | Interstellar | film | unavailable | F6TU69adAzE | https://www.youtube.com/watch?v=F6TU69adAzE |
| 233 | Jojo Rabbit | film | unavailable | hETB0WX3dM8 | https://www.youtube.com/watch?v=hETB0WX3dM8 |
| 203 | Jurassic Park | film | unavailable | bGcVMSdGPFE | https://www.youtube.com/watch?v=bGcVMSdGPFE |
| 27 | Knives Out | film | unavailable | xiuxF2ubRBM | https://www.youtube.com/watch?v=xiuxF2ubRBM |
| 261 | Life of Pi | film | unavailable | tKw0N6g9jp4 | https://www.youtube.com/watch?v=tKw0N6g9jp4 |
| 229 | Lost in Translation | film | unavailable | Tvhg97D-jvo | https://www.youtube.com/watch?v=Tvhg97D-jvo |
| 210 | Minority Report | film | unavailable | bpn8oGwXdZI | https://www.youtube.com/watch?v=bpn8oGwXdZI |
| 246 | No Country for Old Men | film | unavailable | zk8mWRcF-GA | https://www.youtube.com/watch?v=zk8mWRcF-GA |
| 506 | Overcooked! 2 | oyun | unavailable | uKLb8D36YKk | https://www.youtube.com/watch?v=uKLb8D36YKk |
| 22 | Parasite | film | unavailable | oiF1dHVcqM8 | https://www.youtube.com/watch?v=oiF1dHVcqM8 |
| 484 | RimWorld | oyun | age | 1wlXzkMjXRg | https://www.youtube.com/watch?v=1wlXzkMjXRg |
| 268 | Saving Private Ryan | film | unavailable | _TDNs9Sn3BE | https://www.youtube.com/watch?v=_TDNs9Sn3BE |
| 249 | Se7en | film | unavailable | LcPGbwvKNgY | https://www.youtube.com/watch?v=LcPGbwvKNgY |
| 286 | Shoplifters | film | unavailable | U0QrJ5xHl54 | https://www.youtube.com/watch?v=U0QrJ5xHl54 |
| 251 | Shutter Island | film | geo | wd6LnQm9HPo | https://www.youtube.com/watch?v=wd6LnQm9HPo |
| 20 | Spirited Away | film | unavailable | NlVXKRdcP2E | https://www.youtube.com/watch?v=NlVXKRdcP2E |
| 242 | The Departed | film | unavailable | 9qhx9KDfy00 | https://www.youtube.com/watch?v=9qhx9KDfy00 |
| 204 | The Fifth Element | film | unavailable | Xhgl_-7rYho | https://www.youtube.com/watch?v=Xhgl_-7rYho |
| 239 | The Godfather | film | unavailable | mJLWydHPkMw | https://www.youtube.com/watch?v=mJLWydHPkMw |
| 240 | The Godfather Part II | film | unavailable | BZJ9_hcDM2c | https://www.youtube.com/watch?v=BZJ9_hcDM2c |
| 217 | The Green Mile | film | unavailable | WKKiIRbwLQY | https://www.youtube.com/watch?v=WKKiIRbwLQY |
| 274 | The Holdovers | film | unavailable | YTLQW_Ic5K4 | https://www.youtube.com/watch?v=YTLQW_Ic5K4 |
| 54 | The Last of Us Part I | oyun | age | WxjeV10H1F0 | https://www.youtube.com/watch?v=WxjeV10H1F0 |
| 295 | The Lighthouse | film | unavailable | aDyxvmHjCok | https://www.youtube.com/watch?v=aDyxvmHjCok |
| 280 | The Lobster | film | unavailable | Zpkekh50sHE | https://www.youtube.com/watch?v=Zpkekh50sHE |
| 26 | The Lord of the Rings: The Fellowship of the Ring | film | unavailable | ct8VQ7sNhlQ | https://www.youtube.com/watch?v=ct8VQ7sNhlQ |
| 191 | The Martian | film | unavailable | TeZDLAaDYos | https://www.youtube.com/watch?v=TeZDLAaDYos |
| 23 | The Matrix | film | unavailable | _XrKhqC5rQQ | https://www.youtube.com/watch?v=_XrKhqC5rQQ |
| 228 | The Notebook | film | unavailable | gS5zxF7E6L8 | https://www.youtube.com/watch?v=gS5zxF7E6L8 |
| 262 | The Pursuit of Happyness | film | unavailable | SIZKoak6gp8 | https://www.youtube.com/watch?v=SIZKoak6gp8 |
| 259 | The Revenant | film | unavailable | bKWv056LqZs | https://www.youtube.com/watch?v=bKWv056LqZs |
| 195 | The Shawshank Redemption | film | unavailable | ZWXKyDK8eZE | https://www.youtube.com/watch?v=ZWXKyDK8eZE |
| 30 | The Truman Show | film | unavailable | LFTz6_lqWhg | https://www.youtube.com/watch?v=LFTz6_lqWhg |
| 495 | This War of Mine | oyun | age | FHzW6ZtN3Q8 | https://www.youtube.com/watch?v=FHzW6ZtN3Q8 |
| 433 | VA-11 Hall-A | oyun | age | SiZ5TMm1DJk | https://www.youtube.com/watch?v=SiZ5TMm1DJk |

## Calisan ornekler

| ID | Eser | Kategori | Video ID |
| --- | --- | --- | --- |
| 385 | Adventure Time | dizi | OEznILDuGj4 |
| 337 | All of Us Are Dead | dizi | IN5TD4VRcSM |
| 331 | Altered Carbon | dizi | HmDxxoFslzs |
| 257 | American Beauty | film | XCxzXblZyfQ |
| 24 | Amélie | film | Py7cDXQae2U |
| 304 | Andor | dizi | cKOegEuCcfw |
| 269 | Apocalypse Now | film | FTjG-Aux_yQ |
| 360 | Barry | dizi | T2nSqBNk538 |

## Dogrulanamayanlar (tekrar denenmeli)

YouTube, tarama ortasinda (yaklasik 200 istekten sonra) "Sign in to confirm you're not a bot" dogrulamasi istedi.
Erisim korumasi asilmadi; bu kayitlar `blocked` olarak isaretlendi. Tekrar denemek icin:

```
python docs/tools/audit_trailers.py --api http://127.0.0.1:8000/api/contents \
  --out docs/audits/trailer-audit-<tarih> --workers 1 --ids <video-id ...>
```

## Sinirlamalar

- `playable_in_embed` YouTube oynatici yanitindan gelir; embed yasagi ve yas siniri icin kanit kabul edildi.
- Bolge engeli, istenen formatlar cozulurken gerçek akis asamasinda yakalanir (yalnizca HTTP 200/oEmbed sayilmadi).
- Ayni video birden fazla eserde kullanilabiliyor; ozet hem benzersiz video hem kayit bazinda verilir.
- `deleted` yalnizca acik kaldirma/hesap kapatma mesaji varsa kullanilir; generic "not available" `unavailable` (sebep belirsiz) sayilir.
- "Kesin bozuk" ifadesi burada yalnizca "URL bu baglamda oynatilamiyor" anlamindadir; icerigin silindigi iddia edilmez.
