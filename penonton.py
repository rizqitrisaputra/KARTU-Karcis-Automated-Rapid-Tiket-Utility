"""
Modul Penonton (Anggota 2)
Menerapkan:
- Encapsulation: Private attributes (__nama, __email, __riwayat_pembelian, __akun_valid) & @property/@setter (Pertemuan 3)
- Collection (List): Menyimpan riwayat kode e-ticket yang dibeli penonton secara berurutan (Pertemuan 9)
- Custom Exception: PenontonTidakValidError yang mewarisi Exception (Pertemuan 10)
"""


class PenontonTidakValidError(Exception):
    """Exception khusus ketika data atau status akun penonton tidak valid."""
    pass


class Penonton:
    """Class yang merepresentasikan data pembeli/penonton event."""

    def __init__(self, nama, email, akun_valid=True):
        self.__nama = str(nama).strip()
        self.__email = str(email).strip()
        self.__riwayat_pembelian = []  # List untuk menyimpan urutan riwayat tiket (Pertemuan 9)
        self.__akun_valid = bool(akun_valid)

    # --- ENCAPSULATION: @property & @setter dengan validasi (Pertemuan 3) ---
    @property
    def nama(self):
        return self.__nama

    @nama.setter
    def nama(self, nama_baru):
        nama_bersih = str(nama_baru).strip()
        if not nama_bersih:
            raise PenontonTidakValidError("Nama penonton tidak boleh kosong!")
        self.__nama = nama_bersih

    @property
    def email(self):
        return self.__email

    @email.setter
    def email(self, email_baru):
        email_bersih = str(email_baru).strip()
        if not email_bersih or "@" not in email_bersih or "." not in email_bersih.split("@")[-1]:
            raise PenontonTidakValidError("Format email tidak valid!")
        self.__email = email_bersih

    @property
    def akun_valid(self):
        return self.__akun_valid

    @akun_valid.setter
    def akun_valid(self, status):
        self.__akun_valid = bool(status)

    @property
    def riwayat_pembelian(self):
        return list(self.__riwayat_pembelian)

    # --- EXCEPTION HANDLING: Validasi bisnis dengan raise Custom Exception (Pertemuan 10) ---
    def validasi_akun(self):
        """Memvalidasi status akun, nama, dan format email penonton."""
        if not self.__akun_valid:
            raise PenontonTidakValidError("Akun penonton tidak terdaftar atau diblokir!")
        if not self.__nama or "@" not in self.__email:
            raise PenontonTidakValidError("Data nama atau format email tidak valid!")
        return True

    # --- GETTER & METHOD COLLECTION (Kompatibilitas & Iterasi - Pertemuan 9) ---
    def get_nama(self):
        return self.__nama

    def get_email(self):
        return self.__email

    def tambah_riwayat(self, kode_tiket):
        """Menambahkan kode tiket ke dalam List riwayat pembelian."""
        if not kode_tiket or not str(kode_tiket).strip():
            raise ValueError("Kode tiket tidak boleh kosong!")
        self.__riwayat_pembelian.append(str(kode_tiket).strip())

    def get_riwayat(self):
        return self.__riwayat_pembelian
