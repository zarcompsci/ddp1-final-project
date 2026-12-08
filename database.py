import json
import os
import sqlite3

DB_NAME = os.path.join(os.path.dirname(os.path.abspath(__file__)), "jadwal.db")
KELOMPOK_DEFAULT = "Kelompok 1"


def get_connection():
    return sqlite3.connect(DB_NAME)


def init_db():
    """Membuat tabel jadwal dan kelompok (kalo belum ada)
        -Abizar"""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS kelompok (
            nama TEXT PRIMARY KEY,
            pilihan TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS jadwal (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            kelompok TEXT NOT NULL DEFAULT 'Kelompok 1',
            nama TEXT NOT NULL,
            hari TEXT NOT NULL,
            jam_mulai TEXT NOT NULL,
            jam_selesai TEXT NOT NULL
        )
    """)

    # Migrasi aman jika jadwal.db lama belum punya kolom kelompok
    cursor.execute("PRAGMA table_info(jadwal)")
    kolom = [row[1] for row in cursor.fetchall()]
    if "kelompok" not in kolom:
        cursor.execute(
            "ALTER TABLE jadwal ADD COLUMN kelompok TEXT NOT NULL DEFAULT 'Kelompok 1'"
        )

    cursor.execute(
        "INSERT OR IGNORE INTO kelompok (nama) VALUES (?)",
        (KELOMPOK_DEFAULT,),
    )
    cursor.execute(
        "INSERT OR IGNORE INTO kelompok (nama) SELECT DISTINCT kelompok FROM jadwal"
    )

    conn.commit()
    conn.close()


def daftar_kelompok():
    """Mengembalikan daftar nama kelompok."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT nama FROM kelompok ORDER BY rowid")
    rows = [row[0] for row in cursor.fetchall()]
    conn.close()
    return rows or [KELOMPOK_DEFAULT]


def buat_kelompok(nama, salin_dari=None):
    """Membuat kelompok baru dan opsional menyalin jadwal dari kelompok lain."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("INSERT OR IGNORE INTO kelompok (nama) VALUES (?)", (nama,))

    if salin_dari:
        cursor.execute(
            "SELECT nama, hari, jam_mulai, jam_selesai FROM jadwal WHERE kelompok = ?",
            (salin_dari,),
        )
        rows = cursor.fetchall()
        cursor.executemany(
            "INSERT INTO jadwal (kelompok, nama, hari, jam_mulai, jam_selesai) VALUES (?, ?, ?, ?, ?)",
            [(nama, orang, hari, mulai, selesai) for orang, hari, mulai, selesai in rows],
        )

    conn.commit()
    conn.close()


def hapus_kelompok(nama):
    """Menghapus kelompok beserta seluruh jadwalnya."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM jadwal WHERE kelompok = ?", (nama,))
    cursor.execute("DELETE FROM kelompok WHERE nama = ?", (nama,))
    conn.commit()
    conn.close()


def ambil_pilihan(kelompok):
    """Mengembalikan slot terpilih untuk suatu kelompok."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT pilihan FROM kelompok WHERE nama = ?", (kelompok,))
    row = cursor.fetchone()
    conn.close()
    if row and row[0]:
        return json.loads(row[0])
    return None


def simpan_pilihan(kelompok, pilihan):
    """Menyimpan slot terpilih untuk suatu kelompok."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("INSERT OR IGNORE INTO kelompok (nama) VALUES (?)", (kelompok,))
    data_json = json.dumps(pilihan) if pilihan is not None else None
    cursor.execute(
        "UPDATE kelompok SET pilihan = ? WHERE nama = ?",
        (data_json, kelompok),
    )
    conn.commit()
    conn.close()


def tambah_jadwal(nama, hari, jam_mulai, jam_selesai, kelompok=KELOMPOK_DEFAULT):
    """Add one busy time slot for a member."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("INSERT OR IGNORE INTO kelompok (nama) VALUES (?)", (kelompok,))
    cursor.execute(
        "INSERT INTO jadwal (kelompok, nama, hari, jam_mulai, jam_selesai) VALUES (?, ?, ?, ?, ?)",
        (kelompok, nama, hari, jam_mulai, jam_selesai),
    )

    conn.commit()
    conn.close()


def ganti_jadwal_orang(kelompok, nama, blok):
    """Mengganti seluruh jadwal sibuk satu orang pada kelompok tertentu."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("INSERT OR IGNORE INTO kelompok (nama) VALUES (?)", (kelompok,))
    cursor.execute(
        "DELETE FROM jadwal WHERE kelompok = ? AND nama = ?",
        (kelompok, nama),
    )
    cursor.executemany(
        "INSERT INTO jadwal (kelompok, nama, hari, jam_mulai, jam_selesai) VALUES (?, ?, ?, ?, ?)",
        [(kelompok, nama, b["hari"], b["mulai"], b["selesai"]) for b in blok],
    )

    conn.commit()
    conn.close()


def ambil_semua_jadwal(kelompok=KELOMPOK_DEFAULT):
    """Mengembalikan semua jadwal grouped by member."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT id, nama, hari, jam_mulai, jam_selesai FROM jadwal WHERE kelompok = ?",
        (kelompok,),
    )
    rows = cursor.fetchall()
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