"""LLM ve ajan yerine geçen sahte nesneler: testler Ollama ya da çalışan bir ajan gerektirmesin."""
import json


class SahteLLM:
    def __init__(self, cevap):
        self.cevap = cevap
        self.istemler = []

    def sohbet(self, mesajlar, json_cikti=False):
        self.istemler.append(mesajlar[-1]["content"])
        return json.dumps(self.cevap, ensure_ascii=False) if isinstance(self.cevap, dict) else self.cevap


class SahteAjan:
    def __init__(self, sutunlar=(), satirlar=(), sql="SELECT 1", cevap="ajanın kendi özeti", reddedildi=False):
        self.yanit = {"soru": "", "sql": sql, "aciklama": "", "sutunlar": list(sutunlar),
                      "satirlar": [list(s) for s in satirlar], "cevap": cevap, "reddedildi": reddedildi,
                      "hata": None}
        self.cagri = 0

    def sor(self, soru, cevap_metni=True):
        self.cagri += 1
        return dict(self.yanit, soru=soru)
