from database import ambil_semua_jadwal, hapus_jadwal
from fitur.cari_waktu_kosong import HARI


def tampilkan_jadwal():

    data = ambil_semua_jadwal()

    if not data:
        print("Belum ada jadwal sibuk.")
        return

    for nama, daftar in data.items():

        print(f"\nJadwal sibuk {nama}:")

        daftar_urut = sorted(
            daftar,
            key = lambda x: (HARI.index(x["hari"]), x["mulai"])
        )

        for jadwal in daftar_urut:
            print(
                f"ID: {jadwal['id']} | "
                f"{jadwal['hari']} | "
                f"{jadwal['mulai']} - "
                f"{jadwal['selesai']}"
            )


def hapus_jadwal_sibuk(jadwal_id):
    if hapus_jadwal(jadwal_id):
        print("Jadwal berhasil dihapus.")
    else:
        print("ID jadwal tidak ditemukan.")


def ambil_jadwal_kelompok(kelompok):
    """Data jadwal untuk API (berbeda dari tampilan terminal di atas)."""
    return ambil_semua_jadwal(kelompok)
