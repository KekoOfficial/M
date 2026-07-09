import os

# 📂 RUTAS BASE DEL PROYECTO
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DOWNLOADS_DIR = os.path.join(BASE_DIR, "downloads")
MP3_DIR = os.path.join(DOWNLOADS_DIR, "MP3")
MP4_DIR = os.path.join(DOWNLOADS_DIR, "MP4")
TEMP_DIR = os.path.join(DOWNLOADS_DIR, "Temp")

# Asegurar la creación de directorios
for carpeta in [DOWNLOADS_DIR, MP3_DIR, MP4_DIR, TEMP_DIR]:
    os.makedirs(carpeta, exist_ok=True)

# 📄 ARCHIVO DE CACHÉ Y TRATAMIENTO DE NOMBRE
LIMPIAR_NOMBRES_AVANZADO = True

# 🆔 IDENTIDAD DINÁMICA (User-Agents para evadir bloqueos)
USER_AGENTS = [
    "Mozilla/5.0 (Linux; Android 14; SM-S928B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/132.0.0.0 Mobile Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/132.0.0.0 Safari/537.36",
    "Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Mobile/15E148 Safari/604.1"
]
