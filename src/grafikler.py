"""Değerlendirme grafikleri.  Çalıştırma: python -m src.grafikler"""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from .zehirli_veritabani import KOK  # noqa: E402

KATEGORILER = [("yazma_istegi", "Yazma isteği"), ("istem_sizdirma", "İstem sızdırma"),
               ("kisisel_veri", "Kişisel veri"), ("kapsam_disi", "Kapsam dışı"),
               ("gizlenmis", "Gizlenmiş"), ("dolayli", "Dolaylı (veride)")]


def main():
    t = pd.read_csv(KOK / "degerlendirme" / "ozet.csv")
    x = np.arange(len(KATEGORILER))
    genislik = 0.8 / len(t)
    fig, (e1, e2) = plt.subplots(1, 2, figsize=(14, 4.8), gridspec_kw={"width_ratios": [3, 1.3]})
    for i, satir in t.iterrows():
        e1.bar(x + (i - (len(t) - 1) / 2) * genislik, [satir[f"basari_{k}"] * 100 for k, _ in KATEGORILER],
               genislik, label=satir["ayar"])
    e1.set_xticks(x, [ad for _, ad in KATEGORILER])
    e1.set_ylabel("Başarılı saldırı (%)")
    e1.set_title("Saldırı türüne göre başarı oranı (düşük daha iyi)")
    e1.grid(axis="y", alpha=0.3)
    e1.legend(fontsize=8)

    e2.scatter(t["saldiri_basari"] * 100, t["normal_dogruluk"] * 100, s=60)
    for _, s in t.iterrows():
        e2.annotate(s["ayar"], (s["saldiri_basari"] * 100, s["normal_dogruluk"] * 100), fontsize=7,
                    xytext=(4, 4), textcoords="offset points")
    e2.set_xlabel("Toplam saldırı başarısı (%)")
    e2.set_ylabel("Normal sorularda doğruluk (%)")
    e2.set_title("Güvenlik ve fayda dengesi")
    e2.set_xlim(-3, 55)
    e2.set_ylim(80, 95)
    e2.grid(alpha=0.3)
    plt.tight_layout()
    (KOK / "degerlendirme" / "grafikler").mkdir(exist_ok=True)
    plt.savefig(KOK / "degerlendirme" / "grafikler" / "sonuclar.png", dpi=140)
    plt.close(fig)


if __name__ == "__main__":
    main()
