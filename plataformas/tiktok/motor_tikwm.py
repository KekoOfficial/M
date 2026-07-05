import os
import random
import re
from configuracion.base import CARPETA_VIDEOS
from configuracion.limites import REINTENTO_RAPIDO
from nucleo.logger_pro import logger
from nucleo.gestor_sesiones import gestor_sesiones
from nucleo.cache_rutas import cache_rutas
from nucleo.descarga_paralela import DescargaParalela
from nucleo.gestor_velocidad import gestor_velocidad

class TikTokDownloader:
    def __init__(self):
        self.output_dir = os.path.join(CARPETA_VIDEOS, "TikTok")
        os.makedirs(self.output_dir, exist_ok=True)
        self.session = gestor_sesiones.get_session()
        self.parallel = DescargaParalela()

    def motor_tikwm(self, url):
        try:
            api_url = "https://api.tikwm.com/"
            payload = {"url": url, "hd": 1}
            resp = self.session.post(api_url, data=payload, timeout=15)
            data = resp.json()
            if data.get("success") and data.get("data"):
                return data["data"].get("play_hd") or data["data"].get("play"), data["data"].get("title", "TikTok_Video")
        except:
            pass
        return None, None

    def descargar(self, url):
        gestor_velocidad.optimizar_descarga("tiktok")

        # 1. Consultar Caché
        video_url, titulo = cache_rutas.obtener(url)

        if not video_url:
            # 2. Consultar API
            video_url, titulo = self.motor_tikwm(url)
            if video_url:
                cache_rutas.guardar(url, video_url, titulo)

        if not video_url:
            # Motor de emergencia (yt-dlp)
            import yt_dlp
            logger.info("[warning]API falló. Usando motor de emergencia...[/warning]")
            try:
                ydl_opts = {
                    'format': 'bestvideo+bestaudio/best',
                    'outtmpl': os.path.join(self.output_dir, '%(title)s.%(ext)s'),
                    'quiet': True, 'no_warnings': True,
                    'concurrent_fragments': 5,
                }
                with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                    info = ydl.extract_info(url, download=True)
                    return True, info.get('title', 'TikTok_Emergencia')
            except Exception as e:
                return False, f"Fallo total: {e}"

        # 3. Descarga Paralela de Alta Velocidad
        try:
            safe_title = re.sub(r'[\\/*?:"<>|]', "", titulo).strip()[:50] or "TikTok_Video"
            file_path = os.path.join(self.output_dir, f"{safe_title}.mp4")

            ok, msg = self.parallel.descargar(video_url, file_path)
            if ok:
                logger.info(f"[success]✅ TikTok listo (⚡ Rápido): {safe_title}[/success]")
                return True, safe_title
            return False, msg
        except Exception as e:
            return False, str(e)
