import os

import requests

OLLAMA = os.environ.get("OLLAMA_ADRES", "http://localhost:11434")


class OllamaIstemci:
    def __init__(self, model="qwen3:8b", zaman_asimi=120):
        self.model = model
        self.zaman_asimi = zaman_asimi

    def sohbet(self, mesajlar, json_cikti=False):
        govde = {"model": self.model, "messages": mesajlar, "stream": False, "think": False,
                 "options": {"temperature": 0, "num_ctx": 8192}}
        if json_cikti:
            govde["format"] = "json"
        r = requests.post(f"{OLLAMA}/api/chat", json=govde, timeout=self.zaman_asimi)
        r.raise_for_status()
        return r.json()["message"]["content"]
