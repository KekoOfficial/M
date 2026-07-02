import yt_dlp
import requests
import time
import random
import re
from urllib.parse import urlencode
from config import (
    CARPETA_TIKTOK, CALIDAD_MP4, MAX_CONEXIONES,
    REINTENTOS, ESPERA_ENTRE_PET, ARCHIVO_ERRORES
)
from utils import actualizar_carpeta, escribir_error, limpiar_nombre

# ─────────────────────────────────────────────────────────────
# 🎯 MOTOR: SSSTIK.IO/ES
# ─────────────────────────────────────────────────────────────
MOTOR_URL = "https://ssstik.io/es"
API_URL = "https://ssstik.io/abc"

USER_AGENTS = [
    "Mozilla/5.0 (Linux; Android 14; SM-S928B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/132.0.0.0 Mobile Safari/537.36",
    "Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Mobile/15E148 Safari/604.1",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/132.0.0.0 Safari/537.36"
]

OPCIONES_DESCARGA = {
    "format": "best[ext=mp4]/best",
    "outtmpl": f"{CARPETA_TIKTOK}/%(id)s_%(title|Sin_titulo)s.%(ext)s",
    "noplaylist": True,
    "quiet": False,
    "no_warnings": False,
    "overwrites": False,
    "retries": REINTENTOS,
    "sleep_interval": ESPERA_ENTRE_PET,
    "http_headers": {
        "User-Agent": random.choice(USER_AGENTS),
        "Referer": MOTOR_URL,
        "Origin": "https://ssstik.io"
    }
}

# ─────────────────────────────────────────────────────────────
# 🛠️ EXTRAER ENLACE DIRECTO DESDE SSSTIK
# ─────────────────────────────────────────────────────────────
def obtener_enlace_ssstik(enlace_tiktok: str) -> tuple[bool, str, str]:
    """Consulta ssstik.io y devuelve el enlace MP4 sin marca de agua"""
    try:
        headers = {
            "User-Agent": random.choice(USER_AGENTS),
            "Referer": MOTOR_URL,
            "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
            "X-Requested-With": "XMLHttpRequest"
        }

        datos = {
            "id": enlace_tiktok.strip(),
            "locale": "es",
            "tt": ""
        }

        resp = requests.post(
            API_URL,
            data=urlencode(datos),
            headers=headers,
            timeout=20
        )
        resp.raise_for_status()
        respuesta_html = resp.text

        # Buscar enlaces MP4 sin marca de agua
        patron = r'href="(https?://[^"]+?\.mp4[^"]*?)".*?download'
        coincidencias = re.findall(patron, respuesta_html, re.IGNORECASE)

        if not coincidencias:
            escribir_error(f"SSSTik: No se encontró enlace para {enlace_tiktok}")
            return False, "", ""

        enlace_mp4 = coincidencias[0]
        # Extraer título
        patron_titulo = r'<p class="mt-3 text-sm[^>]*>([^<]+)</p>'
        titulo_coincide = re.search(patron_titulo, respuesta_html)
        titulo = titulo_coincide.group(1).strip() if titulo_coincide else "Sin_titulo"

        return True, enlace_mp4, limpiar_nombre(titulo)

    except Exception as e:
        escribir_error(f"Error SSSTik: {enlace_tiktok} | {str(e)[:80]}")
        return False, "", ""

# ─────────────────────────────────────────────────────────────
# 📥 FUNCIÓN PRINCIPAL
# ─────────────────────────────────────────────────────────────
def descargar_tiktok(enlace: str) -> tuple[bool, str]:
    intentos = 0
    max_intentos = 3
    enlace = enlace.strip()

    # Validar formato
    if not re.match(r"^https?://(www\.)?(vt\.tiktok\.com|tiktok\.com)/", enlace):
        return False, "❌ No es un enlace válido de TikTok"

    while intentos < max_intentos:
        try:
            print(f"\n🎬 Procesando vía SSSTik: {enlace[:75]}...")

            ok, enlace_mp4, titulo = obtener_enlace_ssstik(enlace)
            if not ok or not enlace_mp4:
                intentos += 1
                time.sleep(3 * intentos)
                continue

            # Descargar el archivo directo
            opciones = OPCIONES_DESCARGA.copy()
            opciones["outtmpl"] = f"{CARPETA_TIKTOK}/{titulo[:50]}.%(ext)s"

            with yt_dlp.YoutubeDL(opciones) as ydl:
                ydl.download([enlace_mp4])

            actualizar_carpeta(CARPETA_TIKTOK)
            return True, f"✅ TikTok listo: {titulo[:50]}"

        except Exception as e:
            intentos += 1
            error = str(e).lower()

            if "already exists" in error:
                return False, "⚠️ Ya existe, saltado"
            elif "not found" in error or "404" in error:
                return False, "❌ Video eliminado o no existe"
            elif "private" in error:
                return False, "❌ Video privado"

            escribir_error(f"Fallo TikTok: {enlace} | {str(e)[:100]}")
            if intentos < max_intentos:
                time.sleep(5 * intentos)
                continue
            return False, f"❌ Error final: {str(e)[:70]}"

    return False, "❌ Se agotaron los intentos"
