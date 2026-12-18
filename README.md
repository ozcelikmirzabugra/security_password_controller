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
