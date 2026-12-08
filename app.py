"""Website TemuWaktu: menghubungkan HTML/JavaScript dengan modul fitur Python."""
from flask import Flask, jsonify, request

import database
from fitur.cari_waktu_kosong import HARI, to_hours, to_minutes, cari_waktu_kosong
from fitur.filter_durasi import saring_durasi
from fitur.input_jadwal import validasi_blok
from fitur.jadwal_optimal import cari_jadwal_optimal
from fitur.jadwal_sibuk import ambil_jadwal_kelompok
from fitur.tampilkan_hasil import urutkan_hasil

app = Flask(__name__, static_folder="static")
database.init_db()


def siapkan_jadwal(data, peserta, jeda, makan_siang):
    """Tambah jeda di sekitar jadwal sibuk dan blok makan siang opsional."""
    hasil = {}
    for nama in peserta:
        daftar = [{
            "hari": k["hari"],
            "mulai": to_hours(max(0, to_minutes(k["mulai"]) - jeda)),
            "selesai": to_hours(min(1440, to_minutes(k["selesai"]) + jeda)),
        } for k in data.get(nama, [])]
        if makan_siang:
            daftar += [{"hari": h, "mulai": "12:00", "selesai": "13:00"} for h in HARI]
        hasil[nama] = daftar
    return hasil


def hari_boleh(hari, filter_hari):
    urutan = HARI.index(hari)
    return (filter_hari == "semua"
            or (filter_hari == "kerja" and urutan < 5)
            or (filter_hari == "akhir" and urutan >= 5))


def ke_slot(hari, mulai, selesai, hadir, absen):
    return {"hari": hari, "mulai": to_minutes(mulai),
            "selesai": to_minutes(selesai), "hadir": hadir, "absen": absen}


@app.get("/")
def index():
    return app.send_static_file("index.html")


@app.get("/api/state")
def state():
    kelompok = {}
    for nama in database.daftar_kelompok():
        daftar = []
        for orang, blok in ambil_jadwal_kelompok(nama).items():
            for b in blok:
                daftar.append({"id": b["id"], "nama": orang,
                               "hari": b["hari"], "mulai": b["mulai"],
                               "selesai": b["selesai"]})
        kelompok[nama] = {"jadwal": daftar, "terpilih": database.ambil_pilihan(nama)}
    return jsonify({"kelompok": kelompok})


@app.post("/api/orang")
def simpan_orang():
    d = request.get_json(silent=True) or {}
    kelompok, nama, blok = d.get("kelompok", ""), d.get("nama", ""), d.get("jadwal", [])
    if not isinstance(kelompok, str) or not kelompok.strip() or not isinstance(nama, str) or not nama.strip():
        return jsonify({"error": "Kelompok dan nama tidak boleh kosong."}), 400
    if not isinstance(blok, list) or any(not isinstance(b, dict) for b in blok):
        return jsonify({"error": "Format data jadwal tidak benar."}), 400
    for b in blok:
        pesan = validasi_blok(b.get("hari"), b.get("mulai"), b.get("selesai"))
        if pesan:
            return jsonify({"error": pesan}), 400
    database.ganti_jadwal_orang(kelompok.strip(), nama.strip(), blok)
    return jsonify({"ok": True})


@app.post("/api/pilihan")
def simpan_pilihan():
    d = request.get_json(silent=True) or {}
    kelompok = d.get("kelompok", "")
    if not isinstance(kelompok, str) or not kelompok.strip():
        return jsonify({"error": "Kelompok tidak valid."}), 400
    database.simpan_pilihan(kelompok.strip(), d.get("pilihan"))
    return jsonify({"ok": True})


@app.post("/api/kelompok")
def buat_kelompok():
    d = request.get_json(silent=True) or {}
    nama = d.get("nama", "")
    if not isinstance(nama, str) or not nama.strip():
        return jsonify({"error": "Isi nama jadwal dulu."}), 400
    try:
        database.buat_kelompok(nama.strip(), d.get("salin_dari"))
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
    return jsonify({"ok": True})


@app.post("/api/kelompok/hapus")
def hapus_kelompok():
    d = request.get_json(silent=True) or {}
    if not database.hapus_kelompok(d.get("nama", "")):
        return jsonify({"error": "Kelompok tidak ditemukan atau ini kelompok terakhir."}), 400
    return jsonify({"ok": True})


@app.post("/api/hasil")
def hasil():
    d = request.get_json(silent=True) or {}
    awal, akhir = d.get("awal", "08:00"), d.get("akhir", "22:00")
    try:
        batas_awal, batas_akhir = to_minutes(awal), to_minutes(akhir)
        durasi = max(30, int(float(d.get("durasi", 1)) * 60))
        jeda = int(d.get("jeda", 0))
        if jeda < 0 or jeda > 1440 or durasi <= 0:
            raise ValueError()
    except (ValueError, TypeError, AttributeError):
        return jsonify({"error": "Jam, durasi, atau jeda tidak valid."}), 400
    if batas_awal >= batas_akhir:
        return jsonify({"penuh": [], "sisa": []})

    filter_hari = d.get("filter_hari", "semua")
    if filter_hari not in ("semua", "kerja", "akhir"):
        return jsonify({"error": "Filter hari tidak valid."}), 400
    kelompok = d.get("kelompok", database.KELOMPOK_DEFAULT)
    data = ambil_jadwal_kelompok(kelompok)
    nama_dipilih = d.get("peserta", [])
    if not isinstance(nama_dipilih, list):
        return jsonify({"error": "Peserta harus berupa daftar."}), 400
    aktif = [n for n in data if n in nama_dipilih]
    if not aktif:
        return jsonify({"penuh": [], "sisa": []})
    jadwal = siapkan_jadwal(data, aktif, jeda, bool(d.get("makan")))
    hari_diizinkan = [h for h in HARI if hari_boleh(h, filter_hari)]

    # 1) Waktu kosong untuk SEMUA peserta
    slot_kosong = cari_waktu_kosong(jadwal, awal, akhir)
    slot_kosong = saring_durasi(slot_kosong, durasi)
    penuh = [
        ke_slot(s["hari"], s["mulai"], s["selesai"], aktif, [])
        for s in urutkan_hasil(slot_kosong)
        if s["hari"] in hari_diizinkan
    ]

    # 2) Alternatif bila sebagian peserta tidak dapat hadir
    alternatif = cari_jadwal_optimal(
        jadwal, durasi, d.get("wajib", []), batas_awal, batas_akhir,
        hari_diizinkan=hari_diizinkan
    )
    sisa = [
        ke_slot(s["hari"], s["mulai"], s["selesai"], s["hadir"], s["berhalangan"])
        for s in urutkan_hasil(alternatif)
    ][:6]
    return jsonify({"penuh": penuh, "sisa": sisa})


if __name__ == "__main__":
    # Hanya untuk pengembangan di komputer sendiri, bukan server publik.
    app.run(debug=True, port=5001)
