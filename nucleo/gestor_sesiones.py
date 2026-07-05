import requests
import random
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from configuracion.base import USER_AGENTS
from configuracion.limites import MAX_CONEXIONES_SIMULTANEAS

class GestorSesiones:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(GestorSesiones, cls).__new__(cls)
            cls._instance.session = cls._instance._crear_sesion()
        return cls._instance

    def _crear_sesion(self):
        session = requests.Session()
        retry_strategy = Retry(
            total=3,
            backoff_factor=1,
            status_forcelist=[429, 500, 502, 503, 504],
        )
        adapter = HTTPAdapter(
            pool_connections=MAX_CONEXIONES_SIMULTANEAS,
            pool_maxsize=MAX_CONEXIONES_SIMULTANEAS,
            max_retries=retry_strategy
        )
        session.mount("http://", adapter)
        session.mount("https://", adapter)
        session.headers.update({"User-Agent": random.choice(USER_AGENTS)})
        return session

    def get_session(self):
        return self.session

gestor_sesiones = GestorSesiones()
