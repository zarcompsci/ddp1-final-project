HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]

def to_minutes(hours):
    h, m = map(int, hours.split(":"))
    return h * 60 + m

def to_hours(minutes):
    return f"{minutes // 60:02d}:{minutes % 60:02d}"

def cari_waktu_kosong(jadwal_anggota):
    if not jadwal_anggota:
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
        posisi = to_minutes("08:00")
        batas_akhir = to_minutes("22:00")

        for mulai, selesai in jadwal_sibuk:
            mulai = max(mulai, to_minutes("08:00"))
            selesai = min(selesai, batas_akhir)

            if mulai >= selesai:
                continue

            if posisi < mulai:
                hasil.append({
                    "hari": hari,
                    "mulai": to_hours(posisi),
                    "selesai": to_hours(mulai),
                    "durasi_menit": mulai - posisi
                })

            posisi = max(posisi, selesai)

        if posisi < batas_akhir:
            hasil.append({
                "hari": hari,
                "mulai": to_hours(posisi),
                "selesai": to_hours(batas_akhir),
                "durasi_menit": batas_akhir - posisi
            })

    return hasil