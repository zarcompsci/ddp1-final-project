"""Jalankan: python -m unittest discover -s tests -v"""
import os
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import database
from fitur.cari_waktu_kosong import cari_waktu_kosong
from fitur.filter_durasi import saring_durasi
from fitur.jadwal_optimal import cari_jadwal_optimal
from fitur.tampilkan_hasil import urutkan_hasil


class TestProject(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db_lama = database.DB_NAME
        database.DB_NAME = os.path.join(self.tmp.name, 'test.db')
        database.init_db()

    def tearDown(self):
        database.DB_NAME = self.db_lama
        self.tmp.cleanup()

    def test_iris_jadwal_senin(self):
        jadwal = {
            'Alya': [{'hari': 'Senin', 'mulai': '08:00', 'selesai': '10:00'}],
            'Bima': [{'hari': 'Senin', 'mulai': '09:00', 'selesai': '11:00'}],
            'Citra': [{'hari': 'Senin', 'mulai': '13:00', 'selesai': '15:00'}],
        }
        senin = [x for x in cari_waktu_kosong(jadwal) if x['hari'] == 'Senin']
        self.assertEqual([(x['mulai'],x['selesai']) for x in senin],
                         [('11:00','13:00'), ('15:00','22:00')])
        self.assertEqual(len(saring_durasi(senin, 180)), 1)

    def test_slot_tumpang_tindih_dan_batas_waktu(self):
        jadwal = {'A': [
            {'hari':'Senin','mulai':'08:00','selesai':'12:00'},
            {'hari':'Senin','mulai':'09:00','selesai':'15:00'},
            {'hari':'Senin','mulai':'20:00','selesai':'23:00'},
        ]}
        r = [x for x in cari_waktu_kosong(jadwal, '09:00', '22:00') if x['hari']=='Senin']
        self.assertEqual([(s['mulai'],s['selesai']) for s in r],[('15:00','20:00')])

    def test_jadwal_optimal_dengan_wajib(self):
        jadwal = {
            'Alya': [{'hari':'Senin','mulai':'08:00','selesai':'10:00'}],
            'Bima': [{'hari':'Senin','mulai':'09:00','selesai':'11:00'}],
            'Citra': [{'hari':'Senin','mulai':'13:00','selesai':'15:00'}],
        }
        hasil = cari_jadwal_optimal(jadwal, 60, ['Alya'], 540, 660, ['Senin'])
        self.assertEqual(len(hasil),1)
        self.assertEqual(hasil[0]['mulai'], '10:00')
        self.assertEqual(hasil[0]['selesai'], '11:00')
        self.assertEqual(hasil[0]['hadir'], ['Alya','Citra'])
        self.assertEqual(cari_jadwal_optimal(jadwal, 60, ['Bima'], 540, 660, ['Senin']),[])

    def test_group_penyimpanan_dan_pilihan(self):
        self.assertEqual(database.daftar_kelompok(), ['Kelompok 1'])
        database.ganti_jadwal_orang('Kelompok 1','Alya',[
            {'hari':'Senin','mulai':'08:00','selesai':'10:00'}])
        self.assertEqual(len(database.ambil_semua_jadwal()['Alya']),1)
        database.buat_kelompok('Minggu Baru','Kelompok 1')
        self.assertEqual(len(database.ambil_semua_jadwal('Minggu Baru')['Alya']),1)
        database.ganti_jadwal_orang('Minggu Baru','Alya',[])
        self.assertEqual(database.ambil_semua_jadwal('Minggu Baru'),{})
        self.assertEqual(len(database.ambil_semua_jadwal()['Alya']),1)
        database.simpan_pilihan('Kelompok 1', {'hari':'Senin','mulai':660})
        self.assertEqual(database.ambil_pilihan('Kelompok 1'), {'hari':'Senin','mulai':660})
        self.assertTrue(database.hapus_kelompok('Minggu Baru'))
        self.assertFalse(database.hapus_kelompok('Kelompok 1'))

    def test_migrasi_database_lama(self):
        with sqlite3.connect(database.DB_NAME) as conn:
            conn.execute('DROP TABLE jadwal')
            conn.execute('''CREATE TABLE jadwal (
                id INTEGER PRIMARY KEY AUTOINCREMENT, nama TEXT NOT NULL,
                hari TEXT NOT NULL, jam_mulai TEXT NOT NULL, jam_selesai TEXT NOT NULL)''')
            conn.execute('''INSERT INTO jadwal(nama,hari,jam_mulai,jam_selesai)
                            VALUES ('Bima','Senin','09:00','11:00')''')
        database.init_db()
        self.assertEqual(database.ambil_semua_jadwal()['Bima'][0]['mulai'],'09:00')

    def test_urutan(self):
        slots = [{'hari':'Selasa','mulai':'10:00'},
                 {'hari':'Senin','mulai':'11:00'},
                 {'hari':'Senin','mulai':'08:00'}]
        self.assertEqual([(x['hari'],x['mulai']) for x in urutkan_hasil(slots)],
                         [('Senin','08:00'),('Senin','11:00'),('Selasa','10:00')])


if __name__ == '__main__':
    unittest.main()
