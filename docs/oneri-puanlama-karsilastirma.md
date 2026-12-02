# Öneri puanlaması karşılaştırması

500 eserlik katalog, misafir kullanıcı, Benzer modu. İlk beş sonuç. Bu örnekler editoryal inceleme içindir; kullanıcı memnuniyeti ölçümü değildir.

| Kaynak → hedef | Önce | Sonra |
|---|---|---|
| Dune → film | 2001: A Space Odyssey; Alien; Aliens; Blade Runner; Blade Runner 2049 | Interstellar; The Lord of the Rings: The Fellowship of the Ring; Blade Runner 2049; The Matrix; 2001: A Space Odyssey |
| Arrival → oyun | Firewatch; Outer Wilds; Oxenfree; Oxenfree II: Lost Signals; Chants of Sennaar | Firewatch; Oxenfree; Oxenfree II: Lost Signals; Outer Wilds; Chants of Sennaar |
| Dark → kitap | Solaris; Ejderha Dövmeli Kız; Leviathan Uyanıyor; Üç Cisim Problemi; Harry Potter ve Azkaban Tutsağı | Solaris; Ejderha Dövmeli Kız; Leviathan Uyanıyor; Üç Cisim Problemi; Harry Potter ve Azkaban Tutsağı |
| Stardew Valley → dizi | Parks and Recreation; Ted Lasso; The Bear; Adventure Time; Brooklyn Nine-Nine | Ted Lasso; Parks and Recreation; The Bear; Schitt's Creek; The Marvelous Mrs. Maisel |
| The Lighthouse → film | The Wailing; Us; Get Out; Shutter Island; Apocalypse Now | The Wailing; Us; Get Out; Shutter Island; Train to Busan |
| Küçük Prens → oyun | A Short Hike; Story of Seasons: Pioneers of Olive Town; Unravel Two; Valheim; Journey | A Short Hike; Story of Seasons: Pioneers of Olive Town; Unravel Two; Valheim; Journey |
| Severance → dizi | The OA; Counterpart; Sense8; 12 Monkeys; Altered Carbon | The OA; Sense8; Counterpart; Stranger Things; Andor |
| Outer Wilds → kitap | Robinson Crusoe; Simyacı; Define Adası; Denizler Altında Yirmi Bin Fersah; Seksen Günde Devrialem | Simyacı; Robinson Crusoe; Define Adası; Denizler Altında Yirmi Bin Fersah; Seksen Günde Devrialem |
| Dune → kitap | Vakıf; Hyperion; Çöl Gezegeni Mesihi; Leviathan Uyanıyor; Mülksüzler | Vakıf; Hyperion; Çöl Gezegeni Mesihi; Leviathan Uyanıyor; Mülksüzler |
| Arrival → film | Contact; Alien; Inception; Blade Runner; Blade Runner 2049 | Contact; Inception; Alien; Blade Runner 2049; Interstellar |
| Dark → dizi | Fringe; 12 Monkeys; Orphan Black; Westworld; Devs | Fringe; Devs; The OA; Westworld; 12 Monkeys |
| Stardew Valley → oyun | Animal Crossing: New Horizons; My Time at Portia; Spiritfarer; Coral Island; Harvest Moon: Friends of Mineral Town | Animal Crossing: New Horizons; My Time at Portia; Spiritfarer; Slime Rancher; Potion Permit |

## Değişiklik ve değerlendirme

- Tür, tema ve atmosfer için ayrı belge sıklığı hesaplanır. Nadir ortak etiketlerin katkısı 1–2,5 arasında sınırlandırılır.
- Beş etiketten sonra toplam eşleşme puanına karekök uzunluk düzeltmesi uygulanır; çok sayıda etiket sırf sayısıyla avantaj sağlamaz.
- Yinelenen etiketler bir kez sayılır. Gerekçede aynı sözcük iki kez gösterilmez.
- Kullanıcı tercihleri, beğenmeme filtresi, hesap hafızası ve kategori ayrımı korunur.

Stardew Valley → dizi sonuçlarında sakin/topluluk odaklı seçenekler daha görünür; Dark → dizi sonuçlarında Devs yükseliyor. Arrival → oyun sonuçları gizem ve iletişim yönünden makul. Dune → film sonuçları epik atmosferi öne çıkarırken Yüzüklerin Efendisi gibi bilimkurgu olmayan bir eser de üst sıraya çıkabiliyor: kategoriler arası tema önerisi olarak savunulabilir, ancak salt tür benzerliği beklentisini karşılamaz.

Outer Wilds → kitap sonuçları hâlâ zayıf: macera/keşif ağırlığı bilimkurgu ve zaman döngüsü boyutunu temsil etmiyor. Dark → kitap listesinde polisiye ve Harry Potter gibi kısmi eşleşmeler var. Sonraki aşama, bu eserlerin ve adayların eksik/çok genel etiketlerini kaynaklı editoryal incelemeyle düzeltmektir. Bu sonuçlar tüm önerilerin iyi olduğunu veya kullanıcı memnuniyetinin arttığını kanıtlamaz.

## Doğrulama

60 backend testi, Ruff, 10 frontend testi, ESLint/TypeScript ve üretim derlemesi geçti. Mevcut 12 kaynak/hedef kalite senaryosu korundu. Ek testler nadir etiket önceliğini, çok etiket avantajını, yinelenen etiketleri ve ilgisiz adayların yenilik/beğeni bonusuyla önerilmemesini denetler.
