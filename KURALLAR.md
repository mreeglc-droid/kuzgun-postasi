# Yayın kuralları

Sayıyı yayından önce okuyan bir insan yok. Bir haberin kurala uyduğundan emin değilsen haberi çıkar.

## Seçim
- Türkiye ve dünyadan günün 8-12 haberi. En önemli haber ilk sırada durur. En az bir bilim, bir kültür ya da spor haberi olsun.
- Az haber geçerse kaç haber varsa o kadarı yayınlanır. Hiç haber geçmezse sayı dosyası oluşturma, bir şey gönderme.
- Her haber `kaynaklar.json` listesinden, `grup` değeri farklı en az iki yayında geçmeli. İki metni de `oku` komutuyla açıp oku; yalnızca başlığa bakarak yazma. Metni açılmayan yayın, RSS özeti ana bilgiyi doğruluyorsa ek kaynak olabilir.
- İki yayın aynı ajans metnini basmışsa bağımsız sayılmaz. Bir kaynak daha ara.
- Türkiye siyaseti, hükümet, seçim, yargı ve savunma haberlerinde `"turkiye_siyaset": true` yaz; iki kaynağın `kume` değeri de farklı olmalı.

## Yayınlanmayacaklar
- Adı geçen ya da kimliği anlaşılan bir kişiye yöneltilen suçlama, soruşturma, dava, gözaltı haberleri.
- İntihar, cinsel şiddet, tek tek kişilerin öldürüldüğü adli olaylar.
- Çocukların mağdur, zanlı ya da haberin öznesi olduğu olaylar.
- Söylenti, isimsiz kaynağa dayanan iddia, sağlık ve yatırım tavsiyesi.

## Yazım
- Düz haber dili. Büyü göndermesi, espri, abartı, yorum, öğüt yok.
- 120-180 kelime, 3-4 paragraf. Bütün cümleler özgün olmalı. Kaynak metinden cümle çevirme ya da kopyalama.
- Her bilgi okuduğun metinlerden birinde bulunmalı. Kendi çıkarımını ekleme.
- Kaynaklar çelişiyorsa bunu yaz ve hangi sayının hangi yayından geldiğini belirt. Doğrulanmamış iddiayı söyleyenin adıyla ver.
- "bugün", "dün" sayının tarihine göre yazılır. Metin gün içinde eskiyecekse gün adı kullan.
- Haberin nereden bildirildiği kaynakta yoksa `yer` boş kalır.
- Uzun tire kullanma. Başlık 2-6 kelime, soru işaretsiz ve metnin söylediğinden fazlasını söylemez.

## Fotoğraf
- Yalnızca Wikimedia Commons'taki serbest lisanslı fotoğraflar. `indir` komutu lisansı denetler. İndirdiğin dosyayı Read ile aç ve konuya uyduğunu gör.
- Etikette ne olduğu, yılı ve "Arşiv fotoğrafı" yazar. Eski kare bugünün olayı gibi sunulmaz.
- Net ve ayrıntısı seçilen kareyi seç. Kısa kenarı 800 pikselin altındaki, bulanık ya da çok karanlık kareyi ancak daha iyisi yoksa kullan.
- Tanınan bir kişinin portresini, yaralı ya da ölü insan içeren kareyi kullanma. Uygun kare yoksa `"foto": null`.
- `hareket`: `sis`, `kar`, `isik`, `suzul` (0-1 arası güç) ve `dalga` (suyun başladığı yükseklik, 0 üst, 1 alt). Kar yalnızca kış karesinde kullanılır.
- `kirp`: [sol, üst, genişlik, yükseklik], 0-1 arası oran.

## Günün kelimesi
- `"kelime": {"soz": "arife", "tur": "isim", "koken": "Arapça ʿarefe", "anlam": "...", "ornek": "..."}`. `soz`, `tur` ve `koken` TDK Güncel Türkçe Sözlük kaydındaki gibi yazılır; kayıtta köken yoksa `koken` boş kalır.
- Güne ya da günün haberlerinden birine yakışan, okurun merak edeceği bir Türkçe sözlük kelimesi seç. Önceki sayılarda çıkmış kelimeyi, özel adı, argoyu ve acı bir haberi hafife alan kelimeyi seçme.
- Anlamı 5-30 kelimeyle kendi cümlenle yaz, sözlükten kopyalama. Sözlükte olmayan köken hikâyesi anlatma.
- Örnek kısa ve gündelik bir cümle olsun, haber bilgisi taşımasın.

## Düzeltme
- Hatalı haberde metni düzelt ve `"duzeltme": {"tarih": "YYYY-AA-GG", "not": "Neyin yanlış olduğu ve doğrusu"}` ekle.
- Kaldırılacak haberde `"kaldirildi": true` ve aynı notu yaz. Başlık suçlama içeriyorsa başlığı da değiştir.
- Sonra `python araclar/kuzgun.py uret` çalıştır.
