
import json
import sqlite3
from pathlib import Path

DB_NAME = str(Path(__file__).resolve().parent / "jadwal.db")
KELOMPOK_DEFAULT = "Kelompok 1"


def get_connection():
    return sqlite3.connect(DB_NAME, timeout=10)


def init_db():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS kelompok (
                nama TEXT PRIMARY KEY,
                pilihan TEXT
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS jadwal (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nama TEXT NOT NULL,
                hari TEXT NOT NULL,
                jam_mulai TEXT NOT NULL,
                jam_selesai TEXT NOT NULL,
                kelompok TEXT NOT NULL DEFAULT 'Kelompok 1'
            )
        """)
        kolom = [row[1] for row in conn.execute("PRAGMA table_info(jadwal)")]
        if "kelompok" not in kolom:  # Migrasi database lama
            conn.execute("ALTER TABLE jadwal ADD COLUMN kelompok TEXT NOT NULL DEFAULT 'Kelompok 1'")
        conn.execute("INSERT OR IGNORE INTO kelompok(nama) VALUES (?)", (KELOMPOK_DEFAULT,))
        for (nama,) in conn.execute("SELECT DISTINCT kelompok FROM jadwal"):
            conn.execute("INSERT OR IGNORE INTO kelompok(nama) VALUES (?)", (nama,))
        conn.execute("CREATE INDEX IF NOT EXISTS idx_jadwal_grup ON jadwal(kelompok, nama)")


def daftar_kelompok():
    with get_connection() as conn:
        return [row[0] for row in conn.execute("SELECT nama FROM kelompok ORDER BY rowid")]


def buat_kelompok(nama, salin_dari=None):
    nama = nama.strip()
    if not nama:
        raise ValueError("Nama kelompok tidak boleh kosong")
    with get_connection() as conn:
        if conn.execute("SELECT 1 FROM kelompok WHERE nama=?", (nama,)).fetchone():
            raise ValueError("Nama kelompok sudah digunakan")
        conn.execute("INSERT INTO kelompok(nama) VALUES (?)", (nama,))
        if salin_dari and conn.execute("SELECT 1 FROM kelompok WHERE nama=?", (salin_dari,)).fetchone():
            conn.execute("""
                INSERT INTO jadwal(nama, hari, jam_mulai, jam_selesai, kelompok)
                SELECT nama, hari, jam_mulai, jam_selesai, ?
                FROM jadwal WHERE kelompok=?
            """, (nama, salin_dari))


def hapus_kelompok(nama):
    with get_connection() as conn:
        jumlah = conn.execute("SELECT COUNT(*) FROM kelompok").fetchone()[0]
        if jumlah <= 1:
            return False
        conn.execute("DELETE FROM jadwal WHERE kelompok=?", (nama,))
        return conn.execute("DELETE FROM kelompok WHERE nama=?", (nama,)).rowcount > 0


def tambah_jadwal(nama, hari, jam_mulai, jam_selesai, kelompok=KELOMPOK_DEFAULT):
    with get_connection() as conn:
        conn.execute("INSERT OR IGNORE INTO kelompok(nama) VALUES (?)", (kelompok,))
        cur = conn.execute("""
            INSERT INTO jadwal(nama, hari, jam_mulai, jam_selesai, kelompok)
            VALUES (?, ?, ?, ?, ?)
        """, (nama, hari, jam_mulai, jam_selesai, kelompok))
        return cur.lastrowid


def ambil_semua_jadwal(kelompok=KELOMPOK_DEFAULT):
    with get_connection() as conn:
        rows = conn.execute("""
            SELECT id, nama, hari, jam_mulai, jam_selesai
            FROM jadwal WHERE kelompok=? ORDER BY id
        """, (kelompok,)).fetchall()
    hasil = {}
    for jadwal_id, nama, hari, mulai, selesai in rows:
        hasil.setdefault(nama, []).append({
            "id": jadwal_id, "hari": hari, "mulai": mulai, "selesai": selesai
        })
    return hasil


def ganti_jadwal_orang(kelompok, nama, blok):
    """Simpan ulang semua blok milik satu orang (sesuai cara frontend bekerja)."""
    with get_connection() as conn:
        conn.execute("INSERT OR IGNORE INTO kelompok(nama) VALUES (?)", (kelompok,))
        conn.execute("DELETE FROM jadwal WHERE kelompok=? AND nama=?", (kelompok, nama))
        conn.executemany("""
            INSERT INTO jadwal(nama, hari, jam_mulai, jam_selesai, kelompok)
            VALUES (?, ?, ?, ?, ?)
        """, [(nama, b["hari"], b["mulai"], b["selesai"], kelompok) for b in blok])


def hapus_jadwal(jadwal_id, kelompok=KELOMPOK_DEFAULT):
    with get_connection() as conn:
        return conn.execute(
            "DELETE FROM jadwal WHERE id=? AND kelompok=?", (jadwal_id, kelompok)
        ).rowcount > 0


def simpan_pilihan(kelompok, pilihan):
    with get_connection() as conn:
        conn.execute("INSERT OR IGNORE INTO kelompok(nama) VALUES (?)", (kelompok,))
        conn.execute("UPDATE kelompok SET pilihan=? WHERE nama=?", (
            json.dumps(pilihan, ensure_ascii=False) if pilihan is not None else None, kelompok
        ))


def ambil_pilihan(kelompok):
    with get_connection() as conn:
        row = conn.execute("SELECT pilihan FROM kelompok WHERE nama=?", (kelompok,)).fetchone()
    return json.loads(row[0]) if row and row[0] else None
