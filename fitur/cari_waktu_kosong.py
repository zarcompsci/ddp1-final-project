"""Mencari irisan waktu kosong semua anggota, per hari."""

HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]


def to_minutes(hours):
    h, m = map(int, hours.split(":"))
    if not (0 <= h <= 24 and 0 <= m <= 59 and (h != 24 or m == 0)):
        raise ValueError("Format jam tidak valid")
    return h * 60 + m


def to_hours(minutes):
    return f"{minutes // 60:02d}:{minutes % 60:02d}"


def cari_waktu_kosong(jadwal_anggota, jam_awal="08:00", jam_akhir="22:00", durasi_minimal=0):
    """Hasil: [{hari, mulai, selesai, durasi_menit}, ...].

    Kalau 3 anggota tersedia 11:00-13:00, hasilnya satu slot utuh,
    bukan pecahan setiap 30 menit.
    """
    if not jadwal_anggota:
        return []

    awal = to_minutes(jam_awal)
    akhir = to_minutes(jam_akhir)
    if awal >= akhir:
        return []

    hasil = []
    for hari in HARI:
        jadwal_sibuk = []
        for kegiatan_list in jadwal_anggota.values():
            for kegiatan in kegiatan_list:
                if kegiatan["hari"] != hari:
                    continue
                mulai = max(awal, to_minutes(kegiatan["mulai"]))
                selesai = min(akhir, to_minutes(kegiatan["selesai"]))
                if mulai < selesai:
                    jadwal_sibuk.append((mulai, selesai))

        jadwal_sibuk.sort()
        posisi = awal
        for mulai, selesai in jadwal_sibuk:
            if posisi < mulai:
                hasil.append({
                    "hari": hari,
                    "mulai": to_hours(posisi),
                    "selesai": to_hours(mulai),
                    "durasi_menit": mulai - posisi,
                })
            posisi = max(posisi, selesai)  # Tangani jadwal sibuk yang tumpang tindih

        if posisi < akhir:
            hasil.append({
                "hari": hari,
                "mulai": to_hours(posisi),
                "selesai": to_hours(akhir),
                "durasi_menit": akhir - posisi,
            })

    return [slot for slot in hasil if slot["durasi_menit"] >= durasi_minimal]
