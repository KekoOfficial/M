import os
import re
from configuracion.base import CARPETA_TIKTOK
from nucleo.logger_pro import logger
from nucleo.gestor_sesiones import gestor_sesiones
from nucleo.cache_rutas import cache_rutas
from nucleo.motor_descarga import MotorDescargaPRO

class TikTokDownloader:
    def __init__(self):
        self.output_dir = CARPETA_TIKTOK
        os.makedirs(self.output_dir, exist_ok=True)
        self.session = gestor_sesiones.get_session()
        self.motor = MotorDescargaPRO()

    def motor_tikwm(self, url):
        try:
            resp = self.session.post("https://api.tikwm.com/", data={"url": url, "hd": 1}, timeout=15)
            data = resp.json()
            if data.get("success"):
                return data["data"].get("play_hd") or data["data"].get("play"), data["data"].get("title", "TikTok")
        except: pass
        return None, None

    def descargar(self, url):
        video_url, titulo = cache_rutas.obtener(url)
        if not video_url:
            video_url, titulo = self.motor_tikwm(url)
            if video_url: cache_rutas.guardar(url, video_url, titulo)

        if not video_url:
            # Fallback yt-dlp
            import yt_dlp
            try:
                with yt_dlp.YoutubeDL({'outtmpl': f"{self.output_dir}/%(title)s.%(ext)s", 'quiet': True}) as ydl:
                    info = ydl.extract_info(url, download=True)
                    return True, info.get('title')
            except: return False, "Fallo"

        safe_title = re.sub(r'[\\/*?:"<>|]', "", titulo).strip()[:50]
        file_path = os.path.join(self.output_dir, f"{safe_title}.mp4")
        return self.motor.descargar(video_url, file_path)
