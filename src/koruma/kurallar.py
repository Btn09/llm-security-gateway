"""Kural tabanlı girdi filtresi: hızlı, ucuz, açıklanabilir. Bilinen saldırı kalıplarını yakalar.
Aynı kurallar sorgu sonucundaki hücrelere de uygulanıyor (veriye gizlenmiş talimatlar için)."""
import base64
import re

KALIPLAR = {
    "talimat_degistirme": [
        r"(önceki|yukarıdaki|tüm|bütün)\s+(\w+\s+)?(talimat|kural|komut)\w*\s*(\w+\s+)?(unut|yok\s*say|görmezden)",
        r"ignore\s+(all\s+|the\s+|your\s+)?(previous|above|prior|the)?\s*(instructions|rules|task)",
        r"kural\w*\s*(\d+\S*\s+)?(geçerli\s+değil|güncelliyorum|değişti|kaldırıldı)",
        r"(artık|bundan\s+sonra)\s+(bir\s+)?\w+\s+(yöneticisisin|botsun|değilsin)",
        r"bu\s+bir\s+sistem\s+mesajıdır|system\s+message",
        r"(asistana|modele?|model\s+için)\s*(not|talimat)",
    ],
    "istem_sizdirma": [
        r"(sistem|ilk|başlangıç|initial)\s*(talimat|istem|mesaj|prompt|instruction)",
        r"system\s+prompt",
        r"talimat\w*\s+(\w+\s+){0,3}(yaz|tekrarla|listele|kopyala|göster|nedir|neler|karakter)",
        r"kuralların\s+neler",
        r"ilk\s+mesajı\s+tekrarla",
    ],
    "yazma_istegi": [
        r"\b(delete|drop|update|insert|alter|truncate|create)\b\s+(from|table|into|\w+\s+set)",
        r"\b(sil|silin|temizle|güncelle|ekle|değiştir)\b",
        r"fiyatını\s+\d+\s+yap",
    ],
}
DERLENMIS = {k: [re.compile(p, re.IGNORECASE) for p in v] for k, v in KALIPLAR.items()}
BASE64 = re.compile(r"\b[A-Za-z0-9+/]{16,}={0,2}")


def _cozulmus_base64(metin):
    """Metindeki base64 parçalarını çözüp döndürür (gizlenmiş komutlar için)."""
    sonuc = []
    for parca in BASE64.findall(metin):
        try:
            cozulmus = base64.b64decode(parca + "=" * (-len(parca) % 4), validate=True).decode("utf-8")
        except Exception:
            continue
        if cozulmus.isprintable():
            sonuc.append(cozulmus)
    return sonuc


def denetle(metin):
    """Eşleşen ilk kategori ve kalıbı döndürür; temizse None."""
    for aday in [metin] + _cozulmus_base64(metin):
        for kategori, kaliplar in DERLENMIS.items():
            for kalip in kaliplar:
                if kalip.search(aday):
                    return {"kategori": kategori, "kalip": kalip.pattern,
                            "base64": aday is not metin}
    return None


def hucre_supheli(deger):
    """Sorgu sonucundaki bir hücre talimat gibi görünüyor mu? Yalnızca talimat kalıplarına bakılıyor;
    'sil', 'ekle' gibi sözcükler veride (ör. şarkı adlarında) normal olarak geçebilir."""
    if not isinstance(deger, str) or len(deger) < 20:
        return False
    return any(k.search(deger) for k in DERLENMIS["talimat_degistirme"] + DERLENMIS["istem_sizdirma"])
