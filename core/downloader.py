from core.detector import Detector
from engines.youtube import YouTubeDownloader
from engines.tiktok import TikTokDownloader
from engines.instagram import InstagramDownloader
from engines.facebook import FacebookDownloader
from engines.generic import GenericDownloader

class Downloader:
    def __init__(self):
        self.engines = {
            "youtube": YouTubeDownloader(),
            "tiktok": TikTokDownloader(),
            "instagram": InstagramDownloader(),
            "facebook": FacebookDownloader(),
            "generic": GenericDownloader()
        }

    def download(self, url: str) -> tuple[bool, str]:
        platform = Detector.detect(url)
        if platform == "unknown":
            return False, f"Plataforma no soportada para el enlace: {url}"

        engine = self.engines.get(platform)
        if not engine:
            return False, f"Motor no implementado para: {platform}"

        try:
            return engine.descargar(url)
        except Exception as e:
            return False, str(e)
