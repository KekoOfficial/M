import os
from urllib.parse import urlencode
from configuracion.base import CARPETA_INSTAGRAM
from nucleo.gestor_sesiones import gestor_sesiones
from nucleo.cache_rutas import cache_rutas
from nucleo.motor_descarga import MotorDescargaPRO

class InstagramDownloader:
    def __init__(self):
        self.output_dir = CARPETA_INSTAGRAM
        os.makedirs(self.output_dir, exist_ok=True)
        self.session = gestor_sesiones.get_session()
        self.motor = MotorDescargaPRO()

    def obtener_enlace(self, url):
        try:
            payload = urlencode({"url": url})
            resp = self.session.post("https://sssinstagram.com/api/instagram", data=payload, headers={"Content-Type": "application/x-www-form-urlencoded"}, timeout=15)
            data = resp.json()
            if data.get("success"):
                return data["video"].get("url") or data["video"].get("download"), data.get("title", "Instagram")
        except: pass
        return None, None

    def descargar(self, url):
        v_url, titulo = cache_rutas.obtener(url)
        if not v_url:
            v_url, titulo = self.obtener_enlace(url)
            if v_url: cache_rutas.guardar(url, v_url, titulo)

        if not v_url: return False, "Error IG"

        safe_title = "".join([c for c in titulo if c.isalnum() or c in (' ', '_')]).strip()[:50]
        file_path = os.path.join(self.output_dir, f"{safe_title}.mp4")
        return self.motor.descargar(v_url, file_path)
