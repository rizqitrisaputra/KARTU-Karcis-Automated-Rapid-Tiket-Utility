"""
Modul Manifest Tiket / Laporan (Anggota 4)
Menerapkan:
- Encapsulation: Private attributes (__daftar_tiket, __data_tiket, __email_pembeli_unik) & @property (Pertemuan 3)
- Collection Framework Lengkap (Pertemuan 9):
  1. List (self.__daftar_tiket = []): Menyimpan urutan kode e-ticket yang terjual.
  2. Dictionary (self.__data_tiket = {}): Menyimpan detail tiket berbasis Key (kode) untuk pencarian cepat (.get()).
  3. Set (self.__email_pembeli_unik = set()): Menyimpan daftar email penonton unik tanpa duplikat (.add()).
  4. Iterasi Collection: Menggunakan for loop pada List, Set, dan Dictionary (.items()).
- Custom Exception: TiketTidakDitemukanError untuk pencarian kode tiket yang tidak terdaftar (Pertemuan 10)
"""


class TiketTidakDitemukanError(Exception):
    """Exception khusus ketika kode e-ticket tidak ditemukan di dalam manifest."""
    pass


class ManifestTiket:
    """Class untuk mengelola manifest/laporan seluruh tiket yang terjual beserta pencetakan struk."""

    def __init__(self):
        # 1. List: menyimpan urutan kode tiket (Pertemuan 9)
        self.__daftar_tiket = []
        # 2. Dictionary: menyimpan pasangan Key (kode) -> Value (detail tiket) (Pertemuan 9)
        self.__data_tiket = {}
        # 3. Set: menyimpan email pembeli unik agar bebas duplikat (Pertemuan 9)
        self.__email_pembeli_unik = set()

    # --- ENCAPSULATION: @property (Pertemuan 3) ---
    @property
    def daftar_tiket(self):
        return self.__daftar_tiket

    @property
    def data_tiket(self):
        return self.__data_tiket

    @property
    def email_pembeli_unik(self):
        return self.__email_pembeli_unik

    # --- OPERASI COLLECTION (List, Dict, Set - Pertemuan 9) ---
    def tambah_tiket(self, penonton, nama_event, jenis_tiket, jumlah):
        """Mencatat tiket baru ke dalam List, Dictionary, Set, dan riwayat Penonton."""
        if jumlah <= 0:
            raise ValueError("Jumlah tiket yang dicatat harus lebih dari 0!")

        kode_tiket = []
        for _ in range(jumlah):
            kode = f"TKT-{len(self.__daftar_tiket) + 1:04d}"
            data = {
                "kode": kode,
                "nama": penonton.get_nama(),
                "email": penonton.get_email(),
                "event": nama_event,
                "jenis": jenis_tiket
            }
            # Simpan ke List (urutan), Dictionary (key-value), dan Set (data unik)
            self.__daftar_tiket.append(kode)
            self.__data_tiket[kode] = data
            self.__email_pembeli_unik.add(penonton.get_email())

            # Catat juga ke riwayat milik objek Penonton (Relasi Antar-Objek)
            penonton.tambah_riwayat(kode)
            kode_tiket.append(kode)

        return kode_tiket

    def cari_tiket(self, kode):
        """
        Mencari detail tiket secara cepat berdasarkan Key (kode) menggunakan Dict .get().
        Melempar TiketTidakDitemukanError jika kode tidak ditemukan.
        """
        kode_bersih = str(kode).strip().upper()
        data = self.__data_tiket.get(kode_bersih)
        if data is None:
            raise TiketTidakDitemukanError(f"Tiket dengan kode '{kode_bersih}' tidak ditemukan!")
        return data

    def cetak_struk(self, penonton, nama_event, jenis_tiket,
                    jumlah, harga_satuan, total_harga, kode_tiket):
        """Mencetak struk pembelian beserta iterasi daftar kode E-Ticket."""
        print("\n================================")
        print("       STRUK PEMBELIAN TIKET")
        print("================================")
        print(f"Nama Pembeli : {penonton.get_nama()}")
        print(f"Email        : {penonton.get_email()}")
        print(f"Event        : {nama_event}")
        print(f"Jenis Tiket  : {jenis_tiket}")
        print(f"Jumlah       : {jumlah}")
        print(f"Harga Satuan : Rp{harga_satuan:,.0f}")
        print(f"Total Harga  : Rp{total_harga:,.0f}")
        print("\nKode E-Ticket:")
        for kode in kode_tiket:
            print(f"- {kode}")
        print("================================")
        print("   TERIMA KASIH TELAH MEMBELI")
        print("================================")
