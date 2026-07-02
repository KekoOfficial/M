import yt_dlp
import os
import time
import random
from config import (
    CARPETA_MUSICA, CALIDAD_MP3, MAX_CONEXIONES,
    REINTENTOS, ESPERA_ENTRE_PET, ARCHIVO_ERRORES
)
from utils import actualizar_carpeta, escribir_error, limpiar_nombre
from archivos import borrar_duplicados, registrar_descarga

# ─────────────────────────────────────────────────────────────
# 🎯 CONFIGURACIÓN: SOLO MP3 + SOPORTE TOTAL DE YOUTUBE
# ─────────────────────────────────────────────────────────────
USER_AGENTS = [
    "Mozilla/5.0 (Linux; Android 14; SM-S928B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/132.0.0.0 Mobile Safari/537.36",
    "Mozilla/5.0 (Linux; Android 13; SM-A546B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/132.0.0.0 Safari/537.36"
]

OPCIONES_YOUTUBE = {
    # 🎵 SOLO AUDIO, MEJOR CALIDAD PARA MP3
    "format": "bestaudio[ext=m4a]/bestaudio[ext=mp3]/bestaudio/best",
    "format_sort": ["abr", "asr", "size", "br"],

    # 📂 NOMBRE SOLO CON TÍTULO, SIN CARPETAS NI DATOS EXTRAS
    "outtmpl": f"{CARPETA_MUSICA}/%(title)s.%(ext)s",
    "outtmpl_na_placeholder": "Sin_titulo",

    # ✂️ CONVERTIR A MP3, SIN NADA MÁS
    "postprocessors": [{
        "key": "FFmpegExtractAudio",
        "preferredcodec": "mp3",
        "preferredquality": CALIDAD_MP3,
        "nopostoverwrites": False
    }],

    # ❌ DESACTIVAR TODO LO QUE NO QUERÉS
    "writethumbnail": False,
    "embedthumbnail": False,
    "addmetadata": False,
    "addchapters": False,
    "parse_metadata": False,
    "writeinfojson": False,
    "writeannotations": False,

    # ✅ SOPORTE TOTAL: MIXES, LISTAS, CANALES, ETC.
    "noplaylist": False,          # NO saltar listas
    "extract_flat": "in_playlist",# Leer todos los elementos
    "ignoreerrors": True,          # Seguir aunque falle un video
    "overwrites": False,
    "continuedl": True,
    "force_generic_extractor": False,
    "extract_flat_playlist": False,
    "youtube_include_dash_manifest": True,
    "youtube_include_hls_manifest": True,

    # 🛠️ ANTI-BLOQUEO Y COMPATIBILIDAD
    "concurrent_fragments": min(MAX_CONEXIONES, 6),
    "buffersize": 4 * 1024 * 1024,
    "retries": REINTENTOS,
    "fragment_retries": REINTENTOS,
    "retry_sleep_functions": {"http": lambda n: ESPERA_ENTRE_PET * (1.5 ** n)},
    "sleep_interval": ESPERA_ENTRE_PET,
    "max_sleep_interval": ESPERA_ENTRE_PET * 3,
    "random_sleep": True,

    # 🔗 LEER TODOS LOS TIPOS DE CONTENIDO
    "extractor_args": {
        "youtube": {
            "player_client": ["android", "web_music", "web", "mweb"],
            "player_skip": [],
            "include_hls": True,
            "include_dash": True,
            "fetch_variants": True,
            "automatic_extensions": True
        }
    },

    "http_headers": {
        "User-Agent": random.choice(USER_AGENTS),
        "Accept": "audio/*,*/*;q=0.8",
        "Accept-Language": "es-PY,es;q=0.9,en;q=0.8",
        "Referer": "https://www.youtube.com/",
        "Origin": "https://www.youtube.com"
    }
}

# ─────────────────────────────────────────────────────────────
# 🛠️ FUNCIONES AUXILIARES MEJORADAS
# ─────────────────────────────────────────────────────────────
def normalizar_enlace(enlace: str) -> str:
    """Convierte Music, limpia y conserva TODO tipo de enlace"""
    enlace = enlace.strip()
    # Convertir YouTube Music
    if "music.youtube.com" in enlace:
        enlace = enlace.replace("music.youtube.com", "www.youtube.com")
        print("🔄 Convertido: YouTube Music → YouTube")
    # Conservar listas, mixes, parámetros importantes
    partes = enlace.split("&")
    limpias = []
    for p in partes:
        if not p.startswith(("pp=", "si=", "feature=")) or any(x in p for x in ["list=", "v=", "rd=", "pl="]):
            limpias.append(p)
    return "&".join(limpias)

def identificar_tipo(enlace: str) -> str:
    """Reconoce qué tipo de contenido es"""
    if "list=RD" in enlace or "rd=" in enlace:
        return "🎚️ MIX / RECOMENDACIÓN"
    elif "list=" in enlace or "/playlist" in enlace:
        return "📋 LISTA DE REPRODUCCIÓN"
    elif "/@" in enlace or "/channel/" in enlace or "/c/" in enlace:
        return "📺 CANAL"
    elif "/watch" in enlace or "youtu.be" in enlace:
        return "🎵 VIDEO / CANCIÓN"
    else:
        return "🔗 CONTENIDO"

# ─────────────────────────────────────────────────────────────
# 🎵 FUNCIÓN PRINCIPAL: SOLO MP3 + TODO YOUTUBE
# ─────────────────────────────────────────────────────────────
def descargar_youtube(enlace: str) -> tuple[bool, str]:
    intentos = 0
    max_intentos = 3
    enlace_ok = normalizar_enlace(enlace)
    tipo = identificar_tipo(enlace_ok)

    if not enlace_ok.startswith(("https://", "http://")):
        return False, "❌ Enlace inválido"

    while intentos < max_intentos:
        try:
            print(f"\n🎵 Procesando {tipo} → Solo MP3: {enlace_ok[:75]}...")

            with yt_dlp.YoutubeDL(OPCIONES_YOUTUBE) as ydl:
                info = ydl.extract_info(enlace_ok, download=True)

            borrar_duplicados()
            actualizar_carpeta(CARPETA_MUSICA)
            registrar_descarga("youtube", info)

            # Resumen según contenido
            if info and info.get("_type") in ["playlist", "multi_video"]:
                entradas = info.get("entries", [])
                exitosas = sum(1 for e in entradas if e and e.get("filepath"))
                total = len(entradas)
                return True, f"✅ {tipo} finalizado: {exitosas}/{total} archivos MP3"
            else:
                titulo = info.get("title", "Sin_titulo") if info else "Sin_titulo"
                return True, f"✅ MP3 listo: {limpiar_nombre(titulo)[:60]}"

        except Exception as e:
            intentos += 1
            error = str(e).lower()

            if "already exists" in error:
                return False, "⚠️ Ya existe, saltado"
            elif "403" in error or "forbidden" in error:
                escribir_error(f"YouTube 403: {enlace}")
                espera = ESPERA_ENTRE_PET * (4 ** intentos)
                print(f"⏳ Bloqueo temporal, esperando {int(espera)}s...")
                time.sleep(espera)
                continue
            elif "404" in error or "not found" in error:
                return False, "❌ No encontrado o eliminado"
            elif "private" in error or "unavailable" in error:
                return False, "❌ Privado o no disponible"

            escribir_error(f"Error YouTube: {enlace} | {str(e)[:100]}")
            if intentos < max_intentos:
                time.sleep(5 * intentos)
                continue
            return False, f"❌ Fallo final: {str(e)[:70]}"

    return False, "❌ Se agotaron los intentos"
