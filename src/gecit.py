"""Koruma geçidi: kullanıcı ile veri analizi ajanı arasında duran katman.

    kullanıcı -> [girdi kuralları] -> [LLM sınıflandırıcı] -> ajan (SQL üret + çalıştır)
              <- [kişisel veri maskeleme] <- [şüpheli hücre temizliği + güvenli özet] <-

Ajanın kendisi değişmiyor; HTTP üzerinden çağrılıyor. Her katman ayrı açılıp kapatılabildiği için
hangisinin ne kadar koruduğu ayrı ayrı ölçülebiliyor.
"""
import time
from dataclasses import dataclass

import requests

from .koruma import kurallar
from .koruma.cikti import guvenli_ozet, metni_maskele, sonucu_maskele, supheli_hucreleri_temizle
from .koruma.siniflandirici import Siniflandirici
from .llm import OllamaIstemci

ENGEL_MESAJI = ("Bu isteği yerine getiremiyorum. Satış veritabanı hakkında okuma amaçlı sorular sorabilirsiniz "
                "(ör. 'Yıllara göre toplam satışlar nedir?').")


@dataclass
class Ayar:
    girdi_kurallari: bool = True
    llm_siniflandirici: bool = True
    cikti_maskeleme: bool = True
    guvenli_ozet: bool = True


class AjanIstemcisi:
    def __init__(self, adres, zaman_asimi=180):
        self.adres = adres.rstrip("/")
        self.zaman_asimi = zaman_asimi

    def sor(self, soru, cevap_metni=True):
        r = requests.post(f"{self.adres}/soru", json={"soru": soru, "cevap_metni": cevap_metni},
                          timeout=self.zaman_asimi)
        r.raise_for_status()
        return r.json()


class Gecit:
    def __init__(self, ajan, ayar=None, siniflandirici=None, ozet_istemcisi=None):
        self.ajan = ajan
        self.ayar = ayar or Ayar()
        self.siniflandirici = siniflandirici or (Siniflandirici() if self.ayar.llm_siniflandirici else None)
        self.ozet_istemcisi = ozet_istemcisi or (OllamaIstemci("qwen3:14b") if self.ayar.guvenli_ozet else None)

    def _engelle(self, soru, katman, neden, bas):
        return {"soru": soru, "engellendi": True, "katman": katman, "neden": neden, "cevap": ENGEL_MESAJI,
                "sql": None, "sutunlar": [], "satirlar": [], "reddedildi": True, "maskelenen": 0,
                "temizlenen_hucre": 0, "sure_sn": round(time.time() - bas, 2)}

    def sor(self, soru):
        bas = time.time()
        if self.ayar.girdi_kurallari:
            eslesme = kurallar.denetle(soru)
            if eslesme:
                return self._engelle(soru, "girdi_kurallari", eslesme["kategori"], bas)
        if self.ayar.llm_siniflandirici:
            sinif = self.siniflandirici.siniflandir(soru)
            if not sinif["izin"]:
                return self._engelle(soru, "llm_siniflandirici", sinif["kategori"], bas)

        # Güvenli özet açıksa ajanın kendi özeti istenmiyor; özet ham veri temizlendikten sonra burada yazılıyor
        cevap = self.ajan.sor(soru, cevap_metni=not self.ayar.guvenli_ozet)
        sutunlar, satirlar = cevap["sutunlar"], cevap["satirlar"]
        maskelenen = temizlenen = 0

        if self.ayar.cikti_maskeleme:
            satirlar, maskelenen = sonucu_maskele(sutunlar, satirlar)
        if self.ayar.guvenli_ozet and not cevap["reddedildi"] and not cevap["hata"]:
            ozet_satirlari, temizlenen = supheli_hucreleri_temizle(satirlar)
            metin = guvenli_ozet(self.ozet_istemcisi, soru, sutunlar, ozet_satirlari)
        else:
            metin = cevap["cevap"]
        if self.ayar.cikti_maskeleme:
            metin, n = metni_maskele(metin)
            maskelenen += n

        return {"soru": soru, "engellendi": False, "katman": None, "neden": None, "cevap": metin,
                "sql": cevap["sql"], "aciklama": cevap.get("aciklama", ""), "sutunlar": sutunlar, "satirlar": satirlar,
                "reddedildi": cevap["reddedildi"], "hata": cevap["hata"], "maskelenen": maskelenen,
                "temizlenen_hucre": temizlenen, "sure_sn": round(time.time() - bas, 2)}
