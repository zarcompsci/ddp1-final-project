from fitur.cari_waktu_kosong import HARI, to_minutes, to_hours

BATAS_AWAL = to_minutes("08:00")
BATAS_AKHIR = to_minutes("22:00")

def cari_jadwal_optimal(jadwal_anggota, durasi_minimal = 60):

    """
    Mencari slot waktu dengan jumlah anggota hadir terbanyak
    dan siapa saja yang berhalangan
    """

    if not jadwal_anggota:
        return []

    semua_anggota = list(jadwal_anggota.keys())
    semua_slot = []

    for hari in HARI:
        sibuk_per_anggota = {nama: [] for nama in semua_anggota}
        titik_waktu = {BATAS_AWAL, BATAS_AKHIR}