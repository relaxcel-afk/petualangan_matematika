"""
struktur_data.py
Modul 7 - Struktur Data: Stack dan Queue (berbasis array/list).

Uji lewat terminal:  python struktur_data.py
"""


class Stack:
    """Tumpukan (LIFO).
    Dipakai untuk: inventory potion dan soal yang dijawab salah (latihan ulang).
    """

    def __init__(self, kapasitas=50):
        self.__kapasitas = kapasitas
        self.__data = [None] * kapasitas   # array penampung
        self.__top = -1                    # penunjuk elemen teratas

    def is_empty(self):
        return self.__top == -1

    def is_full(self):
        return self.__top == self.__kapasitas - 1

    def push(self, item):
        """Tambahkan item di atas stack. Kembalikan False jika stack penuh."""
        if self.is_full():
            return False
        self.__top += 1
        self.__data[self.__top] = item
        return True

    def pop(self):
        """Ambil dan hapus item teratas. Kembalikan None jika kosong."""
        if self.is_empty():
            return None
        item = self.__data[self.__top]
        self.__data[self.__top] = None
        self.__top -= 1
        return item

    def peek(self):
        """Lihat item teratas tanpa menghapusnya (None jika kosong)."""
        if self.is_empty():
            return None
        return self.__data[self.__top]

    def ukuran(self):
        return self.__top + 1


class Queue:
    """Antrean (FIFO) berbentuk circular queue.
    Dipakai untuk: urutan giliran (pahlawan, monster, pahlawan, ...).
    """

    def __init__(self, kapasitas=10):
        self.__kapasitas = kapasitas
        self.__data = [None] * kapasitas
        self.__depan = 0       # indeks elemen paling depan
        self.__belakang = -1   # indeks elemen paling belakang
        self.__jumlah = 0      # banyak elemen saat ini

    def is_empty(self):
        return self.__jumlah == 0

    def is_full(self):
        return self.__jumlah == self.__kapasitas

    def enqueue(self, item):
        """Masukkan item di belakang antrean. Kembalikan False jika penuh."""
        if self.is_full():
            return False
        self.__belakang = (self.__belakang + 1) % self.__kapasitas
        self.__data[self.__belakang] = item
        self.__jumlah += 1
        return True

    def dequeue(self):
        """Ambil dan hapus item paling depan. Kembalikan None jika kosong."""
        if self.is_empty():
            return None
        item = self.__data[self.__depan]
        self.__data[self.__depan] = None
        self.__depan = (self.__depan + 1) % self.__kapasitas
        self.__jumlah -= 1
        return item

    def peek_depan(self):
        """Lihat item paling depan tanpa menghapusnya (None jika kosong)."""
        if self.is_empty():
            return None
        return self.__data[self.__depan]

    def ukuran(self):
        return self.__jumlah


if __name__ == "__main__":
    # ----- uji Stack -----
    s = Stack(3)
    print("Stack kosong?", s.is_empty())              # True
    s.push("potion 1")
    s.push("potion 2")
    s.push("potion 3")
    print("Stack penuh?", s.is_full())                # True
    print("Push saat penuh:", s.push("potion 4"))     # False
    print("Peek:", s.peek())                          # potion 3
    print("Pop :", s.pop(), "| ukuran:", s.ukuran())  # potion 3 | 2
    s.pop()
    s.pop()
    print("Pop saat kosong:", s.pop())                # None

    # ----- uji Queue (circular) -----
    q = Queue(3)
    q.enqueue("pahlawan")
    q.enqueue("monster")
    print("Depan:", q.peek_depan())                   # pahlawan
    print("Dequeue:", q.dequeue())                    # pahlawan
    q.enqueue("pahlawan")                             # indeks berputar (circular)
    q.enqueue("monster 2")
    print("Queue penuh?", q.is_full())                # True
    while not q.is_empty():
        print("Keluar:", q.dequeue())                 # monster, pahlawan, monster 2
    print("Dequeue saat kosong:", q.dequeue())        # None
