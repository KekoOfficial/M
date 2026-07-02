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
# 🎯 CONFIGURACIÓN
# ─────────────────────────────────────────────────────────────
USER_AGENTS = [
    "Mozilla/5.0 (Linux; Android 14; SM-S928B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/132.0.0.0 Mobile Safari/537.36",
    "Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Mobile/15E148 Safari/604.1"
]

SESION = requests.Session()
SESION.headers.update({"User-Agent": random.choice(USER_AGENTS)})

# ─────────────────────────────────────────────────────────────
# 🛠️ VALIDACIÓN FLEXIBLE (AHORA SÍ FUNCIONA CON TODOS)
# ─────────────────────────────────────────────────────────────
def es_enlace_tiktok_valido(enlace: str) -> bool:
    enlace = enlace.lower().strip()
    dominios = ["vt.tiktok.com", "vm.tiktok.com", "tiktok.com", "www.tiktok.com"]
    return any(d in enlace for d in dominios)

def resolver_enlace_corto(enlace: str) -> str:
    if "vt.tiktok.com/" in enlace or "vm.tiktok.com/" in enlace:
        try:
            return SESION.head(enlace, allow_redirects=True, timeout=15).url
        except RequestException:
            return enlace
    return enlace

# ─────────────────────────────────────────────────────────────
# 🛠️ CARPETA Y NOMBRES
# ─────────────────────────────────────────────────────────────
def asegurar_carpeta():
    os.makedirs(CARPETA_TIKTOK, exist_ok=True)
    try: os.chmod(CARPETA_TIKTOK, 0o755)
    except: pass

def nombre_seguro(texto: str) -> str:
    return limpiar_nombre(texto or "Video_TikTok")[:50] + ".mp4"

# ─────────────────────────────────────────────────────────────
# 🛠️ MOTORES DE DESCARGA
# ─────────────────────────────────────────────────────────────
def motor_tikwm(enlace: str) -> Tuple[bool, str, str]:
    try:
        r = SESION.post("https://api.tikwm.com/", json={"url": enlace, "hd":1}, timeout=20)
        r.raise_for_status()
        d = r.json()
        if d.get("success") and d.get("data"):
            mp4 = d["data"].get("play_hd") or d["data"].get("play")
            if mp4: return True, mp4, nombre_seguro(d["data"].get("title"))
        return False, "", ""
    except RequestException:
        return False, "", ""

def motor_ssstik(enlace: str) -> Tuple[bool, str, str]:
    try:
        r = SESION.post("https://ssstik.io/abc", data={"id": enlace, "locale":"es"}, timeout=20, headers={"Referer":"https://ssstik.io/es"})
        r.raise_for_status()
        mp4 = re.search(r'https?://[^"\']+\.mp4[^"\']*', r.text(), re.I)
        if mp4: return True, mp4.group(0), nombre_seguro("")
        return False, "", ""
    except RequestException:
        return False, "", ""

# ─────────────────────────────────────────────────────────────
# 🛠️ DESCARGA SEGURA
# ─────────────────────────────────────────────────────────────
def guardar_video(enlace: str, nombre: str) -> Tuple[bool, str]:
    ruta = os.path.join(CARPETA_TIKTOK, nombre)
    try:
        with SESION.get(enlace, stream=True, timeout=30) as r:
            r.raise_for_status()
            if "video/mp4" not in r.headers.get("Content-Type","") and "octet-stream" not in r.headers.get("Content-Type",""):
                return False, "No es un video"
            with open(ruta, "wb") as f:
                for t in r.iter_content(16384): f.write(t)
        actualizar_carpeta(CARPETA_TIKTOK)
        return True, f"✅ Listo: {nombre[:-4]}"
    except Exception as e:
        if os.path.exists(ruta): os.remove(ruta)
        escribir_error(f"Fallo guardando: {str(e)[:50]}")
        return False, f"❌ {str(e)[:60]}"

# ─────────────────────────────────────────────────────────────
# 📥 FUNCIÓN PRINCIPAL
# ─────────────────────────────────────────────────────────────
def descargar_tiktok(enlace: str) -> Tuple[bool, str]:
    asegurar_carpeta()
    enlace = enlace.strip()

    if not es_enlace_tiktok_valido(enlace):
        return False, "❌ Enlace no reconocido como TikTok"

    enlace_ok = resolver_enlace_corto(enlace)
    print(f"\n🎬 Procesando: {enlace_ok[:70]}...")

    for intento in range(REINTENTOS):
        for nombre, funcion in [("TikWM", motor_tikwm), ("SSSTik", motor_ssstik)]:
            print(f"🔹 Intento {intento+1} → {nombre}...")
            ok, mp4, titulo = funcion(enlace_ok)
            if ok and mp4: return guardar_video(mp4, titulo)
        time.sleep(ESPERA_ENTRE_PET * (intento+1))

    return False, "❌ Fallaron todos los métodos"
