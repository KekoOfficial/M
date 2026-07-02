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
# 🎯 CONFIGURACIÓN: SOLO MP3 + CANALES SIN FALLOS
# ─────────────────────────────────────────────────────────────
USER_AGENTS = [
    "Mozilla/5.0 (Linux; Android 14; SM-S928B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/132.0.0.0 Mobile Safari/537.36",
    "Mozilla/5.0 (Linux; Android 13; SM-A546B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36"
]

OPCIONES_YOUTUBE = {
    # 🎵 SOLO AUDIO MP3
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

    # ❌ SIN IMÁGENES NI DATOS EXTRAS
    "writethumbnail": False,
    "embedthumbnail": False,
    "addmetadata": False,
    "addchapters": False,
    "parse_metadata": False,

    # ✅ SOPORTE TODO: CANALES, LISTAS, MIXES
    "noplaylist": False,
    "extract_flat": False,
    "ignoreerrors": True,
    "overwrites": False,
    "continuedl": True,
    "force_generic_extractor": False,
    "youtube_include_dash_manifest": True,
    "youtube_include_hls_manifest": True,

    # 🛠️ SOLUCIÓN AL ERROR DE PESTAÑA: SALTAR TAB, USAR LISTA DIRECTA
    "extractor_args": {
        "youtube": {
            "player_client": ["web", "android"],
            "player_skip": [],
            "include_hls": True,
            "include_dash": True,
            "skip_tab_extraction": True,  # ✅ CLAVE: NO USAR EL EXTRACTOR QUE FALLA
            "fetch_variants": True
        }
    },

    # ANTI-BLOQUEO
    "concurrent_fragments": min(MAX_CONEXIONES, 6),
    "buffersize": 4 * 1024 * 1024,
    "retries": REINTENTOS,
    "fragment_retries": REINTENTOS,
    "retry_sleep_functions": {"http": lambda n: ESPERA_ENTRE_PET * (1.5 ** n)},
    "sleep_interval": ESPERA_ENTRE_PET,
    "max_sleep_interval": ESPERA_ENTRE_PET * 3,
    "random_sleep": True,

    "http_headers": {
        "User-Agent": random.choice(USER_AGENTS),
        "Accept": "audio/*,*/*;q=0.8",
        "Accept-Language": "es-PY,es;q=0.9,en;q=0.8",
        "Referer": "https://www.youtube.com/"
    }
}

# ─────────────────────────────────────────────────────────────
# 🛠️ CONVERSIÓN PERFECTA DE ENLACES
# ─────────────────────────────────────────────────────────────
def normalizar_enlace(enlace: str) -> str:
    enlace = enlace.strip()
    # Convertir YouTube Music
    if "music.youtube.com" in enlace:
        enlace = enlace.replace("music.youtube.com", "www.youtube.com")
        print("🔄 Convertido: YouTube Music → YouTube")
    # ✅ CANALES: Convertir a lista directa de videos SIN pasar por pestaña
    if "@" in enlace and "/channel/" not in enlace and "/c/" not in enlace:
        base = enlace.split("?")[0].rstrip("/")
        # Usar el formato de lista directa que NO falla
        enlace = f"{base}/videos?view=0&sort=dd&shelf_id=0"
        print(f"🔄 Canal convertido a lista directa: {base}")
    # Conservar listas, mixes, videos
    partes = enlace.split("&")
    limpias = []
    for p in partes:
        if not p.startswith(("si=", "pp=", "feature=")) or any(x in p for x in ["list=", "v=", "rd="]):
            limpias.append(p)
    return "&".join(limpias)

def identificar_tipo(enlace: str) -> str:
    if "/videos" in enlace or "/@" in enlace:
        return "📺 CANAL COMPLETO"
    elif "list=RD" in enlace:
        return "🎚️ MIX / RECOMENDACIÓN"
    elif "list=" in enlace or "/playlist" in enlace:
        return "📋 LISTA"
    else:
        return "🎵 VIDEO"

# ─────────────────────────────────────────────────────────────
# 🎵 FUNCIÓN PRINCIPAL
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

            if info and info.get("_type") in ["playlist", "multi_video", "channel"]:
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
                time.sleep(ESPERA_ENTRE_PET * (4 ** intentos))
                continue
            elif "404" in error or "not found" in error:
                return False, "❌ No encontrado o eliminado"

            escribir_error(f"Error: {enlace} | {str(e)[:100]}")
            if intentos < max_intentos:
                time.sleep(5 * intentos)
                continue
            return False, f"❌ Fallo: {str(e)[:70]}"

    return False, "❌ Se agotaron los intentos"
