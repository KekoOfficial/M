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
# 🎯 CONFIGURACIÓN GENERAL
# ─────────────────────────────────────────────────────────────
USER_AGENTS = [
    "Mozilla/5.0 (Linux; Android 14; SM-S928B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/132.0.0.0 Mobile Safari/537.36",
    "Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Mobile/15E148 Safari/604.1",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/132.0.0.0 Safari/537.36"
]

# ─────────────────────────────────────────────────────────────
# 🛠️ PASO 1: RESOLVER ENLACES CORTOS
# ─────────────────────────────────────────────────────────────
def resolver_enlace_corto(enlace: str) -> str:
    if "vt.tiktok.com/" in enlace or "vm.tiktok.com/" in enlace:
        try:
            h = {"User-Agent": random.choice(USER_AGENTS)}
            r = requests.head(enlace, headers=h, allow_redirects=True, timeout=15)
            return r.url
        except:
            return enlace
    return enlace

# ─────────────────────────────────────────────────────────────
# 🛠️ MÉTODO A: MOTOR TIKCDN (SIN MARCA DE AGUA)
# ─────────────────────────────────────────────────────────────
def motor_tikcdn(enlace: str) -> tuple[bool, str, str]:
    try:
        api = "https://api.tikcdn.io/"
        h = {
            "User-Agent": random.choice(USER_AGENTS),
            "Content-Type": "application/json"
        }
        datos = {"url": enlace}
        resp = requests.post(api, json=datos, headers=h, timeout=20)
        resp.raise_for_status()
        res = resp.json()

        if res.get("success") and res.get("video"):
            mp4 = res["video"].get("url") or res["video"].get("hd") or res["video"].get("play")
            titulo = limpiar_nombre(res.get("title", "Sin_titulo"))[:60]
            return True, mp4, titulo
        return False, "", ""
    except Exception as e:
        escribir_error(f"TikCDN falló: {str(e)[:50]}")
        return False, "", ""

# ─────────────────────────────────────────────────────────────
# 🛠️ MÉTODO B: MOTOR SNAPTIK (RESPALDO SEGURO)
# ─────────────────────────────────────────────────────────────
def motor_snaptik(enlace: str) -> tuple[bool, str, str]:
    try:
        api = "https://snaptik.app/abc.php"
        h = {
            "User-Agent": random.choice(USER_AGENTS),
            "Referer": "https://snaptik.app/",
            "Content-Type": "application/x-www-form-urlencoded",
            "X-Requested-With": "XMLHttpRequest"
        }
        datos = {"url": enlace, "locale": "es"}
        resp = requests.post(api, data=datos, headers=h, timeout=20)
        resp.raise_for_status()
        html = resp.text

        mp4 = re.search(r'href="(https?://[^"]+\.mp4[^"]*)"[^>]*>Download', html, re.I)
        if not mp4:
            return False, "", ""
        mp4_url = mp4.group(1)

        titulo = re.search(r'<p class="mt-3[^>]*>([^<]+)</p>', html)
        titulo = limpiar_nombre(titulo.group(1).strip())[:60] if titulo else "Sin_titulo"
        return True, mp4_url, titulo
    except Exception as e:
        escribir_error(f"Snaptik falló: {str(e)[:50]}")
        return False, "", ""

# ─────────────────────────────────────────────────────────────
# 🛠️ DESCARGA DIRECTA SIN YT-DLP (MÁS ESTABLE)
# ─────────────────────────────────────────────────────────────
def descargar_archivo_directo(enlace_mp4: str, nombre: str) -> tuple[bool, str]:
    try:
        ruta_salida = f"{CARPETA_TIKTOK}/{nombre}.mp4"
        h = {"User-Agent": random.choice(USER_AGENTS)}
        resp = requests.get(enlace_mp4, headers=h, stream=True, timeout=30)
        resp.raise_for_status()

        with open(ruta_salida, "wb") as f:
            for trozo in resp.iter_content(chunk_size=8192):
                if trozo:
                    f.write(trozo)

        actualizar_carpeta(CARPETA_TIKTOK)
        return True, f"✅ TikTok listo: {nombre[:50]}"
    except Exception as e:
        escribir_error(f"Descarga fallida: {str(e)[:60]}")
        return False, f"❌ No se pudo guardar: {str(e)[:70]}"

# ─────────────────────────────────────────────────────────────
# 📥 FUNCIÓN PRINCIPAL (MOTORES EN CADENA)
# ─────────────────────────────────────────────────────────────
def descargar_tiktok(enlace: str) -> tuple[bool, str]:
    enlace = enlace.strip()
    if not re.match(r"^https?://(www\.)?(vt\.|vm\.|)tiktok\.com/", enlace):
        return False, "❌ No es enlace válido de TikTok"

    enlace_ok = resolver_enlace_corto(enlace)
    print(f"\n🎬 Procesando: {enlace_ok[:75]}...")

    # Lista de motores en orden: si falla uno pasa al siguiente
    motores = [
        ("TikCDN", motor_tikcdn),
        ("Snaptik", motor_snaptik)
    ]

    for nombre_motor, funcion in motores:
        print(f"🔹 Usando motor: {nombre_motor}...")
        ok, mp4, titulo = funcion(enlace_ok)
        if ok and mp4:
            return descargar_archivo_directo(mp4, titulo)
        time.sleep(2)

    # Si todos fallan
    escribir_error(f"Todos los motores fallaron para: {enlace_ok}")
    return False, "❌ No se pudo obtener el video | Probá en unos minutos"
