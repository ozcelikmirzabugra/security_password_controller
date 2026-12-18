"""
Birim testleri. Çalıştırma:  python3 -m unittest -v
HIBP isteği sahte (mock) yanıtla test edilir, internet gerekmez.
"""

import io
import string
import unittest
from unittest import mock

import sizinti_kontrol
from kalip_kontrol import ardisik_bul, kalip_analizi, tekrar_bul, yaygin_sifre_mi, yil_bul
from password_checker import entropi_hesapla, karakter_analizi, sifre_kontrol_et
from sifre_uretici import parola_cumlesi_uret, parola_entropisi, sifre_uret


class SahteYanit(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *a):
        pass


class TestAsama1GucAnalizi(unittest.TestCase):
    def test_karakter_turleri(self):
        a = karakter_analizi("aB3!")
        self.assertTrue(all([a["kucuk_harf"], a["buyuk_harf"], a["rakam"], a["sembol"]]))

    def test_bos_sifre_entropisi_sifir(self):
        self.assertEqual(entropi_hesapla(""), 0.0)

    def test_uzunluk_entropiyi_artirir(self):
        self.assertGreater(entropi_hesapla("abcdefghijkm"), entropi_hesapla("abcdef"))


class TestAsama2Kaliplar(unittest.TestCase):
    def test_yaygin_sifre(self):
        self.assertIsNotNone(yaygin_sifre_mi("123456"))

    def test_leetspeak(self):
        self.assertIsNotNone(yaygin_sifre_mi("P@ssw0rd"))

    def test_ardisik(self):
        self.assertEqual(ardisik_bul("xx1234yy"), "1234")
        self.assertIsNotNone(ardisik_bul("qwerty"))

    def test_tekrar(self):
        self.assertIsNotNone(tekrar_bul("aaaa1111"))

    def test_yil(self):
        self.assertEqual(yil_bul("Galatasaray1905"), "1905")

    def test_kelime_entropiyi_dusurur(self):
        self.assertIsNotNone(kalip_analizi("Merhaba1")["tavan"])

    def test_rastgele_sifrede_kalip_yok(self):
        self.assertEqual(kalip_analizi("tX9#vLq2!mRz")["uyarilar"], [])


class TestAsama3Sizinti(unittest.TestCase):
    def _sahte_api(self, sifre, sayi):
        sonek = sizinti_kontrol.sha1_hash(sifre)[5:]
        govde = f"0000000000000000000000000000000AAAA:0\n{sonek}:{sayi}\n".encode()
        return mock.patch("urllib.request.urlopen", return_value=SahteYanit(govde))

    def test_sadece_5_karakter_gonderilir(self):
        with self._sahte_api("password", 1) as sahte:
            sizinti_kontrol.sizinti_sayisi("password")
        url = sahte.call_args[0][0].full_url
        self.assertTrue(url.endswith("/5BAA6"))

    def test_sizmis_sifre(self):
        with self._sahte_api("password", 52256179):
            self.assertEqual(sizinti_kontrol.sizinti_sayisi("password"), 52256179)

    def test_sizmamis_sifre(self):
        with self._sahte_api("password", 5):
            self.assertEqual(sizinti_kontrol.sizinti_sayisi("baskaBirSifre!9"), 0)

    def test_internet_yoksa_none(self):
        import urllib.error
        with mock.patch("urllib.request.urlopen", side_effect=urllib.error.URLError("yok")):
            self.assertIsNone(sizinti_kontrol.sizinti_sayisi("x"))

    def test_sizmis_sifre_seviyesi(self):
        with self._sahte_api("tX9#vLq2!mRz", 3):
            self.assertIn("Sızdırılmış", sifre_kontrol_et("tX9#vLq2!mRz")["seviye"])


class TestAsama4Uretici(unittest.TestCase):
    def test_uzunluk_ve_turler(self):
        for _ in range(50):
            s = sifre_uret(16)
            self.assertEqual(len(s), 16)
            self.assertTrue(any(c in string.ascii_lowercase for c in s))
            self.assertTrue(any(c in string.ascii_uppercase for c in s))
            self.assertTrue(any(c in string.digits for c in s))

    def test_karisan_karakter_yok(self):
        for _ in range(50):
            self.assertFalse(set(sifre_uret(32)) & set("lI1O0"))

    def test_kisa_uzunluk_reddedilir(self):
        with self.assertRaises(ValueError):
            sifre_uret(4)

    def test_her_seferinde_farkli(self):
        self.assertEqual(len({sifre_uret() for _ in range(100)}), 100)

    def test_parola_cumlesi(self):
        self.assertEqual(len(parola_cumlesi_uret(5).split("-")), 5)
        self.assertGreater(parola_entropisi(5), 64)


if __name__ == "__main__":
    unittest.main()
