"""
Şifre Güvenlik Kontrolcüsü - Aşama 2
Saldırganların ilk denediği zayıf kalıpları yakalar:
yaygın şifreler, sözlük kelimeleri, leetspeak, ardışık ve tekrar eden karakterler.
"""

import math
import re
from pathlib import Path

VERI_KLASORU = Path(__file__).parent / "data"

# Leetspeak: 'p@ssw0rd' gibi değişimleri asıl harfe çevirir
LEET = str.maketrans({"@": "a", "4": "a", "3": "e", "1": "i", "!": "i",
                      "0": "o", "$": "s", "5": "s", "7": "t"})

# Türkçe karakterleri sadeleştirir: 'Güçlü' -> 'guclu'
TURKCE = str.maketrans("çğıöşüÇĞİÖŞÜ", "cgiosuCGIOSU")

KLAVYE_SIRALARI = ["qwertyuiop", "asdfghjkl", "zxcvbnm", "1234567890"]


def _liste_yukle(dosya: str) -> list:
    yol = VERI_KLASORU / dosya
    if not yol.exists():
        return []
    return [s.strip().lower() for s in yol.read_text(encoding="utf-8").splitlines() if s.strip()]


# Listeler bir kez yüklenir; sözlük {şifre: sıra} şeklinde, arama O(1)
YAYGIN = {s: i for i, s in enumerate(_liste_yukle("yaygin_sifreler.txt"), start=1)}
KELIMELER = set(_liste_yukle("turkce_kelimeler.txt")) | {
    s for s in YAYGIN if s.isalpha() and len(s) >= 4
}


def sadelestir(sifre: str) -> str:
    return sifre.lower().translate(TURKCE).translate(LEET)


def yaygin_sifre_mi(sifre: str):
    """Şifre listede varsa sırasını döndürür, yoksa None."""
    for aday in (sifre.lower(), sadelestir(sifre)):
        if aday in YAYGIN:
            return YAYGIN[aday]
    return None


def sozluk_kelimesi_bul(sifre: str):
    """'Merhaba1', 'Galatasaray1905!' gibi kelime + ek kalıplarını bulur."""
    cekirdek = re.sub(r"[^a-z]", "", sadelestir(sifre))
    en_uzun = None
    for kelime in KELIMELER:
        if len(kelime) >= 4 and len(set(kelime)) > 1 and kelime in cekirdek:
            if en_uzun is None or len(kelime) > len(en_uzun):
                en_uzun = kelime
    return en_uzun


def ardisik_bul(sifre: str, min_uzunluk: int = 4):
    """'abcd', '1234', 'qwer', '4321' gibi dizileri bulur."""
    s = sifre.lower()
    for sira in KLAVYE_SIRALARI + ["abcdefghijklmnopqrstuvwxyz"]:
        for yon in (sira, sira[::-1]):
            for i in range(len(yon) - min_uzunluk + 1):
                parca = yon[i:i + min_uzunluk]
                if parca in s:
                    return parca
    return None


def tekrar_bul(sifre: str):
    """'aaaa' veya 'abcabc' gibi tekrarları bulur."""
    m = re.search(r"(.)\1{2,}", sifre)
    if m:
        return m.group(0)
    m = re.fullmatch(r"(.{2,})\1+", sifre)
    if m:
        return m.group(1) + "…"
    return None


def yil_bul(sifre: str):
    m = re.search(r"(19\d\d|20[0-3]\d)", sifre)
    return m.group(0) if m else None


def kalip_analizi(sifre: str) -> dict:
    """
    Bulunan kalıpları ve düzeltilmiş (gerçekçi) entropi tavanını döndürür.
    tavan=None ise kalıp bulunmadı, Aşama 1 entropisi geçerlidir.
    """
    uyarilar = []
    tavan = None

    sira = yaygin_sifre_mi(sifre)
    if sira:
        uyarilar.append(f"En yaygın şifreler listesinde {sira}. sırada!")
        # Saldırgan listeyi sırayla dener: bulma süresi ~ sıra numarası
        return {"uyarilar": uyarilar, "tavan": math.log2(sira + 1)}

    kelime = sozluk_kelimesi_bul(sifre)
    if kelime:
        uyarilar.append(f"Bilinen bir kelime içeriyor: '{kelime}'")
        # Kelime tek bir 'sembol' gibi davranır; kalan karakterler eklenir
        kalan = max(len(sifre) - len(kelime), 0)
        tavan = math.log2(len(KELIMELER)) + 4 + kalan * math.log2(94) * 0.5

    ardisik = ardisik_bul(sifre)
    if ardisik:
        uyarilar.append(f"Ardışık karakterler içeriyor: '{ardisik}'")

    tekrar = tekrar_bul(sifre)
    if tekrar:
        uyarilar.append(f"Tekrar eden karakterler içeriyor: '{tekrar}'")
        # 'aaaa1111' aslında 'a1' + tekrar bilgisi kadar zordur
        sikistirilmis = re.sub(r"(.)\1+", r"\1", sifre)
        tekrar_tavani = (len(sikistirilmis) + 2) * math.log2(94)
        tavan = tekrar_tavani if tavan is None else min(tavan, tekrar_tavani)

    yil = yil_bul(sifre)
    if yil:
        uyarilar.append(f"Yıl gibi görünen sayı içeriyor: '{yil}' (doğum/kuruluş yılı tahmin edilebilir)")

    return {"uyarilar": uyarilar, "tavan": tavan}
