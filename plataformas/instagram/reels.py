import os
import random
from urllib.parse import urlencode
from configuracion.base import CARPETA_VIDEOS
from nucleo.logger_pro import logger
from nucleo.gestor_sesiones import gestor_sesiones
from nucleo.cache_rutas import cache_rutas
from nucleo.descarga_paralela import DescargaParalela
from nucleo.gestor_velocidad import gestor_velocidad

class InstagramDownloader:
    def __init__(self):
        self.output_dir = os.path.join(CARPETA_VIDEOS, "Instagram")
        os.makedirs(self.output_dir, exist_ok=True)
        self.api_url = "https://sssinstagram.com/api/instagram"
        self.session = gestor_sesiones.get_session()
        self.parallel = DescargaParalela()

    def obtener_enlace_directo(self, url):
        try:
            headers = {
                "X-Requested-With": "XMLHttpRequest",
                "Content-Type": "application/x-www-form-urlencoded"
            }
            payload = urlencode({"url": url})
            resp = self.session.post(self.api_url, data=payload, headers=headers, timeout=15)
            data = resp.json()
            if data.get("success") and data.get("video"):
                return data["video"].get("url") or data["video"].get("download"), data.get("title", "Instagram_Post")
            return None, None
        except:
            return None, None

    def descargar(self, url):
        gestor_velocidad.optimizar_descarga("instagram")

        # 1. Consultar Caché
        video_url, titulo = cache_rutas.obtener(url)

        if not video_url:
            # 2. Consultar API
            video_url, titulo = self.obtener_enlace_directo(url)
            if video_url:
                cache_rutas.guardar(url, video_url, titulo)

        if not video_url:
            return False, "No se pudo obtener enlace de Instagram"

        # 3. Descarga Paralela
        try:
            safe_title = "".join([c for c in titulo if c.isalnum() or c in (' ', '_')]).strip()[:50]
            file_path = os.path.join(self.output_dir, f"{safe_title}.mp4")

            ok, msg = self.parallel.descargar(video_url, file_path)
            if ok:
                logger.info(f"[success]✅ Instagram listo (⚡ Rápido): {safe_title}[/success]")
                return True, safe_title
            return False, msg
        except Exception as e:
            return False, str(e)
