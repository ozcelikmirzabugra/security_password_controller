"""
Şifre Güvenlik Kontrolcüsü - Aşama 3
Have I Been Pwned (HIBP) ile sızıntı kontrolü.

k-anonymity yöntemi:
  1. Şifrenin SHA-1 hash'i bilgisayarında hesaplanır.
  2. Sunucuya yalnızca hash'in ilk 5 karakteri gönderilir.
  3. Sunucu bu 5 karakterle başlayan yüzlerce hash'in geri kalanını döndürür.
  4. Eşleşme bilgisayarında aranır.
Böylece ne şifre ne de tam hash internete çıkar.
"""

import hashlib
import urllib.error
import urllib.request

API_URL = "https://api.pwnedpasswords.com/range/"
ZAMAN_ASIMI = 5  # saniye


def sha1_hash(sifre: str) -> str:
    return hashlib.sha1(sifre.encode("utf-8")).hexdigest().upper()


def sizinti_sayisi(sifre: str):
    """
    Şifrenin sızıntılarda kaç kez görüldüğünü döndürür.
    0 = bulunamadı, None = kontrol yapılamadı (internet yok vb.)
    """
    tam_hash = sha1_hash(sifre)
    onek, sonek = tam_hash[:5], tam_hash[5:]

    istek = urllib.request.Request(
        API_URL + onek,
        headers={
            "User-Agent": "security_password_controller",
            # Padding: yanıt boyutundan bile bilgi sızmasın diye sahte satırlar eklenir
            "Add-Padding": "true",
        },
    )
    try:
        with urllib.request.urlopen(istek, timeout=ZAMAN_ASIMI) as yanit:
            icerik = yanit.read().decode("utf-8")
    except (urllib.error.URLError, TimeoutError):
        return None

    for satir in icerik.splitlines():
        hash_sonu, _, sayi = satir.partition(":")
        if hash_sonu == sonek:
            return int(sayi)  # padding satırlarının sayısı 0'dır
    return 0
