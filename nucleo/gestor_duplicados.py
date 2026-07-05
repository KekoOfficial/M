import os
import sqlite3
from configuracion.base import RUTA_DB

class GestorDuplicados:
    def __init__(self):
        os.makedirs(os.path.dirname(RUTA_DB), exist_ok=True)
        self.conn = sqlite3.connect(RUTA_DB)
        self.cursor = self.conn.cursor()
        self._crear_tabla()

    def _crear_tabla(self):
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS descargas (
                id TEXT PRIMARY KEY,
                titulo TEXT,
                plataforma TEXT,
                fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        self.conn.commit()

    def existe(self, video_id):
        self.cursor.execute('SELECT 1 FROM descargas WHERE id = ?', (video_id,))
        return self.cursor.fetchone() is not None

    def registrar(self, video_id, titulo, plataforma):
        try:
            self.cursor.execute('INSERT INTO descargas (id, titulo, plataforma) VALUES (?, ?, ?)',
                              (video_id, titulo, plataforma))
            self.conn.commit()
            return True
        except sqlite3.IntegrityError:
            return False
