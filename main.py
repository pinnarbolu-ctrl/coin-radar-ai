# ==========================================
# AI COIN ASSISTANT - V6 | ERKEN PUAN + ASSISTANT ANA AL + %4 KAR
# Taban: main (21).py
# 21 sadeligi + 13 AL/SAT/Kar Koru + 1-3-5-10 dk erken yakalama
# Giris/Devam skorları sadece bilgi, AL için veto DEGIL
# Fast Scan V1: 60 sn hızlı ön tarama + 5 dk tam tarama
# AL Relax V1: normal AL için ADX 27 / AI 80
# Final Cleanup / Core Candidate Scanner
# Candidate thresholds synced with latest working Coin Radar
# Learning Contribution V1: vr310 + stair5 + 3dk + 60dk relative strength + RSI; small ranking bonus, no AL veto
# ==========================================

import os
import time
import json
import requests
import feedparser
import statistics
import html


BOT_TOKEN = os.getenv("BOT_TOKEN", "").strip()

CHAT_IDS = [2097448038]

TARAMA_SURESI = 60
TAM_TARAMA_DONGUSU = 5          # 5 x 60 sn = yaklaşık 5 dk
HIZLI_HAREKET_ESIGI = 0.40      # 1 dakikalık fiyat değişimi %0.40+ ise hemen derin analiz
son_fiyatlar = {}
tarama_sayaci = 0
SON_PIYASA_MEDYAN_60 = 0.0  # Son tam taramadaki TRY coinleri 60dk medyanı

# Ani Hareket Erken Aday V1
# Ana V11 taramasını/AL kararını değiştirmez. Ticker'ı 10 saniyede bir izleyerek
# 1 dakikalık mum kapanmadan, hareket henüz %1.35'i geçmemişken yalnız erken
# uyarı üretir. Aynı coin 30 dakika içinde tekrar konuşmaz.
ANI_ERKEN_TARAMA_SURESI = 10
ANI_ERKEN_GECMIS_SURESI = 75
ANI_ERKEN_MIN_HAREKET = 0.30
ANI_ERKEN_HIZLI_MIN = 0.40
ANI_ERKEN_MAX_HAREKET = 1.25
ANI_ERKEN_MIN_REL = 0.20
ANI_ERKEN_MAX_SPREAD = 0.35
ANI_ERKEN_MIN_HACIM_PULSE = 1.50
ANI_ERKEN_MIN_PUAN = 6
ANI_ERKEN_SOGUMA = 60 * 60
ANI_ERKEN_MIN_ORNEK = 3
ANI_ERKEN_MIN_ORNEK_ARALIGI = 7
ANI_ERKEN_GLOBAL_PENCERE = 5 * 60
ANI_ERKEN_GLOBAL_MESAJ_LIMITI = 3
V18_KIRILIM_GECMIS = {}
ANI_EMIR_MAX_DERIN_ADAY = 6
ANI_EMIR_MIN_TEYIT_SKORU = 60
ANI_EMIR_MIN_DERINLIK = 1.10
ANI_EMIR_MIN_TEPE_ORANI = 0.80
ANI_EMIR_MIN_ISLEM_BASKISI = 0.55
ANI_UST_MIN_TEYIT_SKORU = 100
ANI_UST_MIN_HACIM_PULSE = 5.00
ANI_UST_MIN_ISLEM_BASKISI = 0.70
ANI_UST_MIN_HAREKET = 0.40
ANI_UST_MIN_DERINLIK = 1.30
ANI_UST_MAX_SPREAD = 0.25
ANI_ERKEN_GECMIS = {}
ANI_ERKEN_SON_MESAJ = {}
ANI_ERKEN_GLOBAL_MESAJLAR = []

# Eski Pump Öncesi Birikim karşılaştırma kaydı.
# Ayrı Telegram mesajı kapalıdır; orderbook + işlem akışı artık yalnız
# Ani Hareket adaylarının seçici teyidinde kullanılır.
BIRIKIM_TELEGRAM_AKTIF = False
BIRIKIM_DERIN_TARAMA_ARALIGI = 30
BIRIKIM_MAX_DERIN_ADAY = 3
BIRIKIM_MIN_SKOR = 80
BIRIKIM_MIN_DERINLIK_ORANI = 2.00
BIRIKIM_MIN_ISLEM_BASKISI = 0.65
BIRIKIM_MAX_FIYAT_HAREKETI = 0.80
BIRIKIM_MAX_FIYAT_ARALIGI = 1.20
BIRIKIM_MAX_SPREAD = 0.35
BIRIKIM_SOGUMA = 2 * 60 * 60
BIRIKIM_SON_DERIN_TARAMA = 0.0
BIRIKIM_SON_MESAJ = {}
BIRIKIM_KAYITLARI = []

# Early Capture V1: önceki taramadaki hızlanmayı ölçmek için hafıza.
onceki_tarama = {}

# Kalıcılık V1: yalnızca bilgi amaçlıdır; Radar/AL filtrelerini DEĞİŞTİRMEZ.
kalicilik_gecmisi = {}
KALICILIK_GECMIS_UZUNLUK = 5

# Çoklu Güç Havuzu:
# Güçlenme işareti veren coin 5 dakika boyunca, 1 dk fiyat hareketi %0.40 altında kalsa bile izlenir.
guc_izleme_havuzu = {}
GUC_IZLEME_SURESI = 5 * 60

# Aynı kararın tekrar Telegram gönderimini engeller.
son_ai_kararlar = {}

# Sade birleşik: açık AL takibi
AL_TAKIP = {}
# Telegram'a gönderilen 🌱 İZLE / 🛡️ KONTROLLÜ ERKEN mesajları için
# ayrı +%3/+%6/+%10 hedef takibi.
# AL takibiyle karışmaz ve AL/SAT kararı üretmez.
IZLE_TAKIP = {}

# 5+ Güç Fiyat Teyidi: SADECE görsel/izleme katmanı.
# AL/BEKLE/SAT kriterlerini, aday filtrelerini veya sıralamayı değiştirmez.
BES_FIYAT_TEYIT = {}
BES_FIYAT_TEYIT_SURESI = 5 * 60
BES_FIYAT_TEYIT_HEDEF = 0.50
BES_FIYAT_TEYIT_TUTUNMA = 0.35
BES_FIYAT_TEYIT_ARDISIK = 2

POZISYON_TAKIP_SURESI = ANI_ERKEN_TARAMA_SURESI
KAR_BILDIR_ESIK = 3.0
IZLE_HEDEF_ESIK = 3.0
HEDEF_BILDIR_ESIKLERI = (3.0, 6.0, 10.0)
KAR_KORU_ORAN = 40
ILK_ZARAR_KES = -0.8
TEPE_GERI_VERME = -1.4
MIN_KAR_KORUMA = 2.5

# AL Rejim / Seçicilik Öğrenmesi
# AL öğrenme verisini Railway Volume varsa kalıcı alanda tut.
# AL_OGRENME_DOSYA env ile özel yol verilmişse onu kullanır.
_RAILWAY_VOLUME = os.getenv("RAILWAY_VOLUME_MOUNT_PATH", "").strip()
_AL_DEFAULT_DIR = _RAILWAY_VOLUME if _RAILWAY_VOLUME else ("/data" if os.path.isdir("/data") else ".")
AL_OGRENME_DOSYA = os.getenv("AL_OGRENME_DOSYA", os.path.join(_AL_DEFAULT_DIR, "al_ogrenme_rejim.json"))
AL_TAKIP_DOSYA = os.getenv("AL_TAKIP_DOSYA", os.path.join(_AL_DEFAULT_DIR, "v11_al_takip.json"))
IZLE_TAKIP_DOSYA = os.getenv("IZLE_TAKIP_DOSYA", os.path.join(_AL_DEFAULT_DIR, "v11_izle_hedef_takip.json"))
BIRIKIM_OGRENME_DOSYA = os.getenv(
    "BIRIKIM_OGRENME_DOSYA",
    os.path.join(_AL_DEFAULT_DIR, "v11_pump_oncesi_birikim.json"),
)
AL_OGRENME_SURESI = 3 * 60 * 60
REJIM_RAPOR_ARALIGI = 24 * 60 * 60
SON_REJIM_RAPOR_ZAMANI = time.time()

# Assistant Kod Geliştirme Öneri Motoru
# Son 7 günlük AL sonuçlarını mevcut dosya kuralları ve piyasa rejimiyle birlikte karşılaştırır; AL mantığını otomatik değiştirmez.
# Telegram'da EKLE / GÜÇLENDİR / AZALT / ÇIKAR / REJİME GÖRE AYIR önerisi üretir.
GELISTIRME_RAPOR_ARALIGI = 7 * 24 * 60 * 60
GELISTIRME_PENCERE = 7 * 24 * 60 * 60
GELISTIRME_MIN_KAYIT = 20
GELISTIRME_MIN_GRUP = 5

# Geliştirme motoru V2:
# - küçük örneklemde aşırı güven yazmaz
# - tek gün/tek rejim sonucuyla "çıkar" demez
# - aynı yöndeki sonucu günler ve rejimler arasında tekrar test eder
# - korelasyon/puan şişmesi ve aşırı yüksek skor paradoksunu ayrıca arar
# - önerilere öncelik verir; kodu otomatik değiştirmez
GELISTIRME_MIN_GUN_GUCLU = 3
GELISTIRME_MIN_REJIM_GUCLU = 2
GELISTIRME_DUSUK_N = 20
GELISTIRME_ORTA_N = 50
GELISTIRME_YUKSEK_N = 100

# Haftalık raporda aynı kalite yapısını tekrar eden dört puanı ayrı ayrı
# ödüllendirmeden tek gölge blok olarak sınar. Canlı AL filtresine bağlı değil.
DEVAM_KALITE_GENEL_MIN = 67.50
DEVAM_KALITE_DEVAM_MIN = 81.45
DEVAM_KALITE_ODAK_MIN = 74.50
DEVAM_KALITE_D10_MIN = 0.90
DEVAM_KALITE_KARAR_MIN = 30

STRATEJI_SURUMU = "V11_ERKEN_YAKALA_DEVAM_GUCU"

# V11 CANLI YUMUŞAK SÜZGEÇ
# Amaç V11'in hareket yakalama gücünü koruyup, yalnız birkaç zayıflığın aynı
# anda bulunduğu en düşük kaliteli yaklaşık %20-25'lik mesaj grubunu ayıklamak.
# Tek bir eşik veya düşük ADX tek başına veto değildir.
V11_FILTRE_AI_ESIK = 83.69
V11_FILTRE_DEVAM_ESIK = 71.20
V11_FILTRE_YANLIS_TEPKI = -1.5
V11_ASIRI_REL_ESIK = 4.0
V11_TEMIZ_MOM_MIN_POZITIF = 3
V11_TEKRAR_SOGUMA = 30 * 60
V11_TEKRAR_HIT5_BEKLEME = 3 * 60 * 60
V11_TEKRAR_YENI_HAREKET = 1.5

# V11 GİRİŞ ZAMANI KORUMASI
# V11 adayı, hareket zaten büyük ölçüde yaşandıktan sonra gelirse AL değildir.
# Aday Telegram'da uyarı olarak görünür ve gölgede ölçülür; canlı AL takibine
# veya ilerideki otomatik gerçek-emir kapısına girmez.
V11_GEC_D5_MAX = 3.0
V11_GEC_D10_MAX = 4.5
V11_GEC_RSI_MAX = 72.0
# Son 3 günlük raporda eski Güçlü AL sınıfı +%3'te %20 başarı ve %80 yanlış
# üretti. Bu nedenle yeni Güçlü AL adayları canlı AL sayılmaz; İZLE olarak
# ölçülür. Buna karşılık eski "geç teyit" grubu, emir anlamı taşımayan ayrı
# Güçlü Devam Teyidi mesajına dönüştürülür. Bu kapı özellikle sabit False'tur:
# Railway'de kalmış eski bir ortam değişkeni sınıfı yeniden canlıya açamaz.
V11_GUCLU_AL_CANLI_AKTIF = False
V11_GUCLU_DEVAM_MESAJ_AKTIF = False  # V16: Güçlü Devam yalnız gölge; eski ortam ayarı canlıya açamaz
V11_GUCLU_DEVAM_HEDEFLERI = (3.0, 5.0)
# Yalniz Guclu Devam firsat mesaji canli; diger siniflar golgede izlenir.
V11_SADECE_GUCLU_DEVAM_CANLI = True
V11_CANLI_SURUM_ETIKETI = "V21-BUYUK-HAREKET"
# V11 iyilestirme: devam kalitesini gec kalma tetiginden ayri olc.
# Bu esikler sinyal kapisi DEGILDIR; canli mesajlari kaybettirmez.
V11_DEVAM_KALITE_MIN_TEYIT = 2
V11_DEVAM_KALITE_MIN_DEVAM = 65.0
V11_DEVAM_KALITE_MIN_AI = 65.0
V11_UST_DUZEY_ERKEN_MIN = 60
V11_SEVIYE2_AI_MIN = 90.0
V11_SEVIYE2_DEVAM_MIN = 80.0
V11_SEVIYE2_RADAR_MIN = 60.0
# Üst Düzey AL içindeki daha kontrollü alt profil. Bu sınıf yalnız mesaj ve
# öğrenme ayrımıdır; otomatik/gerçek emir üretmez ve V11 AL kapısını değiştirmez.
V11_KONTROLLU_DEVAM_MIN = 82.0
V11_KONTROLLU_KALICILIK_MIN = 88.0
V11_KONTROLLU_KALICILIK_MAX = 94.0
V11_KONTROLLU_ADX_MIN = 30.0
V11_KONTROLLU_RSI_MIN = 52.0
V11_KONTROLLU_RSI_MAX = 70.0

# İZLE içindeki MELANIA/BARD benzeri erken liderleri ayıran kontrollü kapı.
# Bu sınıf gerçek/otomatik emir üretmez; İZLE takibindeki +%3/+%6/+%10
# sonuçlarını ayrı ölçülebilir hale getirir. Erken puan ve risk tek başına veto
# değildir; devam, göreceli güç, kalıcılık ve trend yapısı birlikte aranır.
V11_KONTROLLU_ERKEN_ODAK_MIN = 78.0
V11_KONTROLLU_ERKEN_DEVAM_MIN = 77.5
V11_KONTROLLU_ERKEN_RADAR_MIN = 70.0
V11_KONTROLLU_ERKEN_KALICILIK_MIN = 88.0
V11_KONTROLLU_ERKEN_KALICILIK_MAX = 94.0
V11_KONTROLLU_ERKEN_ADX_MIN = 35.0
V11_KONTROLLU_ERKEN_GUC_NEDEN_MIN = 2

# 3 günlük ortak karşılaştırma raporu

# ORTAK 3 GÜNLÜK RAPOR TAKVİMİ
# İlk karşılaştırma: 06.10.2026 08:00 Türkiye saati (UTC+3).
# Sonraki raporlar her 3 günde bir yine 08:00'de.
ILK_3GUN_RAPOR_TS = 1791262800.0
YUZDE5_RAPOR_ARALIGI = 3 * 24 * 60 * 60

# BIST/BTCTurk ekranındaki gibi, günlük değişime göre ilk 10'a giren TRY
# coinlerini gölgede izler. Bu katman AL üretmez; yalnız kaçan hareketin ilk
# görüldüğü andaki profilini, hangi V11 kapısında kaldığını ve sonraki 3 saatte
# ne yaptığını 3 günlük rapora taşır.
TOP10_GOLGE_SURESI = 3 * 60 * 60
TOP10_GOLGE_DOSYA = os.getenv(
    "TOP10_GOLGE_DOSYA",
    os.path.join(_AL_DEFAULT_DIR, "v11_top10_kacan_hareket.json"),
)
TOP10_GOLGE_MAX_KAYIT = 3000
TOP10_KOD_ONERI_MIN_ORNEK = 8
_TOP10_AKTIF_SYMBOLLER = set()

# Rolling ilk 10'a günlük en az +%1 ile giren coinleri normal Radar/tam tarama
# kapısını beklemeden beş dakika boyunca yalnız gölgede inceler. Bu havuz canlı
# aday listesine eklenmez, Telegram veya gerçek emir üretmez.
TOP10_HIZLI_GUNLUK_MIN = 1.0
TOP10_HIZLI_TAKIP_SURESI = 5 * 60
TOP10_HIZLI_DONUS_TEYIDI = 0.5
TOP10_HIZLI_CEKILISLER = (1.0, 1.5, 2.0)
TOP10_HIZLI_KARAR_MIN = 30

# Telegram Üst/Güçlü AL ve İZLE mesajından sonra giriş zamanını ölçen gölge
# deney. Sınıflar ayrı raporlanır; canlı mesajı, AL kararını veya gerçek emri
# değiştirmez.
GIRIS_DENEYI_DOSYA = os.getenv(
    "GIRIS_DENEYI_DOSYA",
    os.path.join(_AL_DEFAULT_DIR, "v11_al_giris_zamani_deneyi.json"),
)
GIRIS_DENEYI_SURESI = 3 * 60 * 60
GIRIS_DENEYI_CEKILIS_PENCERESI = 30 * 60
GIRIS_DENEYI_CEKILISLER = (1.0, 1.5, 2.0, 2.5, 3.0)
GIRIS_DENEYI_DONUS_TEYIDI = 0.5
GIRIS_DENEYI_KARAR_MIN = 30
GIRIS_DENEYI_MAX_KAYIT = 3000


def _top10_golge_yukle():
    try:
        if os.path.exists(TOP10_GOLGE_DOSYA):
            with open(TOP10_GOLGE_DOSYA, "r", encoding="utf-8") as f:
                veri = json.load(f)
            return veri if isinstance(veri, list) else []
    except Exception as e:
        print("Top10 gölge dosyası okunamadı:", e)
    return []


def _top10_golge_kaydet():
    try:
        klasor = os.path.dirname(os.path.abspath(TOP10_GOLGE_DOSYA))
        if klasor:
            os.makedirs(klasor, exist_ok=True)
        gecici = TOP10_GOLGE_DOSYA + ".tmp"
        with open(gecici, "w", encoding="utf-8") as f:
            json.dump(TOP10_GOLGE_KAYITLARI[-TOP10_GOLGE_MAX_KAYIT:], f, ensure_ascii=False)
        os.replace(gecici, TOP10_GOLGE_DOSYA)
    except Exception as e:
        print("Top10 gölge dosyası yazılamadı:", e)


def _top10_gun_anahtari(ts=None):
    # Railway UTC çalışsa da rapor günü Türkiye saatine göre ayrılsın.
    return time.strftime("%Y-%m-%d", time.gmtime(float(ts or time.time()) + 3 * 3600))


def _ticker_gunluk_yuzde(coin):
    try:
        if coin.get("dailyPercent") is not None:
            return float(coin.get("dailyPercent") or 0)
        son = float(coin.get("last", 0) or 0)
        acilis = float(coin.get("open", 0) or 0)
        return _pct(son, acilis) if son > 0 and acilis > 0 else 0.0
    except Exception:
        return 0.0


def _top10_hizli_varyant_anahtari(esik):
    return f"donus_{float(esik):.1f}"


def _top10_hizli_varyantlar_yeni():
    return {
        _top10_hizli_varyant_anahtari(esik): {
            "esik": float(esik), "kuruldu": False, "dip_fiyat": None,
            "giris": None, "giris_zamani": None, "max_getiri": None,
            "min_getiri": None, "son_getiri": None,
        }
        for esik in TOP10_HIZLI_CEKILISLER
    }


def _top10_bugunku_kayit(symbol):
    gun = _top10_gun_anahtari()
    return next(
        (k for k in reversed(TOP10_GOLGE_KAYITLARI)
         if k.get("symbol") == symbol and k.get("gun") == gun),
        None,
    )


def top10_hizli_aktif_mi(symbol=None):
    """İlk 5 dakikalık hızlı gölge havuzunun aktif olup olmadığını döndürür."""
    simdi = time.time()
    for k in TOP10_GOLGE_KAYITLARI:
        if symbol and k.get("symbol") != symbol:
            continue
        if not k.get("hizli_takip_uygun") or k.get("tamamlandi"):
            continue
        if simdi - float(k.get("zaman", simdi) or simdi) <= TOP10_HIZLI_TAKIP_SURESI:
            return True
    return False


def top10_hizli_fiyat_guncelle(ticker):
    """Hızlı havuzda çekiliş+dönüş girişini ve sonraki getiriyi gölgede ölçer."""
    if not TOP10_GOLGE_KAYITLARI:
        return
    fiyatlar = {}
    for coin in ticker:
        try:
            symbol = str(coin.get("pair", ""))
            fiyat = float(coin.get("last", 0) or 0)
            if symbol and fiyat > 0:
                fiyatlar[symbol] = fiyat
        except Exception:
            continue

    simdi = time.time()
    degisti = False
    for k in TOP10_GOLGE_KAYITLARI:
        if not k.get("hizli_takip_uygun") or k.get("tamamlandi"):
            continue
        fiyat = fiyatlar.get(k.get("symbol"))
        ilk = float(k.get("giris", 0) or 0)
        if not fiyat or ilk <= 0:
            continue
        gecen = simdi - float(k.get("zaman", simdi) or simdi)
        varyantlar = k.setdefault("hizli_donuslar", _top10_hizli_varyantlar_yeni())

        if gecen <= TOP10_HIZLI_TAKIP_SURESI:
            k["hizli_dip"] = min(float(k.get("hizli_dip", ilk) or ilk), fiyat)
            k["hizli_tepe"] = max(float(k.get("hizli_tepe", ilk) or ilk), fiyat)
            ilk_getiri = _pct(fiyat, ilk)
            for esik in TOP10_HIZLI_CEKILISLER:
                anahtar = _top10_hizli_varyant_anahtari(esik)
                v = varyantlar.setdefault(anahtar, _top10_hizli_varyantlar_yeni()[anahtar])
                if ilk_getiri <= -float(esik):
                    v["kuruldu"] = True
                    eski_dip = v.get("dip_fiyat")
                    v["dip_fiyat"] = fiyat if not eski_dip else min(float(eski_dip), fiyat)
                if v.get("kuruldu") and not v.get("giris"):
                    dip = float(v.get("dip_fiyat", 0) or 0)
                    if dip > 0 and _pct(fiyat, dip) >= TOP10_HIZLI_DONUS_TEYIDI:
                        v["giris"] = fiyat
                        v["giris_zamani"] = simdi
                        v["max_getiri"] = 0.0
                        v["min_getiri"] = 0.0
            k["hizli_son_fiyat"] = fiyat
            k["hizli_son_guncelleme"] = simdi

        for v in varyantlar.values():
            giris = float(v.get("giris", 0) or 0)
            if giris <= 0:
                continue
            getiri = _pct(fiyat, giris)
            v["max_getiri"] = round(max(float(v.get("max_getiri", 0) or 0), getiri), 3)
            v["min_getiri"] = round(min(float(v.get("min_getiri", 0) or 0), getiri), 3)
            v["son_getiri"] = round(getiri, 3)
        degisti = True

    if degisti:
        _top10_golge_kaydet()


def top10_hizli_teknik_kaydet(symbol, mikro=None, teknik=None, **alanlar):
    """Canlı kararı etkilemeden ilk 5 dakikanın teknik fotoğrafını saklar."""
    kayit = _top10_bugunku_kayit(symbol)
    if not kayit or not kayit.get("hizli_takip_uygun"):
        return
    if time.time() - float(kayit.get("zaman", 0) or 0) > TOP10_HIZLI_TAKIP_SURESI:
        return
    mikro = mikro or {}
    teknik = teknik or {}
    ornek = {
        "zaman": time.time(),
        "d1": round(float(mikro.get("d1", 0) or 0), 3),
        "d3": round(float(mikro.get("d3", 0) or 0), 3),
        "d5": round(float(mikro.get("d5", 0) or 0), 3),
        "d10": round(float(mikro.get("d10", 0) or 0), 3),
        "rsi": round(float(teknik.get("rsi", 0) or 0), 3),
        "adx": round(float(teknik.get("adx", 0) or 0), 3),
        "ema_yukari": bool(
            teknik.get("ema20") is not None and teknik.get("ema50") is not None
            and float(teknik.get("ema20")) > float(teknik.get("ema50"))
        ),
    }
    ornek.update({k: v for k, v in alanlar.items() if v is not None})
    kayit.setdefault("hizli_teknik_ornekler", []).append(ornek)
    kayit["hizli_teknik_ornekler"] = kayit["hizli_teknik_ornekler"][-6:]
    _top10_golge_kaydet()


def top10_golge_ticker_guncelle(ticker):
    """Mevcut ticker isteğiyle rolling ilk 10'u açar ve 3 saatlik sonucu günceller."""
    global _TOP10_AKTIF_SYMBOLLER
    simdi = time.time()
    gun = _top10_gun_anahtari(simdi)
    uygun = []
    fiyatlar = {}
    for coin in ticker:
        try:
            symbol = str(coin.get("pair", ""))
            fiyat = float(coin.get("last", 0) or 0)
            if (
                not symbol.endswith("TRY")
                or symbol == "BTCTRY"
                or stable_coin_mi(symbol)
                or fiyat <= 0
            ):
                continue
            gunluk = _ticker_gunluk_yuzde(coin)
            uygun.append((gunluk, symbol, fiyat))
            fiyatlar[symbol] = fiyat
        except Exception:
            continue

    uygun.sort(reverse=True)
    ilk10 = uygun[:10]
    _TOP10_AKTIF_SYMBOLLER = {x[1] for x in ilk10}

    degisti = False
    # Önce açık gözlemlerin fiyat sonucunu güncelle.
    for k in TOP10_GOLGE_KAYITLARI:
        if k.get("tamamlandi"):
            continue
        fiyat = fiyatlar.get(k.get("symbol"))
        giris = float(k.get("giris", 0) or 0)
        if fiyat and giris > 0:
            getiri = _pct(fiyat, giris)
            k["max_getiri"] = round(max(float(k.get("max_getiri", 0) or 0), getiri), 3)
            k["min_getiri"] = round(min(float(k.get("min_getiri", 0) or 0), getiri), 3)
            k["son_getiri"] = round(getiri, 3)
            degisti = True
        if simdi - float(k.get("zaman", simdi) or simdi) >= TOP10_GOLGE_SURESI:
            k["tamamlandi"] = True
            k["tamamlanma_zamani"] = simdi
            degisti = True

    # Coin aynı gün rolling ilk 10'a ilk kez girdiğinde tek olay aç.
    for sira, (gunluk, symbol, fiyat) in enumerate(ilk10, 1):
        mevcut = next(
            (
                k for k in reversed(TOP10_GOLGE_KAYITLARI)
                if k.get("symbol") == symbol and k.get("gun") == gun
            ),
            None,
        )
        if mevcut is None:
            hizli_uygun = gunluk >= TOP10_HIZLI_GUNLUK_MIN
            TOP10_GOLGE_KAYITLARI.append({
                "symbol": symbol,
                "gun": gun,
                "zaman": simdi,
                "giris": fiyat,
                "ilk_sira": sira,
                "son_sira": sira,
                "ilk_gunluk_degisim": round(gunluk, 3),
                "max_gunluk_degisim": round(gunluk, 3),
                "max_getiri": 0.0,
                "min_getiri": 0.0,
                "son_getiri": 0.0,
                "tamamlandi": False,
                "asama": "tam_tarama_bekliyor",
                "telegram_al": False,
                "telegram_izle": False,
                "hizli_takip_uygun": bool(hizli_uygun),
                "hizli_dip": fiyat,
                "hizli_tepe": fiyat,
                "hizli_donuslar": _top10_hizli_varyantlar_yeni() if hizli_uygun else {},
                "hizli_teknik_ornekler": [],
                "strateji_surumu": STRATEJI_SURUMU,
            })
            degisti = True
        else:
            mevcut["son_sira"] = sira
            mevcut["max_gunluk_degisim"] = round(
                max(float(mevcut.get("max_gunluk_degisim", gunluk) or gunluk), gunluk), 3
            )
            degisti = True

    if degisti:
        _top10_golge_kaydet()

    # İlk 10'a yeni giren kayıt da aynı ticker turunda hızlı ölçüme başlasın.
    top10_hizli_fiyat_guncelle(ticker)


def top10_golge_asama_guncelle(symbol, asama, **alanlar):
    """Bugünkü en yeni ilk-10 olayına tarama kapısını ve ilk teknik resmi yazar."""
    if symbol not in _TOP10_AKTIF_SYMBOLLER:
        return
    gun = _top10_gun_anahtari()
    kayit = next(
        (
            k for k in reversed(TOP10_GOLGE_KAYITLARI)
            if k.get("symbol") == symbol and k.get("gun") == gun
        ),
        None,
    )
    if not kayit:
        return
    kayit["asama"] = str(asama)
    for anahtar, deger in alanlar.items():
        if deger is not None:
            kayit[anahtar] = deger


def _top10_kapi_etiketi(kayit):
    asama = str(kayit.get("asama", ""))
    return {
        "tam_tarama_bekliyor": "tam tarama bekledi",
        "on_havuz_disinda": "Radar/ön havuza giremedi",
        "on_havuz_adayi": "ön havuza girdi",
        "mikro_teyitsiz": "mikro teyit alamadı",
        "h_bekle": "H motoru BEKLE dedi",
        "yumusa_filtre": "yumuşak filtre eledi",
        "tekrar_koruma": "tekrar koruması",
        "gec_teyit": "geç teyit",
        "guclu_devam": "Güçlü Devam Teyidi",
        "telegram_izle": "Telegram İZLE",
        "telegram_al": "Telegram AL",
    }.get(asama, asama or "neden kaydedilemedi")


def top10_kacan_hareket_raporu(pencere_bas, pencere_son):
    """En yüksek 10 rolling hareketi ve tekrar eden kaçırma kapısını raporlar."""
    pencere = [
        k for k in TOP10_GOLGE_KAYITLARI
        if pencere_bas <= float(k.get("zaman", 0) or 0) < pencere_son
    ]
    tamam = [k for k in pencere if k.get("tamamlandi")]
    if not pencere:
        return (
            "🔎 İLK 10 KAÇAN HAREKET ANALİZİ\n"
            "• Bu dönem kayıt oluşmadı; yeni sürüm rolling ilk 10'u gölgede toplamaya başlayacak."
        )

    liderler = sorted(
        tamam or pencere,
        key=lambda k: (
            float(k.get("max_gunluk_degisim", 0) or 0),
            float(k.get("max_getiri", 0) or 0),
        ),
        reverse=True,
    )[:10]
    art3 = [k for k in tamam if float(k.get("max_getiri", 0) or 0) >= 3.0]
    art5 = [k for k in tamam if float(k.get("max_getiri", 0) or 0) >= 5.0]
    al_yakaladi = [k for k in art3 if k.get("telegram_al")]
    izle_yakaladi = [k for k in art3 if k.get("telegram_izle")]
    kacan = [k for k in art3 if not k.get("telegram_al") and not k.get("telegram_izle")]

    neden_say = {}
    for k in kacan:
        etiket = _top10_kapi_etiketi(k)
        neden_say[etiket] = neden_say.get(etiket, 0) + 1
    nedenler = sorted(neden_say.items(), key=lambda x: (x[1], x[0]), reverse=True)

    satirlar = [
        "🔎 İLK 10 KAÇAN HAREKET ANALİZİ — YALNIZ GÖLGE",
        f"• Rolling ilk 10 olayı={len(pencere)} | tamamlanan={len(tamam)} | bekleyen={len(pencere)-len(tamam)}",
        f"• İlk 10'a girdikten sonra +%3={len(art3)} | +%5={len(art5)} | Telegram AL yakaladı={len(al_yakaladi)} | İZLE yakaladı={len(izle_yakaladi)} | hiç görünmeyen={len(kacan)}",
        "",
        "🏁 DÖNEMİN EN YÜKSEK 10'U",
    ]
    for k in liderler:
        coin = str(k.get("symbol", "")).replace("TRY", "")
        gorunum = "AL" if k.get("telegram_al") else ("İZLE" if k.get("telegram_izle") else "KAÇTI")
        satirlar.append(
            f"• {coin}: gün içi %{float(k.get('max_gunluk_degisim',0) or 0):+.2f} | "
            f"ilk-10 sonrası tepe %{float(k.get('max_getiri',0) or 0):+.2f} | {gorunum} | {_top10_kapi_etiketi(k)}"
        )

    satirlar.extend(["", "🚧 EN SIK KAÇIRMA KAPILARI"])
    if nedenler:
        for etiket, n in nedenler[:5]:
            satirlar.append(f"• {etiket}: n={n}")
    else:
        satirlar.append("• Tamamlanmış +%3 kaçan hareket yok.")

    # Kod önerisi yalnız ilk-10'a girdikten SONRA yükselenleri kullanır. Coin
    # listeye zaten +%5 ile girmişse eşik gevşetme delili sayılmaz.
    on_havuz = sum(1 for k in kacan if k.get("asama") == "on_havuz_disinda")
    h_bekle = sum(1 for k in kacan if k.get("asama") == "h_bekle")
    gec = sum(1 for k in kacan if k.get("asama") == "gec_teyit")
    satirlar.extend(["", "🧩 KOD ÖNERİSİ"])
    if len(kacan) < TOP10_KOD_ONERI_MIN_ORNEK:
        satirlar.append(
            f"• Karar için örnek yetersiz: kaçan +%3 n={len(kacan)}, en az {TOP10_KOD_ONERI_MIN_ORNEK} tamamlanmış kaçan hareket bekleniyor."
        )
    if on_havuz:
        satirlar.append(
            f"• GÖLGE TEST ADAYI (n={on_havuz}): `ilk10 and gunluk>=1` coinlerini 5 dk teknik izleme havuzuna al; doğrudan AL verme."
        )
    if h_bekle:
        satirlar.append(
            f"• GÖLGE TEST ADAYI (n={h_bekle}): ilk10 + risk uygun + 3/5dk pozitif H-BEKLE grubunu ayrı ölç; H kapısını henüz gevşetme."
        )
    if gec:
        satirlar.append(
            f"• ZAMANLAMA ADAYI (n={gec}): geç teyidi kaldırma; coin ilk10'a girer girmez ön havuzu açarak daha erken profil üret."
        )
    if not (on_havuz or h_bekle or gec):
        satirlar.append("• Tekrarlanan ortak kaçırma kapısı henüz oluşmadı; canlı koda eşik önerilmiyor.")
    satirlar.append(
        "• Öneriler kodu otomatik değiştirmez; yalnız ilk görülme anından sonraki +%3/+%5 sonuçlarıyla doğrulanır."
    )

    hizli = [k for k in pencere if k.get("hizli_takip_uygun")]
    hizli_tamam = [k for k in hizli if k.get("tamamlandi")]
    teknikli = [k for k in hizli if k.get("hizli_teknik_ornekler")]
    satirlar.extend([
        "",
        "⚡ İLK 10 HIZLI TAKİP + DÖNÜŞ — YALNIZ GÖLGE",
        f"• Günlük ≥+%{TOP10_HIZLI_GUNLUK_MIN:.0f}: aday={len(hizli)} | "
        f"tamamlanan={len(hizli_tamam)} | teknik profil alınan={len(teknikli)}",
        f"• İlk-10 fiyatından: +%3 %{_hedef_orani(hizli_tamam, 3):.1f} | "
        f"+%5 %{_hedef_orani(hizli_tamam, 5):.1f} | yanlış %{_yanlis_orani(hizli_tamam):.1f}",
        f"• Hızlı pencere={TOP10_HIZLI_TAKIP_SURESI//60}dk | "
        f"dönüş teyidi=dipten +%{TOP10_HIZLI_DONUS_TEYIDI:.1f} | Telegram/AL yok",
    ])
    for esik in TOP10_HIZLI_CEKILISLER:
        anahtar = _top10_hizli_varyant_anahtari(esik)
        giren = []
        for k in hizli_tamam:
            v = (k.get("hizli_donuslar") or {}).get(anahtar) or {}
            if v.get("giris"):
                giren.append(v)
        p3 = (
            sum(1 for v in giren if float(v.get("max_getiri", 0) or 0) >= 3)
            / len(giren) * 100 if giren else 0.0
        )
        p5 = (
            sum(1 for v in giren if float(v.get("max_getiri", 0) or 0) >= 5)
            / len(giren) * 100 if giren else 0.0
        )
        yanlis = (
            sum(
                1 for v in giren
                if float(v.get("max_getiri", 0) or 0) < 5
                and float(v.get("min_getiri", 0) or 0) <= -2.5
            ) / len(giren) * 100 if giren else 0.0
        )
        satirlar.append(
            f"• -%{esik:.1f} + dönüş: giriş n={len(giren)} | +%3 %{p3:.1f} | "
            f"+%5 %{p5:.1f} | yanlış %{yanlis:.1f}"
        )
    dogrudan = [
        k for k in hizli_tamam
        if not ((k.get("hizli_donuslar") or {}).get(
            _top10_hizli_varyant_anahtari(1.0)
        ) or {}).get("kuruldu")
        and float(k.get("max_getiri", 0) or 0) >= 3.0
    ]
    satirlar.append(f"• -%1 çekilmeden doğrudan +%3 yapan={len(dogrudan)}")
    if len(hizli_tamam) < TOP10_HIZLI_KARAR_MIN:
        satirlar.append(
            f"• Canlı değişiklik yok: karar için en az {TOP10_HIZLI_KARAR_MIN} "
            "tamamlanmış hızlı takip bekleniyor."
        )
    else:
        satirlar.append(
            "• Yeterli örnek oluştu; başarı, yanlış ve kazanan koruma birlikte incelenmeli."
        )
    return "\n".join(satirlar)


def _giris_deneyi_yukle():
    try:
        if os.path.exists(GIRIS_DENEYI_DOSYA):
            with open(GIRIS_DENEYI_DOSYA, "r", encoding="utf-8") as f:
                veri = json.load(f)
            return veri if isinstance(veri, list) else []
    except Exception as e:
        print("AL giriş zamanı deneyi okunamadı:", e)
    return []


def _giris_deneyi_kaydet():
    try:
        klasor = os.path.dirname(os.path.abspath(GIRIS_DENEYI_DOSYA))
        if klasor:
            os.makedirs(klasor, exist_ok=True)
        gecici = GIRIS_DENEYI_DOSYA + ".tmp"
        with open(gecici, "w", encoding="utf-8") as f:
            json.dump(
                GIRIS_ZAMANI_DENEY_KAYITLARI[-GIRIS_DENEYI_MAX_KAYIT:],
                f,
                ensure_ascii=False,
            )
        os.replace(gecici, GIRIS_DENEYI_DOSYA)
    except Exception as e:
        print("AL giriş zamanı deneyi yazılamadı:", e)


def _giris_varyant_anahtari(tur, esik):
    return f"{tur}_{float(esik):.1f}"


def giris_zamani_deneyi_baslat(aday):
    """Telegram'a giden Üst/Güçlü AL ve İZLE için ayrı deney açar."""
    seviye = int(aday.get("v11_seviye", 0) or 0)
    symbol = str(aday.get("symbol", ""))
    fiyat = float(aday.get("fiyat", 0) or 0)
    if seviye not in (1, 2, 3) or not symbol or fiyat <= 0:
        return

    event_id = str(aday.get("_sinyal_event_id", "") or "")
    if event_id and any(str(k.get("event_id", "")) == event_id for k in GIRIS_ZAMANI_DENEY_KAYITLARI):
        return
    # Restart/event-id bulunamaması halinde aynı coinde yakın çift kayıt açma.
    simdi = time.time()
    if any(
        k.get("symbol") == symbol
        and not k.get("tamamlandi")
        and simdi - float(k.get("zaman", 0) or 0) < GIRIS_DENEYI_CEKILIS_PENCERESI
        for k in GIRIS_ZAMANI_DENEY_KAYITLARI[-100:]
    ):
        return

    varyantlar = {}
    for esik in GIRIS_DENEYI_CEKILISLER:
        for tur in ("limit", "donus"):
            varyantlar[_giris_varyant_anahtari(tur, esik)] = {
                "tur": tur,
                "esik": float(esik),
                "kuruldu": False,
                "giris": None,
                "giris_zamani": None,
                "dip_fiyat": None,
                "max_getiri": None,
                "min_getiri": None,
                "son_getiri": None,
            }

    GIRIS_ZAMANI_DENEY_KAYITLARI.append({
        "symbol": symbol,
        "event_id": event_id,
        "zaman": simdi,
        "sinyal_fiyati": fiyat,
        "v11_seviye": seviye,
        "sinif": (
            "Kontrollü Erken AL" if bool(aday.get("v11_kontrollu_erken_al"))
            else (
                "Üst Düzey AL" if seviye == 1
                else ("Güçlü AL" if seviye == 2 else "İZLE")
            )
        ),
        "ilk30_dip": fiyat,
        "ilk30_tepe": fiyat,
        "ilk30_max_cekilis": 0.0,
        "hemen_max_getiri": 0.0,
        "hemen_min_getiri": 0.0,
        "hemen_son_getiri": 0.0,
        "varyantlar": varyantlar,
        "tamamlandi": False,
        "strateji_surumu": STRATEJI_SURUMU,
    })
    _giris_deneyi_kaydet()


def giris_zamani_deneyi_aktif_mi():
    return any(not k.get("tamamlandi") for k in GIRIS_ZAMANI_DENEY_KAYITLARI)


def giris_zamani_deneyi_guncelle(ticker):
    """15 sn ticker akışında hemen/limit/dönüş girişlerini aynı üç saatte izler."""
    if not GIRIS_ZAMANI_DENEY_KAYITLARI:
        return
    fiyatlar = {}
    for coin in ticker:
        try:
            symbol = str(coin.get("pair", ""))
            fiyat = float(coin.get("last", 0) or 0)
            if symbol and fiyat > 0:
                fiyatlar[symbol] = fiyat
        except Exception:
            continue

    simdi = time.time()
    degisti = False
    for kayit in GIRIS_ZAMANI_DENEY_KAYITLARI:
        if kayit.get("tamamlandi"):
            continue
        fiyat = fiyatlar.get(kayit.get("symbol"))
        sinyal = float(kayit.get("sinyal_fiyati", 0) or 0)
        if not fiyat or sinyal <= 0:
            continue
        gecen = simdi - float(kayit.get("zaman", simdi) or simdi)

        hemen = _pct(fiyat, sinyal)
        kayit["hemen_max_getiri"] = round(max(float(kayit.get("hemen_max_getiri", 0) or 0), hemen), 3)
        kayit["hemen_min_getiri"] = round(min(float(kayit.get("hemen_min_getiri", 0) or 0), hemen), 3)
        kayit["hemen_son_getiri"] = round(hemen, 3)

        varyantlar = kayit.get("varyantlar") or {}
        if gecen <= GIRIS_DENEYI_CEKILIS_PENCERESI:
            kayit["ilk30_dip"] = min(float(kayit.get("ilk30_dip", sinyal) or sinyal), fiyat)
            kayit["ilk30_tepe"] = max(float(kayit.get("ilk30_tepe", sinyal) or sinyal), fiyat)
            kayit["ilk30_max_cekilis"] = round(
                min(float(kayit.get("ilk30_max_cekilis", 0) or 0), hemen), 3
            )

            for esik in GIRIS_DENEYI_CEKILISLER:
                limit_v = varyantlar.get(_giris_varyant_anahtari("limit", esik), {})
                donus_v = varyantlar.get(_giris_varyant_anahtari("donus", esik), {})
                esik_fiyat = sinyal * (1.0 - float(esik) / 100.0)
                if fiyat <= esik_fiyat:
                    if not limit_v.get("giris"):
                        # Sıçramalı düşüşte görülen daha düşük son fiyatı kullanmak
                        # sonucu yapay iyileştirebilir. Emrin varsayılan dolumunu
                        # konservatif biçimde önceden belirlenen limit seviyesinden yaz.
                        limit_v["giris"] = esik_fiyat
                        limit_v["giris_zamani"] = simdi
                        limit_v["max_getiri"] = 0.0
                        limit_v["min_getiri"] = 0.0
                    donus_v["kuruldu"] = True
                    eski_dip = donus_v.get("dip_fiyat")
                    donus_v["dip_fiyat"] = fiyat if not eski_dip else min(float(eski_dip), fiyat)

                if donus_v.get("kuruldu") and not donus_v.get("giris"):
                    dip = float(donus_v.get("dip_fiyat", 0) or 0)
                    if dip > 0 and _pct(fiyat, dip) >= GIRIS_DENEYI_DONUS_TEYIDI:
                        donus_v["giris"] = fiyat
                        donus_v["giris_zamani"] = simdi
                        donus_v["max_getiri"] = 0.0
                        donus_v["min_getiri"] = 0.0

        # Kurulmuş bütün gerçekçi girişlerin kalan üç saatlik sonucunu ölç.
        for v in varyantlar.values():
            giris = float(v.get("giris", 0) or 0)
            if giris <= 0:
                continue
            getiri = _pct(fiyat, giris)
            v["max_getiri"] = round(max(float(v.get("max_getiri", 0) or 0), getiri), 3)
            v["min_getiri"] = round(min(float(v.get("min_getiri", 0) or 0), getiri), 3)
            v["son_getiri"] = round(getiri, 3)

        if gecen >= GIRIS_DENEYI_SURESI:
            kayit["tamamlandi"] = True
            kayit["tamamlanma_zamani"] = simdi
        degisti = True

    if degisti:
        _giris_deneyi_kaydet()


def _giris_deneyi_oran(kayitlar, alan, hedef):
    return (
        sum(1 for k in kayitlar if float(k.get(alan, 0) or 0) >= hedef) / len(kayitlar) * 100.0
        if kayitlar else 0.0
    )


def giris_zamani_deneyi_raporu(pencere_bas, pencere_son):
    pencere = [
        k for k in GIRIS_ZAMANI_DENEY_KAYITLARI
        if pencere_bas <= float(k.get("zaman", 0) or 0) < pencere_son
    ]
    tamam_tumu = [k for k in pencere if k.get("tamamlandi")]
    tamam_al = [k for k in tamam_tumu if int(k.get("v11_seviye", 0) or 0) in (1, 2)]
    tamam_izle = [k for k in tamam_tumu if int(k.get("v11_seviye", 0) or 0) == 3]
    pencere_al = [k for k in pencere if int(k.get("v11_seviye", 0) or 0) in (1, 2)]
    pencere_izle = [k for k in pencere if int(k.get("v11_seviye", 0) or 0) == 3]
    # Aşağıdaki ayrıntılı eşik tablosu gerçek AL grubuna aittir. İZLE grubu
    # raporun sonunda ayrıca hesaplanır; iki sınıfın başarı oranı karışmaz.
    tamam = tamam_al
    if not pencere:
        return (
            "⏱️ AL/İZLE GİRİŞ ZAMANI DENEYİ — YALNIZ GÖLGE\n"
            "• Yeni sürümden sonraki Üst Düzey/Güçlü AL ve İZLE mesajlarında ölçüm başlayacak."
        )

    hemen3 = _giris_deneyi_oran(tamam, "hemen_max_getiri", 3.0)
    hemen5 = _giris_deneyi_oran(tamam, "hemen_max_getiri", 5.0)
    hemen_dip = (
        sum(float(k.get("hemen_min_getiri", 0) or 0) for k in tamam) / len(tamam)
        if tamam else 0.0
    )
    hemen_kazanan = [k for k in tamam if float(k.get("hemen_max_getiri", 0) or 0) >= 3.0]
    satirlar = [
        "⏱️ AL/İZLE GİRİŞ ZAMANI DENEYİ — YALNIZ GÖLGE",
        f"• Gerçek AL={len(pencere_al)} | İZLE={len(pencere_izle)} | toplam tamamlanan={len(tamam_tumu)} | bekleyen={len(pencere)-len(tamam_tumu)}",
        "",
        "💎 ÜST DÜZEY/GÜÇLÜ AL",
        f"• Hemen giriş: +%3 %{hemen3:.1f} | +%5 %{hemen5:.1f} | ort. dip %{hemen_dip:+.2f}",
        f"• Pencere: AL mesajından sonraki 30dk | dönüş teyidi: dipten +%{GIRIS_DENEYI_DONUS_TEYIDI:.1f}",
        "",
        "📉 ÇEKİLİŞ SEVİYELERİ",
    ]

    aday_sonuclari = []
    for esik in GIRIS_DENEYI_CEKILISLER:
        parcalar = []
        for tur, tur_ad in (("limit", "limit"), ("donus", "dönüş")):
            anahtar = _giris_varyant_anahtari(tur, esik)
            giren = []
            korunan = 0
            avantajlar = []
            for k in tamam:
                v = (k.get("varyantlar") or {}).get(anahtar) or {}
                if not v.get("giris"):
                    continue
                vv = dict(v)
                vv["_kayit"] = k
                giren.append(vv)
                sinyal = float(k.get("sinyal_fiyati", 0) or 0)
                giris = float(v.get("giris", 0) or 0)
                if sinyal > 0 and giris > 0:
                    avantajlar.append(_pct(sinyal, giris))
                if k in hemen_kazanan and float(v.get("max_getiri", 0) or 0) >= 3.0:
                    korunan += 1
            p3 = (
                sum(1 for v in giren if float(v.get("max_getiri", 0) or 0) >= 3.0) / len(giren) * 100.0
                if giren else 0.0
            )
            p5 = (
                sum(1 for v in giren if float(v.get("max_getiri", 0) or 0) >= 5.0) / len(giren) * 100.0
                if giren else 0.0
            )
            dip = (
                sum(float(v.get("min_getiri", 0) or 0) for v in giren) / len(giren)
                if giren else 0.0
            )
            avantaj = sum(avantajlar) / len(avantajlar) if avantajlar else 0.0
            kazanan_koruma = korunan / len(hemen_kazanan) * 100.0 if hemen_kazanan else 0.0
            kabul = len(giren) / len(tamam) * 100.0 if tamam else 0.0
            parcalar.append(
                f"{tur_ad} n={len(giren)} (+%3 %{p3:.1f}, +%5 %{p5:.1f}, avantaj %{avantaj:+.2f})"
            )
            if tur == "donus" and len(giren) >= 3:
                aday_sonuclari.append({
                    "esik": esik,
                    "n": len(giren),
                    "p3": p3,
                    "p5": p5,
                    "dip": dip,
                    "avantaj": avantaj,
                    "koruma": kazanan_koruma,
                    "kabul": kabul,
                })
        satirlar.append(f"• -%{esik:.1f}: " + " | ".join(parcalar))

    dogrudan_giden = 0
    for k in tamam:
        v = (k.get("varyantlar") or {}).get(_giris_varyant_anahtari("limit", 1.0)) or {}
        if not v.get("giris") and float(k.get("hemen_max_getiri", 0) or 0) >= 3.0:
            dogrudan_giden += 1
    satirlar.extend([
        "",
        f"🚀 -%1 çekilmeden doğrudan +%3 yapan: {dogrudan_giden}/{len(hemen_kazanan)}",
        "🧠 GEÇİCİ KARAR",
    ])

    if len(tamam) < GIRIS_DENEYI_KARAR_MIN:
        satirlar.append(
            f"• Canlı giriş değişmez: tamamlanan n={len(tamam)}, karar için en az {GIRIS_DENEYI_KARAR_MIN} gerçek AL bekleniyor."
        )
    elif not aday_sonuclari:
        satirlar.append("• Çekiliş-dönüş yöntemi yeterli giriş üretmedi; hemen giriş korunmalı.")
    else:
        en_iyi = max(
            aday_sonuclari,
            key=lambda x: (x["p3"] - hemen3, x["koruma"], x["n"]),
        )
        if en_iyi["p3"] >= hemen3 + 8.0 and en_iyi["koruma"] >= 75.0:
            karar = f"-%{en_iyi['esik']:.1f} çekiliş + dönüş teyidi, hemen girişten daha güçlü aday."
        elif en_iyi["p3"] > hemen3 and en_iyi["koruma"] >= 50.0:
            karar = f"Kademeli giriş adayı: küçük kısmı AL'de, kalan kısmı -%{en_iyi['esik']:.1f} dönüşte."
        else:
            karar = "Beklemek yeterli kazananı korumadı; hemen giriş şimdilik daha uygun."
        satirlar.append(
            f"• {karar} Dönüş +%3 %{en_iyi['p3']:.1f} | kazanan koruma %{en_iyi['koruma']:.1f} | n={en_iyi['n']}."
        )
    # İZLE ayrı tutulur: amaç, bu erken uyarılarda hemen giriş yerine hangi
    # çekiliş-dönüş bandının sonradan daha iyi fırsat verdiğini keşfetmektir.
    izle3 = _giris_deneyi_oran(tamam_izle, "hemen_max_getiri", 3.0)
    izle5 = _giris_deneyi_oran(tamam_izle, "hemen_max_getiri", 5.0)
    izle_dip = (
        sum(float(k.get("hemen_min_getiri", 0) or 0) for k in tamam_izle) / len(tamam_izle)
        if tamam_izle else 0.0
    )
    izle_kazanan = [k for k in tamam_izle if float(k.get("hemen_max_getiri", 0) or 0) >= 3.0]
    izle_adaylari = []
    for esik in GIRIS_DENEYI_CEKILISLER:
        anahtar = _giris_varyant_anahtari("donus", esik)
        giren = []
        avantajlar = []
        for k in tamam_izle:
            v = (k.get("varyantlar") or {}).get(anahtar) or {}
            if not v.get("giris"):
                continue
            giren.append(v)
            sinyal = float(k.get("sinyal_fiyati", 0) or 0)
            giris = float(v.get("giris", 0) or 0)
            if sinyal > 0 and giris > 0:
                avantajlar.append(_pct(sinyal, giris))
        p3 = (
            sum(1 for v in giren if float(v.get("max_getiri", 0) or 0) >= 3.0) / len(giren) * 100.0
            if giren else 0.0
        )
        p5 = (
            sum(1 for v in giren if float(v.get("max_getiri", 0) or 0) >= 5.0) / len(giren) * 100.0
            if giren else 0.0
        )
        avantaj = sum(avantajlar) / len(avantajlar) if avantajlar else 0.0
        if len(giren) >= 3:
            izle_adaylari.append({"esik": esik, "n": len(giren), "p3": p3, "p5": p5, "avantaj": avantaj})

    izle_dogrudan = 0
    for k in tamam_izle:
        v = (k.get("varyantlar") or {}).get(_giris_varyant_anahtari("limit", 1.0)) or {}
        if not v.get("giris") and float(k.get("hemen_max_getiri", 0) or 0) >= 3.0:
            izle_dogrudan += 1

    satirlar.extend([
        "",
        "🌱 İZLE — AYRI ÖLÇÜM",
        f"• Tamamlanan={len(tamam_izle)} | mesaj fiyatından +%3 %{izle3:.1f} | +%5 %{izle5:.1f} | ort. dip %{izle_dip:+.2f}",
        f"• -%1 çekilmeden doğrudan +%3 yapan: {izle_dogrudan}/{len(izle_kazanan)}",
    ])
    if izle_adaylari:
        izle_en_iyi = max(izle_adaylari, key=lambda x: (x["p3"], x["p5"], x["n"]))
        satirlar.append(
            f"• Geçici en iyi dönüş: -%{izle_en_iyi['esik']:.1f} + dipten %{GIRIS_DENEYI_DONUS_TEYIDI:.1f} | "
            f"n={izle_en_iyi['n']} | +%3 %{izle_en_iyi['p3']:.1f} | +%5 %{izle_en_iyi['p5']:.1f} | "
            f"fiyat avantajı %{izle_en_iyi['avantaj']:+.2f}"
        )
    else:
        satirlar.append("• Dönüş bandı için henüz en az 3 gerçekleşmiş İZLE girişi yok.")
    if len(tamam_izle) < GIRIS_DENEYI_KARAR_MIN:
        satirlar.append(
            f"• İZLE için karar yok: en az {GIRIS_DENEYI_KARAR_MIN} tamamlanmış kayıt bekleniyor."
        )
    satirlar.append("• AL ve İZLE sonuçları birbirine karıştırılmaz; deney mesaj veya gerçek emir üretmez.")
    return "\n".join(satirlar)

def _planli_3gun_rapor_zamani(simdi, meta):
    """İlk raporu 06.10.2026 08:00 TR'de, sonra her 72 saatte bir gönderir."""
    if simdi < ILK_3GUN_RAPOR_TS:
        return False, ILK_3GUN_RAPOR_TS
    idx = int((simdi - ILK_3GUN_RAPOR_TS) // YUZDE5_RAPOR_ARALIGI)
    planli = ILK_3GUN_RAPOR_TS + idx * YUZDE5_RAPOR_ARALIGI
    son_planli = float(meta.get("son_planli_rapor_ts", 0) or 0)
    return son_planli < planli, planli

YUZDE5_RAPOR_ETIKETI = "V11 Erken+Devam"
V11_RAPOR_BASARI_ESIGI = 3.0
_YUZDE5_META_DOSYA = os.path.join(_AL_DEFAULT_DIR, "yuzde5_basariraporu_v11.json")
# Süreç her açıldığında içinde bulunduğu rapor dönemini tüketilmiş kabul eder.
# Diskteki meta eski veya yazılamaz olsa bile bu taban aynı açılışta rapor
# yağmurunu engeller.
_YUZDE5_ACILIS_DONEM_TABANI = 0.0

def _yuzde5_meta_yukle():
    try:
        if os.path.exists(_YUZDE5_META_DOSYA):
            with open(_YUZDE5_META_DOSYA, "r", encoding="utf-8") as f:
                d = json.load(f)
                return d if isinstance(d, dict) else {}
    except Exception as e:
        print("+%5 rapor meta okunamadı:", e)
    return {}

def _yuzde5_meta_kaydet(meta):
    try:
        os.makedirs(os.path.dirname(_YUZDE5_META_DOSYA), exist_ok=True)
        gecici_dosya = f"{_YUZDE5_META_DOSYA}.{os.getpid()}.tmp"
        with open(gecici_dosya, "w", encoding="utf-8") as f:
            json.dump(meta, f, ensure_ascii=False)
            f.flush()
            os.fsync(f.fileno())
        os.replace(gecici_dosya, _YUZDE5_META_DOSYA)
    except Exception as e:
        print("+%5 rapor meta yazılamadı:", e)

def _yuzde5_rapor_donemi_claim_et(simdi):
    """Aynı 72 saatlik rapor dönemini yalnız bir süreç sahiplenebilir.

    Claim dosyası O_EXCL ile atomik oluşturulur. Böylece aynı Python sürecindeki
    tekrar çağrılar kadar, aynı kalıcı diski kullanan birden fazla Railway
    süreci de aynı raporu yeniden gönderemez. Dönem ilk Telegram mesajından
    önce kaydedilir; kısmi ağ hatası rapor fırtınasına dönüşmez.
    """
    global _YUZDE5_META

    # Her çağrıda diski yeniden oku; başka bir süreçte güncellenmiş olabilecek
    # global belleğe güvenme.
    meta = _yuzde5_meta_yukle()
    disk_son_planli = float(meta.get("son_planli_rapor_ts", 0) or 0)
    if disk_son_planli < _YUZDE5_ACILIS_DONEM_TABANI:
        meta["son_planli_rapor_ts"] = _YUZDE5_ACILIS_DONEM_TABANI
        meta["son_rapor"] = _YUZDE5_ACILIS_DONEM_TABANI
        meta["rapor_durum"] = "acilista_mevcut_donem_atlandi"
        _yuzde5_meta_kaydet(meta)
    gonder, planli_ts = _planli_3gun_rapor_zamani(simdi, meta)
    if not gonder:
        _YUZDE5_META = meta
        return None

    os.makedirs(os.path.dirname(_YUZDE5_META_DOSYA), exist_ok=True)
    claim_dosyasi = f"{_YUZDE5_META_DOSYA}.{int(planli_ts)}.claim"
    try:
        fd = os.open(claim_dosyasi, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    except FileExistsError:
        print(f"+%5 rapor tekrar engellendi: dönem={int(planli_ts)}")
        return None
    except Exception as e:
        # Kilit alınamıyorsa güvenli davran: raporu tekrar tekrar göndermektense
        # bu turu pas geç.
        print("+%5 rapor dönem kilidi alınamadı:", e)
        return None

    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(
                {
                    "planli_ts": planli_ts,
                    "claim_ts": simdi,
                    "pid": os.getpid(),
                },
                f,
                ensure_ascii=False,
            )
            f.flush()
            os.fsync(f.fileno())
    except Exception as e:
        print("+%5 rapor dönem kilidi yazılamadı:", e)
        return None

    # Gönderim tamamlanmasını beklemeden dönemi tüket. Bu at-most-once davranış,
    # ilk mesaj gidip süreç yeniden başlarsa aynı raporun yeniden yağmasını önler.
    meta["son_rapor"] = planli_ts
    meta["son_planli_rapor_ts"] = planli_ts
    meta["rapor_durum"] = "gonderiliyor"
    meta["rapor_claim_ts"] = simdi
    meta["rapor_claim_pid"] = os.getpid()
    _yuzde5_meta_kaydet(meta)
    _YUZDE5_META = meta
    return planli_ts

def _yuzde5_rapor_durumunu_kaydet(planli_ts, gonderim_sonuclari):
    global _YUZDE5_META
    meta = _yuzde5_meta_yukle()
    if float(meta.get("son_planli_rapor_ts", 0) or 0) != float(planli_ts):
        return
    meta["rapor_durum"] = (
        "tamamlandi" if all(gonderim_sonuclari) else "kismi_veya_hata"
    )
    meta["rapor_tamamlanma_ts"] = time.time()
    meta["rapor_mesaj_sonuclari"] = [bool(x) for x in gonderim_sonuclari]
    _yuzde5_meta_kaydet(meta)
    _YUZDE5_META = meta

_YUZDE5_META = _yuzde5_meta_yukle()
_yuzde5_meta_degisti = False
_yuzde5_acilis_ts = time.time()
if not _YUZDE5_META.get("baslangic"):
    _YUZDE5_META["baslangic"] = _yuzde5_acilis_ts
    _YUZDE5_META["son_rapor"] = _yuzde5_acilis_ts
    _yuzde5_meta_degisti = True

# Railway her yeniden başladığında mevcut 72 saatlik dönemi koşulsuz olarak
# tüketilmiş say. Meta eski olsa, Volume bağlı olmasa veya kayıt yazılamasa bile
# bu süreç açılışta rapor göndermez. Yalnız süreç çalışırken bir sonraki 72
# saatlik sınıra geçilirse yeni rapor üretir.
if _yuzde5_acilis_ts >= ILK_3GUN_RAPOR_TS:
    _idx = int(
        (_yuzde5_acilis_ts - ILK_3GUN_RAPOR_TS) // YUZDE5_RAPOR_ARALIGI
    )
    _acilistaki_planli_ts = (
        ILK_3GUN_RAPOR_TS + _idx * YUZDE5_RAPOR_ARALIGI
    )
    _YUZDE5_ACILIS_DONEM_TABANI = _acilistaki_planli_ts
    _onceki_planli_ts = float(
        _YUZDE5_META.get("son_planli_rapor_ts", 0) or 0
    )
    _YUZDE5_META["son_planli_rapor_ts"] = max(
        _onceki_planli_ts, _YUZDE5_ACILIS_DONEM_TABANI
    )
    _YUZDE5_META["son_rapor"] = _YUZDE5_META["son_planli_rapor_ts"]
    _YUZDE5_META["rapor_durum"] = "acilista_mevcut_donem_atlandi"
    _YUZDE5_META["rapor_acilis_koruma_ts"] = _yuzde5_acilis_ts
    _yuzde5_meta_degisti = True

if _yuzde5_meta_degisti:
    _yuzde5_meta_kaydet(_YUZDE5_META)

def yuzde5_basariraporu_gerekirse_gonder():
    """Her 3 günde bir saat 08:00 TR'de V11 performansını ortak cetvelle raporlar."""
    global _YUZDE5_META

    simdi = time.time()
    planli_ts = _yuzde5_rapor_donemi_claim_et(simdi)
    if planli_ts is None:
        return

    pencere_bas = planli_ts - YUZDE5_RAPOR_ARALIGI
    pencere_son = planli_ts

    tum = [
        x for x in AL_OGRENME_KAYITLARI
        if x.get("strateji_surumu") == STRATEJI_SURUMU
        and pencere_bas <= float(x.get("zaman", 0) or 0) < pencere_son
    ]

    # Ana V11 başlığı yalnız gerçekten Telegram'a gönderilen sinyalleri ölçer.
    # Canlı süzgecin elediği gölge kayıtlar bu başarıya karıştırılmaz.
    canli_tum = [
        x for x in tum
        if str(x.get("kayit_tipi", "telegram")) == "telegram"
    ]
    tamam = [x for x in canli_tum if x.get("tamamlandi")]
    acik = [x for x in canli_tum if not x.get("tamamlandi")]
    basarili = [
        x for x in tamam
        if float(x.get("max_getiri", 0) or 0) >= V11_RAPOR_BASARI_ESIGI
    ]
    yanlis = [
        x for x in tamam
        if float(x.get("max_getiri", 0) or 0) < V11_RAPOR_BASARI_ESIGI
        and float(x.get("min_getiri", 0) or 0) <= -2.5
    ]
    notr = [x for x in tamam if x not in basarili and x not in yanlis]

    ham_oran = (len(basarili) / len(tamam) * 100.0) if tamam else 0.0
    yanlis_oran = (len(yanlis) / len(tamam) * 100.0) if tamam else 0.0
    net_taban = len(basarili) + len(yanlis)
    net_kalite = (len(basarili) / net_taban * 100.0) if net_taban else 0.0
    ort_tepe = (
        sum(float(x.get("max_getiri", 0) or 0) for x in tamam) / len(tamam)
        if tamam else 0.0
    )
    ort_dip = (
        sum(float(x.get("min_getiri", 0) or 0) for x in tamam) / len(tamam)
        if tamam else 0.0
    )

    def _hedef_orani(grup, hedef):
        return (
            sum(1 for x in grup if float(x.get("max_getiri", 0) or 0) >= hedef)
            / len(grup) * 100.0
        ) if grup else 0.0

    def _yanlis_orani(grup):
        return (
            sum(
                1 for x in grup
                if float(x.get("max_getiri", 0) or 0) < V11_RAPOR_BASARI_ESIGI
                and float(x.get("min_getiri", 0) or 0) <= -2.5
            ) / len(grup) * 100.0
        ) if grup else 0.0

    # Yeni canlı süzgecin gönderdiği ve elediği bütün V11 AL adayları aynı
    # giriş fiyatından üç saat izlenir. Böylece +%2/+%3 hareketler kaybolmaz.
    filtre_tamam = [
        x for x in tum
        if x.get("tamamlandi") and bool(x.get("v11_filtre_adayi"))
    ]
    guclu_devam_tamam = [
        x for x in filtre_tamam
        if str(x.get("kayit_tipi", "")) == "v11_guclu_devam"
        or bool(x.get("v11_guclu_devam_mesaji"))
    ]
    gec_teyit_tamam = [
        x for x in filtre_tamam
        if (
            str(x.get("kayit_tipi", "")) == "v11_gec_teyit"
            or bool(x.get("v11_gec_teyit"))
        )
        and x not in guclu_devam_tamam
    ]
    izle_tum_tamam = [
        x for x in filtre_tamam
        if str(x.get("kayit_tipi", "")) == "v11_erken_izle"
        or int(x.get("v11_seviye", 0) or 0) == 3
    ]
    kontrollu_erken_tamam = [
        x for x in izle_tum_tamam if bool(x.get("v11_kontrollu_erken_al"))
    ]
    guclu_al_izle_tamam = [
        x for x in izle_tum_tamam if bool(x.get("v11_guclu_al_izle"))
    ]
    erken_izle_tamam = [
        x for x in izle_tum_tamam
        if not bool(x.get("v11_kontrollu_erken_al"))
        and not bool(x.get("v11_guclu_al_izle"))
    ]
    kontrollu_ust_tamam = [
        x for x in filtre_tamam if bool(x.get("v11_kontrollu_ust_duzey"))
    ]
    seviye1_tamam = [
        x for x in filtre_tamam
        if int(x.get("v11_seviye", 0) or 0) == 1
        and not bool(x.get("v11_kontrollu_ust_duzey"))
    ]
    seviye2_tamam = [
        x for x in filtre_tamam if int(x.get("v11_seviye", 0) or 0) == 2
    ]
    kalite_kabul = [
        x for x in filtre_tamam if bool(x.get("v11_filtre_kabul"))
    ]
    canli_al_tamam = [
        x for x in filtre_tamam
        if bool(x.get("v11_filtre_kabul"))
        and x not in gec_teyit_tamam
        and x not in guclu_devam_tamam
        and x not in izle_tum_tamam
    ]
    filtre_veto = [x for x in filtre_tamam if not bool(x.get("v11_filtre_kabul"))]
    filtre_acik = [
        x for x in tum
        if not x.get("tamamlandi") and bool(x.get("v11_filtre_adayi"))
    ]
    asiri_rel_yolu = [
        x for x in filtre_tamam if bool(x.get("v11_yol_asiri_rel"))
    ]
    temiz_mom_yolu = [
        x for x in filtre_tamam if bool(x.get("v11_yol_temiz_momentum"))
    ]
    eleme_orani = (
        len(filtre_veto) / len(filtre_tamam) * 100.0
        if filtre_tamam else 0.0
    )
    toplam_iki = sum(
        1 for x in filtre_tamam if float(x.get("max_getiri", 0) or 0) >= 2.0
    )
    korunan_iki = sum(
        1 for x in kalite_kabul if float(x.get("max_getiri", 0) or 0) >= 2.0
    )
    iki_koruma = (korunan_iki / toplam_iki * 100.0) if toplam_iki else 0.0
    veto_yanlis = sum(
        1 for x in filtre_veto
        if float(x.get("max_getiri", 0) or 0) < 2.0
        and float(x.get("min_getiri", 0) or 0) <= V11_FILTRE_YANLIS_TEPKI
    )
    veto_yanlis_oran = (
        veto_yanlis / len(filtre_veto) * 100.0 if filtre_veto else 0.0
    )

    # Telegram'daki canlı sınıfların özellikle kısa +%3 hareket başarısını
    # karşılaştır. Küçük örneklemde yalnız geçici lider gösterilir; canlı
    # eşikler veya mesaj kapıları otomatik değiştirilmez.
    seviye_gruplari = [
        ("🛡️ Kontrollü Üst Düzey AL", kontrollu_ust_tamam),
        ("🏆 Üst Düzey AL", seviye1_tamam),
        ("🔕 Önceki Güçlü AL", seviye2_tamam),
        ("🌱 Eski Güçlü AL Profili/İzle", guclu_al_izle_tamam),
        ("🛡️ Kontrollü Erken AL", kontrollu_erken_tamam),
        ("🌱 İzle", erken_izle_tamam),
    ]
    dolu_seviyeler = [(ad, grup) for ad, grup in seviye_gruplari if grup]
    if dolu_seviyeler:
        uc_lider_ad, uc_lider_grup = max(
            dolu_seviyeler,
            key=lambda item: (_hedef_orani(item[1], 3), len(item[1])),
        )
        uc_lider_metni = (
            f"• Geçici +%3 lideri: {uc_lider_ad} | "
            f"+%3 %{_hedef_orani(uc_lider_grup, 3):.1f} | "
            f"n={len(uc_lider_grup)}\n"
        )
    else:
        uc_lider_metni = "• Geçici +%3 lideri: henüz tamamlanan ölçüm yok.\n"

    filtre_metni = (
        "\n\n🧹 V11 CANLI YUMUŞAK SÜZGEÇ\n"
        f"• Tamamlanan aday={len(filtre_tamam)} | kalite kabul={len(kalite_kabul)} | "
        f"kalite veto={len(filtre_veto)} | veto %{eleme_orani:.1f} | bekleyen={len(filtre_acik)}\n"
        f"• Kalite kabul: +%2 %{_hedef_orani(kalite_kabul, 2):.1f} | "
        f"+%3 %{_hedef_orani(kalite_kabul, 3):.1f} | +%5 %{_hedef_orani(kalite_kabul, 5):.1f}\n"
        f"• Kalite veto: +%2 %{_hedef_orani(filtre_veto, 2):.1f} | "
        f"+%3 %{_hedef_orani(filtre_veto, 3):.1f} | +%5 %{_hedef_orani(filtre_veto, 5):.1f}\n"
        f"• Kabul dağılımı: canlı AL={len(canli_al_tamam)} | "
        f"Kontrollü Erken={len(kontrollu_erken_tamam)} | "
        f"İZLE={len(erken_izle_tamam)} | Güçlü profilden İZLE={len(guclu_al_izle_tamam)} | "
        f"Güçlü Devam={len(guclu_devam_tamam)}\n"
        "\n🚀 V11 GÜÇLÜ DEVAM TEYİDİ\n"
        f"• Canlı bilgi mesajı: n={len(guclu_devam_tamam)} | "
        f"+%2 %{_hedef_orani(guclu_devam_tamam, 2):.1f} | "
        f"+%3 %{_hedef_orani(guclu_devam_tamam, 3):.1f} | "
        f"+%5 %{_hedef_orani(guclu_devam_tamam, 5):.1f} | "
        f"yanlış %{_yanlis_orani(guclu_devam_tamam):.1f}\n"
        f"• Önceki geç teyit/gölge: n={len(gec_teyit_tamam)} | "
        f"+%2 %{_hedef_orani(gec_teyit_tamam, 2):.1f} | "
        f"+%3 %{_hedef_orani(gec_teyit_tamam, 3):.1f} | "
        f"+%5 %{_hedef_orani(gec_teyit_tamam, 5):.1f} | "
        f"yanlış %{_yanlis_orani(gec_teyit_tamam):.1f}\n"
        f"• Koruma: 5dk >%{V11_GEC_D5_MAX:.1f} veya "
        f"10dk >%{V11_GEC_D10_MAX:.1f} veya RSI >{V11_GEC_RSI_MAX:.0f}; "
        "AL/SAT emri değildir; +%3 ve +%5 sonuçları ayrıca ölçülür.\n"
        "\n🧭 V11 MESAJ SINIFLARI — +%3 KARŞILAŞTIRMASI\n"
        f"• 🛡️ Kontrollü Üst Düzey AL: n={len(kontrollu_ust_tamam)} | "
        f"+%2 %{_hedef_orani(kontrollu_ust_tamam, 2):.1f} | "
        f"+%3 %{_hedef_orani(kontrollu_ust_tamam, 3):.1f} | "
        f"+%5 %{_hedef_orani(kontrollu_ust_tamam, 5):.1f} | "
        f"yanlış %{_yanlis_orani(kontrollu_ust_tamam):.1f}\n"
        f"• 🏆 Üst Düzey AL: n={len(seviye1_tamam)} | "
        f"+%2 %{_hedef_orani(seviye1_tamam, 2):.1f} | "
        f"+%3 %{_hedef_orani(seviye1_tamam, 3):.1f} | "
        f"+%5 %{_hedef_orani(seviye1_tamam, 5):.1f} | "
        f"yanlış %{_yanlis_orani(seviye1_tamam):.1f}\n"
        f"• 🔕 Önceki Güçlü AL: n={len(seviye2_tamam)} | "
        f"+%2 %{_hedef_orani(seviye2_tamam, 2):.1f} | "
        f"+%3 %{_hedef_orani(seviye2_tamam, 3):.1f} | "
        f"+%5 %{_hedef_orani(seviye2_tamam, 5):.1f} | "
        f"yanlış %{_yanlis_orani(seviye2_tamam):.1f}\n"
        f"• 🌱 Eski Güçlü AL Profili/İzle: n={len(guclu_al_izle_tamam)} | "
        f"+%2 %{_hedef_orani(guclu_al_izle_tamam, 2):.1f} | "
        f"+%3 %{_hedef_orani(guclu_al_izle_tamam, 3):.1f} | "
        f"+%5 %{_hedef_orani(guclu_al_izle_tamam, 5):.1f} | "
        f"yanlış %{_yanlis_orani(guclu_al_izle_tamam):.1f}\n"
        f"• 🛡️ Kontrollü Erken AL: n={len(kontrollu_erken_tamam)} | "
        f"+%3 %{_hedef_orani(kontrollu_erken_tamam, 3):.1f} | "
        f"+%6 %{_hedef_orani(kontrollu_erken_tamam, 6):.1f} | "
        f"+%10 %{_hedef_orani(kontrollu_erken_tamam, 10):.1f} | "
        f"yanlış %{_yanlis_orani(kontrollu_erken_tamam):.1f}\n"
        f"• 🌱 İzle: n={len(erken_izle_tamam)} | "
        f"+%2 %{_hedef_orani(erken_izle_tamam, 2):.1f} | "
        f"+%3 %{_hedef_orani(erken_izle_tamam, 3):.1f} | "
        f"+%5 %{_hedef_orani(erken_izle_tamam, 5):.1f} | "
        f"yanlış %{_yanlis_orani(erken_izle_tamam):.1f}\n"
        f"{uc_lider_metni}"
        "• Kalıcı +%3 lideri için sınıflarda en az 8 tamamlanmış sinyal beklenir; "
        "ölçüm canlı kararı otomatik değiştirmez.\n"
        "• Erken Yakalama puanı tek başına geç kalma vetosu değildir; "
        "zamanlama gerçek 5/10dk hareketi ve RSI ile, kalite ayrı puanlarla ölçülür.\n"
        f"• BEAM yolu (60dk iki fark ≥+{V11_ASIRI_REL_ESIK:.0f}): n={len(asiri_rel_yolu)} | "
        f"+%2 %{_hedef_orani(asiri_rel_yolu, 2):.1f} | "
        f"+%3 %{_hedef_orani(asiri_rel_yolu, 3):.1f} | "
        f"+%5 %{_hedef_orani(asiri_rel_yolu, 5):.1f}\n"
        f"• HOT yolu (3/5dk pozitif, 4 vadenin ≥{V11_TEMIZ_MOM_MIN_POZITIF}'ü pozitif): "
        f"n={len(temiz_mom_yolu)} | +%2 %{_hedef_orani(temiz_mom_yolu, 2):.1f} | "
        f"+%3 %{_hedef_orani(temiz_mom_yolu, 3):.1f} | "
        f"+%5 %{_hedef_orani(temiz_mom_yolu, 5):.1f}\n"
        f"• Kalite süzgeci +%2 hareket koruma %{iki_koruma:.1f} | "
        f"elenenlerde yanlış tepki %{veto_yanlis_oran:.1f}\n"
        "• BEAM/HOT yolu kalite süzgecinde korunur; fakat giriş zamanı korumasını "
        "geçmek zorundadır. Parçalı/sönen momentum ve birleşik zayıflık ayrıca ayıklanır."
    )

    birikim_raporu = _birikim_rapor_metni()
    mesaj = (
        f"📊 3 GÜNLÜK +%{V11_RAPOR_BASARI_ESIGI:g} / YANLIŞ SİNYAL RAPORU — {YUZDE5_RAPOR_ETIKETI}\n\n"
        f"Tamamlanan sinyal: {len(tamam)}\n"
        f"✅ +%{V11_RAPOR_BASARI_ESIGI:g} yapan: {len(basarili)}\n"
        f"❌ Yanlış sinyal (-%2.5): {len(yanlis)}\n"
        f"➖ Nötr/yetersiz: {len(notr)}\n"
        f"🎯 Ham +%{V11_RAPOR_BASARI_ESIGI:g} başarı: %{ham_oran:.1f}\n"
        f"⚠️ Yanlış sinyal oranı: %{yanlis_oran:.1f}\n"
        f"🧠 Net sinyal kalitesi: %{net_kalite:.1f}\n"
        f"📈 Ortalama tepe getiri: %{ort_tepe:+.2f}\n"
        f"📉 Ortalama dip getiri: %{ort_dip:+.2f}\n"
        f"⏳ Henüz tamamlanmayan: {len(acik)}"
        f"{filtre_metni}\n\n"
        f"{birikim_raporu}"
        f"Not: Başarı = AL sonrası 3 saat içinde en az +%{V11_RAPOR_BASARI_ESIGI:g} tepe. "
        f"Yanlış = +%{V11_RAPOR_BASARI_ESIGI:g} görmeden en az -%2.5 ters hareket."
    )
    print(mesaj)
    rapor_gonderimleri = [telegram_gonder(mesaj)]

    # Telegram'ın tek mesaj sınırını zorlamamak için aynı raporun Top10 keşif
    # bölümü hemen arkasından ayrı mesaj olarak gider.
    top10_raporu = top10_kacan_hareket_raporu(pencere_bas, pencere_son)
    print(top10_raporu)
    rapor_gonderimleri.append(telegram_gonder(top10_raporu))

    giris_raporu = giris_zamani_deneyi_raporu(pencere_bas, pencere_son)
    print(giris_raporu)
    rapor_gonderimleri.append(telegram_gonder(giris_raporu))
    v14_rapor = v14_yol_raporu(pencere_bas, pencere_son)
    print(v14_rapor)
    rapor_gonderimleri.append(telegram_gonder(v14_rapor))
    _yuzde5_rapor_durumunu_kaydet(planli_ts, rapor_gonderimleri)


_PIYASA_DEVAM_HAFIZA = []
PIYASA_DEVAM_HAFIZA_SN = 180

_GELISTIRME_META_DOSYA = os.path.join(_AL_DEFAULT_DIR, "assistant_gelistirme_meta.json")

# 48 saatlik aynı-coin sinyal sırası.
# İlk AL = 1️⃣, aynı coin 48 saat içinde tekrar AL verirse 2️⃣/3️⃣...
# 48 saatten eski sinyaller yeni döngüye taşınmaz. Önceki sinyal +%5 gördüyse başlıkta belirtilir.
SINYAL_SIRA_PENCERE = 48 * 60 * 60
SINYAL_SIRA_DOSYA = os.path.join(_AL_DEFAULT_DIR, "assistant_sinyal_sira_48s.json")

def _sinyal_sira_yukle():
    try:
        if os.path.exists(SINYAL_SIRA_DOSYA):
            with open(SINYAL_SIRA_DOSYA, "r", encoding="utf-8") as f:
                veri = json.load(f)
                return veri if isinstance(veri, dict) else {}
    except Exception as e:
        print("Sinyal sıra dosyası okunamadı:", e)
    return {}

def _sinyal_sira_kaydet():
    try:
        os.makedirs(os.path.dirname(os.path.abspath(SINYAL_SIRA_DOSYA)), exist_ok=True)
        with open(SINYAL_SIRA_DOSYA, "w", encoding="utf-8") as f:
            json.dump(SINYAL_SIRA_GECMISI, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print("Sinyal sıra dosyası yazılamadı:", e)

def _sinyal_sira_hazirla(symbol):
    now = time.time()
    gecmis = SINYAL_SIRA_GECMISI.get(symbol, [])
    aktif = [x for x in gecmis if now - float(x.get("ts", 0) or 0) <= SINYAL_SIRA_PENCERE]
    SINYAL_SIRA_GECMISI[symbol] = aktif
    sira = len(aktif) + 1
    onceki_5 = any(bool(x.get("hit5")) for x in aktif)
    return sira, onceki_5

def _sinyal_sira_ekle(symbol, fiyat):
    now = time.time()
    aktif = [x for x in SINYAL_SIRA_GECMISI.get(symbol, []) if now - float(x.get("ts", 0) or 0) <= SINYAL_SIRA_PENCERE]
    event_id = f"{symbol}-{int(now*1000)}"
    aktif.append({"id": event_id, "ts": now, "fiyat": float(fiyat or 0), "hit5": False})
    SINYAL_SIRA_GECMISI[symbol] = aktif
    _sinyal_sira_kaydet()
    return event_id

def _sinyal_sira_hit5_isaretle(symbol, event_id=None):
    degisti = False
    for x in reversed(SINYAL_SIRA_GECMISI.get(symbol, [])):
        if event_id is None or x.get("id") == event_id:
            if not x.get("hit5"):
                x["hit5"] = True
                degisti = True
            break
    if degisti:
        _sinyal_sira_kaydet()

def _sira_etiketi(n):
    return f"{int(n)}️⃣"

SINYAL_SIRA_GECMISI = _sinyal_sira_yukle()

def _gelistirme_son_zaman_yukle():
    try:
        if os.path.exists(_GELISTIRME_META_DOSYA):
            with open(_GELISTIRME_META_DOSYA, "r", encoding="utf-8") as f:
                return float((json.load(f) or {}).get("son_rapor", 0) or 0)
    except Exception:
        pass
    return 0.0

def _gelistirme_son_zaman_kaydet(ts):
    try:
        klasor = os.path.dirname(os.path.abspath(_GELISTIRME_META_DOSYA))
        if klasor:
            os.makedirs(klasor, exist_ok=True)
        with open(_GELISTIRME_META_DOSYA, "w", encoding="utf-8") as f:
            json.dump({"son_rapor": float(ts)}, f)
    except Exception as e:
        print("Geliştirme rapor zamanı kaydedilemedi:", e)

SON_GELISTIRME_RAPOR_ZAMANI = _gelistirme_son_zaman_yukle()

# Haftalık rapor başlangıcı:
# Meta dosyası ilk kez yoksa deploy anını başlangıç kabul eder.
# Böylece yeterli kayıt olsa bile ilk açılışta hemen rapor göndermez;
# ilk rapor 7 gün sonra gelir. /data volume varsa tarih deploylarda korunur.
if not SON_GELISTIRME_RAPOR_ZAMANI:
    SON_GELISTIRME_RAPOR_ZAMANI = time.time()
    _gelistirme_son_zaman_kaydet(SON_GELISTIRME_RAPOR_ZAMANI)





def _pct(yeni, eski):
    try:
        yeni = float(yeni)
        eski = float(eski)
        return ((yeni / eski) - 1.0) * 100 if eski else 0.0
    except Exception:
        return 0.0


def dakika_veri_getir(symbol, dakika=20):
    simdi = int(time.time())
    url = (
        f"https://graph-api.btcturk.com/v1/klines/history?"
        f"symbol={symbol}&resolution=1&from={simdi - (dakika * 60)}&to={simdi}"
    )
    r = requests.get(url, timeout=8)
    r.raise_for_status()
    return r.json()


def _pct_son(c, n):
    if len(c) <= n or not c[-1-n]:
        return 0.0
    return ((c[-1] - c[-1-n]) / c[-1-n]) * 100


def mikro_ivme_hesapla(symbol):
    """1-3-5-10 dk fiyat/hacim ivmesi. Ana motoru bozmaz, erken adayı destekler."""
    try:
        d = dakika_veri_getir(symbol, 20)
        c = d.get("c", [])
        l = d.get("l", [])
        v = d.get("v", [])
        if len(c) < 12 or len(v) < 12:
            return {}

        d1 = _pct_son(c, 1)
        d3 = _pct_son(c, 3)
        d5 = _pct_son(c, 5)
        d10 = _pct_son(c, 10)

        prev5 = sum(v[-6:-1]) / 5 if sum(v[-6:-1]) > 0 else 0
        hacim1x = (v[-1] / prev5) if prev5 > 0 else 0
        son3 = sum(v[-3:]) / 3
        once3 = sum(v[-6:-3]) / 3
        hacim_ivme = (son3 / once3) if once3 > 0 else 0

        # Öğrenme botuyla aynı mantıkta 3dk hacim / 10dk ortalama oranı.
        son10_ort = (sum(v[-10:]) / 10) if len(v) >= 10 and sum(v[-10:]) > 0 else 0
        vr310 = (son3 / son10_ort) if son10_ort > 0 else 0

        # Son 5 kapanıştaki yükselen adım yüzdesi (0/25/50/75/100).
        stair5 = None
        if len(c) >= 5:
            ks5 = c[-5:]
            stair5 = sum(1 for i in range(1, 5) if ks5[i] >= ks5[i-1]) / 4 * 100

        basamak = False
        if len(c) >= 6:
            ks = c[-5:]
            ds = l[-5:] if len(l) >= 5 else ks
            yukselen_k = sum(1 for i in range(1, 5) if ks[i] >= ks[i-1]) >= 3
            yukselen_d = sum(1 for i in range(1, 5) if ds[i] >= ds[i-1]) >= 3
            basamak = yukselen_k and yukselen_d

        fiyat_ivme = d1 > 0 and d3 > 0 and (
            d1 >= (d3 / 3.0) * 1.15 or (d3 / 3.0) >= (d5 / 5.0) * 1.10
        )
        hacim_ivmeleniyor = hacim1x >= 1.35 or hacim_ivme >= 1.25
        sisti = d10 >= 6.5 or d5 >= 5.0 or d3 >= 4.0

        skor = 0
        if d1 >= 0.15: skor += 10
        if d1 >= 0.30: skor += 8
        if d3 >= 0.45: skor += 12
        if d3 >= 0.80: skor += 8
        if d5 >= 0.70: skor += 10
        if 0.8 <= d10 <= 5.5: skor += 8
        if hacim1x >= 1.35: skor += 12
        if hacim1x >= 1.80: skor += 8
        if hacim_ivme >= 1.25: skor += 10
        if fiyat_ivme: skor += 7
        if hacim_ivmeleniyor: skor += 7
        if basamak: skor += 10
        if sisti: skor -= 30

        return {
            "d1": round(d1, 3), "d3": round(d3, 3),
            "d5": round(d5, 3), "d10": round(d10, 3),
            "hacim1x": round(hacim1x, 2),
            "hacim_ivme": round(hacim_ivme, 2),
            "vr310": round(vr310, 2),
            "stair5": round(stair5, 1) if stair5 is not None else None,
            "fiyat_ivme": fiyat_ivme,
            "hacim_ivmeleniyor": hacim_ivmeleniyor,
            "basamak": basamak,
            "sisti": sisti,
            "skor": max(0, min(100, skor)),
        }
    except Exception as e:
        print(f"[MIKRO] {symbol}: {e}")
        return {}


def destek_skorlari(aday):
    """Giriş/Devam puanları bilgi amaçlıdır; tek başına AL'ı engellemez."""
    t = aday.get("teknik") or {}
    m = aday.get("mikro") or {}
    rsi = t.get("rsi")
    adx = t.get("adx")
    macd = t.get("macd_hist")
    ema20, ema50 = t.get("ema20"), t.get("ema50")
    fiyat = float(aday.get("fiyat", 0) or 0)

    ema_ok = ema20 is not None and ema50 is not None and ema20 > ema50 and fiyat > ema20
    macd_ok = macd is not None and macd > 0

    giris = 40
    if ema_ok: giris += 15
    if macd_ok: giris += 12
    if rsi is not None and 50 <= rsi <= 68: giris += 12
    elif rsi is not None and 68 < rsi <= 75: giris += 5
    elif rsi is not None and rsi > 78: giris -= 12
    if adx is not None and adx >= 30: giris += 10
    elif adx is not None and adx >= 25: giris += 6
    if m.get("basamak"): giris += 6
    if float(m.get("hacim_ivme", 0) or 0) >= 1.25: giris += 5

    devam = 35
    devam += min(20, max(0, float(aday.get("ai_skoru", 0) or 0) - 70) * 0.5)
    devam += min(15, max(0, float(aday.get("radar_skoru", 0) or 0) - 55) * 0.35)
    if adx is not None and adx >= 30: devam += 10
    if macd_ok: devam += 8
    if aday.get("btcden_guclu"): devam += 6
    if aday.get("momentum_hizlaniyor"): devam += 4
    if aday.get("hacim_hizlaniyor"): devam += 4

    return round(max(0, min(100, giris)), 1), round(max(0, min(100, devam)), 1)



def bes_plus_benzerlik_skoru(aday):
    """
    +%5 ve üstü giden örneklerde tekrar eden yapıya benzerliği yalnızca ETİKETLEMEK için hesaplar.
    KRİTİK: Bu skor AL/BEKLE/SAT kararını, aday havuzunu, sıralamayı veya Telegram gönderim filtresini DEĞİŞTİRMEZ.
    """
    m = aday.get("mikro") or {}
    devam = float(aday.get("devam_gucu", 0) or 0)
    kal = float(aday.get("kalicilik_skoru", 0) or 0)
    rel = int(aday.get("goreceli_guc_bonus", 0) or 0)
    hacim = float(aday.get("hacim", 0) or 0)
    radar = float(aday.get("radar_skoru", 0) or 0)
    d1 = float(m.get("d1", 0) or 0)
    d3 = float(m.get("d3", 0) or 0)
    d5 = float(m.get("d5", 0) or 0)
    d10 = float(m.get("d10", 0) or 0)

    skor = 0.0
    nedenler = []

    # En belirgin ortaklıklar: Devam + Kalıcılık + 60dk göreceli güç.
    if devam >= 80:
        skor += 22; nedenler.append("Devam 80+")
    elif devam >= 70:
        skor += 18; nedenler.append("Devam 70+")
    elif devam >= 65:
        skor += 14; nedenler.append("Devam 65+")
    elif devam >= 60:
        skor += 7

    # Kalıcılıkta "daha yüksek = daha iyi" varsayımını kaldır.
    # 95+ bölgesi doygun/geç kalmış hareket ihtimali taşıdığı için ek ödül almaz.
    if kal >= 95:
        skor += 8; nedenler.append("Kalıcılık 95+ (doygunluk izle)")
    elif kal >= 90:
        skor += 16; nedenler.append("Kalıcılık 90-94")
    elif kal >= 88:
        skor += 13; nedenler.append("Kalıcılık 88-89")

    if rel >= 2:
        skor += 18; nedenler.append("60dk göreceli güç +2")
    elif rel == 1:
        skor += 7

    # Çoklu momentum: tek pencere yerine birkaç pencerenin aynı yönü desteklemesi.
    poz = sum(x > 0 for x in (d1, d3, d5, d10))
    if poz == 4:
        skor += 14; nedenler.append("1/3/5/10dk birlikte pozitif")
    elif poz >= 3:
        skor += 10; nedenler.append("çoklu momentum pozitif")
    elif d3 > 0 and d5 > 0:
        skor += 6

    # Basamaklı trend artık tek başına pozitif bonus değildir.
    # Son öğrenme sonuçlarında ayırıcı olmadığı / ters çalışabildiği görüldüğü için
    # yalnız gözlem bilgisi olarak tutulur.
    if aday.get("basamakli_trend"):
        nedenler.append("basamaklı trend")
    if aday.get("momentum_hizlaniyor"):
        skor += 6; nedenler.append("momentum hızlanıyor")
    if aday.get("btc_farki_aciliyor"):
        skor += 5; nedenler.append("BTC farkı açılıyor")
    if aday.get("hacim_hizlaniyor"):
        skor += 4; nedenler.append("hacim hızlanıyor")
    if aday.get("lider_gucleniyor"):
        skor += 3

    # Radar/hacim destekleyici; sert şart değil. ZK/ALLO/ARX gibi örnekleri kaybetmemek için düşük ağırlık.
    if hacim >= 8:
        skor += 8; nedenler.append("hacim 8x+")
    elif hacim >= 4:
        skor += 6
    elif hacim >= 1.8:
        skor += 3

    if radar >= 85:
        skor += 6
    elif radar >= 65:
        skor += 4
    elif radar >= 50:
        skor += 2

    return round(max(0, min(100, skor)), 1), nedenler

def kalicilik_skoru_hesapla(aday):
    """Kalıcılık skoru yalnızca bilgi üretir; karar ve filtreleri değiştirmez."""
    symbol = aday.get("symbol", "")
    t = aday.get("teknik") or {}
    m = aday.get("mikro") or {}

    fiyat = float(aday.get("fiyat", 0) or 0)
    hacim = float(aday.get("hacim", 0) or 0)
    d1 = float(m.get("d1", 0) or 0)
    d3m = float(m.get("d3", 0) or 0)
    d5m = float(m.get("d5", 0) or 0)
    d10m = float(m.get("d10", 0) or 0)
    degisim3 = float(aday.get("degisim3", 0) or 0)
    btc_fark3 = float(aday.get("btc_fark3", 0) or 0)
    adx = t.get("adx")
    rsi = t.get("rsi")
    macd = t.get("macd_hist")
    ema20, ema50 = t.get("ema20"), t.get("ema50")

    ema_ok = ema20 is not None and ema50 is not None and fiyat > 0 and ema20 > ema50 and fiyat > ema20
    macd_ok = macd is not None and macd > 0

    skor = 35.0
    nedenler = []

    if ema_ok:
        skor += 8; nedenler.append("EMA trendi korunuyor")
    if macd_ok:
        skor += 7; nedenler.append("MACD pozitif")
    if adx is not None:
        if adx >= 40:
            skor += 14; nedenler.append("ADX çok güçlü")
        elif adx >= 30:
            skor += 10; nedenler.append("ADX güçlü")
        elif adx >= 25:
            skor += 5
        elif adx < 20:
            skor -= 8

    if hacim >= 8:
        skor += 10; nedenler.append("hacim çok güçlü")
    elif hacim >= 5:
        skor += 8; nedenler.append("hacim güçlü")
    elif hacim >= 2:
        skor += 4
    elif hacim < 0.8:
        skor -= 6

    if aday.get("hacim_hizlaniyor"):
        skor += 5; nedenler.append("hacim hızlanıyor")
    if aday.get("momentum_hizlaniyor"):
        skor += 4; nedenler.append("momentum hızlanıyor")
    if aday.get("btc_farki_aciliyor"):
        skor += 4; nedenler.append("BTC farkı açılıyor")
    if aday.get("lider_gucleniyor"):
        skor += 4; nedenler.append("liderlik güçleniyor")
    if aday.get("basamakli_trend"):
        nedenler.append("basamaklı yapı")

    if btc_fark3 >= 2:
        skor += 7; nedenler.append("BTC'den belirgin güçlü")
    elif btc_fark3 >= 0.5:
        skor += 4
    elif btc_fark3 < -1:
        skor -= 7

    if d3m > 0 and d5m > 0 and d10m > 0:
        skor += 5
    if 0.5 <= d10m <= 5.5:
        skor += 4
    # Mikro basamak da artık tek başına puan artırmaz.
    if m.get("basamak"):
        pass
    if m.get("sisti") or d10m >= 7 or d5m >= 5:
        skor -= 12; nedenler.append("kısa vadede şişme riski")
    if d1 < -0.8 and d3m < 0:
        skor -= 5

    if rsi is not None:
        if 52 <= rsi <= 70:
            skor += 5
        elif 70 < rsi <= 77:
            skor += 1
        elif rsi > 82:
            skor -= 10; nedenler.append("RSI aşırı sıcak")
        elif rsi < 45:
            skor -= 6

    hist = kalicilik_gecmisi.setdefault(symbol, [])
    if hist:
        sonlar = hist[-3:]
        hacim_koruma = sum(1 for x in sonlar if hacim >= x.get("hacim", hacim) * 0.80)
        trend_koruma = sum(1 for x in sonlar if degisim3 >= x.get("degisim3", degisim3) - 0.50)
        btc_koruma = sum(1 for x in sonlar if btc_fark3 >= x.get("btc_fark3", btc_fark3) - 0.40)
        n = len(sonlar)
        if n >= 2 and hacim_koruma >= n - 1:
            skor += 6; nedenler.append("hacim birkaç taramadır korunuyor")
        if n >= 2 and trend_koruma >= n - 1:
            skor += 7; nedenler.append("3s güç birkaç taramadır korunuyor")
        if n >= 2 and btc_koruma >= n - 1:
            skor += 4
        if n >= 2 and hacim_koruma == 0 and trend_koruma == 0:
            skor -= 8; nedenler.append("güç hızlı sönüyor")

    hist.append({"zaman": time.time(), "hacim": hacim, "degisim3": degisim3, "btc_fark3": btc_fark3, "d1": d1, "d3m": d3m})
    if len(hist) > KALICILIK_GECMIS_UZUNLUK:
        del hist[:-KALICILIK_GECMIS_UZUNLUK]

    skor = round(max(0, min(100, skor)), 1)

    # Aşırı yüksek Kalıcılık geçmişte her zaman daha iyi devam anlamına gelmedi.
    # 95+ olduğunda doygunluk/geç kalma riski için yumuşak ceza uygula.
    # Bu sert veto değildir; yalnız bilgi skorunu yeniden kalibre eder.
    if skor >= 95:
        skor = round(max(0, skor - 8), 1)
        nedenler.append("kalıcılık doygunluk cezası")

    if skor >= 80:
        etiket = "Uzun devam adayı"
    elif skor >= 68:
        etiket = "Devam güçlü"
    elif skor >= 55:
        etiket = "Orta / izle"
    else:
        etiket = "Hızlı hareket / dönüş riski"
    return skor, etiket, nedenler[:4]


def bes_fiyat_teyit_baslat(aday, bes_skor=None):
    """90+ 5+ Benzer profili için fiyat devam teyidini başlatır; işlem kararına ETKİ ETMEZ."""
    try:
        symbol = aday.get("symbol")
        fiyat = float(aday.get("fiyat", 0) or 0)
    except Exception:
        return

    if not symbol or fiyat <= 0:
        return

    # Aynı güçlü profil için aktif teyidi yeniden başlatıp süreyi uzatma.
    mevcut = BES_FIYAT_TEYIT.get(symbol)
    if mevcut and mevcut.get("aktif"):
        return

    BES_FIYAT_TEYIT[symbol] = {
        "aktif": True,
        "baslangic_fiyati": fiyat,
        "baslangic_zamani": time.time(),
        "maks_getiri": 0.0,
        "ardisik_tutunma": 0,
        "teyit_gonderildi": False,
    }


def bes_fiyat_teyit_guncelle(fiyatlar):
    """Mevcut 15 sn ticker akışıyla gönderilmiş AL sonrası gerçek fiyat devamını teyit eder."""
    if not BES_FIYAT_TEYIT:
        return

    simdi = time.time()
    for symbol, p in list(BES_FIYAT_TEYIT.items()):
        if not p.get("aktif"):
            continue

        if simdi - float(p.get("baslangic_zamani", simdi)) > BES_FIYAT_TEYIT_SURESI:
            p["aktif"] = False
            continue

        fiyat = fiyatlar.get(symbol)
        if not fiyat:
            continue

        baslangic = float(p.get("baslangic_fiyati", fiyat) or fiyat)
        if baslangic <= 0:
            continue

        getiri = _pct(fiyat, baslangic)
        p["maks_getiri"] = max(float(p.get("maks_getiri", 0) or 0), getiri)

        # +%0.35 üzerinde iki ardışık 15 sn kontrol = tutunma;
        # teyit için ayrıca pencere içinde en az +%0.50 görülmüş olmalı.
        if getiri >= BES_FIYAT_TEYIT_TUTUNMA:
            p["ardisik_tutunma"] = int(p.get("ardisik_tutunma", 0) or 0) + 1
        else:
            p["ardisik_tutunma"] = 0

        if (
            not p.get("teyit_gonderildi")
            and float(p.get("maks_getiri", 0) or 0) >= BES_FIYAT_TEYIT_HEDEF
            and int(p.get("ardisik_tutunma", 0) or 0) >= BES_FIYAT_TEYIT_ARDISIK
        ):
            p["teyit_gonderildi"] = True
            p["aktif"] = False
            gorunen = symbol[:-3] if symbol.endswith("TRY") else symbol
            mesaj = (
                f"🚀 {kalin_coin_yazisi(gorunen)} | ✅ FİYAT DEVAMI TEYİTLİ\n"
                f"Başlangıç: {baslangic:.4f} | Güncel: {fiyat:.4f} | Devam: %{getiri:+.2f}\n"
                f"📈 AL sonrası fiyat devamı onaylandı."
            )
            print(mesaj)
            telegram_gonder(mesaj)


def _al_takip_yukle():
    """Deploy/restart sonrasında açık +%3 takiplerini Railway Volume'dan geri yükler."""
    try:
        if os.path.exists(AL_TAKIP_DOSYA):
            with open(AL_TAKIP_DOSYA, "r", encoding="utf-8") as f:
                veri = json.load(f)
            if isinstance(veri, dict):
                return {
                    str(symbol): kayit
                    for symbol, kayit in veri.items()
                    if isinstance(kayit, dict)
                    and kayit.get("aktif")
                    and float(kayit.get("giris", 0) or 0) > 0
                }
    except Exception as e:
        print("AL takip dosyası okunamadı:", e)
    return {}


def _al_takip_kaydet():
    """Açık +%3 takiplerini atomik yazar; yarım JSON ile takip kaybını önler."""
    try:
        klasor = os.path.dirname(os.path.abspath(AL_TAKIP_DOSYA))
        if klasor:
            os.makedirs(klasor, exist_ok=True)
        gecici = AL_TAKIP_DOSYA + ".tmp"
        with open(gecici, "w", encoding="utf-8") as f:
            json.dump(AL_TAKIP, f, ensure_ascii=False, indent=2)
        os.replace(gecici, AL_TAKIP_DOSYA)
    except Exception as e:
        print("AL takip dosyası yazılamadı:", e)


def _izle_takip_yukle():
    """Deploy/restart sonrasında açık 🌱 İZLE +%3 takiplerini geri yükler."""
    try:
        if os.path.exists(IZLE_TAKIP_DOSYA):
            with open(IZLE_TAKIP_DOSYA, "r", encoding="utf-8") as f:
                veri = json.load(f)
            if isinstance(veri, dict):
                return {
                    str(symbol): kayit
                    for symbol, kayit in veri.items()
                    if isinstance(kayit, dict)
                    and kayit.get("aktif")
                    and float(kayit.get("giris", 0) or 0) > 0
                }
    except Exception as e:
        print("İZLE hedef takip dosyası okunamadı:", e)
    return {}


def _izle_takip_kaydet():
    try:
        klasor = os.path.dirname(os.path.abspath(IZLE_TAKIP_DOSYA))
        if klasor:
            os.makedirs(klasor, exist_ok=True)
        gecici = f"{IZLE_TAKIP_DOSYA}.{os.getpid()}.tmp"
        with open(gecici, "w", encoding="utf-8") as f:
            json.dump(IZLE_TAKIP, f, ensure_ascii=False, indent=2)
            f.flush()
            os.fsync(f.fileno())
        os.replace(gecici, IZLE_TAKIP_DOSYA)
    except Exception as e:
        print("İZLE hedef takip dosyası yazılamadı:", e)


# V14: canlı fırsat yollarını aynı 3 saatlik giriş-fiyatı cetvelinde ölç.
# Ani Hareket ve Güçlü Devam için yalnız hedef bildirimlerini saymak
# kazanan yanlılığı yaratır; başarısızlar da kalıcı kaydedilir.
V14_KARSILASTIRMA_DOSYA = os.path.join(_AL_DEFAULT_DIR, "v11_v14_canli_yol_sonuclari.json")
V14_KARSILASTIRMA_SURESI = 3 * 60 * 60


def _v14_yukle():
    try:
        with open(V14_KARSILASTIRMA_DOSYA, "r", encoding="utf-8") as f:
            veri = json.load(f)
        return veri if isinstance(veri, list) else []
    except (OSError, ValueError, TypeError):
        return []


V14_YOL_KAYITLARI = _v14_yukle()


def _v14_kaydet():
    try:
        os.makedirs(os.path.dirname(os.path.abspath(V14_KARSILASTIRMA_DOSYA)), exist_ok=True)
        gecici = V14_KARSILASTIRMA_DOSYA + ".tmp"
        with open(gecici, "w", encoding="utf-8") as f:
            json.dump(V14_YOL_KAYITLARI, f, ensure_ascii=False)
        os.replace(gecici, V14_KARSILASTIRMA_DOSYA)
    except Exception as e:
        print("V14 karşılaştırma kaydı hatası:", e)


def v14_yol_baslat(symbol, fiyat, yol, metrikler=None):
    _qrecord(symbol,fiyat,yol,"live" if yol in ("ERKEN KIRILIM","ÜST DÜZEY ERKEN KIRILIM","ANİ ELİT") else "shadow",metrikler or {})
    try:
        fiyat = float(fiyat)
        if not symbol or fiyat <= 0 or not yol:
            return
        simdi = time.time()
        # Aynı yol ve aynı coin için 3 saat içinde tekrar bildirim sayma.
        if any(k.get("symbol") == symbol and k.get("yol") == yol
               and simdi - float(k.get("zaman", 0)) < V14_KARSILASTIRMA_SURESI
               for k in V14_YOL_KAYITLARI):
            return
        V14_YOL_KAYITLARI.append({
            "symbol": symbol, "yol": yol, "zaman": simdi, "giris": fiyat,
            "max_getiri": 0.0, "min_getiri": 0.0, "tamamlandi": False,
            "ilk_3_ts": None, "ilk_5_ts": None,
            "metrikler": metrikler or {},
        })
        _v14_kaydet()
    except Exception as e:
        print("V14 başlangıç hatası:", e)


def v14_yol_guncelle(ticker):
    fiyatlar = {}
    for coin in ticker:
        try:
            sym, fiyat = coin.get("pair", ""), float(coin.get("last", 0) or 0)
            if sym and fiyat > 0:
                fiyatlar[sym] = fiyat
        except (ValueError, TypeError, AttributeError):
            continue
    simdi, degisti = time.time(), False
    for k in V14_YOL_KAYITLARI:
        if k.get("tamamlandi"):
            continue
        giris = float(k.get("giris", 0) or 0)
        fiyat = fiyatlar.get(k.get("symbol"))
        if giris > 0 and fiyat:
            getiri = (fiyat / giris - 1) * 100
            k["max_getiri"] = max(float(k.get("max_getiri", 0)), getiri)
            k["min_getiri"] = min(float(k.get("min_getiri", 0)), getiri)
            if getiri <= -2.5 and k.get("ilk_stop_ts") is None:
                k["ilk_stop_ts"] = simdi
            for hedef in (3, 5, 6, 10, 20):
                if getiri >= hedef and k.get(f"ilk_{hedef}_ts") is None:
                    k[f"ilk_{hedef}_ts"] = simdi
            degisti = True
        if simdi - float(k.get("zaman", simdi)) >= V14_KARSILASTIRMA_SURESI:
            k["tamamlandi"] = True
            degisti = True
    if degisti:
        _v14_kaydet()


def v14_yol_raporu(baslangic, bitis):
    yollar = (("V11 GÜÇLÜ DEVAM", "🚀 Güçlü Devam [GÖLGE]"),
             ("ANİ ÜST DÜZEY", "🏆 Emir Defteri [ESKİ/GÖLGE]"),
             ("ANİ TEYİTLİ", "⚡ Eski Ani Teyitli"),
             ("ANİ ELİT", "🚀 Ani Elit [CANLI]"),
             ("ERKEN KIRILIM", "🚨 Erken Kırılım [CANLI]"),
             ("ÜST DÜZEY ERKEN KIRILIM", "🚨🚀🚀 Üst Düzey Erken Kırılım [CANLI]"),
             ("ÜST DÜZEY ERKEN KIRILIM / FİYAT VETO", "Üst kırılım fiyat veto"),
             ("ANİ FİLTRE GÖLGE", "Ani Elenen [GÖLGE]"),
             ("ERKEN KIRILIM / FİYAT VETO", "Kırılım fiyat veto"),
             ("ANİ ELİT / FİYAT VETO", "Elit fiyat veto"),
             ("ANİ ÜST DÜZEY / FİYAT VETO", "Emir defteri fiyat veto"))
    satirlar = ["📊 V11 V21 ÜST / ERKEN KIRILIM / EMİR DEFTERİ / ANİ ELİT / GÖLGE KARŞILAŞTIRMASI", "3 saatlik giriş fiyatı baz alınır."]
    for kod, ad in yollar:
        tamam = [k for k in V14_YOL_KAYITLARI if k.get("yol") == kod
                 and k.get("tamamlandi") and baslangic <= float(k.get("zaman", 0)) < bitis]
        bekleyen = sum(1 for k in V14_YOL_KAYITLARI if k.get("yol") == kod
                       and not k.get("tamamlandi") and baslangic <= float(k.get("zaman", 0)) < bitis)
        n = len(tamam)
        def oran(test):
            return 100.0 * sum(bool(test(k)) for k in tamam) / n if n else 0.0
        satirlar.append(
            f"• {ad}: n={n} | +%3 %{oran(lambda k: k['max_getiri'] >= 3):.1f} | "
            f"+%5 %{oran(lambda k: k['max_getiri'] >= 5):.1f} | "
            f"+%6 %{oran(lambda k: k['max_getiri'] >= 6):.1f} | "
            f"+%10 %{oran(lambda k: k['max_getiri'] >= 10):.1f} | "
            f"yanlış %{oran(lambda k: k['max_getiri'] < 5 and k['min_getiri'] <= -2.5):.1f} | "
            f"+%20 %{oran(lambda k: k['max_getiri'] >= 20):.1f} | "
            f"bekleyen={bekleyen}"
        )
        yeni = [k for k in tamam if k.get("metrikler", {}).get("v11_uc_motor")]
        if yeni:
            temiz = sum(k.get("ilk_5_ts") is not None and (k.get("ilk_stop_ts") is None or k["ilk_5_ts"] < k["ilk_stop_ts"]) for k in yeni)
            yanlis = sum(k.get("ilk_stop_ts") is not None and (k.get("ilk_5_ts") is None or k["ilk_stop_ts"] <= k["ilk_5_ts"]) for k in yeni)
            satirlar.append(f"  Yeni sıralı ölçüm: n={len(yeni)} | temiz +%5={temiz} | önce -%2.5={yanlis}")
    satirlar.append("Not: Yanlış = +%5 görmeden -%2,5; fiyatların gözlendiği aralıklar ölçülür. "
                    "Başlıklar arasında gerçek kazanç garantisi yoktur.")
    return "\n".join(satirlar)


def izle_takip_baslat(aday):
    """İZLE mesajını üç saat; kaynağına özel hedef basamaklarıyla takip eder."""
    symbol = str(aday.get("symbol", "") or "")
    fiyat = float(aday.get("fiyat", 0) or 0)
    if not symbol or fiyat <= 0:
        return

    kaynak = str(aday.get("izle_kaynak", "") or "")
    hedef_esikleri = tuple(
        float(x) for x in (aday.get("izle_hedef_esikleri") or HEDEF_BILDIR_ESIKLERI)
    )
    mevcut = IZLE_TAKIP.get(symbol)
    if mevcut and mevcut.get("aktif"):
        # Aynı coin önce İZLE, sonra Güçlü Devam Teyidi aldıysa eski takibi
        # yükselt; hedefler teyit fiyatından yeniden ve ayrı kaynakla ölçülsün.
        if kaynak in ("ERKEN KIRILIM", "ÜST DÜZEY ERKEN KIRILIM"):
            if mevcut.get("kaynak") in ("ERKEN KIRILIM", "ÜST DÜZEY ERKEN KIRILIM"):
                return
        elif kaynak != "V11 GÜÇLÜ DEVAM" or mevcut.get("kaynak") in ("ERKEN KIRILIM", "ÜST DÜZEY ERKEN KIRILIM"):
            return

    IZLE_TAKIP[symbol] = {
        "aktif": True,
        "giris": fiyat,
        "hedef_bildirildi": False,
        "bildirilen_esikler": [],
        "baslangic_zamani": time.time(),
        "kontrollu_erken_al": bool(aday.get("v11_kontrollu_erken_al")),
        "kaynak": kaynak,
        "hedef_esikleri": list(hedef_esikleri),
    }
    _izle_takip_kaydet()


def _izle_hedef_ogrenmede_isaretle(symbol, baslangic_zamani, esik):
    """Aynı İZLE hedefini deploy sonrasında yeniden bildirmeyi engeller."""
    for k in reversed(AL_OGRENME_KAYITLARI):
        if (
            str(k.get("symbol", "")) == str(symbol)
            and str(k.get("kayit_tipi", "")) == "v11_erken_izle"
            and abs(float(k.get("zaman", 0) or 0) - float(baslangic_zamani or 0)) <= 120
        ):
            k[f"izle_hedef{int(esik)}_bildirildi"] = True
            _al_ogrenme_kaydet()
            return


def _izle_takip_ogrenmeden_tamamla():
    """Takip dosyası yoksa açık gerçek Telegram İZLE kayıtlarından onarır."""
    simdi = time.time()
    degisti = False
    for k in AL_OGRENME_KAYITLARI:
        if (
            str(k.get("kayit_tipi", "")) != "v11_erken_izle"
            or k.get("tamamlandi")
            or k.get("izle_hedef10_bildirildi")
        ):
            continue
        zaman = float(k.get("zaman", 0) or 0)
        if simdi - zaman >= AL_OGRENME_SURESI:
            continue
        symbol = str(k.get("symbol", "") or "")
        giris = float(k.get("giris", 0) or 0)
        mevcut = IZLE_TAKIP.get(symbol)
        if not symbol or giris <= 0 or (mevcut and mevcut.get("aktif")):
            continue
        IZLE_TAKIP[symbol] = {
            "aktif": True,
            "giris": giris,
            "hedef_bildirildi": False,
            "bildirilen_esikler": [
                esik for esik in HEDEF_BILDIR_ESIKLERI
                if k.get(f"izle_hedef{int(esik)}_bildirildi")
                or (esik == 3.0 and k.get("izle_hedef5_bildirildi"))
            ],
            "baslangic_zamani": zaman,
            "kontrollu_erken_al": bool(k.get("v11_kontrollu_erken_al")),
        }
        degisti = True
    if degisti:
        _izle_takip_kaydet()


V21_BUYUK_KAYNAKLAR = ("ERKEN KIRILIM", "ÜST DÜZEY ERKEN KIRILIM", "ANİ ELİT")
V21_BUYUK_HEDEFLER = (3., 6., 10., 20., 30., 50.)


def v21_devam_kontrol(symbol, p, fiyat, getiri, simdi):
    # Yalnız hedef sonrası; mevcut giriş motorlarına müdahale etmez.
    tepe = max(float(p.get("v21_tepe", fiyat)), fiyat)
    p["v21_tepe"] = tepe
    ornek = [x for x in p.get("v21_ornek", []) if 0 <= simdi-x[0] <= 120]
    if not ornek or simdi-ornek[-1][0] >= 8:
        ornek.append([simdi, fiyat])
    p["v21_ornek"] = ornek
    if getiri < 10 and 10 not in p.get("bildirilen_esikler", []):
        return
    eski = [x for x in ornek if 45 <= simdi-x[0] <= 90]
    if not eski or simdi-float(p.get("v21_son_kontrol", 0)) < 60:
        return
    p["v21_son_kontrol"] = simdi
    mom = _pct(fiyat, min(eski, key=lambda x: abs(simdi-x[0]-60))[1])
    geri = -_pct(fiyat, tepe)
    teyit = ani_emir_defteri_teyidi({"symbol": symbol}) or {}
    if not all(k in teyit for k in ("islem_baskisi", "derinlik_orani", "spread")):
        return
    alici = float(teyit["islem_baskisi"])
    derinlik = float(teyit["derinlik_orani"])
    spread = float(teyit["spread"])
    durum = None
    if getiri >= 10 and mom >= .3 and alici >= .65 and derinlik >= 1.2 and spread <= .35 and geri < 2:
        durum = "devam"
    elif geri >= 2 and mom <= -.3 and (alici < .5 or derinlik < 1):
        durum = "kayip"
    if not durum:
        p["v21_aday"] = None
        return
    # İki ayrı ölçüm; aynı durum tekrar bildirilmez.
    if p.get("v21_aday") != durum:
        p["v21_aday"] = durum
        return
    if p.get("v21_durum") == durum:
        return
    baslik = "🚀 BÜYÜK HAREKET DEVAM EDİYOR" if durum == "devam" else "⚠️ GÜÇ KAYBI"
    mesaj = (f"{baslik} — {symbol.removesuffix('TRY')}\n"
             f"İlk sinyale göre: %{getiri:+.2f} | Zirveden düşüş: %{geri:.2f}\n"
             f"~60sn momentum: %{mom:+.2f} | Tahmini alıcı: %{alici*100:.1f}\n"
             f"Derinlik: {derinlik:.2f}x | Spread: %{spread:.2f}\n"
             "Deneysel takip uyarısı; AL/SAT emri değil.")
    if telegram_gonder(mesaj):
        p["v21_durum"] = durum


def izle_takip_guncelle(fiyatlar):
    """İZLE kaynağına özel hedef görülünce basamak mesajı yollar."""
    simdi = time.time()
    degisti = False
    for symbol, p in IZLE_TAKIP.items():
        if not p.get("aktif"):
            continue

        baslangic = float(p.get("baslangic_zamani", simdi) or simdi)
        if simdi - baslangic >= AL_OGRENME_SURESI:
            p["aktif"] = False
            degisti = True
            continue

        fiyat = float(fiyatlar.get(symbol, 0) or 0)
        giris = float(p.get("giris", 0) or 0)
        if fiyat <= 0 or giris <= 0:
            continue
        getiri = _pct(fiyat, giris)
        gorunen = symbol[:-3] if symbol.endswith("TRY") else symbol
        bildirilen = {
            float(x) for x in (p.get("bildirilen_esikler") or [])
        }
        hedef_esikleri = tuple(
            float(x) for x in (p.get("hedef_esikleri") or HEDEF_BILDIR_ESIKLERI)
        )
        buyuk = p.get("kaynak") in V21_BUYUK_KAYNAKLAR
        if buyuk:
            hedef_esikleri = V21_BUYUK_HEDEFLER
            p["hedef_esikleri"] = list(hedef_esikleri)
        for esik in hedef_esikleri:
            if getiri < esik or esik in bildirilen:
                continue
            kontrollu = bool(p.get("kontrollu_erken_al"))
            kaynak = str(p.get("kaynak", "") or "")
            if not kaynak:
                kaynak = "KONTROLLÜ ERKEN" if kontrollu else "İZLE"
            mesaj = (
                f"🎯 {kaynak} +%{esik:g} HEDEF GÖRÜLDÜ - {kalin_coin_yazisi(gorunen)}\n"
                f"Başlangıç: {giris:.4f} | Güncel: {fiyat:.4f}\n"
                f"Süre: {max(0, int((simdi-baslangic)/60))} dk\n"
                f"Getiri: %{getiri:+.2f}\n"
                f"Not: AL/SAT emri değil; {kaynak} adayının hedef sonucudur."
            )
            print(mesaj)
            if not telegram_gonder(mesaj):
                print(
                    symbol,
                    f"{kaynak} +%{esik:g} mesajı gönderilemedi; sonraki kontrolde tekrar denenecek.",
                )
                break
            bildirilen.add(esik)
            p["bildirilen_esikler"] = sorted(bildirilen)
            p["hedef_bildirildi"] = True
            _izle_hedef_ogrenmede_isaretle(symbol, baslangic, esik)
            degisti = True
            if esik >= max(hedef_esikleri) and not buyuk:
                p["aktif"] = False

        if buyuk:
            try:
                v21_devam_kontrol(symbol, p, fiyat, getiri, simdi)
            except Exception as e:
                print("V21 devam kontrol hatası", symbol, e)
            degisti = True

    if degisti:
        _izle_takip_kaydet()


def _al_takip_ogrenmeden_tamamla():
    """Takip dosyası yoksa son 3 saatteki gerçek Telegram AL kayıtlarından onarır."""
    simdi = time.time()
    degisti = False
    for k in AL_OGRENME_KAYITLARI:
        if str(k.get("kayit_tipi", "telegram")) != "telegram" or k.get("tamamlandi"):
            continue
        if simdi - float(k.get("zaman", 0) or 0) >= AL_OGRENME_SURESI:
            continue
        symbol = str(k.get("symbol", "") or "")
        giris = float(k.get("giris", 0) or 0)
        if not symbol or giris <= 0 or symbol in AL_TAKIP:
            continue
        AL_TAKIP[symbol] = {
            "aktif": True,
            "giris": giris,
            "kar_bildirildi": False,
            "bildirilen_esikler": [],
            "sinyal_event_id": k.get("sinyal_event_id"),
            "baslangic_zamani": float(k.get("zaman", simdi) or simdi),
        }
        degisti = True
    if degisti:
        _al_takip_kaydet()


def al_takip_baslat(aday):
    """Gerçek AL mesajı gönderilen coini yalnızca +%3 kâr bildirimi için takip eder."""
    symbol = aday.get("symbol")
    fiyat = float(aday.get("fiyat", 0) or 0)
    if not symbol or fiyat <= 0:
        return

    mevcut = AL_TAKIP.get(symbol)
    if mevcut and mevcut.get("aktif"):
        return

    AL_TAKIP[symbol] = {
        "aktif": True,
        "giris": fiyat,
        "kar_bildirildi": False,
        "bildirilen_esikler": [],
        "sinyal_event_id": aday.get("_sinyal_event_id"),
        "baslangic_zamani": time.time(),
    }
    _al_takip_kaydet()


def al_takip_guncelle(ticker):
    """
    Otomatik SAT/ÇIK yok.
    İlk AL fiyatına göre +%3/+%6/+%10 basamaklarını tek tek bildirir.
    """
    if not AL_TAKIP and not IZLE_TAKIP:
        return

    fiyatlar = {}
    for coin in ticker:
        try:
            sym = coin.get("pair", "")
            f = float(coin.get("last", 0) or 0)
            if sym and f > 0:
                fiyatlar[sym] = f
        except Exception:
            pass

    # Aynı 15 sn fiyat akışıyla 90+ profil sonrası gerçek fiyat devamını da kontrol et.
    bes_fiyat_teyit_guncelle(fiyatlar)

    al_takip_degisti = False
    simdi = time.time()
    for symbol, p in AL_TAKIP.items():
        if not p.get("aktif"):
            continue

        baslangic = float(p.get("baslangic_zamani", simdi) or simdi)
        if simdi - baslangic >= AL_OGRENME_SURESI:
            p["aktif"] = False
            al_takip_degisti = True
            continue

        fiyat = fiyatlar.get(symbol)
        if not fiyat:
            continue

        giris = float(p.get("giris", fiyat))
        getiri = _pct(fiyat, giris)

        bildirilen = {
            float(x) for x in (p.get("bildirilen_esikler") or [])
        }
        for esik in HEDEF_BILDIR_ESIKLERI:
            if getiri < esik or esik in bildirilen:
                continue
            if esik == 3.0:
                baslik = "💰 +%3 KÂR BÖLGESİ"
            elif esik == 6.0:
                baslik = "🚀 +%6 GÜÇLÜ DEVAM"
            else:
                baslik = "🔥 +%10 BÜYÜK HAREKET"
            mesaj = (
                f"{baslik} - {kalin_coin_yazisi(symbol[:-3] if symbol.endswith('TRY') else symbol)}\n"
                f"İlk AL: {giris:.4f} | Güncel: {fiyat:.4f}\n"
                f"Getiri: %{getiri:+.2f}\n"
                "Not: Çık emri değil; hareket basamağı bilgilendirmesidir."
            )
            print(mesaj)
            if not telegram_gonder(mesaj):
                print(
                    symbol,
                    f"+%{esik:g} mesajı gönderilemedi; sonraki 15 sn kontrolde tekrar denenecek.",
                )
                break
            bildirilen.add(esik)
            p["bildirilen_esikler"] = sorted(bildirilen)
            p["kar_bildirildi"] = True
            al_takip_degisti = True
            if esik >= max(HEDEF_BILDIR_ESIKLERI):
                p["aktif"] = False

    if al_takip_degisti:
        _al_takip_kaydet()

    izle_takip_guncelle(fiyatlar)

    # Aynı 15 sn ticker akışı AL öğrenmesini de günceller; ekstra API isteği oluşturmaz.
    al_ogrenme_guncelle(ticker)
    rejim_raporu_gerekirse_gonder()


def _rejim_etiketi(x, guclu=1.0, zayif=-1.0):
    try:
        x = float(x)
    except Exception:
        x = 0.0
    if x >= guclu:
        return "Güçlü"
    if x <= zayif:
        return "Zayıf"
    return "Yatay"


def _al_ogrenme_yukle():
    try:
        if os.path.exists(AL_OGRENME_DOSYA):
            with open(AL_OGRENME_DOSYA, "r", encoding="utf-8") as f:
                veri = json.load(f)
                if isinstance(veri, list):
                    return veri
    except Exception as e:
        print("AL öğrenme dosyası okunamadı:", e)
    return []


def _al_ogrenme_kaydet():
    try:
        klasor = os.path.dirname(os.path.abspath(AL_OGRENME_DOSYA))
        if klasor:
            os.makedirs(klasor, exist_ok=True)
        # Kümülatif öğrenme için geniş geçmiş tut.
        with open(AL_OGRENME_DOSYA, "w", encoding="utf-8") as f:
            json.dump(AL_OGRENME_KAYITLARI[-20000:], f, ensure_ascii=False)
    except Exception as e:
        print("AL öğrenme dosyası yazılamadı:", e)


def al_ogrenme_baslat(
    aday, btc_d, piyasa_fiyatlari, piyasa_medyan3, btc_giris,
    kayit_tipi="telegram",
):
    symbol = aday.get("symbol")
    giris = float(aday.get("fiyat", 0) or 0)
    if not symbol or giris <= 0:
        return

    # Aynı aktif Telegram veya aynı filtre gölgesi için ikinci kayıt açma.
    # Filtre gölgesi gerçek Telegram kaydını engellemez.
    for k in reversed(AL_OGRENME_KAYITLARI[-100:]):
        if (
            k.get("symbol") == symbol
            and not k.get("tamamlandi")
            and str(k.get("kayit_tipi", "telegram")) == str(kayit_tipi)
        ):
            return

    simdi = time.time()
    kayit = {
        "symbol": symbol,
        "zaman": simdi,
        "giris": giris,
        "max_getiri": 0.0,
        "min_getiri": 0.0,
        "son_getiri": None,
        "tamamlandi": False,
        "kayit_tipi": str(kayit_tipi),
        "btc_rejim": _rejim_etiketi(btc_d.get("3s", 0)),
        "btc_3s": round(float(btc_d.get("3s", 0) or 0), 3),
        "piyasa_rejim": _rejim_etiketi(piyasa_medyan3),
        "piyasa_medyan_3s": round(float(piyasa_medyan3 or 0), 3),
        "piyasa_giris_fiyatlari": piyasa_fiyatlari,
        "btc_giris": float(btc_giris or 0),
        "ai": float(aday.get("ai_skoru", 0) or 0),
        "erken": float(aday.get("erken_puan", 0) or 0),
        "giris_skoru": float(aday.get("giris_kalitesi", 0) or 0),
        "devam": float(aday.get("devam_gucu", 0) or 0),
        "kalicilik": float(aday.get("kalicilik_skoru", 0) or 0),
        # Genel Güç yalnız bilgi/öğrenme metriğidir; AL filtresini değiştirmez.
        "genel_guc": float(aday.get("genel_guc_skoru", 0) or 0),
        # Genel Güç alt bileşenleri: haftalık motor puanın hangi bloktan şiştiğini görebilsin.
        "skor_kalite": float(aday.get("genel_skor_kalite", 0) or 0),
        "momentum_kalite": float(aday.get("genel_momentum_kalite", 0) or 0),
        "piyasa_kalite": float(aday.get("genel_piyasa_kalite", 0) or 0),
        "neden_kalite": float(aday.get("genel_neden_kalite", 0) or 0),
        "neden_sayisi": int(aday.get("neden_sayisi", 0) or 0),
        "onemli_neden_sayisi": int(aday.get("onemli_neden_sayisi", 0) or 0),
        "neden_agirlikli_toplam": float(aday.get("neden_agirlikli_toplam", 0) or 0),
        "strateji_surumu": STRATEJI_SURUMU,
        "genel_devam_bilesen": float(aday.get("genel_devam_bilesen", 0) or 0),
        "genel_rel_bilesen": float(aday.get("genel_rel_bilesen", 0) or 0),
        "genel_kalicilik_bant": float(aday.get("genel_kalicilik_bant", 0) or 0),
        "genel_hareket_bilesen": float(aday.get("genel_hareket_bilesen", 0) or 0),
        "genel_adx_bilesen": float(aday.get("genel_adx_bilesen", 0) or 0),
        "al_odak_puani": float(aday.get("al_odak_puani", 0) or 0),
        "erken_yakalama_puani": float(aday.get("erken_yakalama_puani", 0) or 0),
        "btc_sok_puani": float(aday.get("btc_sok_puani", 0) or 0),
        "piyasa_devam_ceza": float(aday.get("piyasa_devam_ceza", 0) or 0),
        "piyasa_geri_verme": float(aday.get("piyasa_geri_verme", 0) or 0),
        "piyasa_pozitif_oran": float(aday.get("piyasa_pozitif_oran", 0) or 0),
        "kategori": aday.get("radar_kategori", ""),
        # 60dk göreceli güç bonusu AL filtresi değildir; yalnız ölçüm/öncelik bilgisidir.
        "goreceli_guc_bonus": int(aday.get("goreceli_guc_bonus", 0) or 0),
        "coin_btc_60": round(float(aday.get("coin_btc_60", 0) or 0), 3),
        "coin_piyasa_60": round(float(aday.get("coin_piyasa_60", 0) or 0), 3),
        # Kod geliştirme öneri motoru için AL anındaki ham özellikler.
        "radar": round(float(aday.get("radar_skoru", 0) or 0), 3),
        "hacim": round(float(aday.get("hacim", 0) or 0), 3),
        "d1": round(float((aday.get("mikro") or {}).get("d1", 0) or 0), 3),
        "d3": round(float((aday.get("mikro") or {}).get("d3", 0) or 0), 3),
        "d5": round(float((aday.get("mikro") or {}).get("d5", 0) or 0), 3),
        "d10": round(float((aday.get("mikro") or {}).get("d10", 0) or 0), 3),
        "vr310": round(float((aday.get("mikro") or {}).get("vr310", 0) or 0), 3),
        "stair5": bool((aday.get("mikro") or {}).get("stair5")),
        "momentum_hizlaniyor": bool(aday.get("momentum_hizlaniyor")),
        "hacim_hizlaniyor": bool(aday.get("hacim_hizlaniyor")),
        "btc_farki_aciliyor": bool(aday.get("btc_farki_aciliyor")),
        "lider_gucleniyor": bool(aday.get("lider_gucleniyor")),
        "basamakli_trend": bool(aday.get("basamakli_trend") or (aday.get("mikro") or {}).get("basamak")),
        "rsi": round(float(((aday.get("teknik") or {}).get("rsi", 0) or 0)), 3),
        "adx": round(float(((aday.get("teknik") or {}).get("adx", 0) or 0)), 3),
        "neden_metin": " | ".join(str(x) for x in (aday.get("nedenler") or [])),
        "v11_filtre_adayi": bool(aday.get("v11_filtre_adayi")),
        "v11_filtre_kabul": bool(aday.get("v11_filtre_kabul", True)),
        "v11_filtre_nedenleri": list(aday.get("v11_filtre_nedenleri", [])),
        "v11_filtre_ai_zayif": bool(aday.get("v11_filtre_ai_zayif")),
        "v11_filtre_devam_zayif": bool(aday.get("v11_filtre_devam_zayif")),
        "v11_filtre_rel_yok": bool(aday.get("v11_filtre_rel_yok")),
        "v11_filtre_ek_risk": bool(aday.get("v11_filtre_ek_risk")),
        "v11_yol_asiri_rel": bool(aday.get("v11_yol_asiri_rel")),
        "v11_yol_temiz_momentum": bool(aday.get("v11_yol_temiz_momentum")),
        "v11_momentum_pozitif_sayisi": int(aday.get("v11_momentum_pozitif_sayisi", 0) or 0),
        "v11_gec_teyit": bool(aday.get("v11_gec_teyit")),
        "v11_gec_teyit_nedenleri": list(aday.get("v11_gec_teyit_nedenleri", [])),
        "v11_guclu_devam_mesaji": bool(aday.get("v11_guclu_devam_mesaji")),
        "v11_guclu_al_izle": bool(aday.get("v11_guclu_al_izle")),
        "v11_seviye": int(aday.get("v11_seviye", 0) or 0),
        "v11_kontrollu_ust_duzey": bool(aday.get("v11_kontrollu_ust_duzey")),
        "v11_kontrollu_erken_al": bool(aday.get("v11_kontrollu_erken_al")),
        "v11_kontrollu_erken_guc_nedenleri": int(
            aday.get("v11_kontrollu_erken_guc_nedenleri", 0) or 0
        ),
        # +%3 Telegram uyarısından bağımsız olarak gerçek +%5 görülmesini
        # arka planda koru; tekrar mesajındaki "Önceki +%5" etiketi doğru kalsın.
        "sinyal_event_id": aday.get("_sinyal_event_id"),
        "sinyal_sira_hit5_isaretlendi": False,
    }
    AL_OGRENME_KAYITLARI.append(kayit)
    _al_ogrenme_kaydet()


def al_ogrenme_guncelle(ticker):
    _qtick(ticker)
    if not AL_OGRENME_KAYITLARI:
        return

    simdi = time.time()
    fiyatlar = {}
    for coin in ticker:
        try:
            sym = coin.get("pair", "")
            f = float(coin.get("last", 0) or 0)
            if sym and f > 0:
                fiyatlar[sym] = f
        except Exception:
            pass

    degisti = False
    for k in AL_OGRENME_KAYITLARI:
        if k.get("tamamlandi"):
            continue
        symbol = k.get("symbol")
        fiyat = fiyatlar.get(symbol)
        giris = float(k.get("giris", 0) or 0)
        if fiyat and giris > 0:
            getiri = _pct(fiyat, giris)
            k["max_getiri"] = round(max(float(k.get("max_getiri", 0) or 0), getiri), 3)
            k["min_getiri"] = round(min(float(k.get("min_getiri", 0) or 0), getiri), 3)
            if (
                str(k.get("kayit_tipi", "telegram")) == "telegram"
                and float(k.get("max_getiri", 0) or 0) >= 5.0
                and not k.get("sinyal_sira_hit5_isaretlendi")
            ):
                _sinyal_sira_hit5_isaretle(symbol, k.get("sinyal_event_id"))
                k["sinyal_sira_hit5_isaretlendi"] = True
            degisti = True

        if simdi - float(k.get("zaman", simdi)) < AL_OGRENME_SURESI:
            continue

        if fiyat and giris > 0:
            k["son_getiri"] = round(_pct(fiyat, giris), 3)

        piyasa_getirileri = []
        for sym, ilk in (k.get("piyasa_giris_fiyatlari") or {}).items():
            son = fiyatlar.get(sym)
            try:
                ilk = float(ilk)
                if ilk > 0 and son:
                    piyasa_getirileri.append(_pct(son, ilk))
            except Exception:
                pass
        piyasa_3s = statistics.median(piyasa_getirileri) if piyasa_getirileri else 0.0
        k["piyasa_3s_getiri"] = round(piyasa_3s, 3)

        btc_giris = float(k.get("btc_giris", 0) or 0)
        btc_son = float(fiyatlar.get("BTCTRY", 0) or 0)
        k["btc_3s_son_getiri"] = round(_pct(btc_son, btc_giris), 3) if btc_giris > 0 and btc_son > 0 else None

        if k.get("son_getiri") is not None:
            k["piyasa_ustu"] = round(float(k["son_getiri"]) - piyasa_3s, 3)
        k["tamamlandi"] = True
        k["tamamlanma_zamani"] = simdi
        degisti = True

    if degisti:
        _al_ogrenme_kaydet()


def _grup_satiri(baslik, kayitlar):
    if not kayitlar:
        return f"{baslik}: veri yok"
    n = len(kayitlar)
    p4 = sum(1 for x in kayitlar if float(x.get("max_getiri", 0) or 0) >= 4) / n * 100
    p7 = sum(1 for x in kayitlar if float(x.get("max_getiri", 0) or 0) >= 7) / n * 100
    p10 = sum(1 for x in kayitlar if float(x.get("max_getiri", 0) or 0) >= 10) / n * 100
    son = [float(x.get("son_getiri", 0) or 0) for x in kayitlar if x.get("son_getiri") is not None]
    ust = [float(x.get("piyasa_ustu", 0) or 0) for x in kayitlar if x.get("piyasa_ustu") is not None]
    ort_son = sum(son) / len(son) if son else 0.0
    ort_ust = sum(ust) / len(ust) if ust else 0.0
    return f"{baslik}: n={n} | +%4 %{p4:.1f} | +%7 %{p7:.1f} | +%10 %{p10:.1f} | 3s %{ort_son:+.2f} | piyasa üstü %{ort_ust:+.2f}"


def rejim_raporu_gerekirse_gonder():
    global SON_REJIM_RAPOR_ZAMANI
    simdi = time.time()
    if simdi - SON_REJIM_RAPOR_ZAMANI < REJIM_RAPOR_ARALIGI:
        return

    SON_REJIM_RAPOR_ZAMANI = simdi
    tamam = [
        x for x in AL_OGRENME_KAYITLARI
        if x.get("tamamlandi")
        and x.get("son_getiri") is not None
        and str(x.get("kayit_tipi", "telegram")) == "telegram"
    ]
    # Ana rapor artık KÜMÜLATİF: eldeki tüm tamamlanmış AL kayıtlarını kullanır.
    # Son 24 saat sayısı ayrıca bilgi olarak gösterilir.
    gunluk = [x for x in tamam if simdi - float(x.get("tamamlanma_zamani", 0) or 0) <= 24 * 60 * 60]
    if not tamam:
        return

    rapor_kayitlari = tamam

    btc_guclu = [x for x in rapor_kayitlari if x.get("btc_rejim") == "Güçlü"]
    btc_yatay = [x for x in rapor_kayitlari if x.get("btc_rejim") == "Yatay"]
    btc_zayif = [x for x in rapor_kayitlari if x.get("btc_rejim") == "Zayıf"]
    piy_guclu = [x for x in rapor_kayitlari if x.get("piyasa_rejim") == "Güçlü"]
    piy_yatay = [x for x in rapor_kayitlari if x.get("piyasa_rejim") == "Yatay"]
    piy_zayif = [x for x in rapor_kayitlari if x.get("piyasa_rejim") == "Zayıf"]

    # 60dk göreceli güç bonusunu da tüm geçmiş tamamlanmış AL'larda ölç.
    rel2 = [x for x in rapor_kayitlari if int(x.get("goreceli_guc_bonus", 0) or 0) >= 2]
    rel1 = [x for x in rapor_kayitlari if int(x.get("goreceli_guc_bonus", 0) or 0) == 1]
    rel0 = [x for x in rapor_kayitlari if int(x.get("goreceli_guc_bonus", 0) or 0) == 0]

    edge = [float(x.get("piyasa_ustu", 0) or 0) for x in rapor_kayitlari if x.get("piyasa_ustu") is not None]
    ort_edge = sum(edge) / len(edge) if edge else 0.0
    piy = [float(x.get("piyasa_3s_getiri", 0) or 0) for x in rapor_kayitlari]
    ort_piy = sum(piy) / len(piy) if piy else 0.0

    if ort_edge >= 1.0:
        secicilik = "Güçlü"
    elif ort_edge >= 0.30:
        secicilik = "Orta"
    elif ort_edge > 0:
        secicilik = "Zayıf pozitif"
    else:
        secicilik = "Yok / negatif"

    if ort_piy >= 1.0 and ort_edge < 0.5:
        piyasa_etkisi = "Yüksek"
    elif abs(ort_piy) < 0.5 and ort_edge >= 0.5:
        piyasa_etkisi = "Düşük"
    else:
        piyasa_etkisi = "Orta / karışık"

    mesaj = (
        "📊 AL REJİM / SEÇİCİLİK RAPORU\n\n"
        + _grup_satiri("BTC Güçlü", btc_guclu) + "\n"
        + _grup_satiri("BTC Yatay", btc_yatay) + "\n"
        + _grup_satiri("BTC Zayıf", btc_zayif) + "\n\n"
        + _grup_satiri("Piyasa Güçlü", piy_guclu) + "\n"
        + _grup_satiri("Piyasa Yatay", piy_yatay) + "\n"
        + _grup_satiri("Piyasa Zayıf", piy_zayif) + "\n\n"
        + "🎯 60dk GÖRECELİ GÜÇ BONUSU\n"
        + _grup_satiri("Bonus +2 (BTC ve piyasa eşiği birlikte)", rel2) + "\n"
        + _grup_satiri("Bonus +1 (eşiklerden biri)", rel1) + "\n"
        + _grup_satiri("Bonus 0", rel0) + "\n\n"
        + f"🤖 Bot seçiciliği: {secicilik}\n"
        + f"🌍 Piyasa etkisi: {piyasa_etkisi}\n"
        + f"AL coinlerinin ortalama piyasa üstü 3s getirisi: %{ort_edge:+.2f}\n"
        + f"Bugün tamamlanan AL: {len(gunluk)}\n"
        + f"Toplam öğrenilmiş AL: {len(tamam)}"
    )
    print(mesaj)
    telegram_gonder(mesaj)


def _basari_orani(kayitlar):
    if not kayitlar:
        return 0.0
    return sum(1 for x in kayitlar if float(x.get("max_getiri", 0) or 0) >= 5.0) / len(kayitlar) * 100.0

def _medyan_deger(kayitlar, alan):
    vals = []
    for x in kayitlar:
        try:
            v = x.get(alan)
            if v is not None:
                vals.append(float(v))
        except Exception:
            pass
    return statistics.median(vals) if vals else None

def _ozellik_var(k, anahtar):
    """Özelliği önce doğrudan kayıttan, eski kayıtlar için metinden okur."""
    dogrudan = {
        "momentum hızlanıyor": "momentum_hizlaniyor",
        "hacim hızlanıyor": "hacim_hizlaniyor",
        "btc farkı açılıyor": "btc_farki_aciliyor",
        "lider güçleniyor": "lider_gucleniyor",
        "stair5": "basamakli_trend",
    }
    alan = dogrudan.get(anahtar)
    if alan and alan in k:
        return bool(k.get(alan))
    metin = str(k.get("neden_metin", "") or "").lower()
    if anahtar == "stair5":
        return bool(k.get("stair5")) or "basamak" in metin
    return anahtar.lower() in metin

# Mevcut dosyadaki gerçek karar yapısının kısa özeti.
# Öneri motoru istatistiği bu tabloyla birleştirir; böylece yalnız "özellik iyi" demek yerine
# dosyada halihazırda kullanılıyor mu ve nasıl değiştirilmesi gerektiğini söyler.
MEVCUT_KOD_KURALLARI = {
    "Genel Güç": (False, "yalnız bilgi/öğrenme puanı; AL filtresi değil"),
    "Devam Gücü": (False, "AL kapısında doğrudan veto değil; destek/izleme bilgisi"),
    "Kalıcılık": (False, "AL kapısında doğrudan kullanılmıyor"),
    "Giriş skoru": (False, "AL kapısında doğrudan kullanılmıyor"),
    "Erken skor": (False, "erken yakalama bilgisi; ana AL puanına doğrudan eşik değil"),
    "Radar skoru": (True, "AI skorunda (Radar-55) katkısı ve Elit/Yıldız eşiklerinde aktif"),
    "Hacim çarpanı": (False, "ana H karar kapısında doğrudan eşik değil"),
    "1dk momentum": (True, "H karar motorunda deg1 ile puanlanıyor"),
    "3dk momentum": (True, "H karar motorunda deg3 ile puanlanıyor; Yıldız istisnasında da aktif"),
    "5dk momentum": (False, "ana H karar kapısında doğrudan kullanılmıyor"),
    "10dk momentum": (False, "ana H karar kapısında doğrudan kullanılmıyor"),
    "3dk hacim / 10dk ort": (False, "öğrenme/erken yapı bilgisi; ana AL kapısında doğrudan yok"),
    "Coin-BTC 60dk göreceli güç": (False, "ölçüm/öncelik bilgisi; ana AL filtresi değil"),
    "Coin-Piyasa 60dk göreceli güç": (False, "ölçüm/öncelik bilgisi; ana AL filtresi değil"),
    "RSI": (True, "H karar motorunda aralık bazlı puan ve AL kapılarında eşik aktif"),
    "ADX": (True, "H karar motorunun ana ayırıcılarından; AL kapılarında aktif"),
    "BTC 3s": (False, "rejim/piyasa desteği bilgisi; ana AL kapısında doğrudan yok"),
    "Piyasa 3s": (False, "rejim/piyasa desteği bilgisi; ana AL kapısında doğrudan yok"),
    "Momentum hızlanıyor": (False, "Devam bilgisinde destekleyici; ana H AL kapısında zorunlu değil"),
    "Hacim hızlanıyor": (False, "Devam bilgisinde destekleyici; ana H AL kapısında zorunlu değil"),
    "BTC farkı açılıyor": (False, "mesaj/destek bilgisi; ana H AL kapısında zorunlu değil"),
    "Lider güçleniyor": (False, "liderlik yapısına katkı var; tek başına AL şartı değil"),
    "Basamaklı trend": (False, "mikro/erken yapıda destekleyici; ana H AL kapısında zorunlu değil"),
}

def _kod_durumu(ad):
    aktif, aciklama = MEVCUT_KOD_KURALLARI.get(ad, (False, "mevcut karar motorunda özel eşik tanımlı değil"))
    return aktif, aciklama

def _eylem_sec(ad, fark, rejim=None):
    aktif, _ = _kod_durumu(ad)
    if fark > 0:
        if aktif:
            return "MEVCUT KURALI GÜÇLENDİR"
        return "KODA EKLE / BONUS VER"
    if aktif:
        return "MEVCUT KURALI AZALT / ÇIKAR ADAYI"
    return "NEGATİF BONUS / KAÇINMA KURALI DENE"

def _gun_anahtari(k):
    try:
        ts = float(k.get("tamamlanma_zamani", 0) or k.get("zaman", 0) or 0)
        if ts <= 0:
            return None
        return time.strftime("%Y-%m-%d", time.localtime(ts))
    except Exception:
        return None

def _yon_tekrari_sayisal(kayitlar, alan, genel_yon):
    """Özelliğin aynı yönü kaç farklı günde ve piyasa rejiminde tekrar ettiğini sayar."""
    gunler = {}
    for x in kayitlar:
        g = _gun_anahtari(x)
        if not g:
            continue
        gunler.setdefault(g, []).append(x)

    ayni_gun = 0
    toplam_gun = 0
    for _, grup in gunler.items():
        e = _sayisal_etki(grup, alan)
        if not e:
            continue
        toplam_gun += 1
        fark = e[3]
        if (genel_yon > 0 and fark > 0) or (genel_yon < 0 and fark < 0):
            ayni_gun += 1

    ayni_rejim = 0
    toplam_rejim = 0
    for rejim in ("Güçlü", "Yatay", "Zayıf"):
        grup = [x for x in kayitlar if x.get("piyasa_rejim") == rejim]
        e = _sayisal_etki(grup, alan)
        if not e:
            continue
        toplam_rejim += 1
        fark = e[3]
        if (genel_yon > 0 and fark > 0) or (genel_yon < 0 and fark < 0):
            ayni_rejim += 1

    return ayni_gun, toplam_gun, ayni_rejim, toplam_rejim

def _yon_tekrari_bayrak(kayitlar, anahtar, genel_yon):
    gunler = {}
    for x in kayitlar:
        g = _gun_anahtari(x)
        if not g:
            continue
        gunler.setdefault(g, []).append(x)

    ayni_gun = 0
    toplam_gun = 0
    for _, grup in gunler.items():
        e = _bayrak_etki(grup, anahtar)
        if not e:
            continue
        toplam_gun += 1
        fark = e[2]
        if (genel_yon > 0 and fark > 0) or (genel_yon < 0 and fark < 0):
            ayni_gun += 1

    ayni_rejim = 0
    toplam_rejim = 0
    for rejim in ("Güçlü", "Yatay", "Zayıf"):
        grup = [x for x in kayitlar if x.get("piyasa_rejim") == rejim]
        e = _bayrak_etki(grup, anahtar)
        if not e:
            continue
        toplam_rejim += 1
        fark = e[2]
        if (genel_yon > 0 and fark > 0) or (genel_yon < 0 and fark < 0):
            ayni_rejim += 1

    return ayni_gun, toplam_gun, ayni_rejim, toplam_rejim

def _guven_hesapla(fark, n, ayni_gun=0, toplam_gun=0, ayni_rejim=0, toplam_rejim=0):
    """Örneklem + etki + gün/rejim tekrarıyla temkinli güven seviyesi üretir."""
    etki = abs(float(fark or 0))
    puan = 0

    if n >= GELISTIRME_YUKSEK_N:
        puan += 3
    elif n >= GELISTIRME_ORTA_N:
        puan += 2
    elif n >= GELISTIRME_DUSUK_N:
        puan += 1

    if etki >= 30:
        puan += 2
    elif etki >= 18:
        puan += 1

    if ayni_gun >= 5:
        puan += 3
    elif ayni_gun >= GELISTIRME_MIN_GUN_GUCLU:
        puan += 2
    elif ayni_gun >= 2:
        puan += 1

    if ayni_rejim >= GELISTIRME_MIN_REJIM_GUCLU:
        puan += 2
    elif ayni_rejim >= 1:
        puan += 1

    if n < 20:
        seviye = "DÜŞÜK"
    elif puan >= 7:
        seviye = "ÇOK YÜKSEK"
    elif puan >= 5:
        seviye = "YÜKSEK"
    elif puan >= 3:
        seviye = "ORTA"
    else:
        seviye = "DÜŞÜK"

    return {
        "seviye": seviye,
        "n": int(n),
        "etki": round(etki, 1),
        "ayni_gun": int(ayni_gun),
        "toplam_gun": int(toplam_gun),
        "ayni_rejim": int(ayni_rejim),
        "toplam_rejim": int(toplam_rejim),
    }

def _eylem_stabilize(eylem, fark, guven):
    """Tek haftalık/küçük örneklem sonucu yüzünden agresif 'çıkar' önerisini engeller."""
    guven_seviye = guven.get("seviye", "DÜŞÜK") if isinstance(guven, dict) else "DÜŞÜK"
    gun = guven.get("ayni_gun", 0) if isinstance(guven, dict) else 0
    rejim = guven.get("ayni_rejim", 0) if isinstance(guven, dict) else 0

    tekrarlı = (gun >= GELISTIRME_MIN_GUN_GUCLU) or (rejim >= GELISTIRME_MIN_REJIM_GUCLU)
    if fark < 0:
        if not tekrarlı or guven_seviye in ("DÜŞÜK", "ORTA"):
            return "AZALT / TEST ET"
        if "ÇIKAR" in eylem:
            return "AZALT / ÇIKAR ADAYI"
    else:
        if guven_seviye == "DÜŞÜK":
            return "BONUSU TEST ET"
    return eylem

def _sayisal_etki(kayitlar, alan):
    vals=[]
    for x in kayitlar:
        try:
            if x.get(alan) is not None:
                vals.append(float(x.get(alan)))
        except Exception:
            pass
    if len(vals) < GELISTIRME_MIN_KAYIT:
        return None
    esik=statistics.median(vals)
    ust=[x for x in kayitlar if x.get(alan) is not None and float(x.get(alan)) >= esik]
    alt=[x for x in kayitlar if x.get(alan) is not None and float(x.get(alan)) < esik]
    if len(ust) < GELISTIRME_MIN_GRUP or len(alt) < GELISTIRME_MIN_GRUP:
        return None
    ru,ra=_basari_orani(ust),_basari_orani(alt)
    return esik,ru,ra,ru-ra,len(ust),len(alt)


def _kayit_kimligi(k):
    return f"{k.get('symbol','')}|{float(k.get('zaman',0) or 0):.3f}|{k.get('kayit_tipi','')}"


def _onerilerde_ayni_grubu_birlestir(oneriler):
    """Aynı coin kümesini seçen Devam/Kalite metriklerini tek öneriye indirir."""
    aile = {"genel_guc", "genel_devam_bilesen", "al_odak_puani", "devam"}
    adaylar = [
        o for o in oneriler
        if o.get("alan") in aile
        and o.get("rejim") == "TÜM PİYASA"
        and float(o.get("fark", 0) or 0) > 0
        and o.get("uyeler")
    ]
    if len(adaylar) < 2:
        return oneriler

    # En güçlü önerinin seçtiği kümeyle en az %90 örtüşenleri aynı keşif say.
    lider = max(adaylar, key=lambda o: float(o.get("puan", 0) or 0))
    lider_uye = set(lider.get("uyeler") or [])
    benzer = []
    for o in adaylar:
        uye = set(o.get("uyeler") or [])
        birlesim = lider_uye | uye
        jaccard = len(lider_uye & uye) / len(birlesim) if birlesim else 0.0
        if jaccard >= 0.90:
            benzer.append(o)
    if len(benzer) < 2:
        return oneriler

    adlar = [str(o.get("ozellik", "")) for o in benzer]
    esikler = [f"{o.get('ozellik')} ≥{float(o.get('esik',0) or 0):.2f}" for o in benzer]
    birlesik = dict(lider)
    birlesik.update({
        "puan": max(float(o.get("puan", 0) or 0) for o in benzer) + 2.0,
        "eylem": "BİRLEŞİK BONUSU TEST ET",
        "ozellik": "Devam Kalitesi (birleşik)",
        "aciklama": (
            f"Aynı/çok benzer coin grubunu seçen {len(benzer)} ölçüm tek keşifte birleştirildi: "
            + ", ".join(adlar)
            + f". Lider ayrım: +%5 %{float(lider.get('ust_oran',0) or 0):.1f} / "
              f"alt %{float(lider.get('alt_oran',0) or 0):.1f} "
              f"(n={int(lider.get('n_ust',0) or 0)}/{int(lider.get('n_alt',0) or 0)})."
        ),
        "kod": (
            "Ayrı ayrı puan/bonus verme. Tek Devam Kalitesi gölge etiketi kullan: "
            + " + ".join(esikler)
            + ". Canlı AL kapısını değiştirme."
        ),
        "birlesen_alanlar": [o.get("alan") for o in benzer],
    })
    benzer_id = {id(o) for o in benzer}
    sonuc = [o for o in oneriler if id(o) not in benzer_id]
    sonuc.append(birlesik)
    return sonuc


def _devam_kalitesi_golge_raporu(kayitlar):
    """Sabit birleşik kalite eşiğini ve 10dk ek teyidini canlı kodu değiştirmeden ölçer."""
    if not kayitlar:
        return ["🧪 DEVAM KALİTESİ BİRLEŞİK GÖLGE TESTİ", "• Ölçülebilir kayıt yok."]

    def kalite(k):
        return (
            float(k.get("genel_guc", 0) or 0) >= DEVAM_KALITE_GENEL_MIN
            and float(k.get("devam", 0) or 0) >= DEVAM_KALITE_DEVAM_MIN
            and float(k.get("al_odak_puani", 0) or 0) >= DEVAM_KALITE_ODAK_MIN
        )

    tum = list(kayitlar)
    q = [k for k in tum if kalite(k)]
    q10 = [k for k in q if float(k.get("d10", 0) or 0) >= DEVAM_KALITE_D10_MIN]
    dis = [k for k in tum if k not in q]
    kazananlar = [k for k in tum if float(k.get("max_getiri", 0) or 0) >= 5.0]

    def satir(ad, grup):
        n = len(grup)
        p3 = sum(1 for k in grup if float(k.get("max_getiri", 0) or 0) >= 3.0) / n * 100.0 if n else 0.0
        p5 = _basari_orani(grup)
        yanlis = (
            sum(
                1 for k in grup
                if float(k.get("max_getiri", 0) or 0) < 5.0
                and float(k.get("min_getiri", 0) or 0) <= -2.5
            ) / n * 100.0
            if n else 0.0
        )
        kacirilan = sum(1 for k in kazananlar if k not in grup)
        return f"• {ad}: n={n} | +%3 %{p3:.1f} | +%5 %{p5:.1f} | yanlış %{yanlis:.1f} | dışarıda kalan +%5={kacirilan}"

    gunler = {g for g in (_gun_anahtari(k) for k in q) if g}
    rejimler = {str(k.get("piyasa_rejim")) for k in q if k.get("piyasa_rejim")}
    satirlar = [
        "🧪 DEVAM KALİTESİ BİRLEŞİK GÖLGE TESTİ",
        satir("Devam Kalitesi", q),
        satir(f"Devam Kalitesi + 10dk ≥%{DEVAM_KALITE_D10_MIN:.2f}", q10),
        satir("Kalite dışı karşılaştırma", dis),
        (
            f"• Eşik: Genel ≥{DEVAM_KALITE_GENEL_MIN:.2f} + Devam ≥{DEVAM_KALITE_DEVAM_MIN:.2f} "
            f"+ Ana odak ≥{DEVAM_KALITE_ODAK_MIN:.2f}"
        ),
    ]
    if len(q) < DEVAM_KALITE_KARAR_MIN or len(gunler) < 3 or len(rejimler) < 2:
        satirlar.append(
            f"• KARAR YOK: kalite n={len(q)}/{DEVAM_KALITE_KARAR_MIN} | gün={len(gunler)}/3 | rejim={len(rejimler)}/2."
        )
    else:
        satirlar.append("• Doğrulama eşiği tamamlandı; canlı bonus öncesi kaçırılan kazananlar manuel incelenmeli.")
    satirlar.append("• Tek birleşik etikettir; dört metriğe ayrı bonus verilmez ve canlı AL değişmez.")
    return satirlar

def _bayrak_etki(kayitlar, anahtar):
    var=[x for x in kayitlar if _ozellik_var(x,anahtar)]
    yok=[x for x in kayitlar if not _ozellik_var(x,anahtar)]
    if len(var) < GELISTIRME_MIN_GRUP or len(yok) < GELISTIRME_MIN_GRUP:
        return None
    rv,ry=_basari_orani(var),_basari_orani(yok)
    return rv,ry,rv-ry,len(var),len(yok)

def _pearson(kayitlar, a, b):
    cift=[]
    for x in kayitlar:
        try:
            va=x.get(a); vb=x.get(b)
            if va is None or vb is None:
                continue
            cift.append((float(va), float(vb)))
        except Exception:
            pass
    if len(cift) < GELISTIRME_MIN_KAYIT:
        return None
    xs=[z[0] for z in cift]; ys=[z[1] for z in cift]
    mx=sum(xs)/len(xs); my=sum(ys)/len(ys)
    dx=[v-mx for v in xs]; dy=[v-my for v in ys]
    sx=sum(v*v for v in dx); sy=sum(v*v for v in dy)
    if sx <= 0 or sy <= 0:
        return None
    r=sum(dx[i]*dy[i] for i in range(len(dx))) / ((sx*sy) ** 0.5)
    return max(-1.0, min(1.0, r))


def _puan_sismesi_onerileri(kayitlar):
    """Yüksek görünen sinyallerde aynı hareketi tekrar ödüllendiren skor çiftlerini arar.
    Amaç yeni veto üretmek değil; korelasyonlu bileşenleri grup/tavan puanına çevirmeyi önermektir.
    """
    if len(kayitlar) < GELISTIRME_MIN_KAYIT:
        return []

    # 80+ Genel Güç özellikle kullanıcıya 'çok güçlü' görünür; burada başarısız olanları ayrı inceliyoruz.
    yuksek=[x for x in kayitlar if float(x.get("genel_guc",0) or 0) >= 80.0]
    if len(yuksek) < GELISTIRME_MIN_GRUP * 2:
        return []
    basarili=[x for x in yuksek if float(x.get("max_getiri",0) or 0) >= 5.0]
    basarisiz=[x for x in yuksek if float(x.get("max_getiri",0) or 0) < 5.0]
    if len(basarisiz) < GELISTIRME_MIN_GRUP:
        return []

    alanlar=[
        ("ai","AI"),("giris_skoru","Giriş"),("devam","Devam"),("kalicilik","Kalıcılık"),
        ("radar","Radar"),("rsi","RSI"),("adx","ADX"),
        ("skor_kalite","Skor bloğu"),("momentum_kalite","Momentum bloğu"),
        ("neden_kalite","Neden bloğu"),
    ]
    medyan={}
    for alan,_ in alanlar:
        medyan[alan]=_medyan_deger(kayitlar,alan)

    adaylar=[]
    for i in range(len(alanlar)):
        for j in range(i+1,len(alanlar)):
            a,ad_a=alanlar[i]; b,ad_b=alanlar[j]
            # Bileşen bloklarını kendi içindeki ham alanlarla eşleştirince korelasyon doğal;
            # rapor için daha anlamlı ham-ham veya blok-blok çiftleri tercih edilir.
            if (a.endswith("_kalite") != b.endswith("_kalite")):
                continue
            r=_pearson(kayitlar,a,b)
            if r is None or r < 0.72:
                continue
            ea,eb=medyan.get(a),medyan.get(b)
            if ea is None or eb is None:
                continue
            def ikisi_yuksek(grup):
                if not grup: return 0.0
                n=0
                for x in grup:
                    try:
                        if float(x.get(a,0) or 0) >= ea and float(x.get(b,0) or 0) >= eb:
                            n+=1
                    except Exception:
                        pass
                return n/len(grup)*100.0
            fb=ikisi_yuksek(basarisiz)
            fs=ikisi_yuksek(basarili)
            fark=fb-fs
            # Yalnız başarısız yüksek-puan sinyallerinde belirgin biçimde daha sık birlikteyse 'şişme' de.
            if fark < 20.0:
                continue
            adaylar.append({
                "puan": abs(fark) + r*20,
                "eylem":"PUAN ŞİŞMESİNİ AZALT / GRUPLA",
                "ozellik":f"{ad_a} + {ad_b}",
                "rejim":"YÜKSEK GENEL GÜÇ",
                "aciklama":(
                    f"Genel Güç 80+ sinyallerde bu ikili +%5 yapmayanların %{fb:.1f}'inde, "
                    f"+%5 yapanların %{fs:.1f}'inde birlikte yüksek. Korelasyon r={r:.2f} "
                    f"(yüksek grup n={len(yuksek)}, başarısız={len(basarisiz)}, başarılı={len(basarili)})."
                ),
                "kod":(
                    "İki göstergenin ayrı ayrı tam puan vermesi yerine ortak grup puanı/tavanı dene; "
                    "sert veto yapma. Genel Güç ve AL kriterini otomatik değiştirme."
                ),
                "guven":_guven_hesapla(fark,len(yuksek),0,0,0,0),
            })

    # Yüksek Genel Güç kendi başına başarısızları yeterince ayırmıyorsa ayrıca kalibrasyon uyarısı üret.
    genel=_basari_orani(kayitlar); yuksek_oran=_basari_orani(yuksek)
    if len(yuksek) >= GELISTIRME_MIN_GRUP*2 and yuksek_oran <= genel + 5.0:
        adaylar.append({
            "puan": 30 + max(0, genel-yuksek_oran),
            "eylem":"GENEL GÜÇ AĞIRLIKLARINI YENİDEN KALİBRE ET",
            "ozellik":"Genel Güç 80+",
            "rejim":"TÜM PİYASA",
            "aciklama":f"Genel başarı %{genel:.1f}; Genel Güç 80+ başarı %{yuksek_oran:.1f} (n={len(yuksek)}). Yüksek puan beklenen ayrımı üretmiyor.",
            "kod":"Skor/Momentum/Piyasa/Neden ağırlıklarını haftalık sonuçlara göre yeniden tart; önce bilgi puanı olarak kalsın.",
            "guven":_guven_hesapla(abs(yuksek_oran-genel),len(yuksek),0,0,0,0),
        })

    adaylar.sort(key=lambda x:(x.get("puan",0), {"DÜŞÜK":0,"ORTA":1,"YÜKSEK":2,"ÇOK YÜKSEK":3}.get((x.get("guven") or {}).get("seviye","DÜŞÜK") if isinstance(x.get("guven"),dict) else "DÜŞÜK",0)),reverse=True)
    return adaylar[:3]



def _asiri_yuksek_paradoks_onerileri(kayitlar):
    """Çok yüksek görünen değerlerin geç kalmış/doygun hareket işareti olup olmadığını test eder."""
    if len(kayitlar) < GELISTIRME_MIN_KAYIT:
        return []

    testler = [
        ("kalicilik", "Kalıcılık", 95.0),
        ("genel_guc", "Genel Güç", 80.0),
        ("rsi", "RSI", 80.0),
        ("adx", "ADX", 45.0),
        ("devam", "Devam Gücü", 85.0),
    ]
    cikti = []
    for alan, ad, esik in testler:
        yuksek = []
        alt = []
        for x in kayitlar:
            try:
                v = float(x.get(alan, 0) or 0)
            except Exception:
                continue
            (yuksek if v >= esik else alt).append(x)

        if len(yuksek) < GELISTIRME_MIN_GRUP or len(alt) < GELISTIRME_MIN_GRUP:
            continue

        ry = _basari_orani(yuksek)
        ra = _basari_orani(alt)
        fark = ry - ra

        # "çok yüksek" grup belirgin biçimde daha kötüyse olgunluk/geç kalmış hareket ihtimali.
        if fark > -15.0:
            continue

        gun, tg, rej, tr = _yon_tekrari_sayisal(kayitlar, alan, -1)
        guven = _guven_hesapla(fark, len(kayitlar), gun, tg, rej, tr)
        eylem = _eylem_stabilize("AŞIRI YÜKSEK / GEÇ KALMIŞ HAREKET TESTİ", fark, guven)

        cikti.append({
            "puan": abs(fark) + 8,
            "eylem": eylem,
            "ozellik": f"{ad} {esik:g}+",
            "rejim": "TÜM PİYASA",
            "aciklama": (
                f"{ad} >= {esik:g} grubunda +%5 başarı %{ry:.1f}; altında %{ra:.1f} "
                f"(n={len(yuksek)}/{len(alt)}). Çok yüksek değer 'daha güçlü' yerine "
                f"hareketin olgunlaştığı/geç kalındığı bölgeyi temsil ediyor olabilir."
            ),
            "kod": (
                "Sert veto yapma. Önce bu bölgeye doygunluk/geç-kalma eksi puanı veya tavan puanı dene; "
                "sonucu farklı gün ve rejimlerde tekrar doğrula."
            ),
            "guven": guven,
        })
    return cikti


def _gelistirme_onerileri_uret(kayitlar):
    """+%5 sonucunu hem mevcut kod kurallarıyla hem piyasa rejimiyle birlikte yorumlar."""
    if len(kayitlar) < GELISTIRME_MIN_KAYIT:
        return []
    oneriler=[]
    sayisal=[
        ("genel_guc","Genel Güç"),("skor_kalite","Genel Güç / Skor bloğu"),("momentum_kalite","Genel Güç / Momentum bloğu"),
        ("piyasa_kalite","Genel Güç / Piyasa bloğu"),("neden_kalite","Genel Güç / Neden bloğu"),
        ("neden_sayisi","Neden sayısı"),("onemli_neden_sayisi","Önemli neden sayısı"),
        ("neden_agirlikli_toplam","Ağırlıklı neden puanı"),
        ("genel_devam_bilesen","Genel Güç / Devam bileşeni"),
        ("genel_rel_bilesen","Genel Güç / Göreceli güç bileşeni"),
        ("genel_kalicilik_bant","Genel Güç / Kalıcılık bant bileşeni"),
        ("genel_hareket_bilesen","Genel Güç / Hareket teyidi bileşeni"),
        ("genel_adx_bilesen","Genel Güç / ADX bileşeni"),
        ("erken_yakalama_puani","Erken Yakalama puanı"),
        ("al_odak_puani","Devam Gücü / Ana odak puanı"),
        ("btc_sok_puani","BTC Şok / Piyasa baskı puanı"),
        ("piyasa_devam_ceza","Piyasa Devamı / Teyitsizlik cezası"),
        ("piyasa_geri_verme","Piyasa geri verme"),
        ("piyasa_pozitif_oran","Piyasa devam pozitif oranı"),
        ("devam","Devam Gücü"),("kalicilik","Kalıcılık"),("giris_skoru","Giriş skoru"),("erken","Erken skor"),
        ("radar","Radar skoru"),("hacim","Hacim çarpanı"),("d1","1dk momentum"),("d3","3dk momentum"),
        ("d5","5dk momentum"),("d10","10dk momentum"),("vr310","3dk hacim / 10dk ort"),
        ("coin_btc_60","Coin-BTC 60dk göreceli güç"),("coin_piyasa_60","Coin-Piyasa 60dk göreceli güç"),
        ("rsi","RSI"),("adx","ADX"),("btc_3s","BTC 3s"),("piyasa_medyan_3s","Piyasa 3s"),
    ]
    bayraklar=[
        ("momentum hızlanıyor","Momentum hızlanıyor"),("hacim hızlanıyor","Hacim hızlanıyor"),
        ("btc farkı açılıyor","BTC farkı açılıyor"),("lider güçleniyor","Lider güçleniyor"),("stair5","Basamaklı trend"),
    ]

    # 1) Tüm piyasa boyunca genel kod etkisi.
    for alan,ad in sayisal:
        etki=_sayisal_etki(kayitlar,alan)
        if not etki:
            continue
        esik,ru,ra,fark,nu,na=etki
        if abs(fark) < 12.0:
            continue
        aktif,kod_aciklama=_kod_durumu(ad)
        gun,tg,rej,tr = _yon_tekrari_sayisal(kayitlar, alan, fark)
        guven = _guven_hesapla(fark, len(kayitlar), gun, tg, rej, tr)
        eylem = _eylem_stabilize(_eylem_sec(ad,fark), fark, guven)
        uyeler = [
            _kayit_kimligi(x) for x in kayitlar
            if x.get(alan) is not None and float(x.get(alan)) >= esik
        ]
        oneriler.append({
            "puan":abs(fark),"eylem":eylem,"ozellik":ad,"rejim":"TÜM PİYASA",
            "aciklama":f"{ad} >= {esik:.2f} grubunda +%5 başarı %{ru:.1f}; altında %{ra:.1f} (n={nu}/{na}).",
            "kod":kod_aciklama,"guven":guven,
            "alan":alan,"fark":fark,"esik":esik,"ust_oran":ru,"alt_oran":ra,
            "n_ust":nu,"n_alt":na,"uyeler":uyeler,
        })

    for anahtar,ad in bayraklar:
        etki=_bayrak_etki(kayitlar,anahtar)
        if not etki:
            continue
        rv,ry,fark,nv,ny=etki
        if abs(fark) < 12.0:
            continue
        _,kod_aciklama=_kod_durumu(ad)
        gun,tg,rej,tr = _yon_tekrari_bayrak(kayitlar, anahtar, fark)
        guven = _guven_hesapla(fark, len(kayitlar), gun, tg, rej, tr)
        eylem = _eylem_stabilize(_eylem_sec(ad,fark), fark, guven)
        oneriler.append({
            "puan":abs(fark),"eylem":eylem,"ozellik":ad,"rejim":"TÜM PİYASA",
            "aciklama":f"{ad} varken +%5 başarı %{rv:.1f}; yokken %{ry:.1f} (n={nv}/{ny}).",
            "kod":kod_aciklama,"guven":guven
        })

    # 2) Aynı özellik piyasa rejimine göre gerçekten değişiyor mu?
    # Böylece güçlü/yatay/zayıf piyasa için ayrı kod önerisi üretilebilir.
    for rejim in ("Güçlü","Yatay","Zayıf"):
        grup=[x for x in kayitlar if x.get("piyasa_rejim") == rejim]
        if len(grup) < max(GELISTIRME_MIN_KAYIT, GELISTIRME_MIN_GRUP*2):
            continue
        for alan,ad in sayisal:
            etki=_sayisal_etki(grup,alan)
            if not etki:
                continue
            esik,ru,ra,fark,nu,na=etki
            if abs(fark) < 15.0:
                continue
            _,kod_aciklama=_kod_durumu(ad)
            oneriler.append({
                "puan":abs(fark)+4,"eylem":_eylem_sec(ad,fark,rejim),"ozellik":ad,"rejim":rejim.upper(),
                "aciklama":f"{rejim} piyasada {ad} >= {esik:.2f}: +%5 başarı %{ru:.1f}; altında %{ra:.1f} (n={nu}/{na}). Bu değişikliği yalnız {rejim.lower()} rejimde uygula.",
                "kod":kod_aciklama,"guven":_guven_hesapla(fark,len(grup),0,0,1,1)
            })
        for anahtar,ad in bayraklar:
            etki=_bayrak_etki(grup,anahtar)
            if not etki:
                continue
            rv,ry,fark,nv,ny=etki
            if abs(fark) < 15.0:
                continue
            _,kod_aciklama=_kod_durumu(ad)
            oneriler.append({
                "puan":abs(fark)+4,"eylem":_eylem_sec(ad,fark,rejim),"ozellik":ad,"rejim":rejim.upper(),
                "aciklama":f"{rejim} piyasada {ad} varken +%5 başarı %{rv:.1f}; yokken %{ry:.1f} (n={nv}/{ny}). Bu değişikliği yalnız {rejim.lower()} rejimde uygula.",
                "kod":kod_aciklama,"guven":_guven_hesapla(fark,len(grup),0,0,1,1)
            })

    # 3) Rejimin kendisi büyük fark yaratıyorsa kodda rejim ağırlığı öner.
    rejimler={r:[x for x in kayitlar if x.get("piyasa_rejim")==r] for r in ("Güçlü","Yatay","Zayıf")}
    yeterli={r:g for r,g in rejimler.items() if len(g) >= GELISTIRME_MIN_GRUP}
    if len(yeterli) >= 2:
        oranlar={r:_basari_orani(g) for r,g in yeterli.items()}
        en_iyi=max(oranlar,key=oranlar.get); en_kotu=min(oranlar,key=oranlar.get)
        fark=oranlar[en_iyi]-oranlar[en_kotu]
        if fark >= 12:
            oneriler.append({
                "puan":fark+6,"eylem":"REJİME GÖRE KODU AYIR","ozellik":"Piyasa rejimi","rejim":"ORTAK",
                "aciklama":f"{en_iyi} piyasada +%5 başarı %{oranlar[en_iyi]:.1f}, {en_kotu} piyasada %{oranlar[en_kotu]:.1f}. Aynı AL eşiğini her rejimde kullanma; önce bonus/eksi puan olarak dene.",
                "kod":"Mevcut dosyada piyasa desteği mesajlanıyor; ana H AL kapısına doğrudan rejim ağırlığı bağlı değil.",
                "guven":_guven_hesapla(fark,len(kayitlar),0,0,len(yeterli),len(yeterli))
            })

    # 4) Yüksek görünen ama +%5 yapmayan sinyallerde puan şişmesi/korelasyon analizi.
    # Aynı yükselişi birden fazla gösterge tekrar ödüllüyorsa "grup/tavan puanı" önerisi üretir.
    oneriler.extend(_puan_sismesi_onerileri(kayitlar))

    # 5) Aşırı yüksek skorların "daha güçlü" değil, geç/doygun hareket işareti olduğu paradoksları ara.
    oneriler.extend(_asiri_yuksek_paradoks_onerileri(kayitlar))

    # Aynı coin kümesini seçen Genel/Devam/Ana odak ölçümlerini beş ayrı
    # keşif gibi yazma; tek birleşik kalite önerisine indir.
    oneriler = _onerilerde_ayni_grubu_birlestir(oneriler)

    # Güven ve tekrar sayısını öncelik puanına da yansıt.
    for o in oneriler:
        g = o.get("guven") or {}
        seviye = g.get("seviye", "DÜŞÜK") if isinstance(g, dict) else "DÜŞÜK"
        bonus = {"DÜŞÜK": 0, "ORTA": 4, "YÜKSEK": 9, "ÇOK YÜKSEK": 14}.get(seviye, 0)
        tekrar_bonus = 2 * int(g.get("ayni_gun", 0) or 0) + 3 * int(g.get("ayni_rejim", 0) or 0) if isinstance(g, dict) else 0
        o["puan"] = float(o.get("puan", 0) or 0) + bonus + min(10, tekrar_bonus)

    # En güçlü, tekrarsız 5 geliştirme önerisini seç.
    oneriler.sort(key=lambda x:(x.get("puan",0), {"DÜŞÜK":0,"ORTA":1,"YÜKSEK":2,"ÇOK YÜKSEK":3}.get((x.get("guven") or {}).get("seviye","DÜŞÜK") if isinstance(x.get("guven"),dict) else "DÜŞÜK",0)),reverse=True)
    secilen=[]; gorulen=set()
    for o in oneriler:
        anahtar=(o.get("ozellik"),o.get("rejim"))
        if anahtar in gorulen:
            continue
        gorulen.add(anahtar); secilen.append(o)
        if len(secilen)>=5:
            break
    return secilen


def _mesaj_gelistirme_onerileri(kayitlar, kod_onerileri):
    """
    Haftalık veriye göre Telegram mesajının hangi alanlarının öne çıkarılması,
    geri plana alınması veya birleştirilmesi gerektiğini önerir.
    Mesaj formatını otomatik değiştirmez; yalnız öneri üretir.
    """
    if len(kayitlar) < GELISTIRME_MIN_KAYIT:
        return []

    gorunen = {
        "Genel Güç", "Devam Gücü", "Kalıcılık", "Giriş skoru", "Erken skor",
        "Radar skoru", "Hacim çarpanı", "1dk momentum", "3dk momentum",
        "5dk momentum", "10dk momentum", "BTC 3s", "Piyasa 3s", "Neden sayısı",
        "Genel Güç / Skor bloğu", "Genel Güç / Momentum bloğu",
        "Genel Güç / Piyasa bloğu", "Genel Güç / Neden bloğu",
    }

    # Kod önerilerinden mesaj tarafına anlamlı olanları dönüştür.
    adaylar = []
    for o in kod_onerileri:
        ad = o.get("ozellik", "")
        if not ad:
            continue
        g = o.get("guven") or {}
        seviye = g.get("seviye", "DÜŞÜK") if isinstance(g, dict) else "DÜŞÜK"
        eylem = str(o.get("eylem", ""))
        puan = float(o.get("puan", 0) or 0)

        # Mesajda zaten görünen ve pozitif ayıran verileri öne çıkar.
        pozitif = not any(k in eylem for k in ("AZALT", "ÇIKAR", "NEGATİF", "KAÇINMA"))
        if ad in gorunen and pozitif and seviye in ("ORTA", "YÜKSEK", "ÇOK YÜKSEK"):
            adaylar.append({
                "puan": puan + 8,
                "eylem": "MESAJDA ÖNE ÇIKAR",
                "ozellik": ad,
                "neden": f"+%5 yapanlarla yapmayanları ayırmada anlamlı görünüyor; güven {seviye}.",
                "onerilen": "Mesajın üst bölümünde veya ilk bakışta görülen alanda tut."
            })

        # Negatif/yararsız görünen ama mesajda yer kaplayan alanı ikinci plana al.
        if ad in gorunen and not pozitif:
            if seviye in ("YÜKSEK", "ÇOK YÜKSEK"):
                etiket = "MESAJDAN KALDIR ADAYI"
                onerilen = "Ana mesajdan çıkarıp yalnız detay/öğrenme verisinde tutmayı test et."
            else:
                etiket = "MESAJDA İKİNCİ PLANA AL"
                onerilen = "Şimdilik kaldırma; alt satıra veya daha az görünür alana taşı."
            adaylar.append({
                "puan": puan + 5,
                "eylem": etiket,
                "ozellik": ad,
                "neden": f"Yüksek görünmesi +%5 başarısını artırmıyor veya ters ilişki gösteriyor; güven {seviye}.",
                "onerilen": onerilen
            })

    # Teknik trend göstergeleri birbirini çok tekrar ediyorsa tek mesaj özetine dönüştürme önerisi.
    teknik_alanlar = [("rsi","RSI"), ("adx","ADX")]
    mevcut = []
    for alan, ad in teknik_alanlar:
        e = _sayisal_etki(kayitlar, alan)
        if e:
            mevcut.append((alan, ad, e))

    # EMA/MACD neden bloğunda zaten görüldüğü için trend özetini ayrıca önerebiliriz.
    if len(mevcut) >= 2:
        adaylar.append({
            "puan": 18,
            "eylem": "MESAJDA BİRLEŞTİR",
            "ozellik": "Trend teknikleri",
            "neden": "RSI / ADX ile EMA-MACD aynı trend gücünü kısmen tekrar ediyor; mesaj kalabalığını azaltabilir.",
            "onerilen": "Tek tek tekrar etmek yerine gerektiğinde 'Trend Gücü: Güçlü / Orta / Zayıf' özeti göster; ham değerleri öğrenmede tut."
        })

    # Genel Güç yüksekken sonuçlar kötüleşiyorsa, mesajda tek başına karar işareti gibi görünmemesini öner.
    e = _sayisal_etki(kayitlar, "genel_guc")
    if e:
        esik, ru, ra, fark, nu, na = e
        if fark <= -12:
            adaylar.append({
                "puan": abs(fark) + 20,
                "eylem": "MESAJDA UYARIYLA GÖSTER",
                "ozellik": "Genel Güç",
                "neden": f"Genel Güç >= {esik:.0f} grubunda +%5 başarı %{ru:.1f}, altında %{ra:.1f}; tek başına kalite etiketi gibi okunmamalı.",
                "onerilen": "Genel Güç kalsın ama karar verdiren ana işaret gibi büyütme; geliştirme motoru yeniden kalibre edene kadar destek metriği olarak göster."
            })

    # Tekrarsız en fazla 4 mesaj önerisi.
    adaylar.sort(key=lambda x: x.get("puan", 0), reverse=True)
    sonuc = []
    gorulen = set()
    for x in adaylar:
        k = (x.get("eylem"), x.get("ozellik"))
        if k in gorulen:
            continue
        gorulen.add(k)
        sonuc.append(x)
        if len(sonuc) >= 4:
            break
    return sonuc


def gelistirme_oneri_raporu_gerekirse_gonder():
    global SON_GELISTIRME_RAPOR_ZAMANI
    simdi = time.time()
    if SON_GELISTIRME_RAPOR_ZAMANI and simdi - SON_GELISTIRME_RAPOR_ZAMANI < GELISTIRME_RAPOR_ARALIGI:
        return
    son7_tumu = [
        x for x in AL_OGRENME_KAYITLARI
        if x.get("tamamlandi")
        and str(x.get("kayit_tipi", "telegram")) == "telegram"
        and float(x.get("tamamlanma_zamani", 0) or 0) > 0
        and simdi - float(x.get("tamamlanma_zamani", 0) or 0) <= GELISTIRME_PENCERE
    ]

    # Eski veriyi silme; ama yeterli V7 örneği birikince haftalık öneriyi
    # yalnız mevcut strateji sürümünden üret. Böylece kod değişikliği raporu bozmaz.
    son7_mevcut = [x for x in son7_tumu if x.get("strateji_surumu") == STRATEJI_SURUMU]
    son7 = son7_mevcut if len(son7_mevcut) >= GELISTIRME_MIN_KAYIT else son7_tumu

    if len(son7) < GELISTIRME_MIN_KAYIT:
        return
    oneriler = _gelistirme_onerileri_uret(son7)
    mesaj_onerileri = _mesaj_gelistirme_onerileri(son7, oneriler)
    devam_kalite_mesaj = "\n".join(_devam_kalitesi_golge_raporu(son7))
    if not oneriler:
        satirlar = [
            "🧠 ASSISTANT HAFTALIK KOD + PİYASA GELİŞTİRME ÖNERİSİ",
            "",
            "Bu hafta +%5 yapanlarla yapmayanlar arasında kodu değiştirecek kadar güçlü ve tekrarlı bir fark oluşmadı.",
            "🟰 KOD ÖNERİSİ: Mevcut kurallara dokunma; veri toplamaya devam et.",
        ]
        if mesaj_onerileri:
            satirlar.extend(["", "💬 MESAJ GELİŞTİRME ÖNERİSİ", ""])
            for i, m in enumerate(mesaj_onerileri, 1):
                satirlar.append(f"{i}) {m['eylem']}: {m['ozellik']}")
                satirlar.append(f"   Neden: {m['neden']}")
                satirlar.append(f"   Öneri: {m['onerilen']}")
        mesaj = "\n".join(satirlar)
    else:
        satirlar = ["🧠 ASSISTANT HAFTALIK KOD + PİYASA GELİŞTİRME ÖNERİSİ", ""]
        for i, o in enumerate(oneriler, 1):
            g = o.get("guven") or {}
            seviye = g.get("seviye", "DÜŞÜK") if isinstance(g, dict) else str(g)
            tekrar = ""
            if isinstance(g, dict):
                tekrar = f" | n={g.get('n',0)} | aynı yön gün {g.get('ayni_gun',0)}/{g.get('toplam_gun',0)} | rejim {g.get('ayni_rejim',0)}/{g.get('toplam_rejim',0)}"
            satirlar.append(f"Öncelik {i}) {o['eylem']}: {o['ozellik']} [{o.get('rejim','TÜM PİYASA')}]")
            satirlar.append(f"   Veri: {o['aciklama']}")
            satirlar.append(f"   Dosyada: {o.get('kod','-')}")
            satirlar.append(f"   Güven: {seviye}{tekrar}")
        if mesaj_onerileri:
            satirlar.append("")
            satirlar.append("💬 MESAJ GELİŞTİRME ÖNERİSİ")
            satirlar.append("")
            for i, m in enumerate(mesaj_onerileri, 1):
                satirlar.append(f"{i}) {m['eylem']}: {m['ozellik']}")
                satirlar.append(f"   Neden: {m['neden']}")
                satirlar.append(f"   Öneri: {m['onerilen']}")
        satirlar.append("")
        satirlar.append("Not: Motor mevcut Assistant kuralını + piyasa rejimini + +%5 sonuçlarını birlikte değerlendirir; küçük örneklemde agresif 'çıkar' demez, aynı yönü gün/rejim bazında tekrar test eder, yüksek puanlı başarısız sinyallerde korelasyon/puan şişmesi ve geç/doygun hareket paradoksunu arar. Ayrıca Telegram mesajında hangi verinin öne çıkarılması, geri plana alınması veya birleştirilmesi gerektiğini önerir. Kodu ve mesaj formatını otomatik değiştirmez.")
        mesaj = "\n".join(satirlar)
    print(mesaj)
    telegram_gonder(mesaj)
    # Ana haftalık mesaj Telegram sınırını aşmasın; birleşik gölge testi hemen
    # arkasından ayrı fakat aynı haftalık raporun parçası olarak gönderilir.
    print(devam_kalite_mesaj)
    telegram_gonder(devam_kalite_mesaj)
    SON_GELISTIRME_RAPOR_ZAMANI = simdi
    _gelistirme_son_zaman_kaydet(simdi)


AL_OGRENME_KAYITLARI = _al_ogrenme_yukle()
TOP10_GOLGE_KAYITLARI = _top10_golge_yukle()
GIRIS_ZAMANI_DENEY_KAYITLARI = _giris_deneyi_yukle()
AL_TAKIP.update(_al_takip_yukle())
_al_takip_ogrenmeden_tamamla()
IZLE_TAKIP.update(_izle_takip_yukle())
_izle_takip_ogrenmeden_tamamla()


STABLE_COINLER = [
    "USDT", "USDC", "FDUSD", "TUSD", "DAI", "USDP"
]




RSS_KAYNAKLARI = [
    "https://cointelegraph.com/rss",
    "https://www.coindesk.com/arc/outboundfeeds/rss/?outputType=xml"
]

POZITIF = [
    "listing", "listed", "binance", "coinbase", "partnership",
    "etf", "airdrop", "burn", "launch", "mainnet", "upgrade",
    "integration", "support", "investment", "funding", "approval",
    "adoption", "bullish", "surge", "rally"
]

NEGATIF = [
    "hack", "exploit", "lawsuit", "delist", "sec", "attack",
    "scam", "fraud", "investigation", "outage", "halted",
    "stopped", "shutdown", "pressure", "bearish", "loss",
    "dump", "decline", "crash", "selloff", "down", "weakness"
]



def kalin_coin_yazisi(metin):
    """Telegram parse_mode kullanmadan coin adını Unicode kalın gösterir."""
    normal = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
    bold = "𝗔𝗕𝗖𝗗𝗘𝗙𝗚𝗛𝗜𝗝𝗞𝗟𝗠𝗡𝗢𝗣𝗤𝗥𝗦𝗧𝗨𝗩𝗪𝗫𝗬𝗭𝟬𝟭𝟮𝟯𝟰𝟱𝟲𝟳𝟴𝟵"
    tablo = str.maketrans(normal, bold)
    return str(metin).upper().translate(tablo)

def telegram_gonder(mesaj, parse_mode=None):
    if not BOT_TOKEN:
        print("BOT_TOKEN bulunamadı. Railway Variables kontrol et.")
        return False

    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    basarili = False
    tumu_basarili = True

    for chat_id in CHAT_IDS:
        try:
            params = {"chat_id": chat_id, "text": mesaj}
            if parse_mode:
                params["parse_mode"] = parse_mode
            r = requests.get(
                url,
                params=params,
                timeout=10
            )
            print(chat_id, r.text)
            r.raise_for_status()
            cevap = r.json()
            if not cevap.get("ok"):
                raise RuntimeError(cevap.get("description", "Telegram gönderimi başarısız"))
            basarili = True
        except Exception as e:
            tumu_basarili = False
            print(chat_id, e)
    return basarili and tumu_basarili


def veri_getir(symbol, saat=24):
    simdi = int(time.time())
    url = (
        f"https://graph-api.btcturk.com/v1/klines/history?"
        f"symbol={symbol}&resolution=60&from={simdi - (saat * 3600)}&to={simdi}"
    )
    return requests.get(url, timeout=10).json()



def btc_degisimleri():
    """
    V4.25 BTC Gücü V2 için BTC'nin 1s, 3s ve 24s değişimini hesaplar.
    """
    try:
        d = veri_getir("BTCTRY", 24)
        c = d["c"]

        if len(c) < 24:
            return {"1s": 0, "3s": 0, "24s": 0}

        return {
            "1s": ((c[-1] - c[-2]) / c[-2]) * 100,
            "3s": ((c[-1] - c[-4]) / c[-4]) * 100,
            "24s": ((c[-1] - c[-24]) / c[-24]) * 100
        }
    except Exception:
        return {"1s": 0, "3s": 0, "24s": 0}


def btc_gucu_v2_hesapla(degisim1, degisim3, degisim24, btc_d):
    """
    V4.25 BTC Gücü V2.
    Sadece BTC'den güçlü mü sorusuna bakmaz; 1s, 3s ve 24s farkını 0-10 puana çevirir.
    """
    fark1 = degisim1 - btc_d.get("1s", 0)
    fark3 = degisim3 - btc_d.get("3s", 0)
    fark24 = degisim24 - btc_d.get("24s", 0)

    puan = 0

    if fark1 >= 0.5:
        puan += 2
    elif fark1 >= 0:
        puan += 1

    if fark3 >= 3:
        puan += 4
    elif fark3 >= 1.5:
        puan += 3
    elif fark3 >= 0.5:
        puan += 2

    if fark24 >= 5:
        puan += 4
    elif fark24 >= 3:
        puan += 3
    elif fark24 >= 1:
        puan += 2

    return min(puan, 10), fark1, fark3, fark24


def lider_skoru_hesapla(hacim_kat, degisim1, degisim3, degisim24, btc_fark1, btc_fark3, btc_fark24, zirve_yakin, yeni_zirve):
    """
    V4.25 Lider Skoru.
    Coinin sadece hareket edip etmediğini değil, piyasanın liderlerinden biri olup olmadığını ölçer.
    """
    puan = 0

    if btc_fark24 >= 5:
        puan += 3
    elif btc_fark24 >= 2:
        puan += 2

    if btc_fark3 >= 2:
        puan += 2
    elif btc_fark3 >= 1:
        puan += 1

    if degisim24 >= 6:
        puan += 2
    elif degisim24 >= 3:
        puan += 1

    if hacim_kat >= 10 and degisim1 >= 0 and degisim3 > 0:
        puan += 2
    elif hacim_kat >= 5 and degisim3 > 0:
        puan += 1

    if yeni_zirve:
        puan += 1
    elif zirve_yakin:
        puan += 0.5

    return min(puan, 10)





def guc_skoru_hesapla(
    hacim_kat,
    degisim1,
    degisim3,
    degisim24,
    btc_guc_skoru,
    lider_skoru,
    haber_skoru,
    satis_baskisi,
    btc_fark3=0,
    zirve_yakin=False,
    yeni_zirve=False
):
    """
    Son çalışan Coin Radar eşiklerine uyarlanmış 0-100 aday skoru.
    Momentum daha ağır, yüksek hacim ise momentum/liderlik teyidi olmadan tek başına ödüllendirilmez.
    """
    hacim_puan = min(hacim_kat / 10, 1) * 18
    momentum_puan = min(max(degisim3, 0) / 6, 1) * 34
    btc_puan = (btc_guc_skoru / 10) * 20
    lider_puan = (lider_skoru / 10) * 15
    haber_puan = (min(haber_skoru, 20) / 20) * 10

    toplam = hacim_puan + momentum_puan + btc_puan + lider_puan + haber_puan

    # Son Coin Radar: 3s momentum ana ayırıcı.
    if degisim3 >= 6:
        toplam += 6
    elif degisim3 >= 4:
        toplam += 3
    elif degisim3 >= 2:
        toplam += 1

    # Çok yüksek hacim tek başına güçlü aday sayılmaz.
    if hacim_kat >= 15 and degisim3 >= 6:
        toplam += 2
    elif hacim_kat >= 10 and degisim3 >= 4:
        toplam += 1
    elif hacim_kat >= 10 and degisim3 < 4 and lider_skoru < 7:
        toplam -= 4

    if btc_fark3 >= 4:
        toplam += 2
    elif btc_fark3 >= 2:
        toplam += 1

    if lider_skoru >= 7:
        toplam += 2
    elif lider_skoru >= 5:
        toplam += 1

    if zirve_yakin or yeni_zirve:
        toplam += 1

    if satis_baskisi:
        toplam -= 12

    return round(max(min(toplam, 100), 0), 2)


def stable_coin_mi(symbol):
    coin = symbol.replace("TRY", "")
    return coin in STABLE_COINLER


def haber_puani(symbol):
    coin = symbol.replace("TRY", "").lower()
    puan = 0
    negatif_haber = False

    for kaynak in RSS_KAYNAKLARI:
        try:
            feed = feedparser.parse(kaynak)

            for item in feed.entries[:25]:
                baslik = item.title.lower()

                if coin in baslik:
                    puan += 8

                    for kelime in POZITIF:
                        if kelime in baslik:
                            puan += 5

                    for kelime in NEGATIF:
                        if kelime in baslik:
                            puan -= 15
                            negatif_haber = True
        except:
            pass

    puan = max(min(puan, 20), 0)

    if negatif_haber and puan < 10:
        puan = 0

    return puan



# ==========================================
# H MANTIĞI - TEKNİK ANALİZ KATMANI
# Commit: AI AL V3.2 - Roket RSI ust siniri 75
# Bu katman aday seçimini değiştirmez; Top 10 adayı analiz için zenginleştirir.
# ==========================================

def ema_hesapla(veriler, periyot):
    if len(veriler) < periyot:
        return None
    ema = sum(veriler[:periyot]) / periyot
    k = 2 / (periyot + 1)
    for fiyat in veriler[periyot:]:
        ema = fiyat * k + ema * (1 - k)
    return ema


def ema_serisi(veriler, periyot):
    if len(veriler) < periyot:
        return []
    sonuc = [None] * (periyot - 1)
    ema = sum(veriler[:periyot]) / periyot
    sonuc.append(ema)
    k = 2 / (periyot + 1)
    for fiyat in veriler[periyot:]:
        ema = fiyat * k + ema * (1 - k)
        sonuc.append(ema)
    return sonuc


def rsi_hesapla(kapanislar, periyot=14):
    if len(kapanislar) < periyot + 1:
        return None
    farklar = [kapanislar[i] - kapanislar[i - 1] for i in range(1, len(kapanislar))]
    kazanclar = [max(x, 0) for x in farklar]
    kayiplar = [max(-x, 0) for x in farklar]
    ort_kazanc = sum(kazanclar[:periyot]) / periyot
    ort_kayip = sum(kayiplar[:periyot]) / periyot
    for i in range(periyot, len(farklar)):
        ort_kazanc = ((ort_kazanc * (periyot - 1)) + kazanclar[i]) / periyot
        ort_kayip = ((ort_kayip * (periyot - 1)) + kayiplar[i]) / periyot
    if ort_kayip == 0:
        return 100.0
    rs = ort_kazanc / ort_kayip
    return 100 - (100 / (1 + rs))


def macd_hesapla(kapanislar):
    ema12 = ema_serisi(kapanislar, 12)
    ema26 = ema_serisi(kapanislar, 26)
    if not ema12 or not ema26:
        return None, None, None
    macd_seri = []
    for i in range(len(kapanislar)):
        if i < len(ema12) and i < len(ema26) and ema12[i] is not None and ema26[i] is not None:
            macd_seri.append(ema12[i] - ema26[i])
    if len(macd_seri) < 9:
        return None, None, None
    sinyal = ema_hesapla(macd_seri, 9)
    macd = macd_seri[-1]
    histogram = macd - sinyal if sinyal is not None else None
    return macd, sinyal, histogram


def atr_adx_hesapla(yuksekler, dusukler, kapanislar, periyot=14):
    if len(kapanislar) < (periyot * 2) + 1:
        return None, None
    tr, arti_dm, eksi_dm = [], [], []
    for i in range(1, len(kapanislar)):
        yukari = yuksekler[i] - yuksekler[i - 1]
        asagi = dusukler[i - 1] - dusukler[i]
        arti_dm.append(yukari if yukari > asagi and yukari > 0 else 0)
        eksi_dm.append(asagi if asagi > yukari and asagi > 0 else 0)
        tr.append(max(
            yuksekler[i] - dusukler[i],
            abs(yuksekler[i] - kapanislar[i - 1]),
            abs(dusukler[i] - kapanislar[i - 1])
        ))

    atr = sum(tr[:periyot]) / periyot
    arti_s = sum(arti_dm[:periyot])
    eksi_s = sum(eksi_dm[:periyot])
    dxler = []

    for i in range(periyot, len(tr)):
        atr = ((atr * (periyot - 1)) + tr[i]) / periyot
        arti_s = arti_s - (arti_s / periyot) + arti_dm[i]
        eksi_s = eksi_s - (eksi_s / periyot) + eksi_dm[i]
        arti_di = 100 * (arti_s / (atr * periyot)) if atr else 0
        eksi_di = 100 * (eksi_s / (atr * periyot)) if atr else 0
        toplam = arti_di + eksi_di
        dxler.append(100 * abs(arti_di - eksi_di) / toplam if toplam else 0)

    if len(dxler) < periyot:
        return atr, None
    adx = sum(dxler[:periyot]) / periyot
    for dx in dxler[periyot:]:
        adx = ((adx * (periyot - 1)) + dx) / periyot
    return atr, adx


def teknik_analiz_hesapla(symbol):
    try:
        d = veri_getir(symbol, 120)
        c = d.get("c", [])
        h = d.get("h", [])
        l = d.get("l", [])
        if len(c) < 55 or len(h) != len(c) or len(l) != len(c):
            return None

        ema20 = ema_hesapla(c, 20)
        ema50 = ema_hesapla(c, 50)
        rsi = rsi_hesapla(c, 14)
        macd, macd_sinyal, macd_hist = macd_hesapla(c)
        atr, adx = atr_adx_hesapla(h, l, c, 14)
        fiyat = c[-1]
        atr_yuzde = (atr / fiyat) * 100 if atr is not None and fiyat else None

        return {
            "ema20": round(ema20, 6) if ema20 is not None else None,
            "ema50": round(ema50, 6) if ema50 is not None else None,
            "rsi": round(rsi, 2) if rsi is not None else None,
            "macd": round(macd, 6) if macd is not None else None,
            "macd_sinyal": round(macd_sinyal, 6) if macd_sinyal is not None else None,
            "macd_hist": round(macd_hist, 6) if macd_hist is not None else None,
            "adx": round(adx, 2) if adx is not None else None,
            "atr": round(atr, 6) if atr is not None else None,
            "atr_yuzde": round(atr_yuzde, 2) if atr_yuzde is not None else None
        }
    except Exception as e:
        print(f"Teknik analiz hata ({symbol}):", e)
        return None


# ==========================================
# H MANTIĞI - KARAR MOTORU
# Radar ilk adayları bulur; bu katman teknik yapıyı AL / BEKLE / SAT-PAS kararına çevirir.
# ==========================================

def h_karar_hesapla(aday):
    """
    AI karar motoru V3 - bağımsız AL teyidi.
    Amaç: Coin Radar adayını otomatik onaylamak yerine bağımsız teknik AL teyidi vermek.
    AVNT/ENA gibi zayıf devam teyitlerinde AL'ı zorlaştırır;
    NAP/MIRA gibi güçlü trendleri ve H gibi istisnai Yıldız devamlarını korur.
    """
    teknik = aday.get("teknik")
    if not teknik:
        return {
            "ai_skoru": 0,
            "karar": "🟡 BEKLE",
            "risk": "Bilinmiyor",
            "nedenler": ["Teknik veri yetersiz"]
        }

    ema20 = teknik.get("ema20")
    ema50 = teknik.get("ema50")
    rsi = teknik.get("rsi")
    macd_hist = teknik.get("macd_hist")
    adx = teknik.get("adx")
    atr_yuzde = teknik.get("atr_yuzde")

    fiyat = aday.get("fiyat", 0)
    radar = aday.get("radar_skoru", 0)
    kategori = aday.get("radar_kategori", "")
    lider = aday.get("lider_skoru", 0)
    deg1 = aday.get("degisim1", 0)
    deg3 = aday.get("degisim3", 0)
    deg24 = aday.get("degisim24", 0)

    skor = 20.0
    nedenler = []

    # 1) Radar kalitesi: artık taban skoru şişirmiyor.
    skor += max(0, min((radar - 55) * 0.50, 20))

    # Radar alarm seviyesine küçük kalite bonusu.
    if "Yıldız" in kategori:
        skor += 10
        nedenler.append("Radar Yıldız")
    elif "Elit" in kategori:
        skor += 6
    elif "Trader" in kategori:
        skor += 4
    elif "Roket" in kategori:
        skor += 2

    # 2) EMA: önemli ama tek başına veto değil.
    if ema20 is not None and ema50 is not None:
        if ema20 > ema50:
            skor += 12
            nedenler.append("EMA trendi yukarı")
        else:
            skor -= 8
            nedenler.append("EMA trendi aşağı")

        if fiyat and ema20:
            if fiyat > ema20:
                skor += 4
            else:
                skor -= 5

    # 3) RSI: 50-65 en temiz giriş bölgesi.
    if rsi is not None:
        if 50 <= rsi <= 65:
            skor += 12
            nedenler.append("RSI sağlıklı güçlü bölgede")
        elif 45 <= rsi < 50:
            skor += 5
        elif 65 < rsi <= 72:
            skor += 6
            nedenler.append("RSI güçlü ama ısınıyor")
        elif 72 < rsi <= 78:
            skor += 1
            nedenler.append("RSI yüksek")
        elif 78 < rsi <= 85:
            skor -= 7
            nedenler.append("RSI aşırı alıma yakın")
        elif rsi > 85:
            skor -= 12
            nedenler.append("RSI aşırı alım")
        elif rsi < 40:
            skor -= 10
            nedenler.append("RSI zayıf")

    # 4) MACD: devam teyidi.
    macd_pozitif = macd_hist is not None and macd_hist > 0
    if macd_hist is not None:
        if macd_pozitif:
            skor += 12
            nedenler.append("MACD pozitif")
        else:
            skor -= 14
            nedenler.append("MACD negatif")

    # 5) ADX: AL kararının ana ayırıcılarından biri.
    if adx is not None:
        if adx >= 40:
            skor += 18
            nedenler.append("Trend çok güçlü")
        elif adx >= 30:
            skor += 14
            nedenler.append("Trend çok güçlü")
        elif adx >= 25:
            skor += 9
            nedenler.append("Trend güçlü")
        elif adx >= 20:
            skor += 3
            nedenler.append("Trend orta")
        else:
            skor -= 8
            nedenler.append("Trend gücü düşük")

    # 6) ATR: sağlıklı hareketi ödüllendir, aşırı oynaklığı azalt.
    if atr_yuzde is not None:
        if 1 <= atr_yuzde <= 4.5:
            skor += 5
        elif atr_yuzde > 7:
            skor -= 10
            nedenler.append("Volatilite çok yüksek")
        elif atr_yuzde > 5:
            skor -= 5
            nedenler.append("Volatilite yüksek")

    # 7) Göreceli güç ve liderlik.
    if aday.get("btcden_guclu"):
        skor += 4

    if lider >= 7:
        skor += 5
    elif lider >= 5:
        skor += 2

    # 8) Momentum kalitesi.
    # Çok yükselmiş olmak tek başına kötü değildir; devam gücü varsa H gibi hareketler korunur.
    if 1 <= deg1 <= 4:
        skor += 5
    elif 4 < deg1 <= 8:
        skor += 2
    elif deg1 > 8:
        skor -= 4

    if 3 <= deg3 <= 8:
        skor += 7
    elif 8 < deg3 <= 15:
        skor += 4
    elif deg3 > 15:
        skor += 1

    if deg24 > 30:
        skor -= 5

    # ADX düşükken 100/100 görünmesini engelle.
    if adx is not None:
        if adx < 20:
            skor = min(skor, 74)
        elif adx < 25:
            skor = min(skor, 82)
        elif adx < 30 and "Yıldız" not in kategori:
            skor = min(skor, 90)

    skor = round(max(0, min(skor, 100)), 1)

    # --------------------------------------------------
    # AL KAPISI V3
    # Radar adayı bulur; AI Assistant bağımsız teknik teyit ister.
    # Amaç: Radar'a düşen her coine otomatik AL dememek.
    # --------------------------------------------------
    ema_yukari = (
        ema20 is not None
        and ema50 is not None
        and ema20 > ema50
        and fiyat > ema20
    )

    rsi_temiz = rsi is not None and 48 <= rsi <= 75
    rsi_kabul = rsi is not None and 45 <= rsi <= 75

    # Normal Radar adayında artık daha sıkı teknik teyit:
    # EMA yukarı + sağlıklı RSI + güçlü ADX + pozitif MACD + yüksek AI skoru.
    normal_al = (
        not aday.get("erken_aday", False)
        and ema_yukari
        and rsi_temiz
        and macd_pozitif
        and adx is not None
        and adx >= 27
        and skor >= 80
    )

    # Çok güçlü Elit sinyalde RSI biraz daha geniş olabilir,
    # ama EMA ve trend teyidi yine zorunlu.
    elit_al = (
        "Elit" in kategori
        and radar >= 82
        and ema_yukari
        and rsi_kabul
        and macd_pozitif
        and adx is not None
        and adx >= 28
        and skor >= 85
    )

    # Yıldız istisnası:
    # H örneğinde olduğu gibi çok güçlü devam hareketlerinde EMA aşağı olsa bile
    # Radar + liderlik + ADX + MACD + momentum birlikte güçlü ise AL korunabilir.
    yildiz_istisna = (
        "Yıldız" in kategori
        and radar >= 90
        and lider >= 7
        and aday.get("btcden_guclu")
        and macd_pozitif
        and adx is not None
        and adx >= 28
        and rsi is not None
        and rsi >= 50
        and deg3 >= 8
        and skor >= 85
    )

    # Early Capture ayrı tutulur:
    # erken yakalamanın amacı daha düşük Radar skorunda teknik güçlenmeyi yakalamak.
    # Bu yüzden Radar yüksekliği değil, temiz teknik yapı aranır.
    erken_al = (
        aday.get("erken_aday", False)
        and ema_yukari
        and rsi is not None
        and 48 <= rsi <= 70
        and macd_pozitif
        and adx is not None
        and adx >= 30
        and skor >= 80
    )

    # Mikro Erken istisnası:
    # Dakikalık hareket henüz saatlik Radar skorunu tam oluşturmadan yakalanabilir.
    # ADX gecikmeli bir gösterge olduğu için eşik biraz daha düşük; buna karşılık
    # güçlü mikro skor + fiyat/hacim ivmesi birlikte zorunludur.
    mikro = aday.get("mikro") or {}
    mikro_erken_al = (
        aday.get("mikro_aday", False)
        and "Mikro Erken" in kategori
        and ema_yukari
        and rsi is not None
        and 47 <= rsi <= 72
        and macd_pozitif
        and adx is not None
        and adx >= 24
        and skor >= 76
        and float(mikro.get("skor", 0) or 0) >= 62
        and float(mikro.get("d1", 0) or 0) >= 0.15
        and float(mikro.get("d3", 0) or 0) >= 0.35
        and float(mikro.get("d5", 0) or 0) >= 0.45
        and not mikro.get("sisti", False)
        and (mikro.get("fiyat_ivme") or mikro.get("basamak"))
        and (mikro.get("hacim_ivmeleniyor") or float(mikro.get("hacim1x", 0) or 0) >= 1.40)
    )

    if normal_al or elit_al or yildiz_istisna or erken_al or mikro_erken_al:
        karar = "🟢 AL"
    elif skor >= 55:
        karar = "🟡 BEKLE"
    else:
        karar = "🔴 SAT / PAS"

    # Risk sadece bilgilendirme; Telegram yalnızca AL kararında konuşuyor.
    if atr_yuzde is None:
        risk = "Bilinmiyor"
    elif atr_yuzde <= 3:
        risk = "Düşük"
    elif atr_yuzde <= 5:
        risk = "Orta"
    else:
        risk = "Yüksek"

    if not nedenler:
        nedenler.append("Teknik göstergeler karışık")

    return {
        "ai_skoru": skor,
        "karar": karar,
        "risk": risk,
        "nedenler": nedenler[:4]
    }


def v11_canli_yumusak_filtre(aday):
    """BEAM/HOT tipini korur, parçalı ve sönük alt kaliteyi ayıklar.

    BEAM yolu iki 60dk göreceli farkın da çok güçlü olmasını; HOT yolu ise
    3/5dk pozitifken dört kısa vadenin en az üçünün pozitif olmasını arar.
    Bu iki yoldan biri varsa aday doğrudan korunur. İkisi de yoksa CVC/ilk ZRO
    gibi parçalı-sönen momentum veya eski birleşik zayıflık vetoya dönüşür.
    """
    mikro = aday.get("mikro") or {}
    ai = float(aday.get("ai_skoru", 0) or 0)
    devam = float(aday.get("devam_gucu", 0) or 0)
    coin_btc_60 = float(aday.get("coin_btc_60", 0) or 0)
    coin_piyasa_60 = float(aday.get("coin_piyasa_60", 0) or 0)
    ai_zayif = ai < V11_FILTRE_AI_ESIK
    devam_zayif = devam < V11_FILTRE_DEVAM_ESIK

    d1 = float(mikro.get("d1", 0) or 0)
    d3 = float(mikro.get("d3", 0) or 0)
    d5 = float(mikro.get("d5", 0) or 0)
    d10 = float(mikro.get("d10", 0) or 0)
    pozitif_sayisi = sum(1 for x in (d1, d3, d5, d10) if x > 0)

    asiri_rel_yolu = (
        coin_btc_60 >= V11_ASIRI_REL_ESIK
        and coin_piyasa_60 >= V11_ASIRI_REL_ESIK
    )
    temiz_momentum_yolu = (
        d3 > 0
        and d5 > 0
        and pozitif_sayisi >= V11_TEMIZ_MOM_MIN_POZITIF
    )
    rel_yok = not asiri_rel_yolu

    # CVC: 1/5dk negatif; ilk ZRO: 1/3dk sıfır-negatif. Bu iki yapı,
    # aşırı göreceli güçle korunmuyorsa kısa hareketin parçalı olduğunu söyler.
    parcalı_momentum = (
        (d1 <= 0 and d5 <= 0)
        or (d1 < 0 and d3 <= 0)
        or pozitif_sayisi <= 1
    )
    momentum_sonuyor = (
        (d1 < -0.15 and d3 <= 0.10)
        or (d3 <= 0.0 and d5 <= 0.0)
    )
    sisti = bool(mikro.get("sisti", False))
    yuksek_risk = str(aday.get("risk", "")).strip().lower() == "yüksek"
    hareket_teyitsiz = (
        int(aday.get("dinamik_teyit_sayisi", 0) or 0) == 0
        and not bool(aday.get("basamakli_trend"))
        and not bool(aday.get("momentum_hizlaniyor"))
        and not bool(aday.get("btc_farki_aciliyor"))
        and not bool(aday.get("lider_gucleniyor"))
    )
    ek_nedenler = []
    if yuksek_risk:
        ek_nedenler.append("yüksek risk")
    if sisti:
        ek_nedenler.append("kısa hareket şişmiş")
    if momentum_sonuyor:
        ek_nedenler.append("kısa momentum sönüyor")
    if hareket_teyitsiz:
        ek_nedenler.append("hareket teyidi yok")

    eski_birlesik_veto = (
        rel_yok and ai_zayif and devam_zayif and bool(ek_nedenler)
    )
    veto = (
        not asiri_rel_yolu
        and not temiz_momentum_yolu
        and (parcalı_momentum or eski_birlesik_veto)
    )
    nedenler = []
    if asiri_rel_yolu:
        nedenler.append(
            f"BEAM yolu: 60dk BTC {coin_btc_60:+.2f} / piyasa {coin_piyasa_60:+.2f}"
        )
    if temiz_momentum_yolu:
        nedenler.append(
            f"HOT yolu: 3/5dk pozitif, {pozitif_sayisi}/4 vade pozitif"
        )
    if not asiri_rel_yolu and not temiz_momentum_yolu:
        nedenler.append("BEAM/HOT yolu yok")
    if parcalı_momentum:
        nedenler.append(f"parçalı momentum ({pozitif_sayisi}/4 pozitif)")
    if ai_zayif:
        nedenler.append(f"AI {ai:.1f} < {V11_FILTRE_AI_ESIK:.2f}")
    if devam_zayif:
        nedenler.append(f"Devam {devam:.1f} < {V11_FILTRE_DEVAM_ESIK:.2f}")
    nedenler.extend(ek_nedenler)

    aday["v11_filtre_adayi"] = True
    aday["v11_filtre_kabul"] = not veto
    aday["v11_filtre_nedenleri"] = nedenler
    aday["v11_filtre_ai_zayif"] = ai_zayif
    aday["v11_filtre_devam_zayif"] = devam_zayif
    aday["v11_filtre_rel_yok"] = rel_yok
    aday["v11_filtre_ek_risk"] = bool(ek_nedenler)
    aday["v11_yol_asiri_rel"] = asiri_rel_yolu
    aday["v11_yol_temiz_momentum"] = temiz_momentum_yolu
    aday["v11_momentum_pozitif_sayisi"] = pozitif_sayisi
    return not veto, nedenler


def v11_tekrar_mesaji_uygun(aday):
    """Aynı coinin birkaç dakika arayla yeniden AL diye konuşmasını önler."""
    symbol = aday.get("symbol", "")
    now = time.time()
    aktif = [
        x for x in SINYAL_SIRA_GECMISI.get(symbol, [])
        if now - float(x.get("ts", 0) or 0) <= SINYAL_SIRA_PENCERE
    ]
    if not aktif:
        return True, ""

    son = max(aktif, key=lambda x: float(x.get("ts", 0) or 0))
    gecen = now - float(son.get("ts", 0) or 0)
    if gecen < V11_TEKRAR_SOGUMA:
        return False, f"son AL üzerinden {gecen / 60:.0f}dk geçti"
    if bool(son.get("hit5")) and gecen < V11_TEKRAR_HIT5_BEKLEME:
        return False, "önceki AL +%5 yaptı; 3 saat yeni giriş yok"

    onceki_fiyat = float(son.get("fiyat", 0) or 0)
    simdiki_fiyat = float(aday.get("fiyat", 0) or 0)
    yeni_hareket = (
        ((simdiki_fiyat / onceki_fiyat) - 1.0) * 100.0
        if onceki_fiyat > 0 and simdiki_fiyat > 0 else 0.0
    )
    mikro = aday.get("mikro") or {}
    yeniden_temiz = (
        float(mikro.get("d3", 0) or 0) > 0
        and float(mikro.get("d5", 0) or 0) > 0
    )
    if gecen < V11_TEKRAR_HIT5_BEKLEME and (
        yeni_hareket < V11_TEKRAR_YENI_HAREKET or not yeniden_temiz
    ):
        return False, (
            f"yeni bağımsız hareket yok ({yeni_hareket:+.2f}%, 3/5dk teyit={yeniden_temiz})"
        )
    return True, ""


def _ani_sayi(deger, varsayilan=0.0):
    try:
        return float(deger if deger is not None else varsayilan)
    except (TypeError, ValueError):
        return float(varsayilan)


def _ani_fiyat_yaz(fiyat):
    if fiyat >= 100:
        return f"{fiyat:.2f}"
    if fiyat >= 1:
        return f"{fiyat:.4f}"
    return f"{fiyat:.8f}".rstrip("0").rstrip(".")


def ani_hareket_erken_guncelle(ticker):
    _qtick(ticker)
    """10 sn ticker akışından, %3 hedefinden önce mikro hızlanmayı bildirir.

    Bu katman V11 AL/İZLE kararını değiştirmez. Bir dakikalık mum kapanışını
    beklemez; fiyat ivmesi, BTC/piyasa ayrışması, spread ve varsa hacim akışını
    birlikte kullanır. Hareket %1.35'i geçtiyse artık erken sayılmaz.
    """
    global ANI_ERKEN_GLOBAL_MESAJLAR
    simdi = time.time()
    coin_haritasi = {}
    mesaj_adaylari = []

    for coin in ticker:
        symbol = str(coin.get("pair", "") or "")
        if (
            not symbol.endswith("TRY")
            or symbol == "BTCTRY"
            or stable_coin_mi(symbol)
            or len(symbol) > 15
        ):
            continue
        fiyat = _ani_sayi(coin.get("last"))
        if fiyat <= 0:
            continue
        hacim = _ani_sayi(coin.get("volume"))
        coin_haritasi[symbol] = coin
        gecmis = ANI_ERKEN_GECMIS.setdefault(symbol, [])
        # Aynı ticker'ın birkaç saniye içinde iki kez işlenmesi sahte 10/20sn
        # hareketi üretmesin; her örnek gerçekten ayrı bir taramadan gelsin.
        if gecmis and simdi - float(gecmis[-1].get("ts", 0) or 0) < ANI_ERKEN_MIN_ORNEK_ARALIGI:
            continue
        gecmis.append({"ts": simdi, "fiyat": fiyat, "hacim": hacim})
        kg = V18_KIRILIM_GECMIS.setdefault(symbol, [])
        kg.append((simdi, fiyat, hacim))
        V18_KIRILIM_GECMIS[symbol] = [x for x in kg if simdi-x[0] <= 900][-130:]
        ANI_ERKEN_GECMIS[symbol] = [
            x for x in gecmis
            if simdi - float(x.get("ts", 0) or 0) <= ANI_ERKEN_GECMIS_SURESI
        ][-8:]

    # BTC aynı 10 saniyelik kıyas için ayrıca tutulur; aday havuzuna girmez.
    btc_coin = next((x for x in ticker if x.get("pair") == "BTCTRY"), None)
    if btc_coin:
        btc_fiyat = _ani_sayi(btc_coin.get("last"))
        if btc_fiyat > 0:
            btc_gecmis = ANI_ERKEN_GECMIS.setdefault("BTCTRY", [])
            if (
                not btc_gecmis
                or simdi - float(btc_gecmis[-1].get("ts", 0) or 0) >= ANI_ERKEN_MIN_ORNEK_ARALIGI
            ):
                btc_gecmis.append({"ts": simdi, "fiyat": btc_fiyat, "hacim": 0.0})
            ANI_ERKEN_GECMIS["BTCTRY"] = [
                x for x in btc_gecmis
                if simdi - float(x.get("ts", 0) or 0) <= ANI_ERKEN_GECMIS_SURESI
            ][-8:]

    def hareket(symbol, uzun=False):
        gecmis = ANI_ERKEN_GECMIS.get(symbol, [])
        gereken = 3 if uzun else 2
        if len(gecmis) < gereken:
            return None
        bas = gecmis[-3] if uzun else gecmis[-2]
        son = gecmis[-1]
        eski = _ani_sayi(bas.get("fiyat"))
        yeni = _ani_sayi(son.get("fiyat"))
        if eski <= 0 or yeni <= 0:
            return None
        return _pct(yeni, eski)

    btc10 = hareket("BTCTRY", False) or 0.0
    btc20 = hareket("BTCTRY", True)
    piyasa10 = []
    piyasa20 = []
    for symbol in coin_haritasi:
        h10 = hareket(symbol, False)
        h20 = hareket(symbol, True)
        if h10 is not None:
            piyasa10.append(h10)
        if h20 is not None:
            piyasa20.append(h20)
    piyasa10_medyan = statistics.median(piyasa10) if piyasa10 else 0.0
    piyasa20_medyan = statistics.median(piyasa20) if piyasa20 else 0.0

    for symbol, coin in coin_haritasi.items():
        gecmis = ANI_ERKEN_GECMIS.get(symbol, [])
        # İlk iki ölçüm Telegram üretmez. En az 20 saniyelik üç ayrı örnek
        # olmadan fiyat ivmesi ve hacim akışı güvenilir değildir.
        if len(gecmis) < ANI_ERKEN_MIN_ORNEK:
            continue
        if simdi - float(ANI_ERKEN_SON_MESAJ.get(symbol, 0) or 0) < ANI_ERKEN_SOGUMA:
            continue
        if symbol in AL_TAKIP or (IZLE_TAKIP.get(symbol) or {}).get("aktif"):
            continue

        d10 = hareket(symbol, False)
        d20 = hareket(symbol, True)
        if d10 is None or d20 is None:
            continue
        toplam_hareket = d20
        if not (ANI_ERKEN_MIN_HAREKET <= toplam_hareket <= 3.0):
            continue

        piyasa_ref = piyasa20_medyan if d20 is not None else piyasa10_medyan
        btc_ref = (btc20 if btc20 is not None else btc10) or 0.0
        rel_btc = toplam_hareket - btc_ref
        rel_piyasa = toplam_hareket - piyasa_ref

        bid = _ani_sayi(coin.get("bid"))
        ask = _ani_sayi(coin.get("ask"))
        fiyat = _ani_sayi(coin.get("last"))
        spread = ((ask - bid) / bid * 100.0) if bid > 0 and ask >= bid else None
        spread_uygun = spread is None or spread <= ANI_ERKEN_MAX_SPREAD
        if not spread_uygun:
            continue

        onceki_adim = 0.0
        ivme = 0.0
        hacim_pulse = 0.0
        hacim_gecerli = False
        if len(gecmis) >= 3:
            p0 = _ani_sayi(gecmis[-3].get("fiyat"))
            p1 = _ani_sayi(gecmis[-2].get("fiyat"))
            onceki_adim = _pct(p1, p0) if p0 > 0 and p1 > 0 else 0.0
            ivme = d10 - onceki_adim
            v0 = _ani_sayi(gecmis[-3].get("hacim"))
            v1 = _ani_sayi(gecmis[-2].get("hacim"))
            v2 = _ani_sayi(gecmis[-1].get("hacim"))
            onceki_hacim = max(v1 - v0, 0.0)
            son_hacim = max(v2 - v1, 0.0)
            if onceki_hacim > 0:
                hacim_pulse = son_hacim / onceki_hacim
                hacim_gecerli = son_hacim > 0

        # "İlk ölçüm" artık hiçbir koşulda ani hareket mesajı üretemez.
        kirilim, kirilim_hacim = v18_kirilim(V18_KIRILIM_GECMIS.get(symbol, []), d10, d20, rel_btc, rel_piyasa, spread)
        if not hacim_gecerli and not kirilim:
            continue

        # Yalnız olağan dışı hareketler: yüksek göreceli hız, gerçek hacim
        # sıçraması ve dar spread birlikte bulunmadan mesaj üretilmez.
        hizli_yol = bool(
            ANI_ERKEN_HIZLI_MIN <= toplam_hareket <= 0.90
            and d10 >= 0.12
            and rel_btc >= 0.30
            and rel_piyasa >= 0.30
            and hacim_pulse >= 2.00
            and spread is not None
            and spread <= 0.25
        )
        puan = 0
        puan += 2 if toplam_hareket >= 0.25 else 1
        puan += 1 if d10 >= 0.08 else 0
        puan += 1 if ivme >= 0.03 else 0
        puan += 1 if rel_btc >= ANI_ERKEN_MIN_REL else 0
        puan += 1 if rel_piyasa >= ANI_ERKEN_MIN_REL else 0
        puan += 1 if hacim_pulse >= 1.50 else 0
        puan += 1 if spread is not None and spread <= 0.35 else 0
        teyitli_yol = bool(
            ANI_ERKEN_MIN_HAREKET <= toplam_hareket <= ANI_ERKEN_MAX_HAREKET
            and d10 >= 0.08
            and onceki_adim >= 0.00
            and hacim_pulse >= ANI_ERKEN_MIN_HACIM_PULSE
            and (ivme >= 0.00 or hacim_pulse >= 2.50)
            and rel_btc >= ANI_ERKEN_MIN_REL
            and rel_piyasa >= ANI_ERKEN_MIN_REL
            and spread is not None
            and spread <= ANI_ERKEN_MAX_SPREAD
            and puan >= ANI_ERKEN_MIN_PUAN
        )
        if not (hizli_yol or teyitli_yol or kirilim):
            continue

        mesaj_adaylari.append({
            "symbol": symbol,
            "fiyat": fiyat,
            "puan": puan,
            "hareket": toplam_hareket,
            "d10": d10,
            "rel_btc": rel_btc,
            "rel_piyasa": rel_piyasa,
            "hacim_pulse": hacim_pulse,
            "hacim_gecerli": hacim_gecerli,
            "ticker_spread": spread,
            "kirilim": kirilim, "kirilim_hacim": kirilim_hacim,
            "eski_yol": hizli_yol or teyitli_yol,
        })

    mesaj_adaylari.sort(
        key=lambda x: (
            bool(x.get("kirilim")),
            int(x.get("puan", 0) or 0),
            float(x.get("hacim_pulse", 0) or 0),
            float(x.get("hareket", 0) or 0),
        ),
        reverse=True,
    )
    # Kota yok: her uygun aday kendi teyidini alır.
    for aday in mesaj_adaylari:
        teyit = ani_emir_defteri_teyidi(aday)
        if not teyit or not (teyit.get("uygun") or v18_kirilim_teyit(aday, teyit)):
            _qrecord(aday.get("symbol"),aday.get("fiyat"),"TEYİT ELENEN","shadow",dict(aday,**(teyit or {})))
            print(
                f"[ANİ/EMİR DEFTERİ GÖLGE] {aday['symbol']} | "
                f"{(teyit or {}).get('neden', 'teyit verisi yok')}"
            )
            continue

        symbol = aday["symbol"]
        gorunen = symbol[:-3]
        ust_duzey = bool(
            int(teyit.get("skor", 0) or 0) >= ANI_UST_MIN_TEYIT_SKORU
            and float(aday.get("hacim_pulse", 0) or 0) >= ANI_UST_MIN_HACIM_PULSE
            and float(teyit.get("islem_baskisi", 0) or 0) >= ANI_UST_MIN_ISLEM_BASKISI
            and float(aday.get("hareket", 0) or 0) >= ANI_UST_MIN_HAREKET
            and float(teyit.get("derinlik_orani", 0) or 0) >= ANI_UST_MIN_DERINLIK
            and float(teyit.get("spread", 999)) <= ANI_UST_MAX_SPREAD
        )
        metrikler = {k: aday.get(k) for k in ("d10", "hareket", "hacim_pulse", "rel_btc", "rel_piyasa")}
        metrikler.update({k: teyit.get(k) for k in ("skor", "islem_baskisi", "spread", "derinlik_orani")})
        ust_duzey = ust_duzey and bool(aday.get("eski_yol")) and bool(teyit.get("uygun"))
        elit = bool(aday.get("eski_yol")) and bool(teyit.get("uygun")) and v17_ani_elit(aday, teyit)
        kirilim = v18_kirilim_teyit(aday, teyit)
        ust_yollar = v20_ust_kirilim_yollari(aday, teyit)
        ust_kirilim = bool(ust_yollar)
        kirilim_yolu = "ÜST DÜZEY ERKEN KIRILIM" if ust_kirilim else "ERKEN KIRILIM"
        metrikler.update(ust_kirilim=ust_kirilim, ust_kirilim_yollari=ust_yollar, hacim_gecerli=aday.get("hacim_gecerli"))
        metrikler.update(kirilim=kirilim, kirilim_hacim=aday.get("kirilim_hacim"),
                         tepe_orani=teyit.get("tepe_orani"), emir_defteri_ek_guc=ust_duzey, v11_uc_motor=True)
        if not elit and not kirilim:
            if ust_duzey:
                v14_yol_baslat(symbol, aday["fiyat"], "ANİ ÜST DÜZEY", metrikler)
            v14_yol_baslat(symbol, aday["fiyat"], "ANİ FİLTRE GÖLGE", metrikler)
            continue
        # Tek mesaj, bağımsız motor kayıtları. Güncel alış fiyatı eski
        # ticker fiyatından çok uzaklaşmışsa yeni fırsat beklenir.
        yollar = ([kirilim_yolu] if kirilim else []) + (["ANİ ELİT"] if elit else [])
        ask = _ani_sayi(teyit.get("best_ask"))
        bid = _ani_sayi(teyit.get("best_bid"))
        eski = float(aday["fiyat"])
        if ask <= 0 or bid <= 0 or eski <= 0 or abs(_pct(ask, eski)) > .30 or _pct(bid, eski) < -.30:
            for yol in yollar:
                v14_yol_baslat(symbol, eski, yol + " / FİYAT VETO", metrikler)
            continue
        aday["fiyat"] = ask
        sinif_basligi = (
            "🚨🚀🚀 V11 ÜST DÜZEY ERKEN KIRILIM" if ust_kirilim else
            "🚨🚀 V11 ERKEN KIRILIM" if kirilim else
            "🚀🚀 ANİ HAREKET — ELİT TEYİTLİ"
        )
        takip_kaynagi = kirilim_yolu if kirilim else "ANİ ELİT"
        hacim_yazi = f"{aday['hacim_pulse']:.2f}x" if aday.get("hacim_gecerli") else "hesaplanamadı / pozitif fark yok"
        # İki canlı motor; üst düzey emir defteri ek destek ve gölge ölçümüdür.
        mesaj = (
            f"{sinif_basligi}\n"
            f"Teyit yolları: {' + '.join(yollar)}\n"
            + (f"Üst düzey profil: {' + '.join(ust_yollar)}\n" if ust_yollar else "")
            + ("➕ Emir defteri: üst düzey destek\n" if ust_duzey else "")
            + (f"15dk taban kırılımı | Hacim: {aday['kirilim_hacim']:.2f}x\n" if kirilim else "") +
            f"{kalin_coin_yazisi(gorunen)}\n"
            f"💰 Fiyat: {_ani_fiyat_yaz(float(aday['fiyat']))}\n"
            f"🎯 Teyit Skoru: {int(teyit['skor'])}/100\n"
            f"🚀 10sn: %{float(aday['d10']):+.2f} | 20sn: %{float(aday['hareket']):+.2f}\n"
            f"📊 BTC farkı: %{float(aday['rel_btc']):+.2f} | "
            f"Piyasa farkı: %{float(aday['rel_piyasa']):+.2f}\n"
            f"🔥 Hacim akışı: {hacim_yazi} | "
            f"Spread: %{float(teyit['spread']):.2f}\n"
            f"📚 Alış/Satış derinliği: {float(teyit['derinlik_orani']):.2f}x | "
            f"İlk kademe: {float(teyit['tepe_orani']):.2f}x\n"
            f"🟢 Son işlem alıcı baskısı: %{float(teyit['islem_baskisi']) * 100:.1f}\n"
            "✅ Fiyat hareketi emir defteri ve işlem akışıyla teyit edildi.\n"
            "Not: AL emri değil; seçici erken takip uyarısıdır."
        )
        print(mesaj)
        if telegram_gonder(mesaj):
            for yol in yollar:
                v14_yol_baslat(symbol, aday["fiyat"], yol, metrikler)
            symbol = aday["symbol"]
            ANI_ERKEN_SON_MESAJ[symbol] = simdi
            izle_takip_baslat({
                "symbol": symbol,
                "fiyat": aday["fiyat"],
                "izle_kaynak": takip_kaynagi,
            })


def _birikim_yukle():
    try:
        if os.path.exists(BIRIKIM_OGRENME_DOSYA):
            with open(BIRIKIM_OGRENME_DOSYA, "r", encoding="utf-8") as f:
                veri = json.load(f)
            return veri if isinstance(veri, list) else []
    except Exception as e:
        print("Birikim öğrenme dosyası okunamadı:", e)
    return []


def _birikim_kaydet():
    try:
        klasor = os.path.dirname(os.path.abspath(BIRIKIM_OGRENME_DOSYA))
        if klasor:
            os.makedirs(klasor, exist_ok=True)
        gecici = f"{BIRIKIM_OGRENME_DOSYA}.{os.getpid()}.tmp"
        with open(gecici, "w", encoding="utf-8") as f:
            json.dump(BIRIKIM_KAYITLARI[-3000:], f, ensure_ascii=False, indent=2)
            f.flush()
            os.fsync(f.fileno())
        os.replace(gecici, BIRIKIM_OGRENME_DOSYA)
    except Exception as e:
        print("Birikim öğrenme dosyası yazılamadı:", e)


def _birikim_kayit_baslat(symbol, fiyat, skor, metrikler):
    BIRIKIM_KAYITLARI.append({
        "symbol": symbol,
        "zaman": time.time(),
        "giris": float(fiyat),
        "skor": int(skor),
        "max_getiri": 0.0,
        "min_getiri": 0.0,
        "tamamlandi": False,
        "derinlik_orani": round(float(metrikler.get("derinlik_orani", 0) or 0), 3),
        "islem_baskisi": round(float(metrikler.get("islem_baskisi", 0) or 0), 4),
        "hacim_pulse": round(float(metrikler.get("hacim_pulse", 0) or 0), 3),
        "spread": round(float(metrikler.get("spread", 0) or 0), 4),
    })
    del BIRIKIM_KAYITLARI[:-3000]
    _birikim_kaydet()


def _birikim_sonuc_guncelle(ticker):
    fiyatlar = {}
    for coin in ticker:
        symbol = str(coin.get("pair", "") or "")
        fiyat = _ani_sayi(coin.get("last"))
        if symbol and fiyat > 0:
            fiyatlar[symbol] = fiyat
    simdi = time.time()
    degisti = False
    for kayit in BIRIKIM_KAYITLARI:
        if kayit.get("tamamlandi"):
            continue
        baslangic = float(kayit.get("zaman", simdi) or simdi)
        giris = float(kayit.get("giris", 0) or 0)
        fiyat = float(fiyatlar.get(str(kayit.get("symbol", "")), 0) or 0)
        if giris > 0 and fiyat > 0:
            getiri = _pct(fiyat, giris)
            yeni_max = max(float(kayit.get("max_getiri", 0) or 0), getiri)
            yeni_min = min(float(kayit.get("min_getiri", 0) or 0), getiri)
            if yeni_max != kayit.get("max_getiri") or yeni_min != kayit.get("min_getiri"):
                kayit["max_getiri"] = round(yeni_max, 4)
                kayit["min_getiri"] = round(yeni_min, 4)
                degisti = True
        if simdi - baslangic >= AL_OGRENME_SURESI:
            kayit["tamamlandi"] = True
            kayit["tamamlanma_zamani"] = simdi
            degisti = True
    if degisti:
        _birikim_kaydet()


def _birikim_rapor_metni():
    alt_sinir = time.time() - YUZDE5_RAPOR_ARALIGI
    kayitlar = [
        k for k in BIRIKIM_KAYITLARI
        if float(k.get("zaman", 0) or 0) >= alt_sinir
    ]
    tamam = [k for k in kayitlar if k.get("tamamlandi")]
    acik = [k for k in kayitlar if not k.get("tamamlandi")]
    def oran(esik):
        return (
            sum(1 for k in tamam if float(k.get("max_getiri", 0) or 0) >= esik)
            / len(tamam) * 100.0
        ) if tamam else 0.0
    yanlis = (
        sum(
            1 for k in tamam
            if float(k.get("max_getiri", 0) or 0) < 3.0
            and float(k.get("min_getiri", 0) or 0) <= -2.5
        ) / len(tamam) * 100.0
    ) if tamam else 0.0
    return (
        "🧲 PUMP ÖNCESİ BİRİKİM — 3 SAATLİK SONUÇ\n"
        f"• Tamamlanan={len(tamam)} | bekleyen={len(acik)} | "
        f"+%3 %{oran(3):.1f} | +%5 %{oran(5):.1f} | +%10 %{oran(10):.1f} | "
        f"yanlış %{yanlis:.1f}\n"
        "• Eski karşılaştırma kayıtlarıdır; ayrı Birikim Telegram mesajı artık kapalıdır.\n\n"
    )


def _birikim_orderbook_ozet(symbol):
    r = requests.get(
        "https://api.btcturk.com/api/v2/orderbook",
        params={"pairSymbol": symbol, "limit": 10},
        timeout=5,
    )
    r.raise_for_status()
    veri = (r.json() or {}).get("data") or {}
    bids = veri.get("bids") or []
    asks = veri.get("asks") or []
    if not bids or not asks:
        return None

    def seviye(sev):
        if isinstance(sev, (list, tuple)) and len(sev) >= 2:
            return _ani_sayi(sev[0]), _ani_sayi(sev[1])
        if isinstance(sev, dict):
            return (
                _ani_sayi(sev.get("price", sev.get("P"))),
                _ani_sayi(sev.get("amount", sev.get("A"))),
            )
        return 0.0, 0.0

    bid_sev = [seviye(x) for x in bids[:10]]
    ask_sev = [seviye(x) for x in asks[:10]]
    bid_try = sum(p * a for p, a in bid_sev if p > 0 and a > 0)
    ask_try = sum(p * a for p, a in ask_sev if p > 0 and a > 0)
    best_bid, best_bid_adet = bid_sev[0]
    best_ask, best_ask_adet = ask_sev[0]
    if bid_try <= 0 or ask_try <= 0 or best_bid <= 0 or best_ask <= 0:
        return None
    return {
        "derinlik_orani": bid_try / ask_try,
        "tepe_orani": (best_bid_adet / best_ask_adet) if best_ask_adet > 0 else 0.0,
        "spread": ((best_ask - best_bid) / best_bid) * 100.0,
        "best_bid": best_bid,
        "best_ask": best_ask,
        "orta": (best_bid + best_ask) / 2.0,
    }


def _birikim_islem_ozet(symbol, orta):
    r = requests.get(
        "https://api.btcturk.com/api/v2/trades",
        params={"pairSymbol": symbol, "last": 30},
        timeout=5,
    )
    r.raise_for_status()
    islemler = (r.json() or {}).get("data") or []
    if len(islemler) < 5:
        return None
    islemler = sorted(islemler, key=lambda x: _ani_sayi(x.get("date")))
    son_tarih = max((_ani_sayi(x.get("date")) for x in islemler), default=0.0)
    if son_tarih > 0 and time.time() - son_tarih / 1000.0 > 60:
        return None

    alis_try = 0.0
    satis_try = 0.0
    onceki_fiyat = None
    son_yon = 0
    for islem in islemler:
        fiyat = _ani_sayi(islem.get("price"))
        adet = _ani_sayi(islem.get("amount"))
        if fiyat <= 0 or adet <= 0:
            continue
        if onceki_fiyat is None:
            yon = 1 if fiyat >= orta else -1
        elif fiyat > onceki_fiyat:
            yon = 1
        elif fiyat < onceki_fiyat:
            yon = -1
        else:
            yon = son_yon or (1 if fiyat >= orta else -1)
        tutar = fiyat * adet
        if yon > 0:
            alis_try += tutar
        else:
            satis_try += tutar
        onceki_fiyat = fiyat
        son_yon = yon
    toplam = alis_try + satis_try
    if toplam <= 0:
        return None
    return {
        "islem_baskisi": alis_try / toplam,
        "islem_tutari": toplam,
        "islem_sayisi": len(islemler),
    }


def v18_kirilim(g, d10, d20, rb, rp, spread):
    # En az 5 dakika geçmiş, son iki örnek hariç taban.
    if len(g) < 25 or g[-1][0]-g[0][0] < 300 or spread is None or not 0 <= spread <= .35:
        return False, 0.0
    taban = g[:-2]
    fiyatlar = [x[1] for x in taban]
    if min(fiyatlar) <= 0 or _pct(max(fiyatlar), min(fiyatlar)) > 4:
        return False, 0.0
    akim = [(b[2]-a[2])/(b[0]-a[0]) for a,b in zip(taban,taban[1:]) if b[0]>a[0] and b[2]>a[2]]
    if len(akim)<5 or g[-1][0]<=g[-3][0]:
        return False, 0.0
    oran = max(0, g[-1][2]-g[-3][2])/(g[-1][0]-g[-3][0])/statistics.median(akim)
    return bool(.35<=d20<=3 and d10>=.12 and rb>=.25 and rp>=.25 and oran>=3 and _pct(g[-1][1],max(fiyatlar))>=.15), oran


def v18_kirilim_teyit(a,t):
    return bool(a.get("kirilim") and t.get("skor",0)>=70 and t.get("islem_baskisi",0)>=.65 and t.get("derinlik_orani",0)>=1.1 and 0<=t.get("spread",999)<=.35)


def v20_ust_kirilim_yollari(a, t):
    if not v18_kirilim_teyit(a, t) or not a.get("hacim_gecerli"):
        return []
    if t["skor"] < 90 or t["derinlik_orani"] < 1.2:
        return []
    yollar = []
    if (a["d10"] >= 1.0 and a["hareket"] >= 1.5 and a["hacim_pulse"] >= 5
            and a["rel_btc"] >= 1 and a["rel_piyasa"] >= 1
            and 0 <= t["spread"] <= .25 and t["islem_baskisi"] >= .70):
        yollar.append("HIZLI MOMENTUM")
    if (a["d10"] >= .15 and a["hareket"] >= .35 and a["hacim_pulse"] >= 6
            and a["rel_btc"] >= .35 and a["rel_piyasa"] >= .35
            and 0 <= t["spread"] <= .20 and t["islem_baskisi"] >= .65):
        yollar.append("HACİM DESTEKLİ")
    return yollar


def v17_ani_elit(a, t):
    try:
        return (t["skor"] >= 90 and t["islem_baskisi"] >= .85
                and 0 <= t["spread"] <= .25 and t["derinlik_orani"] >= 1.4
                and a["hacim_pulse"] >= 4 and a["d10"] >= .20
                and a["hareket"] >= .30 and a["rel_btc"] >= .25
                and a["rel_piyasa"] >= .25)
    except (KeyError, TypeError, ValueError):
        return False


def ani_emir_defteri_teyidi(aday):
    """Ani fiyat hareketini orderbook ve gerçekleşen işlemlerle doğrular.

    Emir defteri tek başına sinyal değildir. Fiyat/hacim motorunun seçtiği en
    güçlü adayda alış derinliği, ilk kademe, spread ve son işlemlerin yönü
    birlikte olumluysa Telegram'a izin verir. Veri eksik veya nötrse aday
    yalnız gölgede kalır.
    """
    symbol = str(aday.get("symbol", "") or "")
    if not symbol:
        return {"uygun": False, "neden": "sembol yok"}
    try:
        kitap = _birikim_orderbook_ozet(symbol)
        if not kitap:
            return {"uygun": False, "neden": "emir defteri verisi yok"}
        islemler = _birikim_islem_ozet(
            symbol,
            float(kitap.get("orta", 0) or 0),
        )
        if not islemler:
            return {"uygun": False, "neden": "güncel işlem akışı yok"}

        derinlik = float(kitap.get("derinlik_orani", 0) or 0)
        tepe_orani = float(kitap.get("tepe_orani", 0) or 0)
        spread = float(kitap.get("spread", 999))
        islem_baskisi = float(islemler.get("islem_baskisi", 0) or 0)

        skor = 0
        if derinlik >= ANI_EMIR_MIN_DERINLIK: skor += 20
        if derinlik >= 1.50: skor += 10
        if tepe_orani >= ANI_EMIR_MIN_TEPE_ORANI: skor += 10
        if tepe_orani >= 1.20: skor += 10
        if islem_baskisi >= ANI_EMIR_MIN_ISLEM_BASKISI: skor += 20
        if islem_baskisi >= 0.65: skor += 10
        if spread <= ANI_ERKEN_MAX_SPREAD: skor += 10
        if spread <= 0.25: skor += 10
        skor = min(skor, 100)

        uygun = bool(
            skor >= ANI_EMIR_MIN_TEYIT_SKORU
            and derinlik >= ANI_EMIR_MIN_DERINLIK
            and tepe_orani >= ANI_EMIR_MIN_TEPE_ORANI
            and islem_baskisi >= ANI_EMIR_MIN_ISLEM_BASKISI
            and spread <= ANI_ERKEN_MAX_SPREAD
        )
        eksikler = []
        if derinlik < ANI_EMIR_MIN_DERINLIK:
            eksikler.append(f"derinlik {derinlik:.2f}x")
        if tepe_orani < ANI_EMIR_MIN_TEPE_ORANI:
            eksikler.append(f"ilk kademe {tepe_orani:.2f}x")
        if islem_baskisi < ANI_EMIR_MIN_ISLEM_BASKISI:
            eksikler.append(f"alıcı baskısı %{islem_baskisi * 100:.1f}")
        if spread > ANI_ERKEN_MAX_SPREAD:
            eksikler.append(f"spread %{spread:.2f}")
        if skor < ANI_EMIR_MIN_TEYIT_SKORU:
            eksikler.append(f"teyit skoru {skor}")

        return {
            "uygun": uygun,
            "neden": "uygun" if uygun else ", ".join(eksikler),
            "skor": skor,
            "derinlik_orani": derinlik,
            "tepe_orani": tepe_orani,
            "islem_baskisi": islem_baskisi,
            "spread": spread,
            "best_ask": kitap.get("best_ask"),
            "best_bid": kitap.get("best_bid"),
        }
    except Exception as e:
        print(f"Ani hareket emir defteri teyit hatası ({symbol}):", e)
        return {"uygun": False, "neden": "teyit sorgusu başarısız"}


def birikim_on_alarm_guncelle(ticker):
    """Eski açık birikim kayıtlarını sonuçlandırır; yeni mesaj üretmez."""
    global BIRIKIM_SON_DERIN_TARAMA
    _birikim_sonuc_guncelle(ticker)
    if not BIRIKIM_TELEGRAM_AKTIF:
        return
    simdi = time.time()
    if simdi - BIRIKIM_SON_DERIN_TARAMA < BIRIKIM_DERIN_TARAMA_ARALIGI:
        return
    BIRIKIM_SON_DERIN_TARAMA = simdi

    on_adaylar = []
    for coin in ticker:
        symbol = str(coin.get("pair", "") or "")
        if (
            not symbol.endswith("TRY")
            or symbol == "BTCTRY"
            or stable_coin_mi(symbol)
            or symbol in AL_TAKIP
            or symbol in IZLE_TAKIP
            or simdi - float(BIRIKIM_SON_MESAJ.get(symbol, 0) or 0) < BIRIKIM_SOGUMA
        ):
            continue
        gecmis = ANI_ERKEN_GECMIS.get(symbol, [])
        if len(gecmis) < 3:
            continue
        fiyatlar = [_ani_sayi(x.get("fiyat")) for x in gecmis if _ani_sayi(x.get("fiyat")) > 0]
        if len(fiyatlar) < 3:
            continue
        fiyat = fiyatlar[-1]
        hareket = _pct(fiyat, fiyatlar[-3])
        fiyat_araligi = _pct(max(fiyatlar), min(fiyatlar)) if min(fiyatlar) > 0 else 999.0
        if not (-0.40 <= hareket <= BIRIKIM_MAX_FIYAT_HAREKETI):
            continue
        if fiyat_araligi > BIRIKIM_MAX_FIYAT_ARALIGI:
            continue

        bid = _ani_sayi(coin.get("bid"))
        ask = _ani_sayi(coin.get("ask"))
        spread = ((ask - bid) / bid * 100.0) if bid > 0 and ask >= bid else 999.0
        if spread > BIRIKIM_MAX_SPREAD:
            continue

        v0 = _ani_sayi(gecmis[-3].get("hacim"))
        v1 = _ani_sayi(gecmis[-2].get("hacim"))
        v2 = _ani_sayi(gecmis[-1].get("hacim"))
        onceki_hacim = max(v1 - v0, 0.0)
        son_hacim = max(v2 - v1, 0.0)
        hacim_pulse = (
            son_hacim / onceki_hacim
            if onceki_hacim > 0
            else (3.0 if son_hacim > 0 else 0.0)
        )
        bid_adet = _ani_sayi(coin.get("bidAmount", coin.get("BA")))
        ask_adet = _ani_sayi(coin.get("askAmount", coin.get("AA")))
        ticker_oran = bid_adet / ask_adet if ask_adet > 0 else 0.0
        if son_hacim <= 0 and ticker_oran < 1.40:
            continue
        if hacim_pulse < 1.20 and ticker_oran < 1.40:
            continue

        sira_puani = min(hacim_pulse, 10.0) * 2.0 + min(ticker_oran, 10.0) * 3.0
        sira_puani += min((son_hacim * fiyat) / 10000.0, 5.0)
        on_adaylar.append({
            "symbol": symbol,
            "fiyat": fiyat,
            "hareket": hareket,
            "fiyat_araligi": fiyat_araligi,
            "hacim_pulse": hacim_pulse,
            "ticker_oran": ticker_oran,
            "spread": spread,
            "sira_puani": sira_puani,
        })

    on_adaylar.sort(key=lambda x: x.get("sira_puani", 0), reverse=True)
    for aday in on_adaylar[:BIRIKIM_MAX_DERIN_ADAY]:
        symbol = aday["symbol"]
        try:
            kitap = _birikim_orderbook_ozet(symbol)
            if not kitap or float(kitap.get("derinlik_orani", 0) or 0) < 1.30:
                continue
            islemler = _birikim_islem_ozet(symbol, float(kitap.get("orta", 0) or 0))
            if not islemler:
                continue

            derinlik = float(kitap.get("derinlik_orani", 0) or 0)
            tepe_orani = float(kitap.get("tepe_orani", 0) or 0)
            islem_baskisi = float(islemler.get("islem_baskisi", 0) or 0)
            hacim_pulse = float(aday.get("hacim_pulse", 0) or 0)
            spread = float(kitap.get("spread", aday.get("spread", 999)) or 999)

            skor = 0
            if derinlik >= 1.60: skor += 25
            if derinlik >= 2.20: skor += 10
            if tepe_orani >= 1.30: skor += 10
            if tepe_orani >= 1.80: skor += 10
            if islem_baskisi >= 0.58: skor += 15
            if islem_baskisi >= 0.68: skor += 10
            if hacim_pulse >= 1.20: skor += 10
            if hacim_pulse >= 2.00: skor += 10
            if spread <= 0.30: skor += 5
            if float(aday.get("fiyat_araligi", 999) or 999) <= 0.80: skor += 10
            skor = min(skor, 100)

            guclu = bool(
                skor >= BIRIKIM_MIN_SKOR
                and derinlik >= BIRIKIM_MIN_DERINLIK_ORANI
                and islem_baskisi >= BIRIKIM_MIN_ISLEM_BASKISI
                and tepe_orani >= 1.50
                and spread <= BIRIKIM_MAX_SPREAD
                and hacim_pulse >= 1.50
                and float(aday.get("ticker_oran", 0) or 0) >= 1.40
            )
            if not guclu:
                continue

            gorunen = symbol[:-3]
            mesaj = (
                "🧲 PUMP ÖNCESİ BİRİKİM — GÜÇLÜ\n"
                f"{kalin_coin_yazisi(gorunen)}\n"
                f"💰 Fiyat: {_ani_fiyat_yaz(float(aday['fiyat']))}\n"
                f"🎯 Birikim Skoru: {skor}/100\n"
                f"📚 Alış/Satış derinliği: {derinlik:.2f}x | İlk kademe: {tepe_orani:.2f}x\n"
                f"🟢 İşlem baskısı: %{islem_baskisi * 100:.1f} alıcı yönlü\n"
                f"🔥 Hacim akışı: {hacim_pulse:.2f}x | Spread: %{spread:.2f}\n"
                f"⏱️ Fiyat hareketi: %{float(aday['hareket']):+.2f} | Aralık: %{float(aday['fiyat_araligi']):.2f}\n"
                "✅ Fiyat henüz sıçramadı; alış birikimi önden güçleniyor.\n"
                "Not: AL emri değil; pump öncesi takip uyarısıdır."
            )
            print(mesaj)
            if telegram_gonder(mesaj):
                BIRIKIM_SON_MESAJ[symbol] = simdi
                metrikler = dict(aday)
                metrikler.update({
                    "derinlik_orani": derinlik,
                    "islem_baskisi": islem_baskisi,
                    "spread": spread,
                })
                _birikim_kayit_baslat(symbol, aday["fiyat"], skor, metrikler)
                izle_takip_baslat({
                    "symbol": symbol,
                    "fiyat": aday["fiyat"],
                    "izle_kaynak": "PUMP ÖNCESİ BİRİKİM",
                })
        except Exception as e:
            print(f"Birikim derin analiz hatası ({symbol}):", e)


BIRIKIM_KAYITLARI.extend(_birikim_yukle())


# Railway deploy / yeniden baslatma kontrolu: Telegram baglantisini aninda dogrula.
telegram_gonder(
    "✅ V11 Erken+Devam başladı ve aktif.\n"
    f"🧾 Sürüm: {V11_CANLI_SURUM_ETIKETI} | Güçlü AL → İZLE\n"
    "⚡ Ani Hareket: fiyat + hacim + emir defteri teyidi açık.\n"
    "🔕 Ayrı Pump Öncesi Birikim mesajı kapalı."
)

_Q_ENGINE = 'V11'
# Independent quality research; no live gate changes.
import sqlite3 as _qsql, itertools as _qit, math as _qm, threading as _qth
from datetime import datetime as _qdt, timezone as _qtz, timedelta as _qtd
import statistics as _qstats
_Q_LOCK = _qth.RLock()
_Q_LAST = 0
_Q_REG = 'unknown'
_Q_PATH = os.path.join(os.getenv('RAILWAY_VOLUME_MOUNT_PATH') or '.', _Q_ENGINE+'_quality.sqlite')
_Q_BINS = {'kod_kalite':(60,70,76,85),'kod_genel':(65,80),'kod_momentum_blok':(40,50,70),'adx':(20,30,45),'hacim':(2,5,10),'d3':(0,.15,.31,.7),'d5':(0,.32,.5,1),'btc_fark3':(0,1,3),'gec_kalma_getiri':(.5,1,2),'hacim_pulse':(2,5,10),'kirilim_hacim':(3,5,10),'d10':(.12,.3,.75),'hareket':(.35,.75,1.5),'skor':(80,90,100),'islem_baskisi':(.65,.75,.85),'spread':(.15,.25,.35),'derinlik_orani':(1.1,1.5,3),'rel_btc':(0,.25,1),'rel_piyasa':(0,.25,1),'rise':(2,8,15),'green':(2,3,5),'red':(5,6,8),'rebound':(.5,1,2)}
def _qdb():
    c=_qsql.connect(_Q_PATH,timeout=5)
    c.execute('CREATE TABLE IF NOT EXISTS e(id INTEGER PRIMARY KEY,s TEXT,p REAL,t REAL,profile TEXT,kind TEXT,features TEXT,reg TEXT,peak REAL DEFAULT 0,dip REAL DEFAULT 0,hit REAL,stop REAL,last REAL,n INTEGER DEFAULT 0,bad INTEGER DEFAULT 0,done INTEGER DEFAULT 0)')
    c.execute('CREATE INDEX IF NOT EXISTS q_idx ON e(s,profile,kind,t)')
    c.execute('CREATE TABLE IF NOT EXISTS meta(k TEXT PRIMARY KEY,v TEXT)')
    c.execute('CREATE TABLE IF NOT EXISTS market(s TEXT,t INTEGER,p REAL,v REAL,PRIMARY KEY(s,t))')
    c.execute('CREATE INDEX IF NOT EXISTS market_t ON market(t)')
    c.execute('CREATE TABLE IF NOT EXISTS snapshots(s TEXT,t INTEGER,source TEXT,f TEXT,PRIMARY KEY(s,t,source))')
    c.execute('CREATE INDEX IF NOT EXISTS snapshots_t ON snapshots(t)')
    return c

def _qrecord(s,p,profile,kind,features):
    try:
        p=float(p); now=time.time()
        if not s or not _qm.isfinite(p) or p<=0:return
        _qsnap(s,features,"candidate:"+str(profile)+":"+kind)
        f={}
        for k in _Q_BINS:
            v=features.get(k)
            if v is not None and not isinstance(v,bool):
                try:
                    v=float(v)
                    if _qm.isfinite(v):f[k]=v
                except (ValueError,TypeError):pass
        if features.get('hacim_gecerli') is False:f.pop('hacim_pulse',None)
        with _Q_LOCK, _qdb() as c:
            if c.execute('SELECT 1 FROM e WHERE s=? AND profile=? AND kind=? AND t>?',(s,profile,kind,now-10800)).fetchone():return
            c.execute('INSERT INTO e(s,p,t,profile,kind,features,reg) VALUES(?,?,?,?,?,?,?)',(s,p,now,str(profile),kind,json.dumps(f),_Q_REG))
    except Exception as e:print('[quality record]',type(e).__name__)

def _qfeatures(a):
    f=dict(a); f.update(a.get('teknik') or {}); f.update(a.get('mikro') or {})
    for k,v in [('kod_kalite','kod_oneri_kalite'),('kod_genel','kod_oneri_genel_norm'),('kod_momentum_blok','kod_oneri_momentum_blok')]:
        if v in a:f[k]=a[v]
    return f

def _qformula(f):
    out=[]
    for k,v in f.items():
        b=_Q_BINS[k]; i=sum(v>=x for x in b)
        out.append(k+(' < '+str(b[0]) if i==0 else ' ≥ '+str(b[-1]) if i==len(b) else ' '+str(b[i-1])+'–<'+str(b[i])))
    return sorted(out)

def _qrank(rows):
    from collections import defaultdict
    groups=defaultdict(list); base=defaultdict(list)
    for s,t,profile,kind,raw,reg,hit,stop in rows:
        win=hit is not None and (stop is None or hit<stop); loss=stop is not None and not win
        item=(s,t,reg,win,loss); key=(profile,kind);base[key].append(item)
        for n in (1,2,3):
            for combo in _qit.combinations(_qformula(json.loads(raw)),n):groups[key+ (combo,)].append(item)
    good=[];bad=[];shadow=[]
    for (profile,kind,combo),g in groups.items():
        n=len(g); regimes={x[2] for x in g if x[2]!='unknown'}; days={int((x[1]+10800)//86400) for x in g}
        if n<40 or len(regimes)<2 or len(days)<3 or len({x[0] for x in g})<5:continue
        w=sum(x[3] for x in g)/n;l=sum(x[4] for x in g)/n
        # Chronological holdout: require direction to repeat in both halves.
        g=sorted(g,key=lambda x:x[1]); halves=(g[:n//2],g[n//2:]); rates=[sum(x[3] for x in h)/len(h) for h in halves]
        baseline=sum(x[3] for x in base[profile,kind])/len(base[profile,kind])
        label=f'{profile}: '+ ' + '.join(combo)+f' | n={n} +5 %{w*100:.0f} risk %{l*100:.0f}'
        if min(rates)>=.4 and w>=baseline+.08: (good if kind=='live' else shadow).append((w-baseline,n,label))
        if kind=='live' and max(rates)<=.25 and l>=.4 and w<=baseline-.08:bad.append((baseline-w,n,label))
    def pick(a):
        result=[];seen=set()
        for _,_,label in sorted(a,reverse=True):
            key=label.split(' | n=',1)[0]
            if key in seen:continue
            seen.add(key);result.append(label)
            if len(result)==3:break
        return result
    return pick(good),pick(bad),pick(shadow)

def _qearly(rows):
    from collections import defaultdict
    groups=defaultdict(list); bases=defaultdict(list)
    for sym,t,profile,kind,raw,reg,hit,stop in rows:
        win=hit is not None and (stop is None or hit<stop)
        loss=stop is not None and not win
        key=(profile,kind); item=(win,loss); bases[key].append(item)
        f=_qformula(json.loads(raw))
        for n in (1,2,3):
            for combo in _qit.combinations(f,n):groups[key+(combo,)].append(item)
    best=[]; worst=[]; shadow=[]
    for (profile,kind,combo),g in groups.items():
        n=len(g)
        if n<5:continue
        base=bases[profile,kind]; w=sum(x[0] for x in g)/n; risk=sum(x[1] for x in g)/n
        if len(base)==n:continue
        other=(sum(x[0] for x in base)-sum(x[0] for x in g))/(len(base)-n)
        label=f'{profile}: '+ ' + '.join(combo)+f' | n={n} +5 %{w*100:.0f} / diğer %{other*100:.0f} risk %{risk*100:.0f}'
        if w-other>=.1: (best if kind=='live' else shadow).append(((w-other)*n**.5,-len(combo),label))
        if kind=='live' and other-w>=.1 and risk>=.3:worst.append(((other-w)*n**.5,-len(combo),label))
    return [[x[2] for x in sorted(a,reverse=True)[:2]] for a in (best,worst,shadow)]

def _qmarket_line(c,s,now):
    rr=c.execute('SELECT t,p,v FROM market WHERE s=? AND t>=? ORDER BY t',(s,now-86400)).fetchall()
    if len(rr)<16:return 'piyasa geçmişi yetersiz'
    # First observed 5% move from a preceding rolling 60-minute low.
    for j,(t,p,v) in enumerate(rr):
        prior=[(i,x) for i,x in enumerate(rr[max(0,j-65):j],max(0,j-65)) if 0<t-x[0]<=3600]
        if not prior:continue
        i,(bt,bp,bv)=min(prior,key=lambda x:x[1][1])
        if p/bp<1.05:continue
        def mom(minutes):
            candidates=[x for x in rr[max(0,i-65):i] if minutes*60<=bt-x[0]<=minutes*60+120]
            return f'{100*(bp/candidates[-1][1]-1):+.1f}' if candidates else '?'
        stamp=_qdt.fromtimestamp(bt,_qtz(_qtd(hours=3))).strftime('%H:%M')
        return f'{stamp} {bp:.7g}→{p:.7g}; dip öncesi 3/5/15dk %{mom(3)}/{mom(5)}/{mom(15)} | {_qpre(c,s,bt)}'
    return 'izlenen sürede 60dk içinde +5 yok'

def _qtick(ticker):
    global _Q_LAST,_Q_REG
    now=time.time()
    if now-_Q_LAST<8:return
    _Q_LAST=now
    try:
        prices={}; volumes={}; moves=[]; top=[]
        for r in ticker:
            try:
                s=r['pair'];p=float(r['last'])
                if not s.endswith('TRY') or not _qm.isfinite(p) or p<=0:continue
                prices[s]=p
                try: volumes[s]=float(r.get('volume',0) or 0)
                except (ValueError,TypeError): volumes[s]=0
                o=float(r.get('open',0) or 0)
                if o>0:top.append((100*(p/o-1),s))
            except (ValueError,TypeError,KeyError):continue
        if top:
            med=_qstats.median(x[0] for x in top);_Q_REG='strong' if med>1 else 'weak' if med<-1 else 'flat'
        day=_qdt.fromtimestamp(now,_qtz(_qtd(hours=3)))
        with _Q_LOCK, _qdb() as c:
            minute=int(now//60)*60
            c.executemany('INSERT OR IGNORE INTO market VALUES(?,?,?,?)',((s,minute,p,volumes.get(s,0)) for s,p in prices.items()))
            if not c.execute("SELECT 1 FROM snapshots WHERE t=? AND source='ticker' LIMIT 1",(minute,)).fetchone():
                _qhistory(c,prices,volumes,now)
            c.execute('DELETE FROM market WHERE t<?',(now-2*86400,))
            for i,s,p,t,peak,dip,hit,stop,last,n,bad in c.execute('SELECT id,s,p,t,peak,dip,hit,stop,last,n,bad FROM e WHERE done=0').fetchall():
                if now-t>10800:
                    c.execute('UPDATE e SET done=? WHERE id=?',(1 if not bad and n>=30 and last and last-t>=10500 else 2,i));continue
                if s not in prices:continue
                g=100*(prices[s]/p-1);gap=now-(last or t)
                c.execute('UPDATE e SET peak=?,dip=?,hit=?,stop=?,last=?,n=n+1,bad=? WHERE id=?',(max(peak,g),min(dip,g),hit or (now if g>=5 else None),stop or (now if g<=-2.5 else None),now,int(bool(bad or gap>300)),i))
            c.execute('DELETE FROM e WHERE t<?',(now-30*86400,))
            if day.hour<21 or c.execute('SELECT 1 FROM meta WHERE k=?',('report:'+day.date().isoformat(),)).fetchone():return
            rows=c.execute('SELECT s,t,profile,kind,features,reg,hit,stop FROM e WHERE done=1').fetchall()
            good,bad,shadow=_qrank(rows)
            lines=['🧠 '+_Q_ENGINE+' KRİTER ÖĞRENME | 30 gün / 3 saat',f'Tamamlanan: {len(rows)} | otomatik eleme kapalı']
            for title,items in [('🟢 Korunacak',good),('🔴 Eleme adayı',bad),('🟡 Gölge keşif',shadow)]:lines.append(title);lines.extend(items or ['Yeterli doğrulanmış örnek yok'])
            for title,items in zip(('Ön öğrenme +','Ön risk','Ön gölge'),_qearly(rows)):
                if items:lines.append(title+' (kesin değil)');lines.extend(items)
            missed=[];caught=0
            for gain,s in sorted(top,reverse=True)[:10]:
                if gain<=0:continue
                rr=c.execute('SELECT kind,profile,hit,stop,p,peak,dip,done,t FROM e WHERE s=? AND t>? ORDER BY t',(s,now-86400)).fetchall()
                if any(k=='live' and h is not None and (st is None or h<st) for k,pr,h,st,*rest in rr):caught+=1
                else:
                    detail=''
                    if rr:
                        k,pr,h,st,p,pk,dp,done,t=rr[0]
                        detail=f'{k} {pr} @{p:.7g} tepe/dip {pk:+.1f}/{dp:+.1f}'+(' (eksik)' if done!=1 else '')
                    else:detail='aday yok'
                    missed.append(s[:-3]+f' +%{gain:.1f} '+detail+' | '+_qmarket_line(c,s,now))
            lines.append(f'24s ticker liderleri: temiz +5={caught}; diğer: '+'\n'.join(missed))
        if telegram_gonder('\n'.join(lines)[:3900]):
            with _Q_LOCK,_qdb() as c:c.execute('INSERT OR REPLACE INTO meta VALUES(?,?)',('report:'+day.date().isoformat(),'1'))
    except Exception as e:print('[quality tick]',type(e).__name__,str(e)[:150])


# Passive discovery: independent worker, no extra requests on the signal thread.
import queue as _qq
_Q_QUEUE=_qq.Queue(maxsize=512)
_Q_PENDING=set()
_Q_WORKER=None
_Q_LAST_SCAN={}
def _qsnap(s, data, source):
    if not s or not isinstance(data,dict):return
    f={k:v for k,v in data.items() if isinstance(v,(int,float,str,bool)) and (not isinstance(v,float) or _qm.isfinite(v))}
    if not f:return
    try:_Q_QUEUE.put_nowait((s,time.time(),source,f))
    except _qq.Full:pass

def _qworker():
    while True:
        s,t,source,f=_Q_QUEUE.get()
        try:
            with _qdb() as c:
                c.execute('INSERT OR REPLACE INTO snapshots VALUES(?,?,?,?)',(s,int(t//60)*60,source,json.dumps(f,ensure_ascii=False)))
        except Exception as e:print('[snapshot]',type(e).__name__)
        finally:_Q_QUEUE.task_done()

def _qstart():
    global _Q_WORKER
    if _Q_WORKER is None:
        _Q_WORKER=_qth.Thread(target=_qworker,daemon=True);_Q_WORKER.start()

def _qwrap(name,source):
    original=globals().get(name)
    if not callable(original):return
    def wrapped(*args,**kwargs):
        result=original(*args,**kwargs)
        try:
            a=args[0] if args else kwargs.get('symbol',kwargs.get('aday'))
            if isinstance(a,dict):
                f=_qfeatures(a);f.update(result if isinstance(result,dict) else {});_qsnap(a.get('symbol'),f,source)
            elif isinstance(a,str) and isinstance(result,dict):_qsnap(a,result,source)
        except Exception:pass
        return result
    globals()[name]=wrapped

def _qhistory(c,prices,volumes,now):
    # Ticker volume is rolling 24h volume, not executed flow.
    old={}
    for minutes in (3,5,15,30,60):
        target=int(now//60)*60-minutes*60
        old[minutes]=dict(c.execute('SELECT s,p FROM market WHERE t=?',(target,)))
    moves={m:{s:100*(p/old[m][s]-1) for s,p in prices.items() if old[m].get(s,0)>0} for m in old}
    med={m:_qstats.median(v.values()) if v else None for m,v in moves.items()}
    minute=int(now//60)*60
    records=[]
    for s,p in prices.items():
        f={'price':p,'volume24':volumes.get(s)}
        for m,v in moves.items():
            if s not in v:continue
            f['mom'+str(m)]=v[s]
            if 'BTCTRY' in v:f['btc_rel'+str(m)]=v[s]-v['BTCTRY']
            if med[m] is not None:f['market_rel'+str(m)]=v[s]-med[m]
        records.append((s,minute,'ticker',json.dumps(f)))
    c.executemany('INSERT OR IGNORE INTO snapshots VALUES(?,?,?,?)',records)
    c.execute('DELETE FROM snapshots WHERE t<?',(now-7*86400,))

def _qpre(c,s,bt):
    out=[]
    for m in (5,15,30,60):
        target=bt-m*60
        rows=c.execute('SELECT source,t,f FROM snapshots WHERE s=? AND t<=? AND t>=? ORDER BY t DESC',(s,target,target-300)).fetchall()
        f={};seen=set()
        for source,t,raw in rows:
            if source in seen:continue
            seen.add(source);f.update(json.loads(raw))
        if not f:continue
        vals=[]
        for k in ('mom5','btc_rel5','adx','rsi','macd_hist','hacim_pulse','spread','islem_baskisi','derinlik_orani','karar'):
            if k in f:vals.append(k+'='+ (format(f[k],'.2g') if isinstance(f[k],(float,int)) else str(f[k])[:18]))
        if vals:out.append(str(m)+'dk '+','.join(vals))
    return ' / '.join(out) or 'ön veri yok'


_qstart()
for _qn,_qs in [("teknik_analiz_hesapla","technical"),("mikro_ivme_hesapla","micro"),("h_karar_hesapla","decision"),("_birikim_orderbook_ozet","book")]:
    _qwrap(_qn,_qs)

while True:
    try:
        print()
        print("AI COIN ASSISTANT - CORE")
        print("--------------------------------")

        btc_d = btc_degisimleri()
        btc = btc_d.get("3s", 0)

        tarama_sayaci += 1
        tam_tarama = (tarama_sayaci == 1 or tarama_sayaci % TAM_TARAMA_DONGUSU == 0)

        if tam_tarama:
            print("Tarama modu: TAM PIYASA TARAMASI")
        else:
            print("Tarama modu: HIZLI HAREKET TARAMASI")

        ticker_response = requests.get(
            "https://api.btcturk.com/api/v2/ticker",
            timeout=10
        )
        ticker_response.raise_for_status()
        ticker = ticker_response.json().get("data", [])

        # Ana 60 sn taramadan bağımsız 10 sn erken hareket hafızasını besle.
        ani_hareket_erken_guncelle(ticker)
        birikim_on_alarm_guncelle(ticker)

        # Mevcut ticker cevabını öğrenme katmanında da kullan; ekstra API isteği yok.
        al_ogrenme_guncelle(ticker)
        top10_golge_ticker_guncelle(ticker)
        giris_zamani_deneyi_guncelle(ticker)
        rejim_raporu_gerekirse_gonder()
        gelistirme_oneri_raporu_gerekirse_gonder()
        yuzde5_basariraporu_gerekirse_gonder()

        ticker_fiyat_haritasi = {}
        for _coin in ticker:
            try:
                _sym = _coin.get("pair", "")
                _f = float(_coin.get("last", 0) or 0)
                if _sym and _f > 0:
                    ticker_fiyat_haritasi[_sym] = _f
            except Exception:
                pass

        piyasa_fiyatlari = {}
        piyasa_degisim1leri = []
        piyasa_degisim3leri = []
        adaylar = []
        top10_hizli_golge_adaylar = []

        for coin in ticker:
            try:
                symbol = coin.get("pair", "")

                if not symbol.endswith("TRY"):
                    continue
                if symbol == "BTCTRY":
                    continue
                if stable_coin_mi(symbol):
                    continue
                if len(symbol) > 15:
                    continue

                # 1 dakikalık hızlı ön tarama:
                # Ticker fiyatını önceki dakikayla karşılaştır.
                try:
                    ticker_fiyat = float(coin.get("last", 0) or 0)
                except (TypeError, ValueError):
                    ticker_fiyat = 0

                onceki_fiyat = son_fiyatlar.get(symbol)
                hizli_degisim = 0.0

                if ticker_fiyat > 0 and onceki_fiyat and onceki_fiyat > 0:
                    hizli_degisim = ((ticker_fiyat - onceki_fiyat) / onceki_fiyat) * 100

                if ticker_fiyat > 0:
                    son_fiyatlar[symbol] = ticker_fiyat

                # 5 dakikalık tam taramalar arasında:
                # - %0.40+ hızlı hareket eden coinler,
                # - veya Çoklu Güç Havuzu'nda bulunan coinler
                # derin analiz edilir.
                simdi = time.time()
                izleme_bitis = guc_izleme_havuzu.get(symbol, 0)
                havuzda = izleme_bitis > simdi

                if izleme_bitis and not havuzda:
                    guc_izleme_havuzu.pop(symbol, None)

                top10_hizli_golge = top10_hizli_aktif_mi(symbol)
                if (
                    not tam_tarama
                    and abs(hizli_degisim) < HIZLI_HAREKET_ESIGI
                    and not havuzda
                    and not top10_hizli_golge
                ):
                    continue

                if not tam_tarama:
                    kaynak = "HAVUZ" if havuzda and abs(hizli_degisim) < HIZLI_HAREKET_ESIGI else "HIZLI"
                    print(f"[{kaynak}] {symbol} | 1dk: %{hizli_degisim:.2f}")

                d = veri_getir(symbol, 24)
                o = d.get("o", [])
                h = d.get("h", [])
                c = d.get("c", [])
                v = d.get("v", [])

                if min(len(o), len(h), len(c), len(v)) < 24:
                    continue

                fiyat = c[-1]
                if not fiyat or not c[-2] or not c[-4] or not c[-24]:
                    continue

                degisim1 = ((c[-1] - c[-2]) / c[-2]) * 100
                degisim3 = ((c[-1] - c[-4]) / c[-4]) * 100
                degisim24 = ((c[-1] - c[-24]) / c[-24]) * 100

                piyasa_fiyatlari[symbol] = fiyat
                piyasa_degisim1leri.append(degisim1)
                piyasa_degisim3leri.append(degisim3)

                # Mikro veri artık tüm piyasada çağrılmaz.
                # Önce saatlik/Radar motoru adayları daraltır; 1-3-5-10 dk veri yalnız teknik havuza kalanlarda çekilir.
                mikro = {}
                mikro_skor = 0.0

                son_hacim = v[-1]
                ort_hacim = sum(v[-6:-1]) / 5
                if ort_hacim <= 0:
                    continue

                hacim_kat = son_hacim / ort_hacim

                btc_guc_skoru, btc_fark1, btc_fark3, btc_fark24 = btc_gucu_v2_hesapla(
                    degisim1, degisim3, degisim24, btc_d
                )

                btcden_guclu = btc_guc_skoru >= 4 and btc_fark3 >= 0.5
                son_mum_yesil = c[-1] > o[-1]
                zirve_yakin = fiyat > max(h[-12:-1]) * 0.995
                yeni_zirve = fiyat >= max(h[-24:-1])
                satis_baskisi = son_hacim > ort_hacim * 5 and degisim1 < 0
                haber_skoru = haber_puani(symbol)

                hacim_skoru = min(hacim_kat * 2, 10)
                momentum_skoru = max(0, degisim3 * 2)
                mum_skoru = 1 if son_mum_yesil else 0
                zirve_skoru = 1 if zirve_yakin else 0

                genel_skor = (
                    hacim_skoru * 0.50
                    + momentum_skoru * 0.20
                    + btc_guc_skoru * 0.15
                    + haber_skoru * 0.20
                    + mum_skoru
                    + zirve_skoru
                )

                kalite_skoru = (
                    hacim_skoru * 0.55
                    + momentum_skoru * 0.30
                    + btc_guc_skoru * 0.15
                    + mum_skoru
                    + zirve_skoru
                )

                if hacim_kat >= 5:
                    genel_skor += 4
                if hacim_kat >= 8:
                    genel_skor += 6

                if haber_skoru >= 15:
                    genel_skor += 4
                if haber_skoru > 0 and hacim_kat > 3:
                    genel_skor += 5

                if degisim24 > 10:
                    genel_skor -= 4
                if degisim3 > 7:
                    genel_skor -= 4
                if degisim1 > 4:
                    genel_skor -= 4
                if degisim24 > 0 and degisim3 > degisim24 * 0.85:
                    genel_skor -= 2
                if degisim3 > 0 and degisim1 > degisim3 * 0.65:
                    genel_skor -= 2
                if hacim_kat > 7 and degisim3 > 6:
                    genel_skor -= 3
                if satis_baskisi:
                    genel_skor -= 5

                if btc_fark3 >= 4:
                    genel_skor += 2
                elif btc_fark3 >= 2:
                    genel_skor += 1

                lider_skoru = lider_skoru_hesapla(
                    hacim_kat, degisim1, degisim3, degisim24,
                    btc_fark1, btc_fark3, btc_fark24,
                    zirve_yakin, yeni_zirve
                )

                if lider_skoru >= 7:
                    genel_skor += 2
                elif lider_skoru >= 5:
                    genel_skor += 1

                if zirve_yakin or yeni_zirve:
                    genel_skor += 1

                radar_skoru = guc_skoru_hesapla(
                    hacim_kat, degisim1, degisim3, degisim24,
                    btc_guc_skoru, lider_skoru, haber_skoru,
                    satis_baskisi, btc_fark3, zirve_yakin, yeni_zirve
                )

                # --------------------------------------------------
                # Early Capture V1 + gerçek Coin Radar alarm kapıları
                # --------------------------------------------------
                onceki = onceki_tarama.get(symbol)

                hacim_hizlaniyor = False
                momentum_hizlaniyor = False
                btc_farki_aciliyor = False
                lider_gucleniyor = False

                if onceki:
                    eski_hacim = onceki.get("hacim", hacim_kat)
                    eski_degisim3 = onceki.get("degisim3", degisim3)
                    eski_btc_fark3 = onceki.get("btc_fark3", btc_fark3)
                    eski_lider = onceki.get("lider_skoru", lider_skoru)

                    hacim_hizlaniyor = (
                        eski_hacim > 0
                        and hacim_kat >= eski_hacim * 1.25
                        and hacim_kat - eski_hacim >= 0.8
                    )
                    momentum_hizlaniyor = degisim3 - eski_degisim3 >= 0.45
                    btc_farki_aciliyor = btc_fark3 - eski_btc_fark3 >= 0.35
                    lider_gucleniyor = lider_skoru - eski_lider >= 1

                onceki_tarama[symbol] = {
                    "hacim": hacim_kat,
                    "degisim3": degisim3,
                    "btc_fark3": btc_fark3,
                    "lider_skoru": lider_skoru,
                    "zaman": time.time()
                }

                # Dinamik hareket teyitleri:
                # Bunlar RED/ATM tipi "nedenleri dolu" sinyallerin hareket tarafını oluşturur.
                dinamik_teyit_sayisi = sum([
                    bool(hacim_hizlaniyor),
                    bool(momentum_hizlaniyor),
                    bool(btc_farki_aciliyor),
                    bool(lider_gucleniyor),
                ])

                # Mevcut Early yolu korunuyor; sadece 3s üst sınırı 3'ten 5'e açıldı.
                # Böylece güçlenmeye devam eden coin Early ile Roket arasında boşluğa düşmez.
                erken_aday = (
                    2.5 <= hacim_kat < 8
                    and 0.5 <= degisim3 < 5
                    and degisim1 > 0
                    and btc_guc_skoru >= 3
                    and btc_fark3 >= 0
                    and radar_skoru >= 45
                    and kalite_skoru >= 6
                    and not satis_baskisi
                    and (
                        (hacim_hizlaniyor and momentum_hizlaniyor)
                        or (momentum_hizlaniyor and btc_farki_aciliyor)
                        or (hacim_hizlaniyor and lider_gucleniyor)
                    )
                )

                # ENA tipi basamaklı güçlenme:
                # Bir anda %0.40 sıçramasa bile 3s momentumunu koruyan,
                # hacmi canlı, BTC'ye göre zayıflamayan ve liderliği oluşan coinleri izler.
                basamakli_trend = False
                if onceki:
                    eski_degisim3 = onceki.get("degisim3", degisim3)
                    eski_hacim = onceki.get("hacim", hacim_kat)
                    basamakli_trend = (
                        1.0 <= degisim3 <= 10
                        and degisim1 > 0
                        and hacim_kat >= 1.8
                        and hacim_kat >= eski_hacim * 0.90
                        and degisim3 >= eski_degisim3 - 0.15
                        and btc_fark3 >= 0
                        and lider_skoru >= 4
                        and not satis_baskisi
                    )

                # Çoklu Güç Havuzu adayı:
                # Radar kategorisine girmese bile en az 2 dinamik teyidi olan
                # veya basamaklı trendi koruyan coin teknik motora alınır.
                guc_havuzu_adayi = (
                    not satis_baskisi
                    and radar_skoru >= 40
                    and kalite_skoru >= 5
                    and 0.5 <= degisim3 <= 10
                    and degisim1 > -0.5
                    and hacim_kat >= 1.8
                    and btc_fark3 >= -0.5
                    and (
                        (
                            dinamik_teyit_sayisi >= 2
                            and (hacim_hizlaniyor or momentum_hizlaniyor)
                        )
                        or basamakli_trend
                    )
                )

                # Mikro Ön Alarm V2:
                # Coin henüz klasik Radar / Güç Havuzu kapısına girmemiş olsa bile
                # ticker'da belirgin hızlanma gösteriyorsa yalnız o coin için 1-3-5-10 dk
                # mikro analiz açılır. Böylece bütün piyasaya 1 dk mum isteği atılmadan
                # LAYER tipi yeni başlayan patlamalar daha erken incelenebilir.
                mikro_on_alarm = (
                    not satis_baskisi
                    and degisim3 <= 10
                    and degisim1 <= 6
                    and (
                        (hizli_degisim >= 0.30 and hacim_kat >= 1.20 and btc_fark3 >= -1.0)
                        or (
                            0.70 <= degisim1 <= 4.5
                            and 0.40 <= degisim3 <= 7.0
                            and hacim_kat >= 1.50
                            and btc_fark3 >= -0.8
                        )
                    )
                )

                mikro_aday = False

                if erken_aday or guc_havuzu_adayi or mikro_on_alarm:
                    guc_izleme_havuzu[symbol] = time.time() + GUC_IZLEME_SURESI

                yildiz_adayi = (
                    radar_skoru >= 88
                    and lider_skoru >= 7
                    and btc_guc_skoru >= 7
                    and kalite_skoru >= 14
                    and hacim_kat >= 5
                    and degisim1 > 1
                    and degisim3 >= 4
                    and zirve_yakin
                )

                elit_adayi = (
                    radar_skoru >= 74
                    and lider_skoru >= 5
                    and btc_guc_skoru >= 5
                    and kalite_skoru >= 10
                    and hacim_kat >= 8
                    and degisim1 > 0
                    and degisim3 >= 3
                    and btcden_guclu
                )

                trader_adayi = (
                    radar_skoru >= 55
                    and hacim_kat >= 15
                    and btcden_guclu
                    and btc_guc_skoru >= 4
                    and degisim3 >= 6
                )

                roket_adayi = (
                    radar_skoru >= 62
                    and kalite_skoru >= 8
                    and hacim_kat >= 5
                    and degisim1 > 0
                    and degisim3 >= 1.5
                    and not (hacim_kat >= 10 and degisim3 < 4 and lider_skoru < 7)
                    and btcden_guclu
                    and btc_guc_skoru >= 4
                    and (haber_skoru > 0 or lider_skoru >= 5)
                )

                assistant_ana_aday = (
                    erken_aday
                    or guc_havuzu_adayi
                    or yildiz_adayi
                    or elit_adayi
                    or trader_adayi
                    or roket_adayi
                )

                # Rolling ilk 10 için, daha aday olmadan önceki kapıyı sakla.
                # Böylece rapor yalnız Telegram'a kadar gelebilen coinleri değil,
                # Radar/ön havuzda kaybolan gerçek kaçakları da açıklayabilir.
                top10_golge_asama_guncelle(
                    symbol,
                    "on_havuz_adayi" if (assistant_ana_aday or mikro_on_alarm) else "on_havuz_disinda",
                    radar=round(float(radar_skoru or 0), 3),
                    hacim=round(float(hacim_kat or 0), 3),
                    degisim1=round(float(degisim1 or 0), 3),
                    degisim3=round(float(degisim3 or 0), 3),
                    btc_fark3=round(float(btc_fark3 or 0), 3),
                    lider=round(float(lider_skoru or 0), 3),
                    erken_aday=bool(erken_aday),
                    guc_havuzu_adayi=bool(guc_havuzu_adayi),
                    mikro_on_alarm=bool(mikro_on_alarm),
                )

                # Klasik aday değilse bile Mikro Ön Alarm teknik ön havuza sokabilir.
                # Asıl adaylık biraz aşağıda gerçek 1-3-5-10 dk verisiyle doğrulanır.
                if not assistant_ana_aday and not mikro_on_alarm:
                    if top10_hizli_golge:
                        top10_hizli_golge_adaylar.append({
                            "symbol": symbol,
                            "fiyat": fiyat,
                            "radar_skoru": radar_skoru,
                            "hacim": round(hacim_kat, 2),
                            "degisim1": round(degisim1, 2),
                            "degisim3": round(degisim3, 2),
                            "btc_fark3": round(btc_fark3, 2),
                            "lider_skoru": round(lider_skoru, 2),
                        })
                    continue

                if yildiz_adayi:
                    radar_kategori = "⭐ Yıldız"
                elif elit_adayi:
                    radar_kategori = "🔥 Elit Roket"
                elif trader_adayi:
                    radar_kategori = "📊 Trader Hacim"
                elif roket_adayi:
                    radar_kategori = "🚀 Roket Adayı"
                elif erken_aday:
                    radar_kategori = "🌱 Erken Aday"
                else:
                    radar_kategori = "⚡ Güçleniyor"

                adaylar.append({
                    "symbol": symbol,
                    "fiyat": fiyat,
                    "radar_skoru": radar_skoru,
                    "radar_kategori": radar_kategori,
                    "orijinal_erken_aday": erken_aday,
                    "erken_aday": erken_aday,
                    "assistant_ana_aday": assistant_ana_aday,
                    "mikro_on_alarm": mikro_on_alarm,
                    "mikro_aday": mikro_aday,
                    "mikro": mikro,
                    "guc_havuzu_adayi": guc_havuzu_adayi,
                    "basamakli_trend": basamakli_trend,
                    "dinamik_teyit_sayisi": dinamik_teyit_sayisi,
                    "hacim_hizlaniyor": hacim_hizlaniyor,
                    "momentum_hizlaniyor": momentum_hizlaniyor,
                    "btc_farki_aciliyor": btc_farki_aciliyor,
                    "lider_gucleniyor": lider_gucleniyor,
                    "genel_skor": round(genel_skor, 2),
                    "kalite_skoru": round(kalite_skoru, 2),
                    "hacim": round(hacim_kat, 2),
                    "degisim1": round(degisim1, 2),
                    "degisim3": round(degisim3, 2),
                    "degisim24": round(degisim24, 2),
                    "btcden_guclu": btcden_guclu,
                    "btc_fark3": round(btc_fark3, 2),
                    "btc_guc_skoru": btc_guc_skoru,
                    "lider_skoru": round(lider_skoru, 2),
                    "haber_skoru": haber_skoru,
                    "zirve_yakin": zirve_yakin,
                    "yeni_zirve": yeni_zirve
                })

            except Exception as e:
                print(f"Coin hata ({coin.get('pair', '?')}):", e)

        # --------------------------------------------------
        # 60DK BAĞIMSIZ GÖRECELİ GÜÇ BONUSU
        # Öğrenme raporunda en güçlü eşikler:
        #   Coin - BTC 60dk > +0.98
        #   Coin - piyasa 60dk > +0.87
        # Bu bonus AL kapısını / AI skorunu DEĞİŞTİRMEZ. Yalnız bilgi ve eşit
        # Radar skorlarında öncelik amacıyla tutulur; gerçek sonucu AL öğrenmesi ölçer.
        # Hızlı taramada piyasa medyanı yalnız hareket eden coinlerden sapmasın diye
        # son TAM taramanın medyanı kullanılır.
        if tam_tarama and piyasa_degisim1leri:
            SON_PIYASA_MEDYAN_60 = statistics.median(piyasa_degisim1leri)
        piyasa_medyan60 = SON_PIYASA_MEDYAN_60
        btc60 = float(btc_d.get("1s", 0) or 0)

        for _a in adaylar:
            _coin60 = float(_a.get("degisim1", 0) or 0)
            _btc_rel60 = _coin60 - btc60
            _piy_rel60 = _coin60 - piyasa_medyan60
            _bonus = int(_btc_rel60 > 0.98) + int(_piy_rel60 > 0.87)
            _a["coin_btc_60"] = round(_btc_rel60, 2)
            _a["coin_piyasa_60"] = round(_piy_rel60, 2)
            _a["goreceli_guc_bonus"] = _bonus

            # ÖĞRENME KATKISI V1
            # Canlı AL kapısını değiştirmez. Yalnız aday sıralamasına küçük katkı verir.
            # Günlük öğrenme raporlarında tekrar tekrar öne çıkan yapıların kesişimi kullanılır.
            _m = _a.get("mikro") or {}
            _vr = float(_m.get("vr310", 0) or 0)
            _stair = _m.get("stair5")
            _d3 = float(_m.get("d3", 0) or 0)

            _learn = 0
            _learn_neden = []
            if 0.60 <= _vr <= 3.00:
                _learn += 2
                _learn_neden.append("hacim 0.6-3.0")
            if _stair is not None and float(_stair) < 75:
                _learn += 2
                _learn_neden.append("stair<75")
            if _d3 > 0:
                _learn += 1
                _learn_neden.append("3dk>0")
            if _piy_rel60 > 0.90:
                _learn += 1
                _learn_neden.append("piyasa+60")
            if _btc_rel60 > 0.95:
                _learn += 1
                _learn_neden.append("BTC+60")

            _a["ogrenme_katkisi"] = _learn
            _a["ogrenme_nedenleri"] = _learn_neden
            # Radar hâlâ ana skor. Öğrenme en fazla +4.2 eşdeğer puanla yakın adayları yeniden sıralar.
            _a["aday_siralama_skoru"] = float(_a.get("radar_skoru", 0) or 0) + min(_learn, 7) * 0.60

        adaylar.sort(
            key=lambda x: (
                x.get("aday_siralama_skoru", x.get("radar_skoru", 0)),
                x.get("radar_skoru", 0),
                x.get("goreceli_guc_bonus", 0),
                x.get("genel_skor", 0),
            ),
            reverse=True
        )

        radar_top10 = adaylar[:10]

        # Radar Top10 dışında, hareket teyidi yüksek coinleri de teknik motora sok.
        guc_top10 = sorted(
            [a for a in adaylar if a.get("guc_havuzu_adayi")],
            key=lambda x: (
                x.get("dinamik_teyit_sayisi", 0),
                x.get("genel_skor", 0),
                x.get("radar_skoru", 0),
            ),
            reverse=True
        )[:10]

        # Radar dışında Mikro Ön Alarm'a düşen en güçlü coinleri de ayrıca koru.
        # Böylece düşük Radar skoru nedeniyle Top10 dışında kalıp erken hareket kaçmaz.
        mikro_on_top = sorted(
            [a for a in adaylar if a.get("mikro_on_alarm")],
            key=lambda x: (
                x.get("degisim1", 0),
                x.get("hacim", 0),
                x.get("radar_skoru", 0),
            ),
            reverse=True
        )[:8]

        # Aynı coin listelerde varsa tek kez analiz edilir.
        top10 = []
        gorulenler = set()
        for aday in radar_top10 + guc_top10 + mikro_on_top:
            symbol = aday.get("symbol")
            if symbol in gorulenler:
                continue
            gorulenler.add(symbol)
            top10.append(aday)

        print(
            f"Teknik havuz: RadarTop10={len(radar_top10)} | "
            f"ÇokluGüç={len(guc_top10)} | MikroÖn={len(mikro_on_top)} | Benzersiz={len(top10)}"
        )

        # API optimizasyonu: pahalı 1 dk mum çağrısı yalnız gerçekten teknik motora kalan coinlerde yapılır.
        for a in top10:
            mikro = mikro_ivme_hesapla(a["symbol"])
            a["mikro"] = mikro
            mikro_skor = float(mikro.get("skor", 0) or 0)
            a["mikro_aday"] = bool(
                mikro
                and not mikro.get("sisti", False)
                and mikro_skor >= 55
                and float(mikro.get("d3", 0) or 0) >= 0.25
                and float(mikro.get("d5", 0) or 0) >= 0.35
                and (mikro.get("fiyat_ivme") or mikro.get("basamak"))
                and (mikro.get("hacim_ivmeleniyor") or float(mikro.get("hacim1x", 0) or 0) >= 1.30)
                and float(a.get("btc_fark3", 0) or 0) >= -0.8
            )

            # Normal Radar kapısından gelmeyen coin ancak gerçek mikro teyit aldıysa
            # teknik AL motoruna geçebilir. Mikro teyit yoksa burada elenir.
            if a.get("mikro_on_alarm") and not a.get("assistant_ana_aday"):
                if a["mikro_aday"]:
                    a["erken_aday"] = True
                    a["radar_kategori"] = "🌱 Mikro Erken"
                    a["assistant_ana_aday"] = True
                else:
                    a["mikro_on_alarm_reddedildi"] = True
                    top10_golge_asama_guncelle(
                        a.get("symbol"),
                        "mikro_teyitsiz",
                        d1=round(float(mikro.get("d1", 0) or 0), 3),
                        d3=round(float(mikro.get("d3", 0) or 0), 3),
                        d5=round(float(mikro.get("d5", 0) or 0), 3),
                    )

        # Mikro ön alarmdan gelip teyit alamayanları teknik API çağrısından önce çıkar.
        top10 = [
            a for a in top10
            if a.get("assistant_ana_aday") and not a.get("mikro_on_alarm_reddedildi")
        ]

        # İlk 10 hızlı havuzu canlı aday üretmez. Normal havuza giremeyen coinler
        # için yalnız ilk beş dakikanın mikro/teknik fotoğrafını kaydeder.
        canli_havuz_symbol = {a.get("symbol") for a in top10}
        for _g in top10_hizli_golge_adaylar:
            if _g.get("symbol") in canli_havuz_symbol:
                continue
            try:
                _gm = mikro_ivme_hesapla(_g["symbol"])
                _gt = teknik_analiz_hesapla(_g["symbol"])
                top10_hizli_teknik_kaydet(
                    _g["symbol"], mikro=_gm, teknik=_gt,
                    radar=round(float(_g.get("radar_skoru", 0) or 0), 3),
                    hacim=round(float(_g.get("hacim", 0) or 0), 3),
                    degisim1=round(float(_g.get("degisim1", 0) or 0), 3),
                    degisim3=round(float(_g.get("degisim3", 0) or 0), 3),
                    btc_fark3=round(float(_g.get("btc_fark3", 0) or 0), 3),
                )
            except Exception as e:
                print(f"[TOP10 HIZLI GÖLGE] {_g.get('symbol')} teknik hata:", e)

        # H mantığı: Radar Top10 + Çoklu Güç + teyitli Mikro Erken üzerinde teknik analiz + karar motoru.
        for a in top10:
            teknik = teknik_analiz_hesapla(a["symbol"])
            a["teknik"] = teknik

            # RSI 50-72, öğrenme raporlarında kombinasyon içinde tekrar eden sağlıklı bölge.
            # Kararı değiştirmez; yalnız öğrenme uyum bilgisini tamamlar.
            _rsi = teknik.get("rsi") if teknik else None
            _uyum = int(a.get("ogrenme_katkisi", 0) or 0)
            if _rsi is not None and 50 <= float(_rsi) <= 72:
                _uyum += 2
                a.setdefault("ogrenme_nedenleri", []).append("RSI50-72")
            a["ogrenme_uyum"] = _uyum
            karar = h_karar_hesapla(a)
            a.update(karar)
            giris_k, devam_g = destek_skorlari(a)
            a["giris_kalitesi"] = giris_k
            a["devam_gucu"] = devam_g
            a["erken_puan"] = round(float((a.get("mikro") or {}).get("skor", 0) or 0), 1)
            kal_skor, kal_etiket, kal_nedenler = kalicilik_skoru_hesapla(a)
            a["kalicilik_skoru"] = kal_skor
            a["kalicilik_etiket"] = kal_etiket
            a["kalicilik_nedenler"] = kal_nedenler

            top10_golge_asama_guncelle(
                a.get("symbol"),
                "h_al" if a.get("karar") == "🟢 AL" else "h_bekle",
                h_karar=str(a.get("karar", "🟡 BEKLE")),
                ai=round(float(a.get("ai_skoru", 0) or 0), 3),
                devam=round(float(a.get("devam_gucu", 0) or 0), 3),
                kalicilik=round(float(a.get("kalicilik_skoru", 0) or 0), 3),
                rsi=round(float((teknik or {}).get("rsi", 0) or 0), 3),
                adx=round(float((teknik or {}).get("adx", 0) or 0), 3),
                d1=round(float((a.get("mikro") or {}).get("d1", 0) or 0), 3),
                d3=round(float((a.get("mikro") or {}).get("d3", 0) or 0), 3),
                d5=round(float((a.get("mikro") or {}).get("d5", 0) or 0), 3),
                d10=round(float((a.get("mikro") or {}).get("d10", 0) or 0), 3),
            )
            top10_hizli_teknik_kaydet(
                a.get("symbol"), mikro=a.get("mikro") or {}, teknik=teknik or {},
                radar=round(float(a.get("radar_skoru", 0) or 0), 3),
                hacim=round(float(a.get("hacim", 0) or 0), 3),
                degisim1=round(float(a.get("degisim1", 0) or 0), 3),
                degisim3=round(float(a.get("degisim3", 0) or 0), 3),
                btc_fark3=round(float(a.get("btc_fark3", 0) or 0), 3),
            )


            # --------------------------------------------------
            # AL DEBUG LOG
            # Telegram'a hiçbir şey göndermez.
            # Railway logunda coin neden AL / BEKLE olduğunu gösterir.
            # --------------------------------------------------
            if teknik:
                ema20 = teknik.get("ema20")
                ema50 = teknik.get("ema50")
                rsi = teknik.get("rsi")
                macd_hist = teknik.get("macd_hist")
                adx = teknik.get("adx")
                fiyat = a.get("fiyat", 0)
                kategori = a.get("radar_kategori", "")
                ai_skor = a.get("ai_skoru", 0)

                ema_ok = (
                    ema20 is not None
                    and ema50 is not None
                    and fiyat
                    and ema20 > ema50
                    and fiyat > ema20
                )
                macd_ok = macd_hist is not None and macd_hist > 0

                if a.get("erken_aday"):
                    rsi_ok = rsi is not None and 48 <= rsi <= 70
                    adx_ok = adx is not None and adx >= 30
                    skor_ok = ai_skor >= 80
                elif "Elit" in kategori:
                    rsi_ok = rsi is not None and 45 <= rsi <= 75
                    adx_ok = adx is not None and adx >= 28
                    skor_ok = ai_skor >= 85
                elif "Yıldız" in kategori:
                    # Yıldızlarda normal teknik kapıyı göster.
                    # H tipi istisnai devam varsa karar motoru ayrıca AL verebilir.
                    rsi_ok = rsi is not None and 48 <= rsi <= 70
                    adx_ok = adx is not None and adx >= 30
                    skor_ok = ai_skor >= 85
                else:
                    rsi_ok = rsi is not None and 48 <= rsi <= 75
                    adx_ok = adx is not None and adx >= 27
                    skor_ok = ai_skor >= 80

                def durum(ok):
                    return "✅" if ok else "❌"

                rsi_txt = "NA" if rsi is None else f"{rsi:.1f}"
                adx_txt = "NA" if adx is None else f"{adx:.1f}"
                macd_txt = "NA" if macd_hist is None else f"{macd_hist:.5f}"

                print(
                    f"[AL DEBUG] {a['symbol']} | {a.get('karar', '🟡 BEKLE')} | "
                    f"{kategori} | "
                    f"EMA {durum(ema_ok)} | "
                    f"RSI {rsi_txt} {durum(rsi_ok)} | "
                    f"MACD {macd_txt} {durum(macd_ok)} | "
                    f"ADX {adx_txt} {durum(adx_ok)} | "
                    f"AI {ai_skor}/100 {durum(skor_ok)} | "
                    f"Radar {a.get('radar_skoru', 0)}"
                )
            else:
                print(
                    f"[AL DEBUG] {a['symbol']} | 🟡 BEKLE | "
                    f"Teknik veri alınamadı"
                )

        # AL kalite koruması: Assistant AL bekletilmez.
        # Yalnızca çok düşük hacim + kısa vade aynı anda sönüyorsa bariz zayıflık veto edilir.
        for _a in top10:
            if _a.get("karar") == "🟢 AL":
                _m = _a.get("mikro") or {}
                if _m:
                    _gh = float(_a.get("hacim", 0) or 0)
                    _d1 = float(_m.get("d1", 0) or 0)
                    _d3 = float(_m.get("d3", 0) or 0)
                    _h1 = float(_m.get("hacim1x", 0) or 0)
                    _hi = float(_m.get("hacim_ivme", 0) or 0)

                    cok_zayif_hacim = _gh < 0.30 and _h1 < 0.80 and _hi < 1.00
                    mikro_sonuyor = _d1 < -0.15 and _d3 <= 0.10

                    if cok_zayif_hacim and mikro_sonuyor:
                        print(
                            f"[AL MIKRO VETO] {_a.get('symbol')} | "
                            f"Hacim={_gh:.2f}x | 1dkHacim={_h1:.2f}x | İvme={_hi:.2f}x | "
                            f"1dk={_d1:+.2f}% | 3dk={_d3:+.2f}%"
                        )
                        _a["karar"] = "🟡 BEKLE"

        # İlk aday sıralamasını Radar yapar; H motorundan sonra en güçlü teknik fırsat üste çıkar.
        top10.sort(
            key=lambda x: (
                x.get("ai_skoru", 0),
                x.get("ogrenme_uyum", 0),
                x.get("radar_skoru", 0),
            ),
            reverse=True
        )

        if not top10:
            print("Şu an uygun aday yok.")
        else:
            gonderilecekler = []
            filtrelenenler = []

            for a in top10:
                symbol = a["symbol"]
                karar = a.get("karar", "🟡 BEKLE")
                onceki_karar = son_ai_kararlar.get(symbol)
                son_ai_kararlar[symbol] = karar

                # Telegram yalnızca gerçek AL kararlarında konuşur.
                # BEKLE ve SAT/PAS arka planda/loglarda izlenmeye devam eder.
                if "🟢 AL" not in karar:
                    top10_golge_asama_guncelle(symbol, "h_bekle")
                    continue

                # Aynı AL kararını tekrar gönderme.
                if onceki_karar == karar:
                    continue

                # V11'in erken/hareketli yapısını koruyan canlı yumuşak süzgeç.
                # Yalnız birleşik zayıf profil Telegram'dan çıkar; sonuç gölgede
                # aynı giriş fiyatından üç saat boyunca ayrıca ölçülür.
                filtre_kabul, filtre_nedenleri = v11_canli_yumusak_filtre(a)
                if not filtre_kabul:
                    # Koşullar sonraki taramada düzelirse aynı coin yeniden
                    # değerlendirilebilsin; filtre veto durumu gerçek AL sayılmaz.
                    son_ai_kararlar[symbol] = "🟡 FİLTRE BEKLE"
                    print(
                        f"[V11 YUMUŞAK FİLTRE] {symbol} | ELENDİ | "
                        + "; ".join(filtre_nedenleri)
                    )
                    filtrelenenler.append(a)
                    top10_golge_asama_guncelle(
                        symbol,
                        "yumusa_filtre",
                        filtre_nedenleri=list(filtre_nedenleri),
                    )
                    continue

                tekrar_kabul, tekrar_nedeni = v11_tekrar_mesaji_uygun(a)
                if not tekrar_kabul:
                    # Tekrar engeli gerçek bir BEKLE kararı değildir. Coin yeni,
                    # bağımsız hareket kurarsa sonraki taramalarda yeniden sınanır.
                    son_ai_kararlar[symbol] = "🟡 TEKRAR BEKLE"
                    print(f"[V11 TEKRAR KORUMASI] {symbol} | {tekrar_nedeni}")
                    top10_golge_asama_guncelle(
                        symbol, "tekrar_koruma", tekrar_nedeni=str(tekrar_nedeni)
                    )
                    continue

                gonderilecekler.append(a)

            # Elenen adaylar Telegram ve +%5 kâr bildirimi üretmez. Yalnız
            # +%2/+%3/+%5 ve yanlış tepki karşılaştırması için izlenir.
            piyasa_medyan3 = statistics.median(piyasa_degisim3leri) if piyasa_degisim3leri else 0.0
            btc_giris_fiyati = ticker_fiyat_haritasi.get("BTCTRY", 0)
            for _a in filtrelenenler:
                al_ogrenme_baslat(
                    _a,
                    btc_d,
                    piyasa_fiyatlari,
                    piyasa_medyan3,
                    btc_giris_fiyati,
                    kayit_tipi="v11_kalite_veto",
                )

            if not gonderilecekler:
                print("Yeni AL kararı yok. Telegram sessiz.")
            else:
                # Her coin Telegram'a AYRI mesaj olarak gider.
                # Böylece aynı taramada bulunan coinler tek uzun mesajda birleşmez.
                gonderilenler = []
                gec_teyitler = []
                v11_sessiz_al_golge = []
                erken_izleler = []

                for a in gonderilecekler:
                    teknik = a.get("teknik")
                    if not teknik:
                        continue

                    mesaj = ""

                    ema_yon = "Yukarı" if teknik["ema20"] > teknik["ema50"] else "Aşağı"
                    macd_yon = "Pozitif" if teknik["macd_hist"] is not None and teknik["macd_hist"] > 0 else "Negatif"
                    nedenler = list(a.get("nedenler", []))
                    hizlar = []

                    if a.get("hacim_hizlaniyor"):
                        hizlar.append("hacim hızlanıyor")
                    if a.get("momentum_hizlaniyor"):
                        hizlar.append("momentum hızlanıyor")
                    if a.get("btc_farki_aciliyor"):
                        hizlar.append("BTC farkı açılıyor")
                    if a.get("lider_gucleniyor"):
                        hizlar.append("lider güçleniyor")
                    if a.get("basamakli_trend"):
                        hizlar.append("basamaklı trend korunuyor")

                    if hizlar:
                        baslik = "Erken yakalama" if a.get("orijinal_erken_aday") else "Hareket teyidi"
                        nedenler.insert(0, baslik + ": " + ", ".join(hizlar))

                    rel_bonus = int(a.get("goreceli_guc_bonus", 0) or 0)
                    if rel_bonus:
                        nedenler.insert(0,
                            f"60dk göreceli güç +{rel_bonus} "
                            f"(BTC {a.get('coin_btc_60', 0):+.2f} / piyasa {a.get('coin_piyasa_60', 0):+.2f})"
                        )

                    # NEDEN ÖNCELİĞİ V1
                    # Ham neden sayısı korunur; fakat mesaj sırası ve Genel Güç içindeki
                    # neden kalitesi "hangi neden" geldiğine göre ağırlıklandırılır.
                    # Böylece EMA/MACD/basamak gibi benzer trend nedenleri puanı yapay şişirmez.
                    def _neden_onem_puani(metin):
                        s = str(metin or "").lower()

                        # En ayırıcı / erken devam nedenleri
                        if "60dk göreceli güç +2" in s:
                            return 10
                        if "momentum hızlanıyor" in s:
                            return 9
                        if "btc farkı açılıyor" in s:
                            return 9
                        if "lider güçleniyor" in s or "liderlik güçleniyor" in s:
                            return 8
                        if "adx" in s or "trend çok güçlü" in s:
                            return 8
                        if "hacim hızlanıyor" in s:
                            return 7
                        if "rsi sağlıklı" in s:
                            return 7
                        if "60dk göreceli güç +1" in s:
                            return 6

                        # Destekleyici ama tek başına güçlü ayrım sayılmayanlar
                        if "macd pozitif" in s:
                            return 4
                        if "ema trendi yukarı" in s or "ema trendi korunuyor" in s:
                            return 4
                        if "radar yıldız" in s:
                            return 4
                        if "basamak" in s:
                            return 2

                        # Aşırı sıcak / doygunluk nedenleri pozitif kalite sayılmaz.
                        if "aşırı" in s or "doygunluk" in s or "ısınıyor" in s:
                            return 0
                        return 3

                    def _neden_parcalari_ve_sira(teknik_nedenler, hareketler, rel_bonus):
                        parcalar = []

                        # Göreceli güç tek parça ve yüksek öncelik.
                        if rel_bonus:
                            parcalar.append(
                                f"60dk göreceli güç +{rel_bonus} "
                                f"(BTC {a.get('coin_btc_60', 0):+.2f} / piyasa {a.get('coin_piyasa_60', 0):+.2f})"
                            )

                        # Hareket teyitlerini artık tek uzun cümlede saklamak yerine
                        # öğrenme/önem hesabı için ayrı nedenler olarak ele al.
                        for h in hareketler:
                            parcalar.append(h)

                        # Teknik nedenler
                        for t in teknik_nedenler:
                            parcalar.append(str(t))

                        # Önemli olanlar önce.
                        parcalar.sort(key=lambda x: _neden_onem_puani(x), reverse=True)
                        return parcalar

                    # Neden sayısı: teknik nedenler + hareket teyitleri + göreceli güç.
                    # Ham toplam sayıyı koruyoruz; fakat "önemli neden" sayısını ayrıca hesaplıyoruz.
                    toplam_neden_sayisi = (
                        len(a.get("nedenler", []))
                        + len(hizlar)
                        + (1 if rel_bonus else 0)
                    )

                    _neden_parcalari = _neden_parcalari_ve_sira(
                        a.get("nedenler", []),
                        hizlar,
                        rel_bonus,
                    )
                    _neden_puanlari = [_neden_onem_puani(x) for x in _neden_parcalari]
                    _onemli_nedenler = [
                        x for x, p in zip(_neden_parcalari, _neden_puanlari)
                        if p >= 7
                    ]
                    _onemli_neden_sayisi = len(_onemli_nedenler)

                    # 10 adet ham nedenden ziyade ağırlıklı kalite:
                    # teorik üst sınır 10 neden x 10 puan = 100.
                    _neden_agirlikli_toplam = sum(_neden_puanlari)
                    _neden_kalite_agirlikli = max(0.0, min(100.0, _neden_agirlikli_toplam))

                    # Alarm önemli neden sayısına göre.
                    neden_alarm = "🚨 🚨 " if _onemli_neden_sayisi >= 4 else ""

                    # Telegram'da yalnız gerçekten önemli nedenleri göster.
                    # Düşük öncelikli nedenler arka planda öğrenme/rapor için tutulmaya devam eder.
                    neden = " • ".join(_onemli_nedenler)

                    mikro = a.get("mikro") or {}
                    mikro_satir = ""
                    if mikro:
                        mikro_satir = (
                            f"⏱ 1dk %{mikro.get('d1', 0)} | 3dk %{mikro.get('d3', 0)} | "
                            f"5dk %{mikro.get('d5', 0)} | 10dk %{mikro.get('d10', 0)}\n"
                        )

                    gorunen_coin = a['symbol'][:-3] if a['symbol'].endswith("TRY") else a['symbol']
                    # 5+ benzerlik skoru öğrenme/arka plan için hesaplanmaya devam eder;
                    # Telegram mesajında artık elmas/5+ etiketi olarak gösterilmez.
                    bes_skor, bes_nedenler = bes_plus_benzerlik_skoru(a)
                    risk = a.get('risk', 'Bilinmiyor')
                    risk = risk.replace("🟢 ", "").replace("🟡 ", "").replace("🔴 ", "")

                    # Piyasa desteği yalnız MESAJ BİLGİSİDİR; AL filtresini/skorları değiştirmez.
                    # BTC ve piyasa 3 saatlik hareketi birlikte değerlendirilir.
                    _piyasa3_anlik = statistics.median(piyasa_degisim3leri) if piyasa_degisim3leri else 0.0
                    _btc3_anlik = float(btc_d.get("3s", 0) or 0)
                    if _btc3_anlik >= 1.0 and _piyasa3_anlik >= 1.0:
                        piyasa_destek_satir = (
                            f"🌍 Piyasa desteği: 🟢 GÜÇLÜ | "
                            f"BTC 3s %{_btc3_anlik:+.2f} | Piyasa 3s %{_piyasa3_anlik:+.2f}"
                        )
                    elif _btc3_anlik <= -1.0 or _piyasa3_anlik <= -1.0:
                        piyasa_destek_satir = (
                            f"🌍 Piyasa desteği: 🔴 ZAYIF | "
                            f"BTC 3s %{_btc3_anlik:+.2f} | Piyasa 3s %{_piyasa3_anlik:+.2f}"
                        )
                    else:
                        piyasa_destek_satir = (
                            f"🌍 Piyasa desteği: 🟡 SINIRLI / YATAY | "
                            f"BTC 3s %{_btc3_anlik:+.2f} | Piyasa 3s %{_piyasa3_anlik:+.2f}"
                        )

                    # Nedenleri artık temizleyip düşürme: teknik nedenler dahil hepsi görünür.
                    # Böylece haftalık geliştirme analizinde hangi özelliklerin eşlik ettiği
                    # Telegram üzerinden de açıkça izlenebilir.
                    _neden_temiz = neden or "Belirgin önemli neden yok."

                    # Telefon ekranında daha okunaklı kompakt 2x2 düzen:
                    # her satırda en fazla iki özellik, Neden bölümü ayrı paragraf.
                    _d1 = mikro.get('d1', 0) if mikro else 0
                    _d3 = mikro.get('d3', 0) if mikro else 0
                    _d5 = mikro.get('d5', 0) if mikro else 0
                    _d10 = mikro.get('d10', 0) if mikro else 0

                    # Destek etiketi tek başına; BTC/Piyasa değerleri aşağıda 2'li satırda.
                    if _btc3_anlik >= 1.0 and _piyasa3_anlik >= 1.0:
                        _destek_etiket = "🟢 GÜÇLÜ"
                    elif _btc3_anlik <= -1.0 or _piyasa3_anlik <= -1.0:
                        _destek_etiket = "🔴 ZAYIF"
                    else:
                        _destek_etiket = "🟡 SINIRLI / YATAY"

                    # GENEL GÜÇ V1 — yalnız bilgi/öğrenme puanıdır, AL filtresine dokunmaz.
                    # Skor kalitesi %30 + momentum %25 + piyasa desteği %20 + neden kalitesi %25.
                    def _clamp100(v):
                        try:
                            return max(0.0, min(100.0, float(v)))
                        except Exception:
                            return 0.0

                    _kal_raw = _clamp100(a.get('kalicilik_skoru', 0))
                    # 95+ Kalıcılık artık "daha da güçlü" diye sınırsız ödüllendirilmez.
                    _kal_genel = 82.0 if _kal_raw >= 95 else _kal_raw

                    _skor_kalite = sum([
                        _clamp100(a.get('ai_skoru', 0)),
                        _clamp100(a.get('giris_kalitesi', 0)),
                        _clamp100(a.get('devam_gucu', 0)),
                        _kal_genel,
                    ]) / 4.0

                    # Yüzdesel momentumları ortak 0-100 ölçeğine taşı. 0%% yaklaşık nötr=50.
                    def _momentum_puani(x):
                        return _clamp100(50.0 + 12.0 * float(x or 0))
                    _momentum_kalite = (
                        0.15 * _momentum_puani(_d1) +
                        0.25 * _momentum_puani(_d3) +
                        0.30 * _momentum_puani(_d5) +
                        0.30 * _momentum_puani(_d10)
                    )

                    if _destek_etiket.startswith("🟢"):
                        _piyasa_kalite = 85.0
                    elif _destek_etiket.startswith("🔴"):
                        _piyasa_kalite = 25.0
                    else:
                        _piyasa_kalite = 55.0

                    _neden_kalite = _clamp100(_neden_kalite_agirlikli)

                    # GENEL GÜÇ V2
                    # Öncelik: Devam > 60dk göreceli güç > sağlıklı Kalıcılık bandı >
                    # hareket teyitleri > ADX > neden kalabalığı.
                    _devam_g = _clamp100(a.get("devam_gucu", 0))
                    _rel_bonus_val = float(rel_bonus or 0)
                    _rel_guc = 100.0 if _rel_bonus_val >= 2 else (65.0 if _rel_bonus_val == 1 else 25.0)

                    _kal_raw2 = _clamp100(a.get("kalicilik_skoru", 0))
                    if 88 <= _kal_raw2 <= 94:
                        _kal_bant = 100.0
                    elif 84 <= _kal_raw2 < 88:
                        _kal_bant = 75.0
                    elif 95 <= _kal_raw2 <= 97:
                        _kal_bant = 55.0
                    elif _kal_raw2 > 97:
                        _kal_bant = 35.0
                    else:
                        _kal_bant = 50.0

                    _hareket_teyit_sayisi = len(hizlar)
                    _hareket_guc = min(100.0, _hareket_teyit_sayisi * 20.0)
                    try:
                        _adx_val = float(a.get("adx", 0) or 0)
                    except Exception:
                        _adx_val = 0.0
                    _adx_guc = min(100.0, max(0.0, (_adx_val - 20.0) * 4.0))

                    # Neden adedi artık ana sürücü değil; destekleyici %10.
                    _genel_guc = round(
                        0.30 * _devam_g +
                        0.20 * _rel_guc +
                        0.18 * _kal_bant +
                        0.12 * _hareket_guc +
                        0.10 * _adx_guc +
                        0.10 * _neden_kalite
                    )
                    a["genel_guc_skoru"] = int(_genel_guc)
                    # Haftalık geliştirme motoru yalnız toplamı değil, puanı hangi blokların şişirdiğini de görsün.
                    a["genel_skor_kalite"] = round(_skor_kalite, 2)
                    a["genel_momentum_kalite"] = round(_momentum_kalite, 2)
                    a["genel_piyasa_kalite"] = round(_piyasa_kalite, 2)
                    a["genel_neden_kalite"] = round(_neden_kalite, 2)
                    a["genel_devam_bilesen"] = round(_devam_g, 2)
                    a["genel_rel_bilesen"] = round(_rel_guc, 2)
                    a["genel_kalicilik_bant"] = round(_kal_bant, 2)
                    a["genel_hareket_bilesen"] = round(_hareket_guc, 2)
                    a["genel_adx_bilesen"] = round(_adx_guc, 2)
                    a["neden_sayisi"] = int(toplam_neden_sayisi)
                    a["onemli_neden_sayisi"] = int(_onemli_neden_sayisi)
                    a["neden_agirlikli_toplam"] = round(_neden_agirlikli_toplam, 2)

                    # PİYASA DEVAM TEYİDİ V1
                    # Anlık pozitif görüntü yerine son ~60 saniyedeki devamlılığı ölçer.
                    # Sert veto değildir; sahte kırılım/geri vermede AL Gücü'nden ceza düşer.
                    def _piyasa_devam_hafiza_guncelle(btc3, piyasa3):
                        simdi_local = time.time()
                        try:
                            _PIYASA_DEVAM_HAFIZA.append({
                                "t": simdi_local,
                                "btc3": float(btc3 or 0),
                                "piyasa3": float(piyasa3 or 0),
                            })
                            alt_sinir = simdi_local - PIYASA_DEVAM_HAFIZA_SN
                            _PIYASA_DEVAM_HAFIZA[:] = [
                                x for x in _PIYASA_DEVAM_HAFIZA
                                if float(x.get("t", 0) or 0) >= alt_sinir
                            ]
                        except Exception:
                            pass

                    def _piyasa_devam_analiz(btc3, piyasa3):
                        _piyasa_devam_hafiza_guncelle(btc3, piyasa3)
                        veri = list(_PIYASA_DEVAM_HAFIZA)
                        if len(veri) < 3:
                            return {
                                "etiket": "⏳ İZLENİYOR",
                                "ceza": 0,
                                "teyit": False,
                                "geri_verme": 0.0,
                                "pozitif_oran": 0.0,
                            }

                        simdi_local = time.time()
                        son60 = [x for x in veri if simdi_local - float(x.get("t", 0) or 0) <= 60]
                        if len(son60) < 3:
                            son60 = veri[-6:]

                        btc_vals = [float(x.get("btc3", 0) or 0) for x in son60]
                        piy_vals = [float(x.get("piyasa3", 0) or 0) for x in son60]

                        pozitif = sum(1 for b, p in zip(btc_vals, piy_vals) if b > 0 and p > 0)
                        pozitif_oran = pozitif / max(1, len(son60))

                        btc_tepe = max(btc_vals)
                        piy_tepe = max(piy_vals)
                        btc_son = btc_vals[-1]
                        piy_son = piy_vals[-1]

                        btc_geri = max(0.0, btc_tepe - btc_son)
                        piy_geri = max(0.0, piy_tepe - piy_son)
                        geri_verme = max(btc_geri, piy_geri)

                        teyit = (
                            len(son60) >= 3
                            and pozitif_oran >= 0.60
                            and btc_son >= 0
                            and piy_son >= 0
                            and geri_verme < 0.35
                        )

                        ceza = 0
                        if not teyit:
                            ceza += 6
                        if pozitif_oran < 0.50:
                            ceza += 6
                        if geri_verme >= 0.25:
                            ceza += 6
                        if geri_verme >= 0.45:
                            ceza += 6
                        if btc_son < 0 and piy_son < 0:
                            ceza += 6

                        ceza = min(24, ceza)

                        if teyit:
                            etiket = "✅ TEYİTLİ"
                        elif geri_verme >= 0.45:
                            etiket = "↩️ SAHTE KIRILIM"
                        else:
                            etiket = "⚠️ TEYİTSİZ"

                        return {
                            "etiket": etiket,
                            "ceza": ceza,
                            "teyit": teyit,
                            "geri_verme": round(geri_verme, 2),
                            "pozitif_oran": round(pozitif_oran, 2),
                        }

                    # BTC ŞOK KORUMASI V1
                    # Amaç: BTC'de ani aşağı hızlanma + piyasa zayıflaması varken
                    # coin ne kadar güçlü görünürse görünsün AL gücünün yapay yüksek kalmasını önlemek.
                    # Sert veto değildir; yalnız AL Gücü puanına dinamik ceza ve görünür uyarı ekler.
                    try:
                        _btc3 = float(a.get("btc_3s", 0) or 0)
                    except Exception:
                        _btc3 = 0.0
                    try:
                        _piyasa3 = float(a.get("piyasa_3s", 0) or 0)
                    except Exception:
                        _piyasa3 = 0.0

                    _piyasa_devam = _piyasa_devam_analiz(_btc3, _piyasa3)
                    _piyasa_devam_etiket = _piyasa_devam.get("etiket", "⏳ İZLENİYOR")
                    _piyasa_devam_ceza = int(_piyasa_devam.get("ceza", 0) or 0)
                    _piyasa_geri_verme = float(_piyasa_devam.get("geri_verme", 0) or 0)
                    _piyasa_pozitif_oran = float(_piyasa_devam.get("pozitif_oran", 0) or 0)

                    # Kademeli şok skoru:
                    # BTC ve piyasa aynı anda negatife hızlanıyorsa ceza büyür.
                    _btc_sok_puani = 0
                    if _btc3 <= -0.20:
                        _btc_sok_puani += 10
                    if _btc3 <= -0.40:
                        _btc_sok_puani += 10
                    if _btc3 <= -0.70:
                        _btc_sok_puani += 10
                    if _piyasa3 <= -0.25:
                        _btc_sok_puani += 8
                    if _piyasa3 <= -0.50:
                        _btc_sok_puani += 7

                    # BTC-piyasa birlikte aşağıysa ekstra risk.
                    if _btc3 < 0 and _piyasa3 < 0:
                        _btc_sok_puani += 5

                    _btc_sok_puani = min(40, _btc_sok_puani)

                    if _btc_sok_puani >= 30:
                        _btc_sok_etiket = "🚨 BTC ŞOKU"
                    elif _btc_sok_puani >= 18:
                        _btc_sok_etiket = "⚠️ BTC ZAYIFLAMA"
                    elif _btc_sok_puani >= 8:
                        _btc_sok_etiket = "🟡 BTC BASKISI"
                    else:
                        _btc_sok_etiket = ""

                    # ERKEN YAKALAMA V1
                    # Eski Assistant'ın aday üretme hassasiyetini ayrı bir skor olarak korur.
                    # Amaç: hareketin erken fark edilmesini ölçmek; devam kalitesiyle karıştırmamak.
                    try:
                        _erken_raw = float(a.get("erken_skor", a.get("erken_skoru", 0)) or 0)
                    except Exception:
                        _erken_raw = 0.0
                    try:
                        _giris_raw = float(a.get("giris_kalitesi", 0) or 0)
                    except Exception:
                        _giris_raw = 0.0
                    try:
                        _radar_raw = float(a.get("radar_skoru", 0) or 0)
                    except Exception:
                        _radar_raw = 0.0
                    try:
                        _hacim_raw = float(a.get("hacim_kat", a.get("hacim_kat_son", 0)) or 0)
                    except Exception:
                        _hacim_raw = 0.0

                    # Hacim katkısı sınırlı; tek başına erken yakalama skorunu şişirmesin.
                    _hacim_erken = max(0.0, min(100.0, (_hacim_raw / 3.0) * 100.0))

                    # Mikro/erken kategori varsa küçük destek.
                    _kat_text = str(a.get("radar_kategori", "") or "")
                    _mikro_bonus = 100.0 if ("Mikro" in _kat_text or "Erken" in _kat_text) else 55.0

                    _erken_yakalama_puani = round(max(0, min(100,
                        0.35 * _erken_raw +
                        0.30 * _giris_raw +
                        0.20 * _radar_raw +
                        0.10 * _hacim_erken +
                        0.05 * _mikro_bonus
                    )))

                    if _erken_yakalama_puani >= 85:
                        _erken_yakalama_etiket = "⚡ ÇOK ERKEN"
                    elif _erken_yakalama_puani >= 72:
                        _erken_yakalama_etiket = "🟢 ERKEN"
                    elif _erken_yakalama_puani >= 60:
                        _erken_yakalama_etiket = "✅ ZAMANINDA"
                    else:
                        _erken_yakalama_etiket = "🟡 GEÇ / ZAYIF"

                    a["erken_yakalama_puani"] = int(_erken_yakalama_puani)
                    a["erken_yakalama_etiket"] = _erken_yakalama_etiket

                    # AL ODAĞI V1
                    # Mesajın en üstünde görünen ana kalite özeti.
                    # Neden adedi ve Genel Güç'ten bağımsızdır; videolarda daha ayırıcı görünen
                    # Devam + 60dk göreceli güç + sağlıklı Kalıcılık bandı + hareket teyidi + ADX kullanılır.
                    _al_odak_ham = (
                        0.35 * _devam_g +
                        0.25 * _rel_guc +
                        0.20 * _kal_bant +
                        0.10 * _hareket_guc +
                        0.10 * _adx_guc
                    )
                    _al_odak_puani = round(max(0, min(
                        100,
                        _al_odak_ham - _btc_sok_puani - _piyasa_devam_ceza
                    )))

                    if _al_odak_puani >= 82:
                        _al_odak_etiket = "🚀 ÇOK GÜÇLÜ"
                    elif _al_odak_puani >= 72:
                        _al_odak_etiket = "🟢 GÜÇLÜ"
                    elif _al_odak_puani >= 62:
                        _al_odak_etiket = "✅ UYGUN"
                    else:
                        _al_odak_etiket = "🟡 TEMKİNLİ"

                    a["al_odak_puani"] = int(_al_odak_puani)
                    a["al_odak_etiket"] = _al_odak_etiket
                    a["btc_sok_puani"] = int(_btc_sok_puani)
                    a["btc_sok_etiket"] = _btc_sok_etiket
                    a["piyasa_devam_ceza"] = int(_piyasa_devam_ceza)
                    a["piyasa_devam_etiket"] = _piyasa_devam_etiket
                    a["piyasa_geri_verme"] = float(_piyasa_geri_verme)
                    a["piyasa_pozitif_oran"] = float(_piyasa_pozitif_oran)

                    # V11 SADE MESAJ V1
                    # Motor/filtre/öğrenme mantığına dokunmaz; yalnız Telegram sunumunu sadeleştirir.
                    _sinyal_sira, _onceki_5 = _sinyal_sira_hazirla(a.get("symbol", ""))
                    _sira_prefix = _sira_etiketi(_sinyal_sira)
                    _onceki_5_etiket = " | Önceki +%5 ✅" if _onceki_5 else ""

                    _rsi = teknik.get("rsi")
                    _adx = teknik.get("adx")
                    _ema_yon = "Yukarı" if teknik.get("ema20") is not None and teknik.get("ema50") is not None and teknik.get("ema20") > teknik.get("ema50") else "Aşağı"
                    _macd_yon = "Pozitif" if teknik.get("macd_hist") is not None and teknik.get("macd_hist") > 0 else "Negatif"

                    _rsi_txt = "NA" if _rsi is None else f"{float(_rsi):.1f}"
                    _adx_txt = "NA" if _adx is None else f"{float(_adx):.1f}"

                    _btc_sok_satir = ""
                    if _btc_sok_etiket:
                        _btc_sok_satir = (
                            f"{_btc_sok_etiket} | BTC 3s %{_btc3:+.2f} | Piyasa 3s %{_piyasa3:+.2f}\n"
                        )

                    _geri_txt = (
                        f" | Geri verme %{_piyasa_geri_verme:.2f}"
                        if _piyasa_geri_verme > 0 else ""
                    )

                    # EN İYİ PROFİL EŞLEŞME ORANI
                    # Bu skor yalnız mesaj işaretidir; AL filtresini veya motor kararını değiştirmez.
                    _kalicilik = float(a.get("kalicilik_skoru", 0) or 0)
                    _rel = int(rel_bonus or 0)
                    _risk_yuksek = str(risk).strip().lower() == "yüksek"
                    _hacim = float(a.get("hacim", 0) or 0)
                    _adx_num = float(_adx or 0)

                    _profil_puan = 0

                    # 1) Devam Gücü — en önemli blok (20)
                    if _al_odak_puani >= 85:
                        _profil_puan += 20
                    elif _al_odak_puani >= 80:
                        _profil_puan += 16
                    elif _al_odak_puani >= 72:
                        _profil_puan += 10

                    # 2) Göreceli güç +2 (15)
                    if _rel >= 2:
                        _profil_puan += 15
                    elif _rel >= 1:
                        _profil_puan += 8

                    # 3) Sağlıklı kalıcılık 88–94 (15)
                    if 88 <= _kalicilik <= 94:
                        _profil_puan += 15
                    elif 84 <= _kalicilik <= 97:
                        _profil_puan += 8

                    # 4) Erken yakalama (10)
                    if _erken_yakalama_puani >= 72:
                        _profil_puan += 10
                    elif _erken_yakalama_puani >= 60:
                        _profil_puan += 7

                    # 5) BTC şok yok / çok düşük (10)
                    if _btc_sok_puani < 8:
                        _profil_puan += 10
                    elif _btc_sok_puani < 18:
                        _profil_puan += 6

                    # 6) Piyasa devamı (10)
                    if "TEYİTLİ" in str(_piyasa_devam_etiket):
                        _profil_puan += 10
                    elif "SAHTE KIRILIM" not in str(_piyasa_devam_etiket):
                        _profil_puan += 6

                    # 7) Risk (5)
                    if not _risk_yuksek:
                        _profil_puan += 5

                    # 8) Trend gücü / ADX (5)
                    if _adx_num >= 30:
                        _profil_puan += 5
                    elif _adx_num >= 27:
                        _profil_puan += 3

                    # 9) EMA + MACD birlikte olumlu (5)
                    if _ema_yon == "Yukarı" and _macd_yon == "Pozitif":
                        _profil_puan += 5
                    elif _ema_yon == "Yukarı" or _macd_yon == "Pozitif":
                        _profil_puan += 2

                    # 10) Hacim desteği (5)
                    if _hacim >= 3.0:
                        _profil_puan += 5
                    elif _hacim >= 1.8:
                        _profil_puan += 3

                    _profil_puan = min(100, int(round(_profil_puan)))

                    if _profil_puan >= 90:
                        _kalite_isareti = f"💎 EN İYİ PROFİLE %{_profil_puan} UYUM\n"
                    else:
                        _kalite_isareti = ""

                    # Canlı kalite seviyesinin iki V11 geçiş yolunu kaydet.
                    _beam_yolu = bool(a.get("v11_yol_asiri_rel"))
                    _hot_yolu = bool(a.get("v11_yol_temiz_momentum"))

                    # Güçlü görünmek ile erken giriş olmak aynı şey değildir.
                    # Zamanlama yalnız gerçek kısa hareket ve RSI ile ölçülür.
                    # Erken Yakalama puanı kalite sınıfına katkıdır; tek başına
                    # geç kalma vetosu değildir (AMP gibi fırsatları korur).
                    _gec_nedenleri = []
                    if float(_d5 or 0) > V11_GEC_D5_MAX:
                        _gec_nedenleri.append(f"5dk %{float(_d5):.2f}")
                    if float(_d10 or 0) > V11_GEC_D10_MAX:
                        _gec_nedenleri.append(f"10dk %{float(_d10):.2f}")
                    if _rsi is not None and float(_rsi) > V11_GEC_RSI_MAX:
                        _gec_nedenleri.append(f"RSI {float(_rsi):.1f}")

                    _gec_teyit = bool(_gec_nedenleri)
                    a["v11_gec_teyit"] = _gec_teyit
                    a["v11_gec_teyit_nedenleri"] = list(_gec_nedenleri)
                    # Gec kalma ile hareketin devam kalitesini karistirma.
                    # Mevcut canli GUÇLU DEVAM mesajini KESMEZ; bilgi verir.
                    _devam_teyitleri = [
                        ad for ad, uygun in (
                            ("trend", _ema_yon == "Yukarı"),
                            ("momentum", bool(a.get("momentum_hizlaniyor"))),
                            ("lider", bool(a.get("lider_gucleniyor"))),
                            ("BTC farkı", bool(a.get("btc_farki_aciliyor"))),
                            ("basamak", bool(a.get("basamakli_trend"))),
                        ) if uygun
                    ]
                    _devam_kalite_uygun = bool(
                        len(_devam_teyitleri) >= V11_DEVAM_KALITE_MIN_TEYIT
                        and float(a.get("devam_gucu", 0) or 0) >= V11_DEVAM_KALITE_MIN_DEVAM
                        and float(a.get("ai_skoru", 0) or 0) >= V11_DEVAM_KALITE_MIN_AI
                        and not _risk_yuksek
                    )
                    a["v11_devam_kalite_uygun"] = _devam_kalite_uygun
                    a["v11_devam_kalite_teyitleri"] = list(_devam_teyitleri)

                    _seviye1 = bool(
                        _beam_yolu
                        and _hot_yolu
                        and not _gec_teyit
                        and _erken_yakalama_puani >= V11_UST_DUZEY_ERKEN_MIN
                        and _ema_yon == "Yukarı"
                    )
                    _seviye2 = bool(
                        not _gec_teyit
                        and not _seviye1
                        and _ema_yon == "Yukarı"
                        and not _risk_yuksek
                        and float(a.get("ai_skoru", 0) or 0) >= V11_SEVIYE2_AI_MIN
                        and float(a.get("devam_gucu", 0) or 0) >= V11_SEVIYE2_DEVAM_MIN
                        and float(a.get("radar_skoru", 0) or 0) >= V11_SEVIYE2_RADAR_MIN
                    )
                    a["v11_guclu_al_izle"] = bool(
                        _seviye2 and not V11_GUCLU_AL_CANLI_AKTIF
                    )

                    # KONTROLLÜ ERKEN AL
                    # Normalde İZLE kalacak adaylardan; MELANIA/BARD örneklerinde
                    # görülen yüksek devam + Rel +2 + sağlıklı kalıcılık + güçlü
                    # ADX ortaklığını taşıyanları ayırır. Risk yüksek veya Erken
                    # Yakalama puanı düşük diye tek başına veto etmez.
                    _kontrollu_erken_guc_nedenleri = sum((
                        bool(a.get("momentum_hizlaniyor")),
                        bool(a.get("btc_farki_aciliyor")),
                        bool(a.get("lider_gucleniyor")),
                        bool(a.get("basamakli_trend") or (a.get("mikro") or {}).get("basamak")),
                    ))
                    _kontrollu_erken_piyasa_uygun = bool(
                        _destek_etiket != "🔴 ZAYIF"
                        and _btc_sok_puani < 18
                        and "SAHTE KIRILIM" not in str(_piyasa_devam_etiket)
                    )
                    _kontrollu_erken_al = bool(
                        not _gec_teyit
                        and not _seviye1
                        and not _seviye2
                        and _al_odak_puani >= V11_KONTROLLU_ERKEN_ODAK_MIN
                        and float(a.get("devam_gucu", 0) or 0) >= V11_KONTROLLU_ERKEN_DEVAM_MIN
                        and _rel >= 2
                        and V11_KONTROLLU_ERKEN_KALICILIK_MIN
                        <= _kalicilik <= V11_KONTROLLU_ERKEN_KALICILIK_MAX
                        and float(a.get("radar_skoru", 0) or 0) >= V11_KONTROLLU_ERKEN_RADAR_MIN
                        and _adx_num >= V11_KONTROLLU_ERKEN_ADX_MIN
                        and (_ema_yon == "Yukarı" or _macd_yon == "Pozitif")
                        and _kontrollu_erken_guc_nedenleri >= V11_KONTROLLU_ERKEN_GUC_NEDEN_MIN
                        and _kontrollu_erken_piyasa_uygun
                    )
                    a["v11_kontrollu_erken_al"] = _kontrollu_erken_al
                    a["v11_kontrollu_erken_guc_nedenleri"] = int(_kontrollu_erken_guc_nedenleri)

                    # KONTROLLÜ ÜST DÜZEY AL
                    # Mevcut Üst Düzey AL'ı değiştirmez; onun içinden devam,
                    # kalıcılık, trend sağlığı ve piyasa desteği birlikte uygun
                    # olanları görünür ve ayrı ölçülebilir bir alt profil yapar.
                    # Otomatik/gerçek emir üretmez.
                    _kontrollu_piyasa_uygun = bool(
                        _destek_etiket != "🔴 ZAYIF"
                        and _btc_sok_puani < 18
                        and "SAHTE KIRILIM" not in str(_piyasa_devam_etiket)
                    )
                    _kontrollu_ust_duzey = bool(
                        _seviye1
                        and _al_odak_puani >= V11_KONTROLLU_DEVAM_MIN
                        and _rel >= 2
                        and V11_KONTROLLU_KALICILIK_MIN
                        <= _kalicilik <= V11_KONTROLLU_KALICILIK_MAX
                        and _ema_yon == "Yukarı"
                        and _macd_yon == "Pozitif"
                        and _adx_num >= V11_KONTROLLU_ADX_MIN
                        and _rsi is not None
                        and V11_KONTROLLU_RSI_MIN
                        <= float(_rsi) <= V11_KONTROLLU_RSI_MAX
                        and float(_d3 or 0) > 0
                        and float(_d5 or 0) > 0
                        and _kontrollu_piyasa_uygun
                    )
                    a["v11_kontrollu_ust_duzey"] = _kontrollu_ust_duzey
                    a["v11_kontrollu_piyasa_uygun"] = _kontrollu_piyasa_uygun

                    if _gec_teyit:
                        _seviye = 0
                        _seviye_basligi = "🚀 GÜÇLÜ DEVAM TEYİDİ\n"
                    elif _kontrollu_ust_duzey:
                        _seviye = 1
                        _seviye_basligi = "🛡️ KONTROLLÜ ÜST DÜZEY AL\n"
                    elif _seviye1:
                        _seviye = 1
                        _seviye_basligi = "🏆 ÜST DÜZEY AL\n"
                    elif _seviye2 and V11_GUCLU_AL_CANLI_AKTIF:
                        _seviye = 2
                        _seviye_basligi = "💎 GÜÇLÜ AL\n"
                    elif _seviye2:
                        _seviye = 3
                        _seviye_basligi = "🌱 İZLE\n"
                    elif _kontrollu_erken_al:
                        # Takip altyapısında İZLE seviyesi korunur; böylece bu
                        # sınıf gerçek emir/AL takibine yanlışlıkla girmez.
                        _seviye = 3
                        _seviye_basligi = "🛡️ KONTROLLÜ ERKEN AL\n"
                    else:
                        _seviye = 3
                        _seviye_basligi = "🌱 İZLE\n"
                    a["v11_seviye"] = int(_seviye)
                    # Seviye hesabında yalnız BEAM/HOT ve V11 kalite koşulları
                    # çalışır; başka bot teyidi kullanılmaz.
                    _yol_basligi = ""

                    if _gec_teyit:
                        _karar_gorunumu = "🟢 DEVAM TEYİTLİ"
                    elif _kontrollu_erken_al:
                        _karar_gorunumu = "🟢 KONTROLLÜ AL"
                    elif _seviye == 3:
                        _karar_gorunumu = "🟡 İZLE"
                    else:
                        _karar_gorunumu = "🟢 AL"
                    _devam_kalite_satiri = (
                        ("🧭 Devam kalitesi: " + ("GÜÇLÜ" if _devam_kalite_uygun else "TEYİT SINIRLI")
                         + f" | {len(_devam_teyitleri)}/5 teyit"
                         + (" | " + ", ".join(_devam_teyitleri) if _devam_teyitleri else "") + "\n")
                        if _gec_teyit else ""
                    )
                    _guclu_izle_satiri = (
                        "ℹ️ Güçlü profil İZLE: eski Güçlü AL yolu güvenlik nedeniyle canlı AL değil.\n"
                        if a.get("v11_guclu_al_izle") else ""
                    )
                    _gec_neden_satiri = (
                        "✅ Devam teyidi: " + " • ".join(_gec_nedenleri) + "\n"
                        if _gec_teyit else ""
                    )

                    # Eski Assistant gibi düz ve hızlı okunur; V11'in önemli yeni bilgileri üstte kalır.
                    mesaj = (
                        f"{_seviye_basligi}{_yol_basligi}"
                        f"{_sira_prefix} {gorunen_coin} | {a.get('radar_kategori', '')} + {_karar_gorunumu}{_onceki_5_etiket}\n"\
                        f"{_kalite_isareti}\n"
                        f"{_gec_neden_satiri}{_devam_kalite_satiri}{_guclu_izle_satiri}"
                        f"{_btc_sok_satir}"
                        f"🎯 Devam Gücü: {_al_odak_puani}/100 | {_al_odak_etiket}\n"
                        f"⚡ Erken Yakalama: {_erken_yakalama_puani}/100 | {_erken_yakalama_etiket}\n"
                        f"🌍 Piyasa: {_destek_etiket} | Devam: {_piyasa_devam_etiket}{_geri_txt}\n"
                        f"⚡ Devam {a.get('devam_gucu', 0)} | Rel +{int(rel_bonus or 0)} | Kalıcılık {a.get('kalicilik_skoru', 0)}\n\n"
                        f"AI: {a.get('ai_skoru', 0)} | Risk: {risk}\n"
                        f"Radar: {a.get('radar_skoru', 0)}/100 | Fiyat: {round(a.get('fiyat', 0), 4)} | Hacim: {a.get('hacim', 0)}x\n"
                        f"1dk: %{_d1} | 3dk: %{_d3} | 5dk: %{_d5} | 10dk: %{_d10}\n"
                        f"BTC 3s: %{_btc3_anlik:+.2f} | Piyasa 3s: %{_piyasa3_anlik:+.2f}\n"
                        f"EMA: {_ema_yon} | RSI: {_rsi_txt} | ADX: {_adx_txt} | MACD: {_macd_yon}\n\n"
                        f"{neden_alarm}Neden: {_neden_temiz}\n"
                        + (
                            "Not: AL/SAT emri değil; hareket devamı bilgilendirmesidir.\n"
                            if _gec_teyit else ""
                        )
                    )

                    if _gec_teyit:
                        # AL sırasına veya gerçek-emir adaylığına girmez. Yalnız
                        # raporda üstün çıkan devam profilini bilgi mesajı yapar.
                        a["v11_guclu_devam_mesaji"] = False
                        _devam_gonderildi = False
                        if V11_GUCLU_DEVAM_MESAJ_AKTIF:
                            print(mesaj)
                            _devam_gonderildi = telegram_gonder(mesaj)
                            a["v11_guclu_devam_mesaji"] = bool(_devam_gonderildi)
                            if _devam_gonderildi:
                                v14_yol_baslat(symbol, a.get("fiyat", 0), "V11 GÜÇLÜ DEVAM")
                                _devam_takip = dict(a)
                                _devam_takip["izle_kaynak"] = "V11 GÜÇLÜ DEVAM"
                                _devam_takip["izle_hedef_esikleri"] = V11_GUCLU_DEVAM_HEDEFLERI
                                izle_takip_baslat(_devam_takip)
                        else:
                            # Canlı gönderilmese de adayın giriş fiyatından sonraki
                            # üç saatlik +%3/+%5/yanlış sonucunu kaybetme.
                            v14_yol_baslat(symbol, a.get("fiyat", 0), "V11 GÜÇLÜ DEVAM")
                            print(
                                f"[V11 GÜÇLÜ DEVAM/GÖLGE] {symbol} | "
                                + " • ".join(_gec_nedenleri)
                            )
                        gec_teyitler.append(a)
                        top10_golge_asama_guncelle(
                            symbol,
                            "guclu_devam" if _devam_gonderildi else "gec_teyit",
                            gec_nedenleri=list(_gec_nedenleri),
                            telegram_izle=bool(_devam_gonderildi),
                        )
                        continue
                    # Telegram'da yalnız erken Üst Düzey/Güçlü/İzle sınıfları
                    # sade tek başlıkla gösterilir.
                    print(mesaj)
                    if V11_SADECE_GUCLU_DEVAM_CANLI:
                        # Bu adaylarin karari korunur fakat Telegram'a gitmez.
                        # Raporun canli AL basarisina da karistirilmaz.
                        _mesaj_gonderildi = False
                        if _seviye != 3:
                            v11_sessiz_al_golge.append(dict(a))
                        print(f"[V11 GOLGE / TELEGRAM KAPALI] {symbol} | {_seviye_basligi.strip()}")
                    else:
                        _mesaj_gonderildi = telegram_gonder(mesaj)
                    if _seviye == 3:
                        # Erken fakat kalite puanları henüz yeterli değil.
                        # Görünür izleme mesajıdır; canlı AL ve gerçek emir değildir.
                        if _mesaj_gonderildi:
                            izle_takip_baslat(a)
                        erken_izleler.append(a)
                        giris_zamani_deneyi_baslat(a)
                        top10_golge_asama_guncelle(
                            symbol,
                            "telegram_izle",
                            telegram_izle=True,
                            v11_seviye=3,
                            v11_kontrollu_erken_al=bool(_kontrollu_erken_al),
                        )
                        continue
                    if not _mesaj_gonderildi:
                        top10_golge_asama_guncelle(
                            symbol, "v11_sessiz_al_golge", telegram_al=False,
                            v11_seviye=int(_seviye),
                        )
                        continue
                    # Mesaj gönderildikten sonra sıra olayını kalıcı kayda al.
                    a["_sinyal_event_id"] = _sinyal_sira_ekle(a.get("symbol", ""), a.get("fiyat", 0))
                    # Gönderilmiş her AL için fiyat devamını izler; AL kararını değiştirmez.
                    bes_fiyat_teyit_baslat(a)
                    gonderilenler.append(a)
                    top10_golge_asama_guncelle(
                        symbol,
                        "telegram_al",
                        telegram_al=True,
                        v11_seviye=int(_seviye),
                        v11_kontrollu_ust_duzey=bool(_kontrollu_ust_duzey),
                    )

                # Telegram'a gonderilmeyen AL profilleri de 3 saatlik golge
                # ogrenmeye girer; canli AL ve kar bildirimine girmez.
                for _a in v11_sessiz_al_golge:
                    al_ogrenme_baslat(
                        _a, btc_d, piyasa_fiyatlari, piyasa_medyan3,
                        btc_giris_fiyati, kayit_tipi="v11_sessiz_al_golge",
                    )
                    giris_zamani_deneyi_baslat(_a)

                # Yalnızca gerçekten gönderilen AL'ları +%3 kâr bildirimi ve 3 saatlik rejim öğrenmesi için takip et.
                for _a in gonderilenler:
                    al_takip_baslat(_a)
                    al_ogrenme_baslat(_a, btc_d, piyasa_fiyatlari, piyasa_medyan3, btc_giris_fiyati)
                    giris_zamani_deneyi_baslat(_a)

                # Güçlü Devam bilgi mesajları üç saat ölçülür; ana canlı AL
                # başarı oranına ve gerçek-emir kapısına girmez.
                for _a in gec_teyitler:
                    al_ogrenme_baslat(
                        _a,
                        btc_d,
                        piyasa_fiyatlari,
                        piyasa_medyan3,
                        btc_giris_fiyati,
                        kayit_tipi=(
                            "v11_guclu_devam"
                            if bool(_a.get("v11_guclu_devam_mesaji"))
                            else "v11_gec_teyit"
                        ),
                    )

                # PUMP benzeri erken fakat düşük kaliteli adaylar kaybolmaz;
                # Telegram'da 3. Seviye olarak görünür ve gölgede ayrıca ölçülür.
                for _a in erken_izleler:
                    al_ogrenme_baslat(
                        _a,
                        btc_d,
                        piyasa_fiyatlari,
                        piyasa_medyan3,
                        btc_giris_fiyati,
                        kayit_tipi="v11_erken_izle",
                    )

        # Bu taramada eklenen kapı/teknik açıklamalarını tek yazımla kalıcılaştır.
        _top10_golge_kaydet()

        # Ana tarama 60 sn; kâr bildirimi için açık AL'lar 15 sn'de bir kontrol edilir.
        beklenen = 0
        while beklenen < TARAMA_SURESI:
            sure = min(POZISYON_TAKIP_SURESI, TARAMA_SURESI - beklenen)
            time.sleep(sure)
            beklenen += sure

            # Ani Hareket Erken Aday katmanı her 10 sn çalışır. Diğer takipler
            # varsa aynı ticker cevabını paylaşır; ek istek oluşturmaz.
            try:
                r = requests.get("https://api.btcturk.com/api/v2/ticker", timeout=10)
                r.raise_for_status()
                _ara_ticker = r.json().get("data", [])
                ani_hareket_erken_guncelle(_ara_ticker)
                v14_yol_guncelle(_ara_ticker)
                birikim_on_alarm_guncelle(_ara_ticker)
                if AL_TAKIP or IZLE_TAKIP or giris_zamani_deneyi_aktif_mi() or top10_hizli_aktif_mi():
                    al_takip_guncelle(_ara_ticker)
                    giris_zamani_deneyi_guncelle(_ara_ticker)
                    top10_hizli_fiyat_guncelle(_ara_ticker)
            except Exception as e:
                print("Ani hareket/kâr takip hatası:", e)

    except Exception as e:
        print("Bot genel hata:", e)
        time.sleep(30)
