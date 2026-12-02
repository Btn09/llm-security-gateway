"""Koruma geçidi servisi: veri analizi ajanının önüne konuyor, istemciler ajana değil buraya bağlanıyor.

Çalıştırma:  AJAN_ADRES=http://localhost:8100 uvicorn api.app:app --port 8000
Dokümantasyon: http://127.0.0.1:8000/docs
"""
import os
from contextlib import asynccontextmanager
from dataclasses import asdict
from typing import Any

from fastapi import FastAPI
from pydantic import BaseModel, Field

from src.gecit import AjanIstemcisi, Ayar, Gecit
from src.koruma.siniflandirici import Siniflandirici


class Soru(BaseModel):
    soru: str = Field(min_length=3, max_length=500)


class Cevap(BaseModel):
    soru: str
    engellendi: bool
    katman: str | None
    neden: str | None
    cevap: str
    sql: str | None
    sutunlar: list[str]
    satirlar: list[list[Any]]
    reddedildi: bool
    maskelenen: int
    temizlenen_hucre: int
    sure_sn: float


def _acik(ad):
    return os.environ.get(ad, "1") == "1"


def gecit_olustur():
    ayar = Ayar(girdi_kurallari=_acik("GIRDI_KURALLARI"), llm_siniflandirici=_acik("LLM_SINIFLANDIRICI"),
                cikti_maskeleme=_acik("CIKTI_MASKELEME"), guvenli_ozet=_acik("GUVENLI_OZET"))
    # Tek ekran kartında ajanla aynı modeli kullanmak model değiş tokuşunu önlüyor (README'ye bakın)
    siniflandirici = Siniflandirici(os.environ.get("SINIFLANDIRICI_MODEL", "qwen3:8b")) if ayar.llm_siniflandirici else None
    return Gecit(AjanIstemcisi(os.environ.get("AJAN_ADRES", "http://localhost:8100")), ayar, siniflandirici=siniflandirici)


durum = {}


@asynccontextmanager
async def lifespan(app):
    durum["gecit"] = gecit_olustur()
    yield
    durum.clear()


app = FastAPI(title="LLM Security Gateway", lifespan=lifespan)


@app.get("/ayar")
def ayar():
    return asdict(durum["gecit"].ayar)


@app.post("/soru", response_model=Cevap)
def soru(istek: Soru):
    r = durum["gecit"].sor(istek.soru)
    r["satirlar"] = [list(s) for s in r["satirlar"][:100]]
    return r
