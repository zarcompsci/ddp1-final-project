"""Pengujian endpoint Flask. Baru dijalankan bila Flask sudah terpasang."""
import os
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

try:
    import flask  # noqa: F401
    import app
    import database
    FLASK_TERSEDIA = True
except ImportError:
    FLASK_TERSEDIA = False


@unittest.skipUnless(FLASK_TERSEDIA, 'Flask belum di-install di lingkungan ini')
class TestFlaskAPI(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db_lama = database.DB_NAME
        database.DB_NAME = os.path.join(self.tmp.name, 'test_api.db')
        database.init_db()
        self.client = app.app.test_client()

    def tearDown(self):
        database.DB_NAME = self.db_lama
        self.tmp.cleanup()

    def test_frontend_and_pencarian(self):
        self.assertEqual(self.client.get('/').status_code, 200)
        self.assertIn('Kelompok 1', self.client.get('/api/state').get_json()['kelompok'])
        for nama, mulai, selesai in [('Alya','08:00','10:00'),
                                      ('Bima','09:00','11:00'),
                                      ('Citra','13:00','15:00')]:
            response = self.client.post('/api/orang', json={
                'kelompok': 'Kelompok 1', 'nama': nama,
                'jadwal': [{'hari': 'Senin', 'mulai': mulai, 'selesai': selesai}]
            })
            self.assertEqual(response.status_code, 200)
        self.assertEqual(len(self.client.get('/api/state').get_json()['kelompok']['Kelompok 1']['jadwal']),3)
        response = self.client.post('/api/hasil', json={
            'kelompok':'Kelompok 1','peserta':['Alya','Bima','Citra'],
            'awal':'08:00','akhir':'22:00','durasi':1,'filter_hari':'kerja'
        })
        self.assertEqual(response.status_code, 200)
        senin = [x for x in response.get_json()['penuh'] if x['hari']=='Senin']
        self.assertEqual([(s['mulai'], s['selesai']) for s in senin],
                         [(660,780),(900,1320)])
        self.assertTrue(response.get_json()['sisa'])

    def test_kelompok_dan_validasi(self):
        self.assertEqual(self.client.post('/api/kelompok',json={'nama':'Grup Baru'}).status_code,200)
        self.assertEqual(self.client.post('/api/kelompok',json={'nama':'Grup Baru'}).status_code,400)
        self.assertEqual(self.client.post('/api/orang',json={
            'kelompok':'Grup Baru','nama':'Alya',
            'jadwal':[{'hari':'HariX','mulai':'08:00','selesai':'10:00'}]
        }).status_code,400)


if __name__ == '__main__':
    unittest.main()
