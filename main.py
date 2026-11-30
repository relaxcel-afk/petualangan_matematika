
import os
import random
import tkinter as tk
from tkinter import messagebox, ttk

from struktur_data import Stack, Queue
from soal import (Soal, SoalTambah, SoalKurang, SoalKali, SoalBagi,
                  LEVEL_MUDAH, LEVEL_SEDANG, LEVEL_SULIT)
from karakter import Pahlawan, Goblin, Naga

DAFTAR_MONSTER = [Goblin, Naga]

PENGALI_BIASA_BENAR = 1.0
PENGALI_BIASA_SALAH = 0.5
PENGALI_CRITICAL_BENAR = 2.5
PENGALI_CRITICAL_SALAH = 0.0
FAKTOR_REDUKSI_BENAR = 0.5   # damage diterima x 0.5
FAKTOR_BLOKIR_BENAR = 0.0    # damage diterima x 0

PILIHAN_LEVEL = [("Mudah (kelas 2-3)", LEVEL_MUDAH),
                 ("Sedang (kelas 4)", LEVEL_SEDANG),
                 ("Sulit (kelas 5-6)", LEVEL_SULIT)]

WARNA_LANGIT = "#87ceeb"
WARNA_RUMPUT = "#6cc04a"

FOLDER_GAMBAR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "gambar")
DAFTAR_GAMBAR = ["hero", "goblin", "naga", "potion"]   # nama file tanpa .png

NAMA_OPERASI = {"tambah": "Penjumlahan (+)", "kurang": "Pengurangan (-)",
                "kali": "Perkalian (x)", "bagi": "Pembagian (:)"}


class AplikasiGame:
    def __init__(self, root):
        self.root = root
        root.title("Petualangan Matematika")
        root.geometry("640x560")
        root.resizable(False, False)

        self.pahlawan = None
        self.monster = None
        self.stage = 0                  
        self.level = LEVEL_MUDAH
        self.giliran = Queue()          
        self.soal_salah = Stack()       
        self.rekap = {"tambah": [0, 0], "kurang": [0, 0],
                      "kali": [0, 0], "bagi": [0, 0]}   

        self.var_nama = tk.StringVar()
        self.var_level = tk.StringVar(value=LEVEL_MUDAH)
        self.tombol_aksi = []          
        self.log_text = None
        self.gambar = {}                

        self.siapkan_warna()
        self.siapkan_style()
        self.muat_gambar()
        self.tampilkan_layar_awal()

    def siapkan_warna(self):
        self.root.configure(bg=WARNA_LANGIT)
        for jenis in ["Toplevel", "Frame", "Label", "Radiobutton"]:
            self.root.option_add(f"*{jenis}.Background", WARNA_LANGIT)
        self.root.option_add("*Radiobutton.activeBackground", WARNA_LANGIT)

    def buat_rumput(self, parent, tinggi=30):
        canvas = tk.Canvas(parent, width=640, height=tinggi, bg=WARNA_LANGIT,
                           highlightthickness=0)
        canvas.create_rectangle(0, 14, 640, tinggi, fill=WARNA_RUMPUT, outline="")
        for x in range(0, 640, 16):                      # ujung daun rumput
            canvas.create_polygon(x, 15, x + 8, 3, x + 16, 15,
                                  fill=WARNA_RUMPUT, outline="")
        daftar_bunga = [(60, "#ffffff"), (190, "#ffeb3b"), (330, "#f48fb1"),
                        (470, "#ffffff"), (580, "#ffeb3b")]
        for x, warna in daftar_bunga:
            canvas.create_oval(x, 18, x + 7, 25, fill=warna, outline="")
        return canvas

    def siapkan_style(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Hero.Horizontal.TProgressbar", troughcolor="#dddddd",
                        background="#43a047", thickness=18)
        style.configure("Monster.Horizontal.TProgressbar", troughcolor="#dddddd",
                        background="#e53935", thickness=18)

    def muat_gambar(self):
        for nama in DAFTAR_GAMBAR:
            try:
                self.gambar[nama] = tk.PhotoImage(
                    master=self.root, file=os.path.join(FOLDER_GAMBAR, nama + ".png"))
            except tk.TclError:
                self.gambar[nama] = None

    def atur_gambar(self, label, kunci, teks_cadangan=""):
        gambar = self.gambar.get(kunci)
        if gambar is None:
            label.config(image="", text=teks_cadangan)
        else:
            label.config(image=gambar, text="")

    # GUI
    def bersihkan_layar(self):
        self.log_text = None
        for widget in self.root.winfo_children():
            widget.destroy()

    def tampilkan_layar_awal(self):
        self.bersihkan_layar()
        self.buat_rumput(self.root, 44).pack(side="bottom", fill="x")
        tk.Label(self.root, text="Petualangan Matematika",
                 font=("Arial", 22, "bold")).pack(pady=(18, 6))

        baris_gambar = tk.Frame(self.root)
        baris_gambar.pack()
        for kunci in ["hero", "goblin", "naga"]:
            lbl = tk.Label(baris_gambar)
            lbl.pack(side="left", padx=8)
            self.atur_gambar(lbl, kunci, kunci.capitalize())

        tk.Label(self.root, text="Jawab soal dengan benar untuk mengalahkan monster!",
                 font=("Arial", 11)).pack(pady=(6, 0))

        tk.Label(self.root, text="Nama pahlawan:", font=("Arial", 12)).pack(pady=(16, 4))
        entry_nama = tk.Entry(self.root, textvariable=self.var_nama,
                              font=("Arial", 13), width=24, justify="center")
        entry_nama.pack()
        entry_nama.focus_set()
        entry_nama.bind("<Return>", lambda event: self.mulai_game())

        tk.Label(self.root, text="Pilih level:", font=("Arial", 12)).pack(pady=(12, 4))
        for teks, nilai in PILIHAN_LEVEL:
            tk.Radiobutton(self.root, text=teks, value=nilai,
                           variable=self.var_level, font=("Arial", 11)).pack()

        tk.Button(self.root, text="Mulai", font=("Arial", 14, "bold"),
                  width=12, bg="#43a047", fg="white",
                  command=self.mulai_game).pack(pady=18)

    def tampilkan_layar_battle(self):
        self.bersihkan_layar()

        self.lbl_stage = tk.Label(self.root, font=("Arial", 11, "bold"))
        self.lbl_stage.pack(pady=(8, 4))

        panel = tk.Frame(self.root)
        panel.pack(fill="x", padx=20)

        kiri = tk.Frame(panel)
        kiri.pack(side="left", expand=True)
        self.lbl_gambar_hero = tk.Label(kiri)
        self.lbl_gambar_hero.pack()
        self.atur_gambar(self.lbl_gambar_hero, "hero", "[Pahlawan]")
        self.lbl_nama_hero = tk.Label(kiri, font=("Arial", 13, "bold"))
        self.lbl_nama_hero.pack()
        self.bar_hero = ttk.Progressbar(kiri, length=240,
                                        style="Hero.Horizontal.TProgressbar")
        self.bar_hero.pack(pady=2)
        self.lbl_hp_hero = tk.Label(kiri, font=("Arial", 10))
        self.lbl_hp_hero.pack()
        self.lbl_potion = tk.Label(kiri, font=("Arial", 10),
                                   image=self.gambar.get("potion") or "", compound="left")
        self.lbl_potion.pack()

        kanan = tk.Frame(panel)
        kanan.pack(side="right", expand=True)
        self.lbl_gambar_monster = tk.Label(kanan)
        self.lbl_gambar_monster.pack()
        self.lbl_nama_monster = tk.Label(kanan, font=("Arial", 13, "bold"))
        self.lbl_nama_monster.pack()
        self.bar_monster = ttk.Progressbar(kanan, length=240,
                                           style="Monster.Horizontal.TProgressbar")
        self.bar_monster.pack(pady=2)
        self.lbl_hp_monster = tk.Label(kanan, font=("Arial", 10))
        self.lbl_hp_monster.pack()

        self.buat_rumput(self.root, 26).pack(fill="x")
        bawah = tk.Frame(self.root, bg=WARNA_RUMPUT)
        bawah.pack(fill="both", expand=True)

        self.lbl_status = tk.Label(bawah, font=("Arial", 12, "bold"),
                                   fg="#0d2b52", bg=WARNA_RUMPUT)
        self.lbl_status.pack(pady=8)

        baris_tombol = tk.Frame(bawah, bg=WARNA_RUMPUT)
        baris_tombol.pack()
        daftar_aksi = [("Serang Biasa (+)", self.aksi_serang_biasa),
                       ("Serang Critical (x)", self.aksi_serang_critical),
                       ("Pakai Potion", self.aksi_pakai_potion)]
        self.tombol_aksi = []
        for teks, perintah in daftar_aksi:
            tombol = tk.Button(baris_tombol, text=teks, width=18,
                               font=("Arial", 11, "bold"), command=perintah)
            tombol.pack(side="left", padx=6)
            self.tombol_aksi.append(tombol)

        bingkai_log = tk.Frame(bawah, bg=WARNA_RUMPUT)
        bingkai_log.pack(fill="both", expand=True, padx=20, pady=10)
        scroll = tk.Scrollbar(bingkai_log)
        scroll.pack(side="right", fill="y")
        self.log_text = tk.Text(bingkai_log, height=6, state="disabled",
                                wrap="word", font=("Arial", 10),
                                yscrollcommand=scroll.set)
        self.log_text.pack(side="left", fill="both", expand=True)
        scroll.config(command=self.log_text.yview)

    def perbarui_tampilan(self):
        h = self.pahlawan
        m = self.monster
        self.lbl_stage.config(
            text=f"Stage {self.stage + 1} dari {len(DAFTAR_MONSTER)}   |   Level: {self.level}")
        self.lbl_nama_hero.config(text=h.get_nama())
        self.bar_hero["maximum"] = h.get_hp_maks()
        self.bar_hero["value"] = h.get_hp()
        self.lbl_hp_hero.config(text=f"HP {h.get_hp()} / {h.get_hp_maks()}")
        self.lbl_potion.config(text=f"Potion: {h.jumlah_potion()}")

        self.atur_gambar(self.lbl_gambar_monster, m.get_nama().lower(), f"[{m.get_nama()}]")
        self.lbl_nama_monster.config(text=m.get_nama())
        self.bar_monster["maximum"] = m.get_hp_maks()
        self.bar_monster["value"] = m.get_hp()
        self.lbl_hp_monster.config(text=f"HP {m.get_hp()} / {m.get_hp_maks()}")

    def tulis_log(self, teks):
        if self.log_text is None:
            return
        self.log_text.config(state="normal")
        self.log_text.insert(tk.END, teks + "\n")
        self.log_text.see(tk.END)
        self.log_text.config(state="disabled")

    def atur_tombol(self, aktif):
        status = "normal" if aktif else "disabled"
        for tombol in self.tombol_aksi:
            tombol.config(state=status)


    #Alur
    def mulai_game(self):
        nama = self.var_nama.get().strip()
        if nama == "":
            messagebox.showerror("Nama kosong", "Tulis nama pahlawanmu dulu ya!")
            return

        self.level = self.var_level.get()
        self.stage = 0
        self.soal_salah = Stack()
        for jenis in self.rekap:
            self.rekap[jenis] = [0, 0]

        self.pahlawan = Pahlawan(nama)
        self.pahlawan.tambah_potion()          # bekal awal: 1 potion
        self.monster = DAFTAR_MONSTER[self.stage]()
        self.siapkan_giliran()

        self.tampilkan_layar_battle()
        self.tulis_log(f"{nama} memulai petualangan! {self.monster.get_nama()} muncul!")
        self.proses_giliran()

    def siapkan_giliran(self):
        while not self.giliran.is_empty():
            self.giliran.dequeue()
        self.giliran.enqueue(self.pahlawan)
        self.giliran.enqueue(self.monster)

    def proses_giliran(self):
        pelaku = self.giliran.peek_depan()
        self.perbarui_tampilan()
        if pelaku is self.pahlawan:
            self.lbl_status.config(text=f"Giliranmu, {self.pahlawan.get_nama()}! Pilih aksi.")
            self.atur_tombol(True)
        else:
            self.lbl_status.config(text=f"Giliran {self.monster.get_nama()}...")
            self.atur_tombol(False)
            self.root.after(700, self.giliran_monster)

    def akhiri_giliran(self):
        self.giliran.enqueue(self.giliran.dequeue())
        self.perbarui_tampilan()
        if self.cek_game_selesai():
            return
        self.proses_giliran()

    def buat_soal(self, jenis):
        match jenis:
            case "tambah":
                soal = SoalTambah(self.level)
            case "kurang":
                soal = SoalKurang(self.level)
            case "kali":
                soal = SoalKali(self.level)
            case "bagi":
                soal = SoalBagi(self.level)
            case _:
                raise ValueError(f"Jenis soal tidak dikenal: {jenis}")
        soal.buat_soal()
        return soal

    def tampilkan_soal(self, soal, jenis, catat=True):
        hasil = {"benar": False}
        jendela = tk.Toplevel(self.root)
        jendela.title("Soal Matematika")
        jendela.resizable(False, False)
        jendela.transient(self.root)
        jendela.protocol("WM_DELETE_WINDOW", lambda: None)   # wajib dijawab
        x = self.root.winfo_rootx() + 160
        y = self.root.winfo_rooty() + 130
        jendela.geometry(f"320x190+{x}+{y}")

        if jenis in NAMA_OPERASI:
            judul = f"Soal {NAMA_OPERASI[jenis]}"
        else:
            judul = "Latihan Ulang"
        tk.Label(jendela, text=judul, font=("Arial", 10)).pack(pady=(12, 0))
        tk.Label(jendela, text=soal.get_pertanyaan(),
                 font=("Arial", 22, "bold")).pack(pady=8)
        entry = tk.Entry(jendela, font=("Arial", 16), width=10, justify="center")
        entry.pack()

        def kirim(event=None):
            teks = entry.get().strip()
            if not teks.isdigit():
                messagebox.showerror("Oops", "Tulis jawabanmu dengan angka ya!",
                                     parent=jendela)
                return
            hasil["benar"] = soal.periksa_jawaban(teks)
            jendela.destroy()

        tk.Button(jendela, text="Jawab", font=("Arial", 12, "bold"), width=10,
                  bg="#1565c0", fg="white", command=kirim).pack(pady=12)
        entry.bind("<Return>", kirim)
        entry.focus_set()

        jendela.wait_visibility()
        jendela.grab_set()
        self.root.wait_window(jendela)

        benar = hasil["benar"]
        if catat and jenis in self.rekap:
            if benar:
                self.rekap[jenis][0] += 1
            else:
                self.rekap[jenis][1] += 1
                self.soal_salah.push(soal)
        return benar

    def aksi_serang_biasa(self):
        self.atur_tombol(False)
        soal = self.buat_soal("tambah")
        benar = self.tampilkan_soal(soal, "tambah")
        if benar:
            pengali = PENGALI_BIASA_BENAR
            self.tulis_log("Benar! Serangan penuh!")
        else:
            pengali = PENGALI_BIASA_SALAH
            self.tulis_log(f"Salah. Jawaban yang benar: {soal.get_jawaban()}. Serangan melemah.")
        damage = self.pahlawan.serang(self.monster, pengali)
        self.tulis_log(f"{self.pahlawan.get_nama()} menyerang {self.monster.get_nama()}: -{damage} HP")
        self.akhiri_giliran()

    def aksi_serang_critical(self):
        self.atur_tombol(False)
        soal = self.buat_soal("kali")
        benar = self.tampilkan_soal(soal, "kali")
        if benar:
            pengali = PENGALI_CRITICAL_BENAR
            self.tulis_log("Benar! SERANGAN CRITICAL!")
        else:
            pengali = PENGALI_CRITICAL_SALAH
            self.tulis_log(f"Salah. Jawaban yang benar: {soal.get_jawaban()}. Seranganmu meleset!")
        damage = self.pahlawan.serang(self.monster, pengali)
        if damage > 0:
            self.tulis_log(f"{self.pahlawan.get_nama()} menyerang {self.monster.get_nama()}: -{damage} HP")
        self.akhiri_giliran()

    def aksi_pakai_potion(self):
        if self.pahlawan.jumlah_potion() == 0:
            messagebox.showinfo("Potion habis", "Kamu belum punya potion.\n"
                                "Kalahkan monster untuk mendapatkannya!")
            return
        if self.pahlawan.get_hp() == self.pahlawan.get_hp_maks():
            messagebox.showinfo("HP penuh", "HP kamu masih penuh, simpan potion dulu ya.")
            return

        self.atur_tombol(False)
        jenis = random.choice(["tambah", "kurang"])
        soal = self.buat_soal(jenis)
        benar = self.tampilkan_soal(soal, jenis)
        if benar and self.pahlawan.pakai_potion():
            self.tulis_log(f"Benar! Potion diminum, HP pulih +{Pahlawan.HEAL_POTION}.")
        else:
            self.tulis_log(f"Salah. Jawaban yang benar: {soal.get_jawaban()}. Potion tidak terpakai.")
        self.akhiri_giliran()

    def pilih_bertahan(self):
        pilihan = tk.StringVar(value="kurang")
        jendela = tk.Toplevel(self.root)
        jendela.title("Bertahan!")
        jendela.resizable(False, False)
        jendela.transient(self.root)
        jendela.protocol("WM_DELETE_WINDOW", lambda: None)
        x = self.root.winfo_rootx() + 130
        y = self.root.winfo_rooty() + 130
        jendela.geometry(f"380x200+{x}+{y}")

        tk.Label(jendela, text=f"{self.monster.get_nama()} menyerang!",
                 font=("Arial", 14, "bold"), fg="#c62828").pack(pady=(14, 6))
        tk.Label(jendela, text="Pilih cara bertahan:", font=("Arial", 11)).pack()
        tk.Radiobutton(jendela, text="Reduksi (soal pengurangan): damage jadi setengah",
                       variable=pilihan, value="kurang", font=("Arial", 10)).pack(anchor="w", padx=20)
        tk.Radiobutton(jendela, text="Blokir (soal pembagian): damage jadi 0",
                       variable=pilihan, value="bagi", font=("Arial", 10)).pack(anchor="w", padx=20)
        tk.Button(jendela, text="Bertahan!", font=("Arial", 12, "bold"), width=12,
                  bg="#1565c0", fg="white", command=jendela.destroy).pack(pady=14)

        jendela.wait_visibility()
        jendela.grab_set()
        self.root.wait_window(jendela)
        return pilihan.get()

    def giliran_monster(self):
        self.atur_tombol(False)
        jenis = self.pilih_bertahan()
        soal = self.buat_soal(jenis)
        benar = self.tampilkan_soal(soal, jenis)

        if jenis == "kurang":
            nama_bertahan = "Reduksi"
            faktor = FAKTOR_REDUKSI_BENAR if benar else 1.0
        else:
            nama_bertahan = "Blokir"
            faktor = FAKTOR_BLOKIR_BENAR if benar else 1.0

        if benar:
            self.tulis_log(f"Benar! {nama_bertahan} berhasil.")
        else:
            self.tulis_log(f"Salah. Jawaban yang benar: {soal.get_jawaban()}. Kamu terkena damage penuh.")

        damage = self.monster.serang(self.pahlawan, faktor=faktor)
        self.tulis_log(f"{self.monster.get_nama()} menyerang {self.pahlawan.get_nama()}: -{damage} HP")
        self.akhiri_giliran()

    def cek_game_selesai(self):
        if not self.pahlawan.is_hidup():
            self.tulis_log(f"{self.pahlawan.get_nama()} tumbang...")
            self.akhir_game(False)
            return True

        if not self.monster.is_hidup():
            self.tulis_log(f"{self.monster.get_nama()} berhasil dikalahkan!")
            self.stage += 1
            if self.stage >= len(DAFTAR_MONSTER):
                self.akhir_game(True)
                return True
            self.pahlawan.tambah_potion()
            self.monster = DAFTAR_MONSTER[self.stage]()
            self.siapkan_giliran()
            self.tulis_log(f"Kamu mendapat 1 potion! {self.monster.get_nama()} muncul!")
        return False

    def akhir_game(self, menang):
        self.atur_tombol(False)
        self.perbarui_tampilan()
        nama = self.pahlawan.get_nama()
        if menang:
            messagebox.showinfo("Menang!", f"Hebat, {nama}! Semua monster sudah dikalahkan!")
        else:
            messagebox.showinfo("Game Over", f"{nama} kalah kali ini. Jangan menyerah, coba lagi ya!")

        jumlah = self.soal_salah.ukuran()
        if jumlah > 0:
            if messagebox.askyesno("Latihan Ulang",
                                   f"Ada {jumlah} soal yang masih salah.\nMau latihan ulang?"):
                self.mode_latihan_ulang()

        self.tampilkan_rekap()
        if messagebox.askyesno("Main Lagi", "Mau bermain lagi?"):
            self.tampilkan_layar_awal()
        else:
            self.root.destroy()

    def mode_latihan_ulang(self):
        """Ambil soal salah satu per satu (Stack), ulangi sampai benar."""
        while not self.soal_salah.is_empty():
            soal = self.soal_salah.pop()
            percobaan = 0
            benar = False
            while not benar:
                benar = self.tampilkan_soal(soal, None, catat=False)
                percobaan += 1
                if benar:
                    messagebox.showinfo("Betul!", "Hebat, jawabanmu sudah benar!")
                elif percobaan >= 3:
                    messagebox.showinfo("Ayo belajar", f"Jawaban yang benar: {soal.get_jawaban()}")
                    break
                else:
                    messagebox.showinfo("Coba lagi", "Belum tepat, ayo coba sekali lagi!")

    def tampilkan_rekap(self):
        baris = []
        total_benar = 0
        total_salah = 0
        for jenis, (benar, salah) in self.rekap.items():
            baris.append(f"{NAMA_OPERASI[jenis]}: benar {benar}, salah {salah}")
            total_benar += benar
            total_salah += salah

        total = total_benar + total_salah
        if total > 0:
            persen = round(total_benar / total * 100)
        else:
            persen = 0
        baris.append("")
        baris.append(f"Total: benar {total_benar}, salah {total_salah} ({persen}% benar)")
        messagebox.showinfo("Rekap Hasil", "\n".join(baris))


if __name__ == "__main__":
    root = tk.Tk()
    app = AplikasiGame(root)
    root.mainloop()
