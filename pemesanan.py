"""
Modul Pemesanan (Anggota 3)
Menerapkan:
- Encapsulation: Private attributes (__penonton, __tiket, __jumlah, __total_harga) & @property/@setter (Pertemuan 3)
- Polymorphism (Dynamic Method Dispatch): Memanggil tiket.hitung_harga() sesuai tipe objek saat runtime (Pertemuan 5)
- Custom Exception: KursiHabisError & MelebihiBatasBeliError (Pertemuan 10)
- Relasi Antar-Class: Berinteraksi dengan objek Penonton dan TiketEvent (Pertemuan 11)
"""


class KursiHabisError(Exception):
    """Exception khusus ketika stok kapasitas kursi habis atau tidak mencukupi."""
    pass


class MelebihiBatasBeliError(Exception):
    """Exception khusus ketika jumlah pembelian melebihi batas maksimal transaksi."""
    pass


class Pemesanan:
    """Class yang menangani logika transaksi pemesanan tiket event."""

    BATAS_PEMBELIAN = 5

    def __init__(self, penonton, tiket, jumlah=1):
        self.__penonton = penonton
        self.__tiket = tiket
        self.__jumlah = jumlah
        self.__total_harga = 0

    # --- ENCAPSULATION: @property & @setter (Pertemuan 3) ---
    @property
    def penonton(self):
        return self.__penonton

    @property
    def tiket(self):
        return self.__tiket

    @property
    def jumlah(self):
        return self.__jumlah

    @jumlah.setter
    def jumlah(self, jumlah_baru):
        if jumlah_baru <= 0:
            raise ValueError("Jumlah tiket harus lebih dari 0!")
        if jumlah_baru > self.BATAS_PEMBELIAN:
            raise MelebihiBatasBeliError("Maksimal pembelian hanya 5 tiket!")
        self.__jumlah = jumlah_baru

    @property
    def total_harga(self):
        return self.__total_harga

    # --- LOGIKA BISNIS & EXCEPTION HANDLING (Pertemuan 10 & 11) ---
    def proses_pemesanan(self):
        """
        Memvalidasi akun penonton, jumlah pembelian, dan ketersediaan kursi,
        lalu menghitung total harga (Polymorphism) dan mengurangi kuota kursi.
        """
        # 1. Validasi akun penonton (memanggil method dari objek Penonton)
        self.__penonton.validasi_akun()

        # 2. Validasi jumlah pembelian
        if self.__jumlah <= 0:
            raise ValueError("Jumlah tiket harus lebih dari 0!")

        if self.__jumlah > self.BATAS_PEMBELIAN:
            raise MelebihiBatasBeliError("Maksimal pembelian hanya 5 tiket!")

        # 3. Validasi kapasitas kursi pada objek TiketEvent
        if self.__jumlah > self.__tiket.get_kapasitas():
            raise KursiHabisError("Stok kursi sudah habis atau tidak mencukupi!")

        # 4. Dynamic Method Dispatch (Polymorphism): hitung_harga() menyesuaikan Reguler/VIP
        harga_satuan = self.__tiket.hitung_harga()
        self.__total_harga = harga_satuan * self.__jumlah
        self.__tiket.kurangi_kursi(self.__jumlah)

        return self.__total_harga
