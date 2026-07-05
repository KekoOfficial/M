import logging
from rich.console import Console
from rich.logging import RichHandler
from rich.theme import Theme
from configuracion.base import RUTA_LOGS

# Configuración de colores Rich
custom_theme = Theme({
    "info": "cyan",
    "warning": "yellow",
    "error": "bold red",
    "success": "bold green",
    "highlight": "magenta"
})

console = Console(theme=custom_theme)

def configurar_logger():
    # Asegurar que el directorio de logs existe
    import os
    os.makedirs(os.path.dirname(RUTA_LOGS), exist_ok=True)

    logging.basicConfig(
        level=logging.INFO,
        format="%(message)s",
        datefmt="[%X]",
        handlers=[
            RichHandler(console=console, rich_tracebacks=True, markup=True),
            logging.FileHandler(RUTA_LOGS, encoding="utf-8")
        ]
    )
    return logging.getLogger("MPRO")

logger = configurar_logger()
