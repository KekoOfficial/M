import os

# 📂 RUTAS BASE DEL PROYECTO
RAIZ_PROYECTO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# 📁 SALIDA TERMOX (Ubicación visible)
CARPETA_SALIDA = os.path.join(RAIZ_PROYECTO, "SALIDA_TERMOX")
CARPETA_MUSICA = os.path.join(CARPETA_SALIDA, "MUSICA_MP3")
CARPETA_TIKTOK = os.path.join(CARPETA_SALIDA, "VIDEOS_TIKTOK")
CARPETA_INSTAGRAM = os.path.join(CARPETA_SALIDA, "REELS_INSTAGRAM")
CARPETA_FACEBOOK = os.path.join(CARPETA_SALIDA, "VIDEOS_FACEBOOK")

# 📄 ARCHIVOS DE REGISTRO Y BASE DE DATOS
RUTA_ALMACENAMIENTO = os.path.join(RAIZ_PROYECTO, "almacenamiento")
RUTA_DB = os.path.join(RUTA_ALMACENAMIENTO, "db", "descargas.db")
RUTA_LOGS = os.path.join(RUTA_ALMACENAMIENTO, "errores", "errores.log")
RUTA_CACHE = os.path.join(RUTA_ALMACENAMIENTO, "cache")
RUTA_CACHE_ENLACES = os.path.join(RUTA_CACHE, "enlaces_directos.json")
RUTA_COLA_JSON = os.path.join(RUTA_ALMACENAMIENTO, "cola_pendientes.json")

# 🆔 IDENTIDAD DINÁMICA
USER_AGENTS = [
    "Mozilla/5.0 (Linux; Android 14; SM-S928B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/132.0.0.0 Mobile Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/132.0.0.0 Safari/537.36"
]

# 🌍 GEOLOCALIZACIÓN
PAIS_DEFAULT = "PY"
IDIOMA_DEFAULT = "es-PY,es;q=0.9,en;q=0.8"
