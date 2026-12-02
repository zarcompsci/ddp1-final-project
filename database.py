import sqlite3

DB_NAME = "jadwal.db"

def get_connection():
    return sqlite3.connect(DB_NAME)

def init_db():
    """Membuat jadwal table (kalo belum ada) 
        -Abizar"""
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
    """Add one busy time slot for a member."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO jadwal (nama, hari, jam_mulai, jam_selesai) VALUES (?, ?, ?, ?)",
        (nama, hari, jam_mulai, jam_selesai),
    )

    conn.commit()
    conn.close()

def ambil_semua_jadwal():
    """Mengembalikan semua jadwal grouped by member and day"""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT id, nama, hari, jam_mulai, jam_selesai FROM jadwal")
    rows = cursor.fetchall()  # List of tuples: [(nama, hari, mulai, selesai), ...]
    conn.close()

    hasil = {}
    for jadwal_id, nama, hari, jam_mulai, jam_selesai in rows:
        if nama not in hasil:
            hasil[nama] = []
        hasil[nama].append({
            "id": jadwal_id,
            "hari": hari,
            "mulai": jam_mulai,
            "selesai": jam_selesai,
        })

    return hasil

def hapus_jadwal(jadwal_id):
    """Delete schedule row berdasarkan ID-nya"""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM jadwal WHERE id = ?", (jadwal_id,))
    berhasil = cursor.rowcount > 0

    conn.commit()
    conn.close()
    return berhasil