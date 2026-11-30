"""
karakter.py
Modul 5-6 - OOP: class, constructor, inheritance, abstract class,
polymorphism, encapsulation (atribut private + getter/setter).

Aturan damage:
    Serang biasa   : benar -> damage normal      | salah -> damage setengah
    Serang critical: benar -> damage x 2.5       | salah -> meleset (0)
    Reduksi        : benar -> damage diterima x 0.5 | salah -> damage penuh
    Blokir         : benar -> damage diterima 0      | salah -> damage penuh
"""

from abc import ABC, abstractmethod

from struktur_data import Stack


class Karakter(ABC):
    """Class abstract untuk semua karakter di dalam game."""

    def __init__(self, nama, hp, damage):
        self.__nama = nama
        self.__hp_maks = hp
        self.__hp = hp
        self.__damage = damage

    # ----- getter / setter (encapsulation) -----
    def get_nama(self):
        return self.__nama

    def get_hp(self):
        return self.__hp

    def get_hp_maks(self):
        return self.__hp_maks

    def get_damage(self):
        return self.__damage

    def set_hp(self, hp):
        """Atur HP, dibatasi antara 0 dan HP maksimum."""
        self.__hp = max(0, min(hp, self.__hp_maks))

    def is_hidup(self):
        return self.__hp > 0

    def terima_damage(self, jumlah, faktor=1.0):
        """Kurangi HP sebesar jumlah x faktor (0.5 = reduksi, 0 = blokir).
        Kembalikan damage yang benar-benar diterima."""
        diterima = int(round(jumlah * faktor))
        hp_sebelum = self.__hp
        self.set_hp(hp_sebelum - diterima)
        return hp_sebelum - self.__hp

    @abstractmethod
    def serang(self, target, pengali=1.0, faktor=1.0):
        """Serang target dengan damage dikali pengali.
        faktor = pengurang damage yang diterima target (hasil bertahan).
        Kembalikan damage yang diberikan."""


class Pahlawan(Karakter):
    """Karakter yang dimainkan anak."""

    HEAL_POTION = 30   # HP yang dipulihkan satu potion

    def __init__(self, nama, hp=100, damage=10):
        super().__init__(nama, hp, damage)
        self.__inventory = Stack()   # tumpukan potion

    def serang(self, target, pengali=1.0, faktor=1.0):
        damage = int(round(self.get_damage() * pengali))
        return target.terima_damage(damage, faktor)

    def tambah_potion(self):
        return self.__inventory.push("potion")

    def pakai_potion(self):
        """Pakai potion teratas lalu pulihkan HP.
        True jika berhasil, False jika inventory kosong."""
        if self.__inventory.pop() is None:
            return False
        self.set_hp(self.get_hp() + self.HEAL_POTION)
        return True

    def jumlah_potion(self):
        return self.__inventory.ukuran()


class Monster(Karakter):
    """Class dasar monster."""

    def serang(self, target, pengali=1.0, faktor=1.0):
        # faktor reduksi/blokir ditentukan dari jawaban pemain saat bertahan
        damage = int(round(self.get_damage() * pengali))
        return target.terima_damage(damage, faktor)


class Goblin(Monster):
    """Monster lemah."""

    def __init__(self):
        super().__init__("Goblin", hp=40, damage=8)


class Naga(Monster):
    """Monster kuat."""

    def __init__(self):
        super().__init__("Naga", hp=80, damage=15)


if __name__ == "__main__":
    hero = Pahlawan("Budi")
    goblin = Goblin()

    print("Serang biasa  :", hero.serang(goblin), "| HP goblin:", goblin.get_hp())        # 10 | 30
    print("Serang crit   :", hero.serang(goblin, 2.5), "| HP goblin:", goblin.get_hp())  # 25 | 5
    print("Goblin vs reduksi:", goblin.serang(hero, faktor=0.5), "| HP hero:", hero.get_hp())  # 4 | 96
    print("Goblin vs blokir :", goblin.serang(hero, faktor=0.0), "| HP hero:", hero.get_hp())  # 0 | 96
    print("Goblin vs penuh  :", goblin.serang(hero), "| HP hero:", hero.get_hp())         # 8 | 88

    print("Pakai potion (kosong):", hero.pakai_potion())                                   # False
    hero.tambah_potion()
    print("Potion:", hero.jumlah_potion())                                                 # 1
    print("Pakai potion:", hero.pakai_potion(), "| HP hero:", hero.get_hp())               # True | 100 (maks)
    hero.serang(goblin)
    print("Goblin hidup?", goblin.is_hidup())                                              # False
