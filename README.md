# 🔐 Şifre Güvenlik Kontrolcüsü

Bir şifrenin gerçekte ne kadar güvenli olduğunu ölçen, veri sızıntılarında geçip geçmediğini **şifreyi internete göndermeden** kontrol eden ve güçlü şifreler üreten Python aracı.

![Arayüz](docs/ekran.png)

## Özellikler

| | Özellik | Nasıl? |
|---|---|---|
| 📏 | **Güç analizi** | Karakter havuzu, entropi (bit), tahmini kırılma süresi |
| 🧩 | **Zayıf kalıp tespiti** | En yaygın 10.000 şifre, sözlük/Türkçe kelimeler, leetspeak (`p@ssw0rd`), ardışık (`1234`, `qwer`), tekrar (`aaaa`), yıl (`1905`) |
| 🕵️ | **Sızıntı kontrolü** | Have I Been Pwned, **k-anonymity**: yalnızca SHA-1 hash'in ilk 5 karakteri gönderilir |
| 🎲 | **Şifre üretici** | `secrets` modülü; rastgele şifre veya EFF Diceware parola cümlesi |
| 🖥️ | **Arayüz** | Tkinter, yazarken canlı analiz, sızıntı kontrolü arka planda |

Ekstra kütüphane gerekmez, yalnızca Python 3 standart kütüphanesi.

## Kurulum ve kullanım

```bash
git clone https://github.com/ozcelikmirzabugra/security_password_controller.git
cd security_password_controller

python3 gui.py               # Arayüz
python3 password_checker.py  # Terminal sürümü
python3 -m unittest -v       # Testler
```

> macOS'ta Homebrew Python kullanıyorsan ve `No module named '_tkinter'` hatası alırsan: `brew install python-tk`

## Nasıl çalışır?

### Entropi
`entropi = uzunluk × log2(karakter havuzu)`. Her ek bit, saldırganın deneme sayısını ikiye katlar. Kırılma süresi saniyede 10 milyar deneme (GPU ile çevrimdışı saldırı) varsayılarak hesaplanır.

### Kalıplar entropiyi neden düşürür?
Saldırganlar rastgele denemez: önce sızmış şifre listelerini, sonra kelime + sayı kombinasyonlarını dener. `Merhaba1` formülle 47 bit görünür ama gerçekte saniyeler içinde kırılır. Kalıp bulunursa entropi gerçekçi bir tavana indirilir.

### k-anonymity
```
"password" → SHA-1 → 5BAA6 | 1E4C9B93F3F0682250B6CF8331B7EE68FD8
                     ↑ gönderilen       ↑ bilgisayarında karşılaştırılan
```
Sunucu, `5BAA6` ile başlayan yüzlerce hash'i döndürür; eşleşme yerelde aranır. `Add-Padding` başlığı, yanıt boyutundan bile bilgi sızmasını önler.

### Neden `secrets`?
`random` modülü tahmin edilebilir bir algoritma kullanır. `secrets` ise işletim sisteminin kriptografik rastgelelik kaynağını kullanır.

## Proje yapısı

```
password_checker.py   Aşama 1: güç analizi + terminal arayüzü
kalip_kontrol.py      Aşama 2: zayıf kalıp tespiti
sizinti_kontrol.py    Aşama 3: HIBP sızıntı kontrolü
sifre_uretici.py      Aşama 4: şifre / parola cümlesi üretici
gui.py                Aşama 5: Tkinter arayüzü
tests/                Birim testleri (internet gerektirmez, HIBP mock'lanır)
data/                 Şifre ve kelime listeleri
```

## Bilinen sınırlamalar
- Kelimelerden oluşan şifreler (`mirza ozcelik gala test`) karakter bazında hesaplandığı için olduğundan güçlü görünebilir.
- Kişisel bilgiler (ad, soyad, doğum tarihi) henüz kontrol edilmiyor.

## Kaynaklar
- [SecLists](https://github.com/danielmiessler/SecLists): yaygın şifreler listesi
- [EFF Diceware](https://www.eff.org/dice): parola cümlesi kelime listesi
- [Have I Been Pwned: Pwned Passwords API](https://haveibeenpwned.com/API/v3#PwnedPasswords)
