from plataformas.youtube.videos import YouTubeDownloader
from nucleo.logger_pro import logger

class CanalProDownloader(YouTubeDownloader):
    def normalizar_canal_url(self, url):
        if "/videos" not in url and any(x in url for x in ["/@", "/channel/", "/c/", "/user/"]):
            url = url.split("?")[0].rstrip("/") + "/videos"
        return url

    def descargar(self, url):
        url_optimizada = self.normalizar_canal_url(url)
        logger.info(f"[highlight]📺 Procesando Canal: {url_optimizada}[/highlight]")
        return super().descargar(url_optimizada)
