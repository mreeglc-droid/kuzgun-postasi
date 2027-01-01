"""Kuzgun Postası araçları. Yalnızca Python standart kitaplığı kullanır.

  python araclar/kuzgun.py topla [--saat 26]        RSS başlıklarını gecici/basliklar.json'a yazar, ekrana döker
  python araclar/kuzgun.py oku yayin "başlık parçası" [...]   Haber metinlerini gecici/metin/ altına indirir
  python araclar/kuzgun.py foto "arama" [...]       Wikimedia Commons'ta serbest lisanslı fotoğraf arar
  python araclar/kuzgun.py kategori "Ad" [...]      Aynı listeyi Commons kategorisinden verir (arama doluysa)
  python araclar/kuzgun.py indir "File:Ad.jpg" kisa-ad [1920]   Fotoğrafı docs/foto/ altına indirir, künyesini basar
  python araclar/kuzgun.py hava 2026-12-31          O günün hava tahminini sayı dosyasına ekler
  python araclar/kuzgun.py kelime arife [...]       Kelimenin TDK Güncel Türkçe Sözlük kaydını gösterir
  python araclar/kuzgun.py dogrula 2026-12-31       Kuralları denetler; geçmeyen haber varsa 1 ile çıkar
  python araclar/kuzgun.py uret                     Bütün sayıları docs/ altına dizer
"""
import concurrent.futures as cf
import html, json, re, sys, time, urllib.error, urllib.parse, urllib.request
import xml.etree.ElementTree as ET
from datetime import date, datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
GECICI, SAYILAR, DOCS = KOK / "gecici", KOK / "sayilar", KOK / "docs"
UA = {"User-Agent": "KuzgunPostasi/1.0 (RSS reader)"}
LISANS = re.compile(r"^(public domain|pd\b|cc0|cc[ -]by(-sa)?[ -]\d)", re.I)
HASSAS = re.compile(r"\b(intihar|istismar|tecavüz|cinsel saldırı|cinayet|zanlı|sanık|firari|şüpheli|gözaltı|tutuklan|tutuklu)", re.I)
AYLAR = "Ocak Şubat Mart Nisan Mayıs Haziran Temmuz Ağustos Eylül Ekim Kasım Aralık".split()
GUNLER = "Pazartesi Salı Çarşamba Perşembe Cuma Cumartesi Pazar".split()


def oku_json(yol):
    return json.loads(Path(yol).read_text(encoding="utf-8"))


def yaz(yol, icerik):
    yol = Path(yol)
    yol.parent.mkdir(parents=True, exist_ok=True)
    if not isinstance(icerik, str):
        icerik = json.dumps(icerik, ensure_ascii=False, indent=1)
    yol.write_text(icerik, encoding="utf-8", newline="\n")


def getir(url):
    url = urllib.parse.quote(url, safe=":/?&=%#+,;@~!$'()*")
    for deneme in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as y:
                return y.read()
        except urllib.error.HTTPError as h:
            bekle = h.headers.get("Retry-After", "")
            if h.code != 429 or deneme == 2:
                raise
            time.sleep(min(int(bekle) if bekle.isdigit() else 5 * (deneme + 1), 30))


def duz(metin):
    return re.sub(r"\s+", " ", html.unescape(re.sub("<[^>]+>", " ", metin or ""))).strip()


def zaman(metin):
    for f in (parsedate_to_datetime, lambda m: datetime.fromisoformat(m.replace("Z", "+00:00"))):
        try:
            z = f(metin)
            return z if z.tzinfo else z.replace(tzinfo=timezone.utc)
        except Exception:
            pass


def yayinlar():
    return {y["id"]: y for y in oku_json(KOK / "kaynaklar.json")["yayinlar"]}


# ---------------------------------------------------------------- toplama
def topla(saat=26):
    def cek(is_):
        kim, url = is_
        try:
            sonuc = []
            for oge in ET.fromstring(getir(url)).iter():
                if oge.tag.split("}")[-1] in ("item", "entry"):
                    a = {c.tag.split("}")[-1]: (c.text or c.get("href") or "").strip() for c in oge}
                    z = zaman(a.get("pubDate") or a.get("date") or a.get("updated") or "")
                    if z and datetime.now(timezone.utc) - z < timedelta(hours=saat):
                        sonuc.append({"yayin": kim, "baslik": duz(a.get("title")), "url": a.get("link", ""),
                                      "zaman": z.isoformat(), "ozet": duz(a.get("description") or a.get("summary"))[:500]})
            return kim, sonuc, ""
        except Exception as h:
            return kim, [], f"HATA {h!r}"[:110]

    isler = [(k, u) for k, y in yayinlar().items() for u in y["rss"]]
    hepsi = []
    with cf.ThreadPoolExecutor(10) as p:
        for kim, liste, hata in p.map(cek, isler):
            print(f"## {kim}: {len(liste)} {hata}")
            for h in liste:
                print("-", h["baslik"][:130])
            hepsi += liste
    yaz(GECICI / "basliklar.json", hepsi)


def oku(ciftler):
    basliklar = oku_json(GECICI / "basliklar.json")
    for kim, parca in zip(ciftler[::2], ciftler[1::2]):
        h = next((h for h in basliklar if h["yayin"] == kim and parca.lower() in h["baslik"].lower()), None)
        if not h:
            print(f"### {kim} | {parca}: BULUNAMADI\n")
            continue
        govde = ""
        try:
            ham = getir(h["url"]).decode("utf-8", "replace")
            ham = re.sub(r"(?s)<(script|style|noscript|nav|footer|aside)\b.*?</\1>", "", ham)
            govde = "\n".join(dict.fromkeys(m for m in map(duz, re.findall(r"(?s)<p[ >].*?</p>", ham)) if len(m) > 45))
        except Exception as hata:
            govde = f"(metin alınamadı: {hata}; yalnızca RSS özeti var)"
        metin = f"{h['baslik']}\n{h['url']}\n{h['zaman']}\nÖZET: {h['ozet']}\n\n{govde}"
        ad = re.sub(r"\W+", "-", f"{kim}-{h['baslik'][:50]}").strip("-")
        yaz(GECICI / "metin" / f"{ad}.txt", metin)
        print(f"### {kim} | {metin[:4500]}\n")


# ---------------------------------------------------------------- fotoğraf
def commons(**p):
    p = {"action": "query", "format": "json", "prop": "imageinfo", "iiprop": "url|size|mime|extmetadata", "iiurlwidth": "1280", **p}
    c = json.loads(getir("https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(p)))
    if "error" in c:
        raise RuntimeError(f"Commons: {c['error'].get('info')}")
    for s in sorted(c.get("query", {}).get("pages", {}).values(), key=lambda s: s.get("index", 0)):
        if s.get("imageinfo"):
            b = s["imageinfo"][0]
            e = {k: duz(str(v.get("value", ""))) for k, v in b["extmetadata"].items()}
            yield {"dosya": s["title"], "lisans": e.get("LicenseShortName", ""), "sahip": e.get("Artist", "")[:90],
                   "tarih": e.get("DateTimeOriginal", "")[:30], "aciklama": e.get("ImageDescription", "")[:160],
                   "sayfa": b["descriptionurl"], "url": b.get("thumburl") or b["url"], "olcu": f"{b['width']}x{b['height']}", "mime": b["mime"]}


def listele(basliklar, sorgu):
    for b in basliklar:
        print(f"=== {b}")
        try:
            for f in commons(**sorgu(b)):
                if LISANS.match(f["lisans"]) and f["mime"] == "image/jpeg":
                    print(f"{f['dosya']} | {f['lisans']} | {f['sahip']} | {f['tarih']} | {f['olcu']}\n    {f['aciklama']}")
        except Exception as h:
            print(f"HATA {h}")
        time.sleep(1)


def foto(*aramalar):
    listele(aramalar, lambda a: {"generator": "search", "gsrsearch": a + " filetype:bitmap", "gsrnamespace": "6", "gsrlimit": "12"})


def kategori(*adlar):
    """Arama servisi doluysa: kategori adıyla listeler, ör. 'Malecón, Havana'."""
    listele(adlar, lambda a: {"generator": "categorymembers", "gcmtitle": "Category:" + a, "gcmtype": "file", "gcmlimit": "40"})


def indir(dosya, kisa, en="1280"):
    f = next(commons(titles=dosya, iiurlwidth=en))
    if not LISANS.match(f["lisans"]):
        sys.exit(f"Lisans uygun değil: {f['lisans']}")
    hedef = DOCS / "foto" / f"{kisa}.jpg"
    hedef.parent.mkdir(parents=True, exist_ok=True)
    hedef.write_bytes(getir(f["url"]))
    print(json.dumps({"dosya": hedef.name, "alt": "", "etiket": "Arşiv fotoğrafı", "sahip": f["sahip"], "lisans": f["lisans"],
                      "sayfa": f["sayfa"], "hareket": "sis"}, ensure_ascii=False, indent=1))


# ---------------------------------------------------------------- hava
def open_meteo(gun, sehirler):
    q = urllib.parse.urlencode({"latitude": ",".join(str(s["enlem"]) for s in sehirler), "longitude": ",".join(str(s["boylam"]) for s in sehirler),
                                "daily": "weather_code,temperature_2m_max,temperature_2m_min", "timezone": "Europe/Istanbul",
                                "start_date": gun, "end_date": gun})
    def tur(k):
        for sinir, ad, simge in ((0, "Açık", "gunes"), (2, "Parçalı bulutlu", "parcali"), (3, "Kapalı", "bulut"), (48, "Sisli", "sis"),
                                 (67, "Yağmurlu", "yagmur"), (77, "Karlı", "kar"), (82, "Sağanak", "yagmur"), (86, "Kar sağanağı", "kar"), (99, "Fırtınalı", "firtina")):
            if k <= sinir:
                return ad, simge
    for d in json.loads(getir("https://api.open-meteo.com/v1/forecast?" + q)):
        g = d["daily"]
        yield *tur(g["weather_code"][0]), g["temperature_2m_max"][0], g["temperature_2m_min"][0]


def met_norway(gun, sehirler):
    """Yedek: Open-Meteo ortak bulut adreslerini geri çevirebiliyor. Tahmin o saatten başlar, bu yüzden yalnızca sabah kullanılır."""
    turler = (("thunder", "Fırtınalı", "firtina"), ("snowshowers", "Kar sağanağı", "kar"), ("snow", "Karlı", "kar"), ("sleet", "Sulu kar", "kar"),
              ("rainshowers", "Sağanak", "yagmur"), ("rain", "Yağmurlu", "yagmur"), ("fog", "Sisli", "sis"),
              ("partlycloudy", "Parçalı bulutlu", "parcali"), ("cloudy", "Kapalı", "bulut"), ("fair", "Az bulutlu", "parcali"), ("clearsky", "Açık", "gunes"))
    for a in sehirler:
        c = json.loads(getir(f"https://api.met.no/weatherapi/locationforecast/2.0/compact?lat={a['enlem']}&lon={a['boylam']}"))
        saatler = {}
        for t in c["properties"]["timeseries"]:
            z = zaman(t["time"]).astimezone(timezone(timedelta(hours=3)))
            if z.date().isoformat() == gun:
                saatler[z.hour] = t["data"]
        if 9 not in saatler:
            raise RuntimeError("MET Norway tahmini günün sabahını kapsamıyor")
        kod = saatler[9]["next_12_hours"]["summary"]["symbol_code"]
        isi = [d["instant"]["details"]["air_temperature"] for d in saatler.values()]
        yield *next((ad, simge) for parca, ad, simge in turler if parca in kod), max(isi), min(isi)


def hava(gun):
    sehirler, yol = oku_json(KOK / "ayarlar.json")["sehirler"], SAYILAR / f"{gun}.json"
    for ad, url, kaynak in (("Open-Meteo", "https://open-meteo.com/", open_meteo), ("MET Norway", "https://www.met.no/en", met_norway)):
        try:
            satirlar = list(kaynak(gun, sehirler))
            break
        except Exception as h:
            print(f"{ad}: HATA {h!r}"[:160])
    else:
        sys.exit("Hava tahmini alınamadı")
    s = oku_json(yol)
    s["hava"] = [{"sehir": a["ad"], "durum": durum, "simge": simge, "en_yuksek": round(ust), "en_dusuk": round(alt)}
                 for a, (durum, simge, ust, alt) in zip(sehirler, satirlar)]
    s["hava_kaynagi"] = {"ad": ad, "url": url}
    yaz(yol, s)
    for h in s["hava"] + [s["hava_kaynagi"]]:
        print(h)


# ---------------------------------------------------------------- günün kelimesi
def tdk(soz):
    c = json.loads(getir("https://sozluk.gov.tr/gts?ara=" + urllib.parse.quote(soz)))
    if not isinstance(c, list):
        return []
    return [{"madde": m["madde"], "koken": m.get("lisan") or "",
             "tur": sorted({o["tam_adi"] for a in m["anlamlarListe"] for o in a.get("ozelliklerListe", [])}),
             "anlam": [duz(a["anlam"]) for a in m["anlamlarListe"]]} for m in c]


def kelime(*sozler):
    for soz in sozler:
        print(f"=== {soz}")
        for m in tdk(soz) or ["TDK sözlüğünde yok"]:
            print(m)


def kelime_denetle(k, gun):
    if any(not k.get(a) for a in ("soz", "tur", "anlam", "ornek")):
        return ["soz, tur, anlam ya da ornek eksik"]
    hatalar = [f"{p.stem} sayısında da çıkmış" for p in SAYILAR.glob("*.json")
               if p.stem != gun and kelimeler((oku_json(p).get("kelime") or {}).get("soz", "")) == kelimeler(k["soz"])]
    try:
        kayit = [m for m in tdk(k["soz"]) if m["madde"] == k["soz"]]
    except Exception as h:
        return hatalar + [f"TDK sözlüğüne ulaşılamadı ({h}); kelimeyi çıkar"]
    if not kayit:
        return hatalar + ["TDK sözlüğünde bu yazımla yok"]
    if k["tur"] not in {t for m in kayit for t in m["tur"]}:
        hatalar.append(f"tür TDK kaydıyla uyuşmuyor: {[m['tur'] for m in kayit]}")
    if k.get("koken") and k["koken"] not in {m["koken"] for m in kayit}:
        hatalar.append(f"köken TDK kaydıyla uyuşmuyor: {[m['koken'] for m in kayit]}")
    a = kelimeler(k["anlam"])
    if not 5 <= len(a) <= 30:
        hatalar.append(f"anlam {len(a)} kelime (5-30 olmalı)")
    sozluk = " " + " ".join(kelimeler(" | ".join(x for m in kayit for x in m["anlam"]))) + " "
    if any(" " + " ".join(a[i:i + 5]) + " " in sozluk for i in range(len(a) - 4)):
        hatalar.append("anlam sözlükten kopyalanmış, kendi cümlenle yaz")
    v = HASSAS.search(" ".join((k["soz"], k["anlam"], k["ornek"])))
    if v:
        hatalar.append(f"hassas konu sözcüğü: {v.group(0)}")
    return hatalar


# ---------------------------------------------------------------- denetim
def kelimeler(m):
    return re.findall(r"\w+", m.replace("İ", "i").lower())


def dogrula(gun):
    yay, s, hatalar = yayinlar(), oku_json(SAYILAR / f"{gun}.json"), []
    kaynak_metin = {p.stem: " " + " ".join(kelimeler(p.read_text(encoding="utf-8"))) + " " for p in (GECICI / "metin").glob("*.txt")}
    if s["tarih"] != gun:
        hatalar.append("tarih dosya adıyla uyuşmuyor")
    for h in s["haberler"]:
        if h.get("kaldirildi"):
            continue
        def ekle(m, h=h):
            hatalar.append(f"{h['id']}: {m}")
        metin = "\n".join(h["metin"])
        bilinmeyen = [k["yayin"] for k in h["kaynaklar"] if k["yayin"] not in yay]
        if bilinmeyen:
            ekle(f"listede olmayan yayın {bilinmeyen}")
            continue
        if len({yay[k["yayin"]]["grup"] for k in h["kaynaklar"]}) < 2:
            ekle("iki bağımsız kaynak yok")
        if h.get("turkiye_siyaset") and len({yay[k["yayin"]]["kume"] for k in h["kaynaklar"]}) < 2:
            ekle("Türkiye siyaseti: kaynaklar aynı kümeden")
        if any(not k["url"].startswith("https://") for k in h["kaynaklar"]):
            ekle("kaynak bağlantısı https değil")
        n = len(kelimeler(metin))
        if not 120 <= n <= 180:
            ekle(f"metin {n} kelime (120-180 olmalı)")
        v = HASSAS.search(h["baslik"] + " " + h["ozet"] + " " + metin)
        if v:
            ekle(f"hassas konu sözcüğü: {v.group(0)}")
        k = kelimeler(metin)
        for i in range(len(k) - 9):
            dizi = " " + " ".join(k[i:i + 10]) + " "
            ayni = next((ad for ad, m in kaynak_metin.items() if dizi in m), None)
            if ayni:
                ekle(f"10 kelime kaynakla aynı ({ayni[:40]}): {dizi.strip()}")
                break
        f = h.get("foto")
        if f:
            if not (DOCS / "foto" / f["dosya"]).exists():
                ekle("fotoğraf dosyası yok")
            if not LISANS.match(f["lisans"]) or not f["sahip"] or not f["alt"]:
                ekle("fotoğraf künyesi eksik ya da lisans uygun değil")
    if s.get("kelime"):
        hatalar += [f"günün kelimesi: {x}" for x in kelime_denetle(s["kelime"], gun)]
    if hatalar:
        print("GEÇMEDİ\n" + "\n".join("- " + x for x in hatalar))
        sys.exit(1)
    print(f"GEÇTİ: {len(s['haberler'])} haber")


# ---------------------------------------------------------------- dizgi
def tarih_yaz(gun, haftagunu=True):
    t = date.fromisoformat(gun)
    return f"{t.day} {AYLAR[t.month - 1]} {t.year}" + (f", {GUNLER[t.weekday()]}" if haftagunu else "")


def uret():
    from dizgi import sayfa, arsiv
    ay, yay = oku_json(KOK / "ayarlar.json"), yayinlar()
    gunler = sorted(p.stem for p in SAYILAR.glob("*.json"))
    if not gunler:
        sys.exit("Sayı yok")
    sayilar = [oku_json(SAYILAR / f"{g}.json") for g in gunler]
    for ad in ("stil.css", "betik.js"):
        yaz(DOCS / ad, (KOK / "sablon" / ad).read_text(encoding="utf-8"))
    for i, s in enumerate(sayilar):
        komsu = (gunler[i - 1] if i else None, gunler[i + 1] if i + 1 < len(gunler) else None)
        yaz(DOCS / "sayi" / s["tarih"] / "index.html", sayfa(s, i + 1, ay, yay, komsu, "../../"))
    yaz(DOCS / "index.html", sayfa(sayilar[-1], len(sayilar), ay, yay, (gunler[-2] if len(gunler) > 1 else None, None), ""))
    yaz(DOCS / "arsiv.html", arsiv(sayilar, ay))
    yaz(DOCS / ".nojekyll", "")
    print(f"{len(gunler)} sayı dizildi, son sayı {gunler[-1]}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.path.insert(0, str(Path(__file__).parent))
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    if a[0] == "topla":
        topla(int(a[2]) if len(a) > 2 else 26)
    elif a[0] == "oku":
        oku(a[1:])
    else:
        {"foto": foto, "kategori": kategori, "indir": indir, "hava": hava, "kelime": kelime, "dogrula": dogrula, "uret": uret}[a[0]](*a[1:])
