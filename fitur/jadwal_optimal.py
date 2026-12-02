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
        # ngumpulin jadwal sibuk per anggota di hari ini (dlm menit)
        sibuk_per_anggota = {nama: [] for nama in semua_anggota}
        titik_waktu = {BATAS_AWAL, BATAS_AKHIR}

        for nama, kegiatan_list in jadwal_anggota.items():
            for kegiatan in kegiatan_list:
                if kegiatan["hari"] == hari:
                    mulai = max(to_minutes(kegiatan["mulai"]), BATAS_AWAL)
                    selesai = min(to_minutes(kegiatan["selesai"]), BATAS_AKHIR)
                    if mulai < selesai:
                        sibuk_per_anggota[nama].append((mulai, selesai))
                        titik_waktu.add(mulai)
                        titik_waktu.add(selesai)

        titik_urut = sorted(titik_waktu)

        # siapa aja yg hadir & berhalangan di tiap interval
        slot_hari_ini = []
        for i in range(len(titik_urut) - 1):
            awal = titik_urut[i]
            akhir = titik_urut[i + 1]

            berhalangan = []
            for nama in semua_anggota:
                # anggota sibuk jika ada jadwal yg overlap
                ada_bentrok = any(
                    mulai < akhir and selesai > awal
                    for mulai, selesai in sibuk_per_anggota[nama]
                )
                if ada_bentrok:
                    berhalangan.append(nama)

            hadir = [nama for nama in semua_anggota if nama not in berhalangan]

            if(
                slot_hari_ini
                and slot_hari_ini[-1]["akhir_menit"] == awal
                and slot_hari_ini[-1]["berhalangan"] == berhalangan
            ):
                slot_hari_ini[-1]["akhir_menit"] = akhir
            else:
                slot_hari_ini.append({
                    "hari": hari,
                    "awal_menit": awal,
                    "akhir_menit": akhir,
                    "hadir": hadir,
                    "berhalangan": berhalangan,
                })

        for slot in slot_hari_ini:
            durasi = slot["akhir_menit"] - slot["awal_menit"]
            if durasi >= durasi_minimal:
                semua_slot.append({
                    "hari": slot["hari"],
                    "mulai": to_hours(slot["awal_menit"]),
                    "selesai": to_hours(slot["akhir_menit"]),
                    "durasi_menit": durasi,
                    "jumlah_hadir": len(slot["hadir"]),
                    "total_anggota": len(semua_anggota),
                    "hadir": slot["hadir"],
                    "berhalangan": slot["berhalangan"],
                })

    if not semua_slot:
        return []

    # Ambil hanya slot dengan jumlah anggota hadir terbanyak
    max_hadir = max(slot["jumlah_hadir"] for slot in semua_slot)
    return [slot for slot in semua_slot if slot["jumlah_hadir"] == max_hadir]