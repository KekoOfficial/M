import os

# 📂 RUTAS BASE DEL PROYECTO
RAIZ_PROYECTO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CARPETA_SALIDA = os.path.join(RAIZ_PROYECTO, "salida")
CARPETA_MUSICA = os.path.join(CARPETA_SALIDA, "Música")
CARPETA_VIDEOS = os.path.join(CARPETA_SALIDA, "Videos")

# 📄 ARCHIVOS DE REGISTRO Y BASE DE DATOS
RUTA_DB = os.path.join(RAIZ_PROYECTO, "almacenamiento", "db", "descargas.db")
RUTA_LOGS = os.path.join(RAIZ_PROYECTO, "almacenamiento", "errores", "errores.log")
RUTA_CACHE = os.path.join(RAIZ_PROYECTO, "almacenamiento", "cache")
RUTA_CACHE_ENLACES = os.path.join(RUTA_CACHE, "enlaces_directos.json")

# 🆔 IDENTIDAD DINÁMICA (User-Agents)
USER_AGENTS = [
    "Mozilla/5.0 (Linux; Android 14; SM-S928B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/132.0.0.0 Mobile Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/132.0.0.0 Safari/537.36",
    "Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Mobile/15E148 Safari/604.1"
]

# 🌍 GEOLOCALIZACIÓN
PAIS_DEFAULT = "PY"
IDIOMA_DEFAULT = "es-PY,es;q=0.9,en;q=0.8"
