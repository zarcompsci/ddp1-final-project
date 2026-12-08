from datetime import datetime

from flask import Flask, jsonify, request

import database
from fitur.cari_waktu_kosong import HARI, to_hours, to_minutes, cari_waktu_kosong
from fitur.jadwal_optimal import cari_jadwal_optimal

app = Flask(__name__, static_folder="static")
database.init_db()


def validasi_blok(hari, mulai, selesai):
    """Validasi yang sama seperti input_jadwal.py. Mengembalikan pesan error atau None."""
    if hari not in HARI:
        return "Hari tidak valid."
    try:
        jam_mulai = datetime.strptime(mulai, "%H:%M")
        jam_selesai = datetime.strptime(selesai, "%H:%M")
    except (ValueError, TypeError):
        return "Format jam harus HH:MM."
    if jam_mulai >= jam_selesai:
        return "Jam selesai harus lebih besar dari jam mulai."
    return None


def siapkan_jadwal(data, peserta, jeda, makan_siang):
    """Memperluas jam sibuk dengan jeda, dan menambah jam makan siang jika diminta."""
    hasil = {}
    for nama in peserta:
        daftar = [{
            "hari": k["hari"],
            "mulai": to_hours(max(0, to_minutes(k["mulai"]) - jeda)),
            "selesai": to_hours(min(1439, to_minutes(k["selesai"]) + jeda)),
        } for k in data.get(nama, [])]
        if makan_siang:
            daftar += [{"hari": h, "mulai": "12:00", "selesai": "13:00"} for h in HARI]
        hasil[nama] = daftar
    return hasil


def hari_boleh(hari, filter_hari):
    urutan = HARI.index(hari)
    return filter_hari == "semua" or (filter_hari == "kerja" and urutan < 5) or (filter_hari == "akhir" and urutan >= 5)


def ke_slot(hari, mulai, selesai, hadir, absen):
    return {"hari": hari, "mulai": to_minutes(mulai), "selesai": to_minutes(selesai), "hadir": hadir, "absen": absen}


@app.get("/")
def index():
    return app.send_static_file("index.html")


@app.get("/api/state")
def state():
    kelompok = {}
    for nama in database.daftar_kelompok():
        daftar = []
        for orang, blok in database.ambil_semua_jadwal(nama).items():
            for b in blok:
                daftar.append({"id": b["id"], "nama": orang, "hari": b["hari"], "mulai": b["mulai"], "selesai": b["selesai"]})
        kelompok[nama] = {"jadwal": daftar, "terpilih": database.ambil_pilihan(nama)}
    return jsonify({"kelompok": kelompok})


@app.post("/api/orang")
def simpan_orang():
    d = request.get_json(silent=True) or {}
    kelompok, nama, blok = d.get("kelompok", "").strip(), d.get("nama", "").strip(), d.get("jadwal", [])
    if not kelompok or not nama:
        return jsonify({"error": "Nama tidak boleh kosong."}), 400
    for b in blok:
        pesan = validasi_blok(b.get("hari"), b.get("mulai"), b.get("selesai"))
        if pesan:
            return jsonify({"error": pesan}), 400
    database.ganti_jadwal_orang(kelompok, nama, blok)
    return jsonify({"ok": True})


@app.post("/api/pilihan")
def simpan_pilihan():
    d = request.get_json(silent=True) or {}
    database.simpan_pilihan(d.get("kelompok", ""), d.get("pilihan"))
    return jsonify({"ok": True})


@app.post("/api/kelompok")
def buat_kelompok():
    d = request.get_json(silent=True) or {}
    nama = d.get("nama", "").strip()
    if not nama:
        return jsonify({"error": "Isi nama jadwal dulu."}), 400
    database.buat_kelompok(nama, d.get("salin_dari"))
    return jsonify({"ok": True})


@app.post("/api/kelompok/hapus")
def hapus_kelompok():
    d = request.get_json(silent=True) or {}
    if len(database.daftar_kelompok()) > 1:
        database.hapus_kelompok(d.get("nama", ""))
    return jsonify({"ok": True})


@app.post("/api/hasil")
def hasil():
    d = request.get_json(silent=True) or {}
    awal, akhir = d.get("awal", "08:00"), d.get("akhir", "22:00")
    if to_minutes(awal) >= to_minutes(akhir):
        return jsonify({"penuh": [], "sisa": []})

    durasi = max(30, int(float(d.get("durasi", 1)) * 60))
    filter_hari = d.get("filter_hari", "semua")
    data = database.ambil_semua_jadwal(d.get("kelompok", database.KELOMPOK_DEFAULT))
    aktif = [n for n in data if n in d.get("peserta", [])]
    jadwal = siapkan_jadwal(data, aktif, int(d.get("jeda", 0)), bool(d.get("makan")))

    # Waktu kosong yang sama untuk SEMUA peserta
    penuh = [
        ke_slot(s["hari"], s["mulai"], s["selesai"], aktif, [])
        for s in cari_waktu_kosong(jadwal, awal, akhir, durasi)
        if hari_boleh(s["hari"], filter_hari)
    ]

    # Slot dengan peserta hadir terbanyak (sebagian orang berhalangan)
    sisa = [
        ke_slot(s["hari"], s["mulai"], s["selesai"], s["hadir"], s["berhalangan"])
        for s in cari_jadwal_optimal(
            jadwal,
            durasi,
            d.get("wajib", []),
            to_minutes(awal),
            to_minutes(akhir),
            hanya_terbaik=False,
        )
        if s["berhalangan"] and hari_boleh(s["hari"], filter_hari)
    ][:6]

    return jsonify({"penuh": penuh, "sisa": sisa})


if __name__ == "__main__":
    app.run(debug=True, port=5001)
