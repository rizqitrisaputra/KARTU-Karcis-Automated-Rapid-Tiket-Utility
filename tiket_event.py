"""
Modul Tiket Event (Anggota 1)
Menerapkan:
- Encapsulation: Private attributes (__nama_event, __harga_dasar, __kapasitas_kursi) & @property/@setter
- Abstraction: Abstract Base Class (ABC) & @abstractmethod (Pertemuan 6)
- Inheritance: Superclass TiketEvent & Subclass TiketReguler, TiketVIP dengan super().__init__() (Pertemuan 4)
- Polymorphism: Method Overriding hitung_harga() & Default Parameter (Pertemuan 5)
- Collection (Tuple): Data kategori & lokasi bersifat tetap/immutable (Pertemuan 9)
"""

from abc import ABC, abstractmethod


class TiketEvent(ABC):
    """Abstract Base Class untuk merepresentasikan tiket sebuah event."""

    # Tuple (immutable) untuk daftar kategori tiket yang valid (Pertemuan 9)
    KATEGORI_VALID = ("Reguler", "VIP")

    def __init__(self, nama_event, harga_dasar, kapasitas_kursi,
                 lokasi=("Main Hall Informatika", "Zona A")):
        if not nama_event or not str(nama_event).strip():
            raise ValueError("Nama event tidak boleh kosong!")
        if harga_dasar < 0 or kapasitas_kursi < 0:
            raise ValueError("Harga dasar dan kapasitas kursi tidak boleh negatif!")

        self.__nama_event = str(nama_event).strip()
        self.__harga_dasar = harga_dasar
        self.__kapasitas_kursi = kapasitas_kursi
        # Tuple untuk menyimpan lokasi tetap (venue, zona) yang bersifat immutable
        self.__lokasi = tuple(lokasi)

    # --- ENCAPSULATION: @property & @setter (Pertemuan 3) ---
    @property
    def nama_event(self):
        return self.__nama_event

    @nama_event.setter
    def nama_event(self, nama_baru):
        if not nama_baru or not str(nama_baru).strip():
            raise ValueError("Nama event tidak boleh kosong!")
        self.__nama_event = str(nama_baru).strip()

    @property
    def harga_dasar(self):
        return self.__harga_dasar

    @harga_dasar.setter
    def harga_dasar(self, harga_baru):
        if harga_baru < 0:
            raise ValueError("Harga dasar tidak boleh negatif!")
        self.__harga_dasar = harga_baru

    @property
    def kapasitas_kursi(self):
        return self.__kapasitas_kursi

    @property
    def lokasi(self):
        return self.__lokasi

    # Method getter untuk kompatibilitas pemanggilan antar-class
    def get_harga_dasar(self):
        return self.__harga_dasar

    def get_kapasitas(self):
        return self.__kapasitas_kursi

    # Method dengan parameter default (Simulasi Overloading - Pertemuan 5)
    def kurangi_kursi(self, jumlah=1):
        """Mengurangi kapasitas kursi yang tersedia setelah divalidasi."""
        if jumlah <= 0:
            raise ValueError("Jumlah pengurangan kursi harus lebih dari 0!")
        if jumlah > self.__kapasitas_kursi:
            raise ValueError("Kapasitas kursi tidak mencukupi!")
        self.__kapasitas_kursi -= jumlah

    # --- ABSTRACTION: Method Abstract yang wajib di-override subclass (Pertemuan 6) ---
    @abstractmethod
    def hitung_harga(self):
        """Menghitung harga jual tiket sesuai jenis tiket (Wajib diimplementasikan subclass)."""
        pass

    def info_tiket(self):
        """Menampilkan informasi ringkas mengenai tiket event."""
        venue, zona = self.__lokasi
        return (
            f"{self.__nama_event} ({venue} - {zona}) | "
            f"Harga: Rp{self.hitung_harga():,.0f} | Sisa Kursi: {self.__kapasitas_kursi}"
        )


class TiketReguler(TiketEvent):
    """Subclass TiketReguler yang mewarisi TiketEvent (Inheritance - Pertemuan 4)."""

    def __init__(self, nama_event, harga_dasar, kapasitas_kursi,
                 lokasi=("Main Hall Informatika", "Zona Reguler")):
        # Memanggil constructor superclass dengan super() (Wajib - Pertemuan 4)
        super().__init__(nama_event, harga_dasar, kapasitas_kursi, lokasi)

    # Method Overriding (Polymorphism - Pertemuan 5)
    def hitung_harga(self):
        return self.harga_dasar

    def info_tiket(self):
        return f"[REGULER] {super().info_tiket()}"


class TiketVIP(TiketEvent):
    """Subclass TiketVIP yang mewarisi TiketEvent (Inheritance - Pertemuan 4)."""

    def __init__(self, nama_event, harga_dasar, kapasitas_kursi,
                 pajak_persen=0.10, biaya_fasilitas=50000,
                 lokasi=("Main Hall Informatika", "Zona VIP")):
        # Memanggil constructor superclass dengan super() (Wajib - Pertemuan 4)
        super().__init__(nama_event, harga_dasar, kapasitas_kursi, lokasi)
        self.__pajak_persen = pajak_persen
        self.__biaya_fasilitas = biaya_fasilitas

    @property
    def pajak_persen(self):
        return self.__pajak_persen

    @property
    def biaya_fasilitas(self):
        return self.__biaya_fasilitas

    # Method Overriding (Polymorphism - Pertemuan 5)
    def hitung_harga(self):
        pajak = self.harga_dasar * self.__pajak_persen
        return self.harga_dasar + pajak + self.__biaya_fasilitas

    def info_tiket(self):
        return f"[VIP] {super().info_tiket()}"
