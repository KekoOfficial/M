import os
import time
import random
import re
from typing import Tuple
import requests
from requests.exceptions import (
    RequestException, Timeout, ConnectionError, HTTPError
)

from config import (
    CARPETA_TIKTOK, REINTENTOS, ESPERA_ENTRE_PET, ARCHIVO_ERRORES
)
from utils import actualizar_carpeta, escribir_error, limpiar_nombre

# ─────────────────────────────────────────────────────────────
# 🎯 CONFIGURACIÓN Y RECURSOS
# ─────────────────────────────────────────────────────────────
USER_AGENTS = [
    "Mozilla/5.0 (Linux; Android 14; SM-S928B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/132.0.0.0 Mobile Safari/537.36",
    "Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Mobile/15E148 Safari/604.1",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/132.0.0.0 Safari/537.36"
]

# Sesión reutilizable para conexiones
SESION = requests.Session()
SESION.headers.update({
    "User-Agent": random.choice(USER_AGENTS),
    "Accept-Language": "es-PY,es;q=0.9,en;q=0.8"
})

# ─────────────────────────────────────────────────────────────
# 🛠️ 1. RESOLVER ENLACES CORTOS (EXCEPCIÓN ESPECÍFICA)
# ─────────────────────────────────────────────────────────────
def resolver_enlace_corto(enlace: str) -> str:
    """Convierte enlaces cortos a completo, captura solo errores de petición"""
    enlace = enlace.strip()
    if any(dominio in enlace for dominio in ["vt.tiktok.com", "vm.tiktok.com"]):
        try:
            resp = SESION.head(enlace, allow_redirects=True, timeout=15)
            resp.raise_for_status()
            return resp.url
        except RequestException:
            escribir_error(f"No se pudo resolver enlace corto: {enlace}")
            return enlace
    return enlace

# ─────────────────────────────────────────────────────────────
# 🛠️ 2. VALIDAR CUALQUIER FORMATO DE ENLACE DE TIKTOK
# ─────────────────────────────────────────────────────────────
def es_enlace_tiktok_valido(enlace: str) -> bool:
    """Acepta dominios oficiales, regionales, formatos con @, videos, etc."""
    patron = r"^https?://(www\.)?(vt\.|vm\.|)tiktok(\.[a-z]{2,3})?\.com/(@[^/]+/video/|video/|t/|v/|)?[a-zA-Z0-9_\-?=&]+$"
    return bool(re.match(patron, enlace, re.IGNORECASE))

# ─────────────────────────────────────────────────────────────
# 🛠️ 3. GESTIÓN DE CARPETA Y NOMBRES SEGUROS
# ─────────────────────────────────────────────────────────────
def asegurar_carpeta_destino():
    """Crea la carpeta si no existe y establece permisos"""
    try:
        os.makedirs(CARPETA_TIKTOK, exist_ok=True)
        os.chmod(CARPETA_TIKTOK, 0o755)
    except Exception as e:
        escribir_error(f"No se pudo crear carpeta destino: {str(e)}")

def nombre_archivo_seguro(nombre_base: str) -> str:
    """Limita longitud total y elimina caracteres prohibidos"""
    nombre_limpio = limpiar_nombre(nombre_base)[:50]  # Más corto para rutas largas
    return f"{nombre_limpio}.mp4"

# ─────────────────────────────────────────────────────────────
# 🛠️ 4. MOTOR A: API PÚBLICA ESTABLE (VERIFICACIÓN DE DATOS)
# ─────────────────────────────────────────────────────────────
def motor_api_publica(enlace: str) -> Tuple[bool, str, str]:
    """Usa API con respaldo, valida que existan todos los campos"""
    try:
        url_api = "https://api.tikwm.com/"
        respuesta = SESION.post(
            url_api,
            json={"url": enlace, "hd": 1},
            timeout=20
        )
        respuesta.raise_for_status()
        datos = respuesta.json()

        if not datos.get("success") or not datos.get("data"):
            return False, "", ""

        data = datos["data"]
        enlace_mp4 = (
            data.get("play_hd") or
            data.get("play") or
            data.get("nwm_video_url_HQ") or
            data.get("nwm_video_url")
        )

        if not enlace_mp4:
            escribir_error("API devolvió respuesta exitosa pero sin enlace MP4")
            return False, "", ""

        titulo = nombre_archivo_seguro(data.get("title", "Sin_titulo"))
        return True, enlace_mp4, titulo

    except (Timeout, ConnectionError, HTTPError) as e:
        escribir_error(f"Motor API falló: {str(e)[:60]}")
        return False, "", ""
    except RequestException as e:
        escribir_error(f"Error de red en API: {str(e)[:60]}")
        return False, "", ""

# ─────────────────────────────────────────────────────────────
# 🛠️ 5. MOTOR B: EXTRACCIÓN SEGURA SIN DEPENDER DE CLASES HTML
# ─────────────────────────────────────────────────────────────
def motor_extraccion_segura(enlace: str) -> Tuple[bool, str, str]:
    """Extrae enlaces MP4 buscando patrones generales, no depende de clases"""
    try:
        url_servicio = "https://ssstik.io/abc"
        respuesta = SESION.post(
            url_servicio,
            data={"id": enlace, "locale": "es"},
            timeout=20,
            headers={"Referer": "https://ssstik.io/es"}
        )
        respuesta.raise_for_status()
        html = respuesta.text

        # Busca cualquier enlace MP4 válido, sin importar clase o texto
        patrones = [
            r'https?://[^"\']+\.mp4[^"\']*',
            r'https?://[^"\']+cdn[^"\']+\.mp4[^"\']*'
        ]

        enlaces_mp4 = []
        for patron in patrones:
            coincidencias = re.findall(patron, html, re.IGNORECASE)
            enlaces_mp4.extend(coincidencias)

        if not enlaces_mp4:
            return False, "", ""

        enlace_valido = enlaces_mp4[0]
        titulo = nombre_archivo_seguro("Video_TikTok")
        return True, enlace_valido, titulo

    except RequestException as e:
        escribir_error(f"Motor extracción falló: {str(e)[:60]}")
        return False, "", ""

# ─────────────────────────────────────────────────────────────
# 🛠️ 6. DESCARGA CON VALIDACIÓN DE CONTENIDO E INTEGRIDAD
# ─────────────────────────────────────────────────────────────
def descargar_y_validar(enlace_mp4: str, nombre_archivo: str) -> Tuple[bool, str]:
    """Descarga y comprueba que sea MP4 válido y completo"""
    ruta_completa = os.path.join(CARPETA_TIKTOK, nombre_archivo)

    try:
        with SESION.get(enlace_mp4, stream=True, timeout=30) as resp:
            resp.raise_for_status()

            # Verificar tipo de contenido
            tipo_contenido = resp.headers.get("Content-Type", "").lower()
            if "video/mp4" not in tipo_contenido and "application/octet-stream" not in tipo_contenido:
                escribir_error(f"El enlace no es un video: {tipo_contenido}")
                return False, "❌ El recurso no es un archivo de video"

            # Verificar tamaño esperado
            tamano_esperado = int(resp.headers.get("Content-Length", 0))
            tamano_descargado = 0

            with open(ruta_completa, "wb") as f:
                for trozo in resp.iter_content(chunk_size=16384):
                    if trozo:
                        tamano_descargado += len(trozo)
                        f.write(trozo)

            # Validar integridad
            if tamano_esperado > 0 and tamano_descargado < tamano_esperado:
                os.remove(ruta_completa)
                escribir_error(f"Descarga incompleta: {tamano_descargado}/{tamano_esperado} bytes")
                return False, "❌ Descarga interrumpida o incompleta"

        actualizar_carpeta(CARPETA_TIKTOK)
        return True, f"✅ TikTok listo: {nombre_archivo[:-4]}"

    except RequestException as e:
        escribir_error(f"Error descargando archivo: {str(e)[:60]}")
        if os.path.exists(ruta_completa):
            os.remove(ruta_completa)
        return False, f"❌ Fallo en descarga: {str(e)[:70]}"

# ─────────────────────────────────────────────────────────────
# 📥 FUNCIÓN PRINCIPAL CON REINTENTOS Y MOTORES EN CADENA
# ─────────────────────────────────────────────────────────────
def descargar_tiktok(enlace: str) -> Tuple[bool, str]:
    asegurar_carpeta_destino()
    enlace = enlace.strip()

    if not es_enlace_tiktok_valido(enlace):
        return False, "❌ Enlace no es válido o no pertenece a TikTok"

    enlace_ok = resolver_enlace_corto(enlace)
    print(f"\n🎬 Procesando: {enlace_ok[:75]}...")

    # Lista de motores probados secuencialmente
    motores = [
        ("API Pública", motor_api_publica),
        ("Extracción Segura", motor_extraccion_segura)
    ]

    for intento in range(REINTENTOS):
        for nombre_motor, funcion in motores:
            print(f"🔹 Intento {intento+1}/{REINTENTOS} | Usando: {nombre_motor}...")
            ok, mp4, titulo = funcion(enlace_ok)

            if ok and mp4:
                return descargar_y_validar(mp4, titulo)

        # Espera progresiva antes de reintentar
        espera = ESPERA_ENTRE_PET * (2 ** intentos)
        print(f"⏳ Esperando {int(espera)}s antes de volver a intentar...")
        time.sleep(espera)

    escribir_error(f"Fallaron todos los métodos después de {REINTENTOS} intentos: {enlace_ok}")
    return False, "❌ No se pudo obtener el video después de varios intentos"
