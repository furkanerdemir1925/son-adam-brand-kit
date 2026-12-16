# son adam

![Çimin üstüne boyalı Bir kişi eksik yazısı, boş halka ve bekleyen futbolcular](assets/kart.jpg)

[Canlı sayfa](https://furkanerdemir1925.github.io/son-adam-brand-kit/) · [Maçlar](https://furkanerdemir1925.github.io/son-adam-brand-kit/#maclar)

Halı saha maçında eksik kalan oyuncuyu bulan uygulama için konsept marka. Kişiler, sahalar ve fiyatlar uydurmadır.

**Fikir:** "1 eksik var, gelen?" Cümlenin noktası boş bir halka. "Ben gelirim"e basınca son adam koşup oraya giriyor.

- `index.html`: tek sayfa, iki görünüm. Hero ve aynı sahanın üstüne açılan maçlar (`#maclar`). Halkaya ya da "Ben gelirim" butonuna bas.
- `site.css`, `site.js`: sayfanın düzeni, kamera geçişi ve etkileşimi.
- `tokens.css`: renk, yazı ve kadro bileşeni.
- `post/`: paylaşım görseli.
- `blender/`: 3D sahne (`sahne.py`), forma çeşitleri (`forma.py`), boya maskesi (`mask.html`), video çekimi (`video.mjs`).

Yazı tipi Google Sans Flex, Google Fonts'tan yüklenir (SIL Open Font License).

Oyuncu modelleri ve hareketleri [Microsoft Rocketbox](https://github.com/microsoft/Microsoft-Rocketbox) kütüphanesinden (MIT). Model dosyaları bu depoda yok; render almak için indirip `INSAN` ortam değişkeniyle klasörü göstermek gerekiyor.
