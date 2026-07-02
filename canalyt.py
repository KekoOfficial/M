import yt_dlp
import time
import random
from config import (
    CARPETA_MUSICA, CALIDAD_MP3, MAX_CONEXIONES,
    REINTENTOS, ESPERA_ENTRE_PET, ARCHIVO_ERRORES
)
from utils import actualizar_carpeta, escribir_error, limpiar_nombre
from archivos import borrar_duplicados, registrar_descarga

# ─────────────────────────────────────────────────────────────
# 🎯 CONFIGURACIÓN EXCLUSIVA: CANALES → SOLO MP3
# ─────────────────────────────────────────────────────────────
USER_AGENTS = [
    "Mozilla/5.0 (Linux; Android 14; SM-S928B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/132.0.0.0 Mobile Safari/537.36",
    "Mozilla/5.0 (Linux; Android 13; SM-A546B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36"
]

OPCIONES_CANAL = {
    # 🎵 SOLO AUDIO MP3 SIN NADA EXTRA
    "format": "bestaudio[ext=m4a]/bestaudio[ext=mp3]/bestaudio/best",
    "format_sort": ["abr", "asr", "size", "br"],
    "outtmpl": f"{CARPETA_MUSICA}/%(title)s.%(ext)s",
    "outtmpl_na_placeholder": "Sin_titulo",

    "postprocessors": [{
        "key": "FFmpegExtractAudio",
        "preferredcodec": "mp3",
        "preferredquality": CALIDAD_MP3,
        "nopostoverwrites": False
    }],

    # ❌ SIN IMÁGENES, METADATOS NI ARCHIVOS EXTRAS
    "writethumbnail": False,
    "embedthumbnail": False,
    "addmetadata": False,
    "addchapters": False,
    "parse_metadata": False,

    # ✅ CLAVE: EVITAR EL EXTRACTOR QUE FALLA
    "noplaylist": False,
    "extract_flat": False,
    "ignoreerrors": True,
    "overwrites": False,
    "continuedl": True,
    "force_generic_extractor": False,
    "skip_tab_extraction": True,  # Elimina el error de "tab page"

    # 🛠️ Extracción directa de lista de videos
    "extractor_args": {
        "youtube": {
            "player_client": ["web", "android"],
            "player_skip": [],
            "include_hls": True,
            "include_dash": True,
            "skip_tab_extraction": True
        }
    },

    # ANTI-BLOQUEO
    "concurrent_fragments": min(MAX_CONEXIONES, 4),
    "buffersize": 2 * 1024 * 1024,
    "retries": REINTENTOS,
    "fragment_retries": REINTENTOS,
    "sleep_interval": ESPERA_ENTRE_PET + 1,
    "max_sleep_interval": 8,
    "random_sleep": True,

    "http_headers": {
        "User-Agent": random.choice(USER_AGENTS),
        "Accept": "audio/*,*/*;q=0.8",
        "Accept-Language": "es-PY,es;q=0.9,en;q=0.8",
        "Referer": "https://www.youtube.com/"
    }
}

# ─────────────────────────────────────────────────────────────
# 🛠️ CONVERTIR CUALQUIER ENLACE DE CANAL A FORMATO QUE SÍ FUNCIONA
# ─────────────────────────────────────────────────────────────
def convertir_enlace_canal(enlace: str) -> str:
    enlace = enlace.strip()
    # Quitar parámetros innecesarios
    enlace = enlace.split("?")[0].rstrip("/")
    
    # Formatos admitidos: @usuario, /channel/, /c/, /user/
    if "@" in enlace or "/channel/" in enlace or "/c/" in enlace or "/user/" in enlace:
        # Convertir a lista directa de videos (NO usa pestaña)
        enlace = f"{enlace}/videos?view=0&sort=dd&shelf_id=0"
        print(f"🔄 Canal convertido a lista directa: {enlace}")
        return enlace
    
    return enlace

# ─────────────────────────────────────────────────────────────
# 📥 FUNCIÓN PRINCIPAL DE CANALES
# ─────────────────────────────────────────────────────────────
def descargar_canal(enlace: str) -> tuple[bool, str]:
    intentos = 0
    max_intentos = 3
    enlace_ok = convertir_enlace_canal(enlace)

    if not enlace_ok.startswith(("https://", "http://")):
        return False, "❌ Enlace inválido"

    print(f"\n📺 PROCESANDO CANAL COMPLETO → SOLO MP3")
    print(f"🔗 Enlace: {enlace_ok[:80]}...\n")

    while intentos < max_intentos:
        try:
            with yt_dlp.YoutubeDL(OPCIONES_CANAL) as ydl:
                info = ydl.extract_info(enlace_ok, download=True)

            borrar_duplicados()
            actualizar_carpeta(CARPETA_MUSICA)
            registrar_descarga("canal_youtube", info)

            if info and info.get("_type") in ["playlist", "multi_video"]:
                entradas = info.get("entries", [])
                exitosas = sum(1 for e in entradas if e and e.get("filepath"))
                total = len(entradas)
                return True, f"✅ CANAL FINALIZADO: {exitosas}/{total} videos en MP3"
            else:
                return False, "❌ No se pudo leer la lista del canal"

        except Exception as e:
            intentos += 1
            error = str(e).lower()

            if "already exists" in error:
                return False, "⚠️ Archivos existentes saltados"
            elif "403" in error or "forbidden" in error:
                escribir_error(f"Canal 403: {enlace}")
                time.sleep(15 * intentos)
                continue
            elif "404" in error or "not found" in error:
                return False, "❌ Canal no existe o es privado"

            escribir_error(f"Error canal: {enlace} | {str(e)[:100]}")
            if intentos < max_intentos:
                time.sleep(8 * intentos)
                continue
            return False, f"❌ Fallo final: {str(e)[:70]}"

    return False, "❌ Se agotaron los intentos"
