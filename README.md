# Şifre Güvenlik Kontrolcüsü

Bir şifrenin gücünü analiz eden Python aracı.

## Aşama 1: Güç analizi
- Karakter türleri (küçük/büyük harf, rakam, sembol)
- Entropi hesabı (bit)
- Tahmini kırılma süresi
- İyileştirme önerileri

## Çalıştırma
```bash
python3 password_checker.py
```

## Aşama 2: Zayıf kalıp tespiti
- En yaygın 10.000 şifre listesiyle karşılaştırma ([SecLists](https://github.com/danielmiessler/SecLists))
- Sözlük ve Türkçe kelime tespiti
- Leetspeak çözümleme (`p@ssw0rd` → `password`)
- Ardışık (`1234`, `qwer`) ve tekrar eden (`aaaa`) karakterler
- Yıl kalıpları (`1905`, `2024`)
- Kalıp bulunursa entropi gerçekçi değere düşürülür

## Aşama 3: Sızıntı kontrolü
- [Have I Been Pwned](https://haveibeenpwned.com/API/v3#PwnedPasswords) Pwned Passwords API
- **k-anonymity:** Yalnızca SHA-1 hash'in ilk 5 karakteri gönderilir; şifre bilgisayardan çıkmaz
- Yanıt boyutundan bilgi sızmaması için `Add-Padding` başlığı kullanılır
- İnternet yoksa araç çalışmaya devam eder, yalnızca bu kontrol atlanır

## Aşama 4: Şifre üretici
- `secrets` modülü ile kriptografik olarak güvenli rastgelelik (`random` değil)
- Rastgele şifre: her karakter türünden en az bir tane, karışan karakterler (`l`, `1`, `O`, `0`) hariç
- Parola cümlesi: [EFF Diceware](https://www.eff.org/dice) listesinden 5 kelime (~68 bit), ezberlemesi kolay
