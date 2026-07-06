import queue
import threading
import time
import json
import os
from nucleo.logger_pro import logger, console
from nucleo.validador_universal import ValidadorUniversal
from plataformas.youtube_pro import YouTubeDownloader
from plataformas.tiktok_pro import TikTokDownloader
from plataformas.instagram_pro import InstagramDownloader
from plataformas.facebook_pro import FacebookDownloader
from configuracion.base import RUTA_COLA_JSON

class GestorCola:
    def __init__(self, gestor_duplicados):
        self.cola = queue.Queue()
        self.lista_cola = []
        self.gestor_duplicados = gestor_duplicados
        self.activo = False
        self.worker_thread = None
        self.pendientes = 0
        self.completados = 0
        self._cargar_cola_persistente()

    def _cargar_cola_persistente(self):
        if os.path.exists(RUTA_COLA_JSON):
            try:
                with open(RUTA_COLA_JSON, 'r', encoding='utf-8') as f:
                    tareas = json.load(f)
                    for t in tareas:
                        self.agregar_tarea(t['url'], guardar=False)
                logger.info(f"[info]🔄 Se recuperaron {len(tareas)} tareas pendientes.[/info]")
            except:
                pass

    def _guardar_cola_persistente(self):
        tareas = [{"url": t[0]} for t in list(self.cola.queue)]
        try:
            with open(RUTA_COLA_JSON, 'w', encoding='utf-8') as f:
                json.dump(tareas, f)
        except:
            pass

    def agregar_tarea(self, url, guardar=True):
        plataforma = ValidadorUniversal.detectar_plataforma(url)
        if plataforma == "desconocido":
            return False

        self.cola.put((url, plataforma))
        self.pendientes += 1
        if guardar:
            self._guardar_cola_persistente()
        return True

    def iniciar_worker(self):
        if not self.worker_thread or not self.worker_thread.is_alive():
            self.activo = True
            self.worker_thread = threading.Thread(target=self._procesar_cola, daemon=True)
            self.worker_thread.start()
            logger.info("[success]▶️ Motor de descarga iniciado.[/success]")

    def ver_cola(self):
        return list(self.cola.queue)

    def _obtener_downloader(self, url, plataforma):
        if plataforma == "youtube":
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
                        logger.info(f"[highlight]⚡ Descargando ({self.pendientes} rest.): {url[:40]}...[/highlight]")
                        ok, mensaje = downloader.descargar(url)
                        if ok:
                            self.gestor_duplicados.registrar(url, mensaje, plataforma)
                            self.completados += 1

                    self.cola.task_done()
                    self.pendientes -= 1
                    self._guardar_cola_persistente()
                else:
                    time.sleep(1)
            except:
                continue

    def detener(self):
        self.activo = False
