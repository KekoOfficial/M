import queue
import threading
import time
from nucleo.logger_pro import logger, console
from nucleo.validador_universal import ValidadorUniversal
from plataformas.youtube.videos import YouTubeDownloader
from plataformas.youtube.canales_pro import CanalProDownloader
from plataformas.tiktok.motor_tikwm import TikTokDownloader
from plataformas.instagram.reels import InstagramDownloader
from plataformas.facebook.videos import FacebookDownloader

class GestorCola:
    def __init__(self, gestor_duplicados):
        self.cola = queue.Queue()
        self.gestor_duplicados = gestor_duplicados
        self.activo = True
        self.worker_thread = threading.Thread(target=self._procesar_cola, daemon=True)
        self.worker_thread.start()
        self.pendientes = 0

    def agregar_tarea(self, url):
        plataforma = ValidadorUniversal.detectar_plataforma(url)
        if plataforma == "desconocido":
            logger.error(f"[error]Plataforma no soportada: {url}[/error]")
            return False

        self.cola.put((url, plataforma))
        self.pendientes += 1
        logger.info(f"[success]📥 Agregado a la cola ({self.pendientes} pendientes): {url[:50]}...[/success]")
        return True

    def _obtener_downloader(self, url, plataforma):
        if plataforma == "youtube":
            if ValidadorUniversal.es_canal_youtube(url):
                return CanalProDownloader()
            return YouTubeDownloader()
        elif plataforma == "tiktok":
            return TikTokDownloader()
        elif plataforma == "instagram":
            return InstagramDownloader()
        elif plataforma == "facebook":
            return FacebookDownloader()
        return None

    def _procesar_cola(self):
        while self.activo:
            try:
                if not self.cola.empty():
                    url, plataforma = self.cola.get(timeout=1)
                    downloader = self._obtener_downloader(url, plataforma)

                    if downloader:
                        # Control de duplicados antes de iniciar
                        if self.gestor_duplicados.existe(url):
                             logger.warning(f"[warning]Saltando duplicado: {url[:50]}...[/warning]")
                        else:
                            try:
                                ok, mensaje = downloader.descargar(url)
                                if ok:
                                    self.gestor_duplicados.registrar(url, mensaje, plataforma)
                            except Exception as e:
                                logger.error(f"[error]Fallo en descarga: {e}[/error]")

                    self.cola.task_done()
                    self.pendientes -= 1
                else:
                    time.sleep(0.5)
            except queue.Empty:
                continue
            except Exception as e:
                logger.error(f"Error en el worker: {e}")
                time.sleep(1)

    def detener(self):
        self.activo = False
        self.cola.join()
