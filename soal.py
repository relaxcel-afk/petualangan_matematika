
import random
from abc import ABC, abstractmethod

LEVEL_MUDAH = "mudah"    
LEVEL_SEDANG = "sedang"  
LEVEL_SULIT = "sulit"    


class Soal(ABC):

    def __init__(self, level):
        self.__level = level
        self.__pertanyaan = ""
        self.__jawaban = 0

    # ----- getter -----
    def get_level(self):
        return self.__level

    def get_pertanyaan(self):
        return self.__pertanyaan

    def get_jawaban(self):
        return self.__jawaban

    def _isi_soal(self, pertanyaan, jawaban):
        self.__pertanyaan = pertanyaan
        self.__jawaban = jawaban

    def periksa_jawaban(self, jawaban_pemain):
        try:
            return int(jawaban_pemain) == self.__jawaban
        except (ValueError, TypeError):
            return False   # bukan angka -> dianggap salah

    @abstractmethod
    def buat_soal(self):
        pass


class SoalTambah(Soal):

    def buat_soal(self):
        match self.get_level():
            case "mudah":
                batas = 10
            case "sedang":
                batas = 100
            case _:
                batas = 1000
        a = random.randint(1, batas - 1)
        b = random.randint(1, batas - a)     
        self._isi_soal(f"{a} + {b} = ?", a + b)

class SoalKurang(Soal):

    def buat_soal(self):
        match self.get_level():
            case "mudah":
                batas = 10
            case "sedang":
                batas = 100
            case _:
                batas = 1000
        a = random.randint(2, batas)
        b = random.randint(1, a)            
        match self.get_level():
            case "mudah":
                batas = 10
            case "sedang":
                batas = 100
            case _:
                batas = 1000
        self._isi_soal(f"{a} - {b}= ?", a - b)


class SoalKali(Soal):

    def buat_soal(self):
        match self.get_level():
            case "mudah":
                a = random.randint(1, 10)
                b = random.randint(1, 10)
            case "sedang":
                a = random.randint(10, 99)   
                b = random.randint(2, 9)    
            case _:
                a = random.randint(10, 99)  
                b = random.randint(10, 99)  
        self._isi_soal(f"{a} x {b} = ?", a * b)


class SoalBagi(Soal):

    def buat_soal(self):
        match self.get_level():
            case "mudah":
                pembagi = random.randint(2, 10)
                hasil = random.randint(1, 10)
            case "sedang":                   
                pembagi = random.randint(2, 9)
                hasil = random.randint(-(-10 ), 99 )
            case _:                          
                pembagi = random.randint(2, 99)
                hasil = random.randint(-(-100 // pembagi), 999 // pembagi)
        a = pembagi * hasil
        self._isi_soal(f"{a} : {pembagi} = ?", hasil)


if __name__ == "__main__":
    daftar_level = [LEVEL_MUDAH, LEVEL_SEDANG, LEVEL_SULIT]
    daftar_kelas = [SoalTambah, SoalKurang, SoalKali, SoalBagi]

    for kelas in daftar_kelas:
        for level in daftar_level:
            print(f"--- {kelas.__name__} | level {level} ---")
            for _ in range(10):
                soal = kelas(level)          
                soal.buat_soal()
                print(f"  {soal.get_pertanyaan():<18} jawaban: {soal.get_jawaban()}")
                assert soal.periksa_jawaban(str(soal.get_jawaban()))
                assert soal.get_jawaban() >= 0

    uji = SoalTambah(LEVEL_MUDAH)
    uji.buat_soal()
    print("Input 'abc' dianggap benar?", uji.periksa_jawaban("abc"))   
