import re
from urllib.parse import urlparse

class ValidadorUniversal:
    @staticmethod
    def limpiar_enlace(url):
        return url.strip()

    @staticmethod
    def detectar_plataforma(url):
        url = url.lower()
        if any(x in url for x in ["youtube.com", "youtu.be", "music.youtube.com"]):
            return "youtube"
        if "instagram.com" in url:
            return "instagram"
        if "tiktok.com" in url:
            return "tiktok"
        if any(x in url for x in ["facebook.com", "fb.watch"]):
            return "facebook"
        return "desconocido"

    @staticmethod
    def es_canal_youtube(url):
        return any(x in url.lower() for x in ["/@", "/channel/", "/c/", "/user/"])
