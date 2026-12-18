"""
Şifre Güvenlik Kontrolcüsü - Aşama 5
Tkinter arayüzü (Python ile birlikte gelir, ekstra kurulum yok).
Çalıştırma:  python3 gui.py
"""

import os
import threading

# macOS'un eski sistem Tk sürümünün uyarısını gizler (tkinter'dan önce ayarlanmalı)
os.environ.setdefault("TK_SILENCE_DEPRECATION", "1")

import tkinter as tk
from tkinter import ttk

from password_checker import sifre_kontrol_et
from sifre_uretici import parola_cumlesi_uret, sifre_uret

RENKLER = {
    "Çok zayıf": "#d32f2f",
    "Zayıf": "#f57c00",
    "Orta": "#fbc02d",
    "Güçlü": "#7cb342",
    "Çok güçlü": "#2e7d32",
}


class Uygulama(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Şifre Güvenlik Kontrolcüsü")
        self.geometry("520x520")
        self.resizable(False, False)
        self._zamanlayici = None
        self._sorgu_no = 0

        cerceve = ttk.Frame(self, padding=16)
        cerceve.pack(fill="both", expand=True)

        ttk.Label(cerceve, text="Şifre", font=("", 13, "bold")).pack(anchor="w")
        satir = ttk.Frame(cerceve)
        satir.pack(fill="x", pady=(4, 8))
        self.sifre = tk.StringVar()
        self.giris = ttk.Entry(satir, textvariable=self.sifre, show="•", font=("", 13))
        self.giris.pack(side="left", fill="x", expand=True)
        self.goster = tk.BooleanVar()
        ttk.Checkbutton(satir, text="Göster", variable=self.goster,
                        command=self._goster_degisti).pack(side="left", padx=(8, 0))

        self.cubuk = tk.Canvas(cerceve, height=14, highlightthickness=0, bg="#e0e0e0")
        self.cubuk.pack(fill="x")
        self.seviye = ttk.Label(cerceve, text="Bir şifre yaz…", font=("", 12, "bold"))
        self.seviye.pack(anchor="w", pady=(6, 0))
        self.detay = ttk.Label(cerceve, text="", justify="left")
        self.detay.pack(anchor="w", pady=(4, 0))
        self.sizinti = ttk.Label(cerceve, text="")
        self.sizinti.pack(anchor="w", pady=(4, 0))

        self.uyarilar = tk.Text(cerceve, height=8, wrap="word", relief="flat",
                                bg=self.cget("bg"), font=("", 11))
        self.uyarilar.pack(fill="both", expand=True, pady=(8, 8))
        self.uyarilar.configure(state="disabled")

        butonlar = ttk.Frame(cerceve)
        butonlar.pack(fill="x")
        ttk.Button(butonlar, text="Rastgele şifre üret",
                   command=lambda: self._uret(sifre_uret(16))).pack(side="left")
        ttk.Button(butonlar, text="Parola cümlesi üret",
                   command=lambda: self._uret(parola_cumlesi_uret(5))).pack(side="left", padx=8)
        ttk.Button(butonlar, text="Kopyala", command=self._kopyala).pack(side="right")

        self.sifre.trace_add("write", lambda *_: self._yazildi())
        self.giris.focus()

    def _goster_degisti(self):
        self.giris.configure(show="" if self.goster.get() else "•")

    def _uret(self, deger):
        self.sifre.set(deger)
        self.goster.set(True)
        self._goster_degisti()

    def _kopyala(self):
        self.clipboard_clear()
        self.clipboard_append(self.sifre.get())

    def _yazildi(self):
        # Her tuşta değil, yazmayı bıraktıktan 0.4 sn sonra analiz et
        if self._zamanlayici:
            self.after_cancel(self._zamanlayici)
        self._zamanlayici = self.after(400, self._analiz_et)

    def _analiz_et(self):
        sifre = self.sifre.get()
        if not sifre:
            self._ciz(0, "#e0e0e0")
            self.seviye.configure(text="Bir şifre yaz…", foreground="")
            self.detay.configure(text="")
            self.sizinti.configure(text="")
            self._uyari_yaz([])
            return
        # Önce internetsiz hızlı analiz, sonra sızıntı kontrolü arka planda
        sonuc = sifre_kontrol_et(sifre, cevrimici=False)
        self._goster(sonuc)
        self.sizinti.configure(text="Sızıntı: kontrol ediliyor…", foreground="")
        self._sorgu_no += 1
        no = self._sorgu_no
        threading.Thread(target=self._sizinti_kontrol, args=(sifre, no), daemon=True).start()

    def _sizinti_kontrol(self, sifre, no):
        sonuc = sifre_kontrol_et(sifre, cevrimici=True)
        # Arayüz yalnızca ana thread'den güncellenebilir
        self.after(0, lambda: self._sizinti_goster(sonuc, no))

    def _sizinti_goster(self, sonuc, no):
        if no != self._sorgu_no:
            return  # kullanıcı bu arada başka bir şey yazmış, eski sonuç
        if sonuc["sizinti"] is None:
            self.sizinti.configure(text="Sızıntı: kontrol edilemedi (internet?)", foreground="gray")
        elif sonuc["sizinti"] > 0:
            self._goster(sonuc)
            self.sizinti.configure(text=f"⚠ {sonuc['sizinti']:,} kez veri sızıntılarında görüldü!",
                                   foreground="#d32f2f")
        else:
            self.sizinti.configure(text="✓ Bilinen sızıntılarda bulunamadı", foreground="#2e7d32")

    def _goster(self, sonuc):
        renk = RENKLER.get(sonuc["seviye"], "#d32f2f")
        self._ciz(min(sonuc["entropi"] / 100, 1.0), renk)
        self.seviye.configure(text=sonuc["seviye"], foreground=renk)
        self.detay.configure(text=f"Uzunluk: {sonuc['uzunluk']}   Entropi: {sonuc['entropi']:.1f} bit\n"
                                  f"Tahmini kırılma süresi: {sonuc['kirilma_suresi']}")
        self._uyari_yaz([f"⚠ {u}" for u in sonuc["uyarilar"]] +
                        [f"• {o}" for o in sonuc["oneriler"]])

    def _ciz(self, oran, renk):
        self.cubuk.delete("all")
        self.cubuk.update_idletasks()
        self.cubuk.create_rectangle(0, 0, self.cubuk.winfo_width() * oran, 14, fill=renk, width=0)

    def _uyari_yaz(self, satirlar):
        self.uyarilar.configure(state="normal")
        self.uyarilar.delete("1.0", "end")
        self.uyarilar.insert("1.0", "\n".join(satirlar))
        self.uyarilar.configure(state="disabled")


if __name__ == "__main__":
    Uygulama().mainloop()
