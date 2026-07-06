import os
import yt_dlp
from configuracion.base import CARPETA_FACEBOOK
from configuracion.formatos import CALIDAD_VIDEO_DEFAULT

class FacebookDownloader:
    def __init__(self):
        self.output_dir = CARPETA_FACEBOOK
        os.makedirs(self.output_dir, exist_ok=True)

    def descargar(self, url):
        try:
            opts = {'format': CALIDAD_VIDEO_DEFAULT, 'outtmpl': f"{self.output_dir}/%(title)s.%(ext)s", 'quiet': True}
            with yt_dlp.YoutubeDL(opts) as ydl:
                info = ydl.extract_info(url, download=True)
                return True, info.get('title', 'Facebook')
        except Exception as e:
            return False, str(e)
