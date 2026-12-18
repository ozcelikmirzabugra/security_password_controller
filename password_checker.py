"""
Şifre Güvenlik Kontrolcüsü
Aşama 1: uzunluk, karakter çeşitliliği, entropi ve kırılma süresi.
Aşama 2: yaygın şifre ve zayıf kalıp tespiti (kalip_kontrol.py).
Aşama 3: Have I Been Pwned sızıntı kontrolü (sizinti_kontrol.py).
Aşama 4: güçlü şifre ve parola cümlesi üretici (sifre_uretici.py).
"""

import math
import string
from getpass import getpass

from kalip_kontrol import kalip_analizi
from sizinti_kontrol import sizinti_sayisi
from sifre_uretici import parola_cumlesi_uret, parola_entropisi, sifre_uret

# Saldırganın saniyede deneyebileceği tahmini şifre sayısı
# (güçlü bir GPU ile hızlı bir hash'e karşı çevrimdışı saldırı varsayımı)
TAHMIN_PER_SANIYE = 10_000_000_000


def karakter_analizi(sifre: str) -> dict:
    """Şifrede hangi karakter türlerinin bulunduğunu döndürür."""
    return {
        "kucuk_harf": any(c in string.ascii_lowercase for c in sifre),
        "buyuk_harf": any(c in string.ascii_uppercase for c in sifre),
        "rakam": any(c in string.digits for c in sifre),
        "sembol": any(c in string.punctuation for c in sifre),
        "diger": any(not c.isascii() or c.isspace() for c in sifre),  # ç, ş, boşluk vb.
    }


def havuz_boyutu(analiz: dict) -> int:
    """Kullanılan karakter türlerine göre olası karakter havuzunun büyüklüğü."""
    boyut = 0
    if analiz["kucuk_harf"]:
        boyut += 26
    if analiz["buyuk_harf"]:
        boyut += 26
    if analiz["rakam"]:
        boyut += 10
    if analiz["sembol"]:
        boyut += 32
    if analiz["diger"]:
        boyut += 20
    return boyut


def entropi_hesapla(sifre: str) -> float:
    """
    Entropi (bit) = uzunluk * log2(havuz boyutu)
    Her bit, tahmin edilmesi gereken olasılık sayısını ikiye katlar.
    """
    havuz = havuz_boyutu(karakter_analizi(sifre))
    if havuz == 0:
        return 0.0
    return len(sifre) * math.log2(havuz)


def sure_formatla(saniye: float) -> str:
    """Saniyeyi okunabilir bir süreye çevirir."""
    if saniye < 1:
        return "anında"
    birimler = [
        ("yıl", 365 * 24 * 3600),
        ("gün", 24 * 3600),
        ("saat", 3600),
        ("dakika", 60),
        ("saniye", 1),
    ]
    for ad, deger in birimler:
        if saniye >= deger:
            miktar = saniye / deger
            if ad == "yıl" and miktar > 1_000_000:
                return "milyonlarca yıldan fazla"
            return f"yaklaşık {miktar:,.0f} {ad}"
    return "anında"


def kirilma_suresi(entropi: float) -> str:
    """Ortalama olarak olasılıkların yarısı denendiğinde şifre bulunur."""
    tahmin_sayisi = 2 ** entropi / 2
    return sure_formatla(tahmin_sayisi / TAHMIN_PER_SANIYE)


def seviye_belirle(entropi: float) -> str:
    if entropi < 28:
        return "Çok zayıf"
    if entropi < 36:
        return "Zayıf"
    if entropi < 60:
        return "Orta"
    if entropi < 80:
        return "Güçlü"
    return "Çok güçlü"


def oneriler(sifre: str, analiz: dict) -> list:
    liste = []
    if len(sifre) < 12:
        liste.append("En az 12 karakter kullan.")
    if not analiz["buyuk_harf"]:
        liste.append("Büyük harf ekle.")
    if not analiz["kucuk_harf"]:
        liste.append("Küçük harf ekle.")
    if not analiz["rakam"]:
        liste.append("Rakam ekle.")
    if not analiz["sembol"]:
        liste.append("Sembol ekle (!, @, # gibi).")
    return liste


def sifre_kontrol_et(sifre: str, cevrimici: bool = True) -> dict:
    """Tüm analizleri yapıp sonuçları tek bir sözlükte toplar."""
    analiz = karakter_analizi(sifre)
    entropi = entropi_hesapla(sifre)
    kalip = kalip_analizi(sifre)
    # Kalıp bulunduysa entropi, saldırganın gerçek işine göre düşürülür
    if kalip["tavan"] is not None:
        entropi = min(entropi, kalip["tavan"])
    sizinti = sizinti_sayisi(sifre) if cevrimici else None
    seviye = seviye_belirle(entropi)
    if sizinti:
        # Sızmış bir şifre, ne kadar karmaşık olursa olsun saldırı listelerindedir
        entropi = min(entropi, 10.0)
        seviye = "Sızdırılmış - kullanma!"
    return {
        "uyarilar": kalip["uyarilar"],
        "uzunluk": len(sifre),
        "analiz": analiz,
        "entropi": entropi,
        "seviye": seviye,
        "sizinti": sizinti,
        "kirilma_suresi": kirilma_suresi(entropi),
        "oneriler": oneriler(sifre, analiz),
    }


def rapor_yazdir(sonuc: dict) -> None:
    isaret = lambda var: "✓" if var else "✗"
    a = sonuc["analiz"]
    print("\n--- Şifre Raporu ---")
    print(f"Uzunluk        : {sonuc['uzunluk']}")
    print(f"Küçük harf     : {isaret(a['kucuk_harf'])}")
    print(f"Büyük harf     : {isaret(a['buyuk_harf'])}")
    print(f"Rakam          : {isaret(a['rakam'])}")
    print(f"Sembol         : {isaret(a['sembol'])}")
    print(f"Entropi        : {sonuc['entropi']:.1f} bit")
    print(f"Seviye         : {sonuc['seviye']}")
    if sonuc["sizinti"] is None:
        print("Sızıntı        : kontrol edilemedi (internet bağlantısı?)")
    elif sonuc["sizinti"] > 0:
        print(f"Sızıntı        : {sonuc['sizinti']:,} kez sızıntılarda görüldü!")
    else:
        print("Sızıntı        : bilinen sızıntılarda bulunamadı ✓")
    print(f"Kırılma süresi : {sonuc['kirilma_suresi']}")
    if sonuc["uyarilar"]:
        print("\nUyarılar:")
        for u in sonuc["uyarilar"]:
            print(f"  ! {u}")
    if sonuc["oneriler"]:
        print("\nÖneriler:")
        for o in sonuc["oneriler"]:
            print(f"  - {o}")


def uretici_menu() -> None:
    print("\n1) Rastgele şifre (16 karakter)")
    print("2) Parola cümlesi (5 kelime, ezberlemesi kolay)")
    secim = input("Seçim (1 veya 2): ").strip()
    if secim == "1":
        sifre = sifre_uret(16)
        print(f"\nŞifre   : {sifre}")
        print(f"Entropi : {entropi_hesapla(sifre):.1f} bit")
    elif secim == "2":
        parola = parola_cumlesi_uret(5)
        print(f"\nParola  : {parola}")
        # Karakter bazlı formül burada yanıltır; kelime bazlı gerçek değeri göster
        print(f"Entropi : {parola_entropisi(5):.1f} bit (saldırgan listeyi bilse bile)")
    else:
        print("Geçersiz seçim: sadece 1 veya 2 yaz.")
        print("Kendi yazdığın bir şifreyi denemek istiyorsan ana menüde [1] Şifre kontrol et'i seç.")


def main():
    print("Şifre Güvenlik Kontrolcüsü")
    while True:
        print("\n[1] Şifre kontrol et  [2] Şifre üret  [Enter] Çık")
        secim = input("> ").strip()
        if secim == "1":
            # getpass, yazılan şifreyi ekranda göstermez
            sifre = getpass("Şifre: ")
            if sifre:
                rapor_yazdir(sifre_kontrol_et(sifre))
        elif secim == "2":
            uretici_menu()
        elif secim == "":
            print("Görüşürüz!")
            break


if __name__ == "__main__":
    main()
