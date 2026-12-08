"""Validasi input dan penyimpanan jadwal sibuk anggota."""
from datetime import datetime

import database
from fitur.cari_waktu_kosong import HARI


def validasi_blok(hari, mulai, selesai):
    """Kembalikan pesan error; None berarti valid."""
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


def tambah_jadwal(nama, hari, jam_mulai, jam_selesai, kelompok=database.KELOMPOK_DEFAULT):
    if not isinstance(nama, str) or not nama.strip():
        return "Nama tidak boleh kosong."
    pesan = validasi_blok(hari, jam_mulai, jam_selesai)
    if pesan:
        return pesan
    database.tambah_jadwal(nama.strip(), hari, jam_mulai, jam_selesai, kelompok)
    return None
