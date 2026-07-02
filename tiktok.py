import yt_dlp
import requests
import time
import random
import re
from config import (
    CARPETA_TIKTOK, CALIDAD_MP4, MAX_CONEXIONES,
    REINTENTOS, ESPERA_ENTRE_PET, ARCHIVO_ERRORES
)
from utils import actualizar_carpeta, escribir_error, limpiar_nombre

# ─────────────────────────────────────────────────────────────
# 🎯 CONFIGURACIONES GENERALES
# ─────────────────────────────────────────────────────────────
USER_AGENTS = [
    "Mozilla/5.0 (Linux; Android 14; SM-S928B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/132.0.0.0 Mobile Safari/537.36",
    "Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Mobile/15E148 Safari/604.1",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/132.0.0.0 Safari/537.36"
]

OPCIONES_NATIVAS = {
    "format": "best[ext=mp4]/best",
    "outtmpl": f"{CARPETA_TIKTOK}/%(id)s_%(title|Sin_titulo)s.%(ext)s",
    "noplaylist": True,
    "quiet": False,
    "no_warnings": False,
    "overwrites": False,
    "retries": REINTENTOS,
    "sleep_interval": ESPERA_ENTRE_PET,
    "extractor_args": {
        "tiktok": {
            "download_without_watermark": True,
            "use_web_api": True,
            "skip_impersonation": True,
            "impersonate": False
        }
    },
    "http_headers": {
        "User-Agent": random.choice(USER_AGENTS),
        "Referer": "https://www.tiktok.com/"
    }
}

OPCIONES_DIRECTAS = {
    "format": "best[ext=mp4]/best",
    "outtmpl": f"{CARPETA_TIKTOK}/%(title|Sin_titulo)s.%(ext)s",
    "overwrites": False,
    "retries": REINTENTOS,
    "http_headers": {
        "User-Agent": random.choice(USER_AGENTS)
    }
}

# ─────────────────────────────────────────────────────────────
# 🛠️ MÉTODO 1: MOTOR SSSTIK.IO (CORREGIDO)
# ─────────────────────────────────────────────────────────────
def motor_ssstik(enlace: str) -> tuple[bool, str, str]:
    try:
        headers = {
            "User-Agent": random.choice(USER_AGENTS),
            "Referer": "https://ssstik.io/es",
            "Origin": "https://ssstik.io",
            "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
            "X-Requested-With": "XMLHttpRequest"
        }
        datos = {"id": enlace.strip(), "locale": "es", "tt": ""}
        resp = requests.post("https://ssstik.io/abc", data=datos, headers=headers, timeout=25)
        resp.raise_for_status()
        html = resp.text

        # Buscar todos los enlaces MP4 válidos
        enlaces = re.findall(r'href="(https?://[^"]+\.mp4[^"]*)"[^>]*>Descargar', html, re.I)
        if not enlaces:
            enlaces = re.findall(r'(https?://[^"\']+cdn[^"\']+\.mp4[^"\']*)', html, re.I)
        if not enlaces:
            return False, "", ""

        # Extraer título
        titulo = re.search(r'<p class="mt-3[^>]*>([^<]+)</p>', html)
        titulo = limpiar_nombre(titulo.group(1).strip())[:60] if titulo else "Sin_titulo"

        return True, enlaces[0], titulo
    except Exception as e:
        escribir_error(f"SSSTik falló: {str(e)[:60]}")
        return False, "", ""

# ─────────────────────────────────────────────────────────────
# 🛠️ MÉTODO 2: RESOLVER ENLACES CORTOS
# ─────────────────────────────────────────────────────────────
def resolver_enlace(enlace: str) -> str:
    if "vt.tiktok.com/" in enlace:
        try:
            headers = {"User-Agent": random.choice(USER_AGENTS)}
            resp = requests.head(enlace, headers=headers, allow_redirects=True, timeout=10)
            return resp.url
        except:
            return enlace
    return enlace

# ─────────────────────────────────────────────────────────────
# 🛠️ MÉTODO 3: RESPALDO NATIVO YT-DLP
# ─────────────────────────────────────────────────────────────
def motor_nativo(enlace: str) -> tuple[bool, str]:
    try:
        with yt_dlp.YoutubeDL(OPCIONES_NATIVAS) as ydl:
            info = ydl.extract_info(enlace, download=True)
        titulo = limpiar_nombre(info.get("title", "Sin_titulo"))[:60]
        return True, f"✅ Listo: {titulo}"
    except Exception as e:
        escribir_error(f"Motor nativo falló: {str(e)[:60]}")
        return False, f"❌ Fallo: {str(e)[:70]}"

# ─────────────────────────────────────────────────────────────
# 📥 FUNCIÓN PRINCIPAL (MOTOR DOBLE AUTOMÁTICO)
# ─────────────────────────────────────────────────────────────
def descargar_tiktok(enlace: str) -> tuple[bool, str]:
    enlace = enlace.strip()
    if not re.match(r"^https?://(www\.)?(vt\.tiktok\.com|tiktok\.com|vm\.tiktok\.com)/", enlace):
        return False, "❌ No es enlace de TikTok"

    enlace_ok = resolver_enlace(enlace)
    print(f"\n🎬 Procesando: {enlace_ok[:70]}...")

    # PRIMERO INTENTAMOS CON SSSTik (SIN MARCA DE AGUA)
    print("🔹 Probando motor SSSTik...")
    ok, enlace_mp4, titulo = motor_ssstik(enlace_ok)
    if ok and enlace_mp4:
        try:
            opts = OPCIONES_DIRECTAS.copy()
            opts["outtmpl"] = f"{CARPETA_TIKTOK}/{titulo}.%(ext)s"
            with yt_dlp.YoutubeDL(opts) as ydl:
                ydl.download([enlace_mp4])
            actualizar_carpeta(CARPETA_TIKTOK)
            return True, f"✅ SSSTik: {titulo[:50]}"
        except Exception as e:
            escribir_error(f"Descarga directa falló: {str(e)[:50]}")

    # SI FALLA, USAMOS MOTOR NATIVO CONFIGURADO
    print("🔄 SSSTik no disponible → Usando motor nativo...")
    ok, msg = motor_nativo(enlace_ok)
    actualizar_carpeta(CARPETA_TIKTOK)
    return ok, msg
