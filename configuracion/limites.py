import os

# 🧠 LÍMITES Y RENDIMIENTO EXTREMO
MAX_CONEXIONES_SIMULTANEAS = 6       # Equilibrio perfecto velocidad/estabilidad
MAX_CONEXIONES_YOUTUBE = 8
MAX_CONEXIONES_OTROS = 5

# 📥 DESCARGA EN BLOQUES
TAMANO_FRAGMENTO = 32 * 1024         # 32 KB por trozo optimizado para disco
HILOS_POR_ARCHIVO = 4                # Descarga paralela interna

# REINTENTOS
MAX_REINTENTOS_RED = 5
MAX_REINTENTOS_FRAG = 15
REINTENTO_RAPIDO = 2                 # Reintentos rápidos antes de cambiar motor

# 🕒 TIEMPOS (Segundos)
ESPERA_MINIMA = 0.5                  # Mínima espera entre peticiones
TIMEOUT_PETICION = 30
ESPERA_ANTIBLOQUEO = 10

# 🧠 CACHÉ DE RUTAS Y ENLACES
USAR_CACHE = True
CACHE_DURACION = 900                 # 15 minutos (900 seg) de caché para enlaces directos
EXPIRACION_CACHE_DIAS = 7            # Días para la DB histórica
