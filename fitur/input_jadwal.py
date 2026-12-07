import sqlite3
from datetime import datetime

DB_NAME = "jadwal.db"


def get_connection():
    return sqlite3.connect(DB_NAME)


def init_db():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS jadwal (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nama TEXT NOT NULL,
            hari TEXT NOT NULL,
            jam_mulai TEXT NOT NULL,
            jam_selesai TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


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

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO jadwal
        (nama, hari, jam_mulai, jam_selesai)
        VALUES (?, ?, ?, ?)
    """, (nama, hari, jam_mulai, jam_selesai))

    conn.commit()
    conn.close()

    print("Jadwal berhasil ditambahkan!")
