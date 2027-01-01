"""Sayfa dizgisi: sayı verisinden HTML üretir. Veriden gelen her metin html.escape'ten geçer."""
import json
import re
from hashlib import md5
from html import escape as ham
from pathlib import Path
from urllib.parse import quote

AYLAR = "Ocak Şubat Mart Nisan Mayıs Haziran Temmuz Ağustos Eylül Ekim Kasım Aralık".split()
GUNLER = "Pazartesi Salı Çarşamba Perşembe Cuma Cumartesi Pazar".split()

def surum(ad):
    """Dosya değişince adresi de değişir; okurun tarayıcısı eski biçimi kullanmaz."""
    return f"{ad}?v={md5((Path(__file__).parent.parent / 'sablon' / ad).read_bytes()).hexdigest()[:8]}"


def e(metin):
    """Okura görünen metin: HTML'den arındırır, kesme işaretini dizgi biçimine çevirir."""
    return ham(re.sub(r"(?<=\w)'(?=\w)", "\u2019", str(metin)))


KUZGUN = """<svg class="kuzgun" viewBox="0 0 200 190" role="img" aria-label="Gagasında mektup taşıyan kuzgun">
<g class="mektup"><path d="M4 66 40 60 45 84 9 90Z" fill="var(--kagit)" stroke="currentColor" stroke-width="2.5"/><path d="m4 66 23 10L40 60" fill="none" stroke="currentColor" stroke-width="2"/></g>
<path fill="currentColor" d="M60 47C68 29 92 23 108 34c13 9 18 24 32 41 21 25 38 51 54 89l-20-10 5 21-19-17-1 21-16-23c-17 3-38 1-53-13C73 126 69 103 70 84c-1-6-6-12-13-16-11 1-22 0-33-4 9-9 21-15 36-17Z"/>
<g fill="none" stroke="var(--kagit)" stroke-linecap="round"><path stroke-width="1.6" d="M26 63c12-3 22-3 32 1"/><path stroke-width="2" d="M96 78c10 30 32 54 66 72M106 74c12 28 32 48 60 68M117 74c10 20 26 36 46 54M90 92c8 24 24 42 48 56"/><path stroke-width="1.5" d="m76 76 4 8m2-12 4 9m3-13 5 9m-19 12 4 9m5-12 3 9"/></g>
<circle class="goz" cx="80" cy="47" r="4.2" fill="var(--kagit)"/><circle cx="79" cy="47" r="1.7" fill="currentColor"/>
<path fill="none" stroke="currentColor" stroke-width="4" stroke-linecap="round" d="M112 152v24m-9 6 9-6 10 6M128 153v22m-8 7 8-7 11 6"/><path stroke="currentColor" stroke-width="3" d="M62 184h112"/></svg>"""

SIMGE = {
    "gunes": '<circle cx="32" cy="32" r="11"/><g class="don"><path d="M32 6v9M32 49v9M6 32h9M49 32h9M14 14l6 6M44 44l6 6M50 14l-6 6M20 44l-6 6"/></g>',
    "parcali": '<g class="don" style="transform-origin:24px 24px"><path d="M24 6v6M6 24h6M11 11l4 4M37 11l-4 4M11 37l4-4"/></g><circle cx="24" cy="24" r="8"/><path class="sal" fill="var(--kagit)" d="M20 50a9 9 0 0 1 1-18 13 13 0 0 1 25 1 9 9 0 0 1 2 17Z"/>',
    "bulut": '<path class="sal" d="M16 46a10 10 0 0 1 1-20 15 15 0 0 1 29 1 10 10 0 0 1 2 19Z"/><path class="sal" d="M20 38h22M24 42h14M26 34h14"/>',
    "sis": '<path class="sal" d="M8 22h40M16 30h42M6 38h36M18 46h38"/>',
    "yagmur": '<path class="sal" d="M16 36a9 9 0 0 1 1-18 14 14 0 0 1 27 1 9 9 0 0 1 2 17Z"/><g class="yag"><path d="m20 42-4 10M32 42l-4 10M44 42l-4 10"/></g>',
    "kar": '<path class="sal" d="M16 36a9 9 0 0 1 1-18 14 14 0 0 1 27 1 9 9 0 0 1 2 17Z"/><g class="yag"><path d="M18 46h6M21 43v6M31 50h6M34 47v6M43 45h6M46 42v6"/></g>',
    "firtina": '<path class="sal" d="M16 34a9 9 0 0 1 1-18 14 14 0 0 1 27 1 9 9 0 0 1 2 17Z"/><path class="simsek" fill="currentColor" d="m34 36-10 12h7l-4 12 12-15h-7Z"/>',
}


def tarih_yaz(gun, hafta=True):
    from datetime import date
    t = date.fromisoformat(gun)
    return f"{t.day} {AYLAR[t.month - 1]} {t.year}" + (f", {GUNLER[t.weekday()]}" if hafta else "")


def govde(baslik, aciklama, kok, icerik, sinif=""):
    return f"""<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(baslik)}</title>
<meta name="description" content="{e(aciklama)}">
<meta property="og:title" content="{e(baslik)}">
<meta property="og:description" content="{e(aciklama)}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Abril+Fatface&family=Grenze+Gotisch:wght@800&family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,600;1,6..72,400&family=Old+Standard+TT:ital,wght@0,400;0,700;1,400&display=swap">
<link rel="stylesheet" href="{kok}{surum("stil.css")}">
</head>
<body class="{sinif}">
{icerik}
<script src="{kok}{surum("betik.js")}"></script>
</body>
</html>
"""


def kunye_basligi(ust_sol, ust_sag, kok, etiket="h1"):
    return f"""<header class="logo">
<{etiket} class="ad"><a href="{kok or './'}"><span>Kuzgun</span>{KUZGUN}<span>Postası</span></a></{etiket}>
<div class="serit"><span>{ust_sol}</span><span class="orta">Her sabah saat yedide, gerçek haberler</span><span>{ust_sag}</span></div>
</header>"""


def foto(h, kok, buyuk=False, hemen=False):
    f = h.get("foto")
    if not f or h.get("kaldirildi"):
        return ""
    k = f.get("kirp", [0, 0, 1, 1])
    adres = f"{kok}foto/{ham(f['dosya'])}"
    kunye = f"{e(f['etiket'])}. "
    if buyuk:
        kunye += f'Fotoğraf: <a href="{ham(f["sayfa"])}">{e(f["sahip"])}</a>, {e(f["lisans"])}. Siyah beyaza çevrildi, kontrastı artırıldı, hareket eklendi.'
    return (f'<figure><div class="canli" data-hareket="{ham(json.dumps(f["hareket"]))}" data-kirp="{ham(json.dumps(k))}">'
            f'<img src="{adres}" alt="{e(f["alt"])}"{"" if hemen else " loading=lazy"}></div><figcaption>{kunye}</figcaption></figure>')


def duzeltme(h):
    d = h.get("duzeltme")
    return f'<p class="duzeltme"><b>Düzeltme, {tarih_yaz(d["tarih"], False)}:</b> {e(d["not"])}</p>' if d else ""


def on_haber(h, i, kok, seviye="h2"):
    if h.get("kaldirildi"):
        return f'<article class="haber b{i % 5}"><{seviye}>{e(h["baslik"])}</{seviye}>{duzeltme(h)}</article>'
    yer = f'<b class="yer">{e(h["yer"])}.</b> ' if h.get("yer") else ""
    devam = "Kaynakları gör" if i == 0 else "Devamını oku"
    paragraflar = h["metin"] if i == 0 else h["metin"][:1]
    metin = "".join(f"<p>{yer if n == 0 else ''}{e(p)}</p>" for n, p in enumerate(paragraflar))
    return f"""<article class="haber b{i % 5}">
<div class="ust"><p class="bolum">{e(h["bolum"])}</p>
<{seviye}><a href="#haber-{ham(h["id"])}">{e(h["baslik"])}</a></{seviye}>
{foto(h, kok, hemen=i < 2)}</div>
<p class="spot">{e(h["ozet"])}</p>{duzeltme(h)}
<div class="metin">{metin}</div>
<a class="devam" href="#haber-{ham(h["id"])}" aria-label="{devam}: {e(h["baslik"])}">{devam}</a>
</article>"""


def tam_haber(h, kok, yay, eposta):
    if h.get("kaldirildi"):
        return ""
    kaynak = "".join(f'<li><a href="{ham(k["url"])}" rel="noopener">{e(yay[k["yayin"]]["ad"])}</a>: {e(k["baslik"])}</li>' for k in h["kaynaklar"])
    hata = f'<p class="hata"><a href="mailto:{ham(eposta)}?subject=Hata%20bildirimi">Bu haberde hata mı var? Bildir</a></p>' if eposta else ""
    yer = f'<b class="yer">{e(h["yer"])}.</b> ' if h.get("yer") else ""
    metin = "".join(f"<p>{yer if n == 0 else ''}{e(p)}</p>" for n, p in enumerate(h["metin"]))
    return f"""<dialog id="haber-{ham(h["id"])}" aria-labelledby="b-{ham(h["id"])}">
<a class="kapat" href="#" aria-label="Haberi kapat">Kapat</a>
<p class="bolum">{e(h["bolum"])}</p><h2 id="b-{ham(h["id"])}">{e(h["baslik"])}</h2>
<p class="spot">{e(h["ozet"])}</p>{duzeltme(h)}
{foto(h, kok, True)}
<div class="metin">{metin}</div>
<h3>Kaynaklar</h3><ul>{kaynak}</ul>{hata}
</dialog>"""


def hava_kutusu(s):
    if not s.get("hava"):
        return ""
    sira = "".join(f'<li><svg viewBox="0 0 64 64" aria-hidden="true">{SIMGE.get(h["simge"], SIMGE["bulut"])}</svg>'
                   f'<b>{e(h["sehir"])}</b><span>{e(h["durum"])}</span><strong>{h["en_yuksek"]}° <small>{h["en_dusuk"]}°</small></strong></li>' for h in s["hava"])
    k = s.get("hava_kaynagi") or {"ad": "Open-Meteo", "url": "https://open-meteo.com/"}
    return f'<section class="hava" aria-labelledby="hava"><h2 id="hava">Bugün gökyüzü</h2><ul>{sira}</ul><p class="kucuk">Gündüz en yüksek, gece en düşük. Veri: <a href="{e(k["url"])}">{e(k["ad"])}</a></p></section>'


def kelime_kutusu(s):
    k = s.get("kelime")
    if not k:
        return ""
    tur = ", ".join(x for x in (k["tur"], k.get("koken")) if x)
    return f"""<section class="kelime" aria-labelledby="kelime"><h2 id="kelime">Günün kelimesi</h2>
<p class="soz">{e(k["soz"])}</p><p class="tur">{e(tur)}</p><p>{e(k["anlam"])}</p><p class="ornek">“{e(k["ornek"])}”</p>
<p class="kucuk">Kaynak: <a href="https://sozluk.gov.tr/?ara={quote(k["soz"])}" rel="noopener">TDK Güncel Türkçe Sözlük</a></p></section>"""


def altlik(ay, kok):
    eposta = f' Hata bildirimi: <a href="mailto:{ham(ay["hata_eposta"])}">{ham(ay["hata_eposta"])}</a>.' if ay.get("hata_eposta") else ""
    sayac = f'<script data-goatcounter="https://{ham(ay["goatcounter"])}.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>' if ay.get("goatcounter") else ""
    return f"""<footer><p><b>Bu gazete yapay zekâ ile otomatik hazırlanıyor.</b> Her haber en az iki bağımsız kaynaktan derlenir ve özgün cümlelerle yazılır, yayından önce insan denetiminden geçmez. Önemli kararlar için kaynak bağlantılarına bakın.{eposta}</p>
<p>Fotoğraflar serbest lisanslı arşiv kareleridir. Siyah beyaza çevrilir, kontrastları artırılır. Sis, kar, su ve ışık hareketleri sonradan eklenir.</p>
<nav><a href="{kok}arsiv.html">Geçmiş sayılar</a><button type="button" id="hareket" hidden>Hareketi durdur</button></nav></footer>{sayac}"""


def sayfa(s, no, ay, yay, komsu, kok):
    h = s["haberler"]
    eski = f'<a href="{kok}sayi/{komsu[0]}/">Önceki sayı</a>' if komsu[0] else f'<a href="{kok}arsiv.html">Geçmiş sayılar</a>'
    yeni = f' <a href="{kok}sayi/{komsu[1]}/">Sonraki sayı</a>' if komsu[1] else ""
    yan = (on_haber(h[1], 1, kok) if len(h) > 1 else "") + kelime_kutusu(s) + hava_kutusu(s)
    kalan = "".join(on_haber(x, i, kok) for i, x in enumerate(h[2:], 2))
    icerik = f"""{kunye_basligi(f"Sayı {no} · {tarih_yaz(s['tarih'])}", eski + yeni, kok)}
<p id="gecikme" data-tarih="{s['tarih']}" data-son="{'0' if kok else '1'}" hidden>Bugünkü baskı henüz çıkmadı. Okuduğunuz sayı: {tarih_yaz(s['tarih'])}.</p>
<main>
<div class="manset{'' if yan else ' tek'}">{on_haber(h[0], 0, kok)}{f'<div class="yan">{yan}</div>' if yan else ''}</div>
{f'<div class="sutunlar">{kalan}</div>' if kalan else ''}
</main>
{altlik(ay, kok)}
{''.join(tam_haber(x, kok, yay, ay.get('hata_eposta')) for x in h)}"""
    return govde(f"Kuzgun Postası, {tarih_yaz(s['tarih'], False)}", f"{h[0]['baslik']}. {h[0]['ozet']}", kok, icerik)


def arsiv(sayilar, ay):
    sira = "".join(f'<li><a href="sayi/{s["tarih"]}/"><b>Sayı {n}</b> {tarih_yaz(s["tarih"])}</a><span>{e(s["haberler"][0]["baslik"])}</span></li>'
                   for n, s in reversed(list(enumerate(sayilar, 1))))
    icerik = f'{kunye_basligi("Geçmiş sayılar", "<a href=./>Son sayı</a>", "", "p")}<main class="arsiv"><h1>Geçmiş sayılar</h1><ul>{sira}</ul></main>{altlik(ay, "")}'
    return govde("Kuzgun Postası arşivi", "Kuzgun Postası'nın bütün sayıları.", "", icerik)
