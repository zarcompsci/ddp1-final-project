HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]

def to_minutes(hours):
    h, m = map(int, hours.split(":"))
    return h * 60 + m

def to_hours(minutes):
    return f"{minutes // 60:02d}:{minutes % 60:02d}"

def cari_waktu_kosong(jadwal_anggota, jam_awal="08:00", jam_akhir="22:00", durasi_minimal=0):
    if not jadwal_anggota:
        return []

    batas_awal = to_minutes(jam_awal)
    batas_akhir = to_minutes(jam_akhir)
    if batas_awal >= batas_akhir:
        return []

    hasil = []

    for hari in HARI:
        jadwal_sibuk = []

        for kegiatan_list in jadwal_anggota.values():
            for kegiatan in kegiatan_list:
                if kegiatan["hari"] == hari:
                    mulai = to_minutes(kegiatan["mulai"])
                    selesai = to_minutes(kegiatan["selesai"])
                    jadwal_sibuk.append((mulai, selesai))

        jadwal_sibuk.sort()
        posisi = batas_awal

        for mulai, selesai in jadwal_sibuk:
            mulai = max(mulai, batas_awal)
            selesai = min(selesai, batas_akhir)

            if mulai >= selesai:
                continue

            if posisi < mulai:
                durasi = mulai - posisi
                if durasi >= durasi_minimal:
                    hasil.append({
                        "hari": hari,
                        "mulai": to_hours(posisi),
                        "selesai": to_hours(mulai),
                        "durasi_menit": durasi,
                    })

            posisi = max(posisi, selesai)

        if posisi < batas_akhir:
            durasi = batas_akhir - posisi
            if durasi >= durasi_minimal:
                hasil.append({
                    "hari": hari,
                    "mulai": to_hours(posisi),
                    "selesai": to_hours(batas_akhir),
                    "durasi_menit": durasi,
                })

    return hasil