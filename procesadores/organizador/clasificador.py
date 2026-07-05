import os
import shutil
from configuracion.base import CARPETA_MUSICA, CARPETA_VIDEOS
from nucleo.logger_pro import logger

class Clasificador:
    @staticmethod
    def organizar_por_plataforma(archivo, plataforma):
        # Esta lógica ya está integrada en los outtmpl de los módulos,
        # pero esto sirve para organización extra si fuera necesaria.
        dest_dir = os.path.join(CARPETA_MUSICA if plataforma == "youtube" else CARPETA_VIDEOS, plataforma.capitalize())
        os.makedirs(dest_dir, exist_ok=True)
        # Lógica de movimiento si el archivo se descargó en temporal
        return dest_dir
