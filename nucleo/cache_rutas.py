import json
import os
import time
from configuracion.base import RUTA_CACHE_ENLACES
from configuracion.limites import CACHE_DURACION

class CacheRutas:
    def __init__(self):
        self.archivo = RUTA_CACHE_ENLACES
        os.makedirs(os.path.dirname(self.archivo), exist_ok=True)
        self.cache = self._cargar_cache()

    def _cargar_cache(self):
        if os.path.exists(self.archivo):
            try:
                with open(self.archivo, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                return {}
        return {}

    def _guardar_cache(self):
        try:
            with open(self.archivo, 'w', encoding='utf-8') as f:
                json.dump(self.cache, f)
        except:
            pass

    def obtener(self, url_original):
        if url_original in self.cache:
            datos = self.cache[url_original]
            if (time.time() - datos['timestamp']) < CACHE_DURACION:
                return datos['url_directa'], datos['titulo']
            else:
                del self.cache[url_original]
                self._guardar_cache()
        return None, None

    def guardar(self, url_original, url_directa, titulo):
        self.cache[url_original] = {
            'url_directa': url_directa,
            'titulo': titulo,
            'timestamp': time.time()
        }
        self._guardar_cache()

cache_rutas = CacheRutas()
