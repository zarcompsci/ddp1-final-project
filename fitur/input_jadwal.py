from datetime import datetime
from database import init_db, tambah_jadwal as db_tambah_jadwal


def tambah_jadwal(nama, hari, jam_mulai, jam_selesai):

    hari_valid = [
        "Senin", "Selasa", "Rabu",
        "Kamis", "Jumat", "Sabtu", "Minggu"
    ]

    if not nama.strip():
        print("Nama tidak boleh kosong.")
        return

    if hari not in hari_valid:
        print("Hari tidak valid.")
        return

    try:
        mulai = datetime.strptime(jam_mulai, "%H:%M")
        selesai = datetime.strptime(jam_selesai, "%H:%M")

        if mulai >= selesai:
            print("Jam selesai harus lebih besar dari jam mulai.")
            return

    except ValueError:
        print("Format jam harus HH:MM.")
        return

    init_db()
    db_tambah_jadwal(nama.strip(), hari, jam_mulai, jam_selesai)

    print("Jadwal berhasil ditambahkan!")
