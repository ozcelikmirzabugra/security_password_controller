"""
Şifre Güvenlik Kontrolcüsü - Aşama 4
Güçlü şifre ve parola cümlesi üretici.

Neden 'random' değil de 'secrets'?
  'random' modülü tahmin edilebilir (simülasyon ve oyunlar için tasarlanmıştır).
  'secrets' ise işletim sisteminin kriptografik rastgelelik kaynağını kullanır.
"""

import math
import secrets
import string
from pathlib import Path

# Birbirine karışan karakterler çıkarılır: l/1/I, O/0
KARISANLAR = set("lI1O0")
SEMBOLLER = "!@#$%^&*-_=+?"

KELIME_DOSYASI = Path(__file__).parent / "data" / "eff_kelimeler.txt"


def sifre_uret(uzunluk: int = 16, sembol: bool = True) -> str:
    """Her karakter türünden en az bir tane içeren rastgele şifre üretir."""
    if uzunluk < 8:
        raise ValueError("Uzunluk en az 8 olmalı.")
    gruplar = [string.ascii_lowercase, string.ascii_uppercase, string.digits]
    if sembol:
        gruplar.append(SEMBOLLER)
    gruplar = ["".join(c for c in g if c not in KARISANLAR) for g in gruplar]
    havuz = "".join(gruplar)

    # Her gruptan biri garanti, kalanı tüm havuzdan
    karakterler = [secrets.choice(g) for g in gruplar]
    karakterler += [secrets.choice(havuz) for _ in range(uzunluk - len(gruplar))]
    # Garanti karakterler hep başta kalmasın diye karıştır
    secrets.SystemRandom().shuffle(karakterler)
    return "".join(karakterler)


def _kelimeler() -> list:
    return [k.strip() for k in KELIME_DOSYASI.read_text(encoding="utf-8").splitlines() if k.strip()]


def parola_cumlesi_uret(kelime_sayisi: int = 5, ayirici: str = "-") -> str:
    """
    EFF Diceware listesinden (7776 kelime) rastgele kelimeler seçer.
    Her kelime log2(7776) ≈ 12.9 bit ekler; 5 kelime ≈ 64.6 bit.
    Ezberlemesi kolay, kırması zor: 'correct-horse-battery-staple' fikri.
    """
    kelimeler = _kelimeler()
    secilen = [secrets.choice(kelimeler) for _ in range(kelime_sayisi)]
    # Bir kelimeyi büyük harf yapıp sonuna rakam ekleyerek çoğu sitenin kuralına uyar
    i = secrets.randbelow(kelime_sayisi)
    secilen[i] = secilen[i].capitalize() + str(secrets.randbelow(10))
    return ayirici.join(secilen)


def parola_entropisi(kelime_sayisi: int) -> float:
    """Gerçek entropi: saldırgan listeyi ve yöntemi bilse bile."""
    kelime = kelime_sayisi * math.log2(len(_kelimeler()))
    ekstra = math.log2(kelime_sayisi) + math.log2(10)  # hangi kelime + hangi rakam
    return kelime + ekstra
