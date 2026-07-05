import os
import threading
from concurrent.futures import ThreadPoolExecutor
from nucleo.gestor_sesiones import gestor_sesiones
from configuracion.limites import TAMANO_FRAGMENTO, HILOS_POR_ARCHIVO
from nucleo.logger_pro import logger

class DescargaParalela:
    def __init__(self):
        self.session = gestor_sesiones.get_session()

    def descargar_fragmento(self, url, inicio, fin, ruta_temp, frag_idx):
        headers = {'Range': f'bytes={inicio}-{fin}'}
        try:
            resp = self.session.get(url, headers=headers, stream=True, timeout=20)
            resp.raise_for_status()
            with open(f"{ruta_temp}.part{frag_idx}", 'wb') as f:
                for chunk in resp.iter_content(chunk_size=TAMANO_FRAGMENTO):
                    if chunk:
                        f.write(chunk)
            return True
        except Exception as e:
            logger.error(f"Error en fragmento {frag_idx}: {e}")
            return False

    def descargar(self, url, ruta_final):
        try:
            head = self.session.head(url, allow_redirects=True, timeout=10)
            tamano_total = int(head.headers.get('content-length', 0))

            if tamano_total <= 0:
                return False, "No se pudo determinar el tamaño del archivo"

            # Dividir en fragmentos
            fragmento_tam = tamano_total // HILOS_POR_ARCHIVO
            futuros = []

            logger.info(f"[info]Iniciando descarga paralela ({HILOS_POR_ARCHIVO} hilos)...[/info]")

            with ThreadPoolExecutor(max_workers=HILOS_POR_ARCHIVO) as executor:
                for i in range(HILOS_POR_ARCHIVO):
                    inicio = i * fragmento_tam
                    fin = (i + 1) * fragmento_tam - 1 if i < HILOS_POR_ARCHIVO - 1 else tamano_total - 1
                    futuros.append(executor.submit(self.descargar_fragmento, url, inicio, fin, ruta_final, i))

            # Verificar resultados
            if all(f.result() for f in futuros):
                # Unir fragmentos
                with open(ruta_final, 'wb') as f_final:
                    for i in range(HILOS_POR_ARCHIVO):
                        part_path = f"{ruta_final}.part{i}"
                        with open(part_path, 'rb') as f_part:
                            f_final.write(f_part.read())
                        os.remove(part_path)
                return True, "Descarga completada"

            return False, "Algunos fragmentos fallaron"

        except Exception as e:
            return False, str(e)
