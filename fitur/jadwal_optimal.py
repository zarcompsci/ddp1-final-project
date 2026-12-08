"""Alternatif waktu dengan jumlah peserta tersedia terbanyak."""
from fitur.cari_waktu_kosong import HARI, to_minutes, to_hours

BATAS_AWAL = to_minutes("08:00")
BATAS_AKHIR = to_minutes("22:00")


def cari_jadwal_optimal(jadwal_anggota, durasi_minimal=60, peserta_wajib=None,
                        batas_awal=BATAS_AWAL, batas_akhir=BATAS_AKHIR,
                        hari_diizinkan=None):
    if not jadwal_anggota or batas_awal >= batas_akhir:
        return []

    semua_anggota = list(jadwal_anggota)
    wajib = set(peserta_wajib or []) & set(semua_anggota)
    hari_diizinkan = set(hari_diizinkan or HARI)
    semua_slot = []

    for hari in HARI:
        if hari not in hari_diizinkan:
            continue
        sibuk_per_anggota = {nama: [] for nama in semua_anggota}
        titik_waktu = {batas_awal, batas_akhir}

        for nama, kegiatan_list in jadwal_anggota.items():
            for kegiatan in kegiatan_list:
                if kegiatan["hari"] != hari:
                    continue
                mulai = max(batas_awal, to_minutes(kegiatan["mulai"]))
                selesai = min(batas_akhir, to_minutes(kegiatan["selesai"]))
                if mulai < selesai:
                    sibuk_per_anggota[nama].append((mulai, selesai))
                    titik_waktu.update((mulai, selesai))

        titik_urut = sorted(titik_waktu)
        slot_hari_ini = []
        for i in range(len(titik_urut) - 1):
            awal, akhir = titik_urut[i], titik_urut[i + 1]
            berhalangan = [
                nama for nama in semua_anggota
                if any(mulai < akhir and selesai > awal
                       for mulai, selesai in sibuk_per_anggota[nama])
            ]
            hadir = [n for n in semua_anggota if n not in berhalangan]

            if slot_hari_ini and slot_hari_ini[-1]["akhir_menit"] == awal \
                    and slot_hari_ini[-1]["berhalangan"] == berhalangan:
                slot_hari_ini[-1]["akhir_menit"] = akhir
            else:
                slot_hari_ini.append({
                    "hari": hari, "awal_menit": awal, "akhir_menit": akhir,
                    "hadir": hadir, "berhalangan": berhalangan,
                })

        for slot in slot_hari_ini:
            durasi = slot["akhir_menit"] - slot["awal_menit"]
            if durasi < durasi_minimal:
                continue
            # Alternatif hanya kalau ada sebagian yang absen tetapi masih ada yang hadir.
            if not slot["berhalangan"] or not slot["hadir"]:
                continue
            if not wajib.issubset(slot["hadir"]):
                continue
            semua_slot.append({
                "hari": hari,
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
    max_hadir = max(slot["jumlah_hadir"] for slot in semua_slot)
    return [slot for slot in semua_slot if slot["jumlah_hadir"] == max_hadir]
