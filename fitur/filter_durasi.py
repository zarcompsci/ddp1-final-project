from datetime import datetime, timedelta
from fitur.jadwal_sibuk import ambil_semua_jadwal


def cari_waktu_kosong(
    hari,
    durasi,
    jam_awal="08:00",
    jam_akhir="18:00",
    peserta=None
):

    data = ambil_semua_jadwal()

    if peserta is None:
        peserta = list(data.keys())

    # Memastikan seluruh peserta memiliki data nama
    for nama in peserta:
        if nama not in data:
            data[nama] = []

    durasi_menit = durasi * 60

    awal = datetime.strptime(jam_awal, "%H:%M")
    akhir = datetime.strptime(jam_akhir, "%H:%M")

    if durasi <= 0 or awal >= akhir:
        print("Durasi atau rentang waktu tidak valid.")
        return []

    hasil = []
    waktu_sekarang = awal

    while (
        waktu_sekarang + timedelta(minutes=durasi_menit)
        <= akhir
    ):

        waktu_selesai = waktu_sekarang + timedelta(
            minutes=durasi_menit
        )

        tersedia = True

        # Periksa jadwal setiap peserta
        for nama in peserta:

            for jadwal in data[nama]:

                if jadwal["hari"] != hari:
                    continue

                mulai_sibuk = datetime.strptime(
                    jadwal["mulai"], "%H:%M"
                )

                selesai_sibuk = datetime.strptime(
                    jadwal["selesai"], "%H:%M"
                )

                # Periksa benturan waktu
                if (
                    waktu_sekarang < selesai_sibuk
                    and waktu_selesai > mulai_sibuk
                ):
                    tersedia = False
                    break

            if not tersedia:
                break

        if tersedia:
            hasil.append((
                waktu_sekarang.strftime("%H:%M"),
                waktu_selesai.strftime("%H:%M")
            ))

        # Interval pencarian setiap 30 menit
        waktu_sekarang += timedelta(minutes=30)

    return hasil


def saring_durasi(daftar_slot, durasi_minimal):
    """Filter yang digunakan website: hanya slot dengan durasi cukup."""
    return [s for s in daftar_slot if s["durasi_menit"] >= durasi_minimal]
