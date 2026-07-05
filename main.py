import sys
import os

# Añadir el directorio raíz al path para que los imports funcionen
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    from interfaces.consola import InterfazConsola
    from nucleo.validador_universal import ValidadorUniversal
    from nucleo.logger_pro import logger, console
    from nucleo.gestor_duplicados import GestorDuplicados
    from plataformas.youtube.videos import YouTubeDownloader
    from plataformas.youtube.canales_pro import CanalProDownloader
    from plataformas.tiktok.motor_tikwm import TikTokDownloader
    from plataformas.instagram.reels import InstagramDownloader
    from plataformas.facebook.videos import FacebookDownloader
except ImportError as e:
    print("\n" + "="*60)
    print("❌ ERROR DE DEPENDENCIAS / DEPENDENCY ERROR")
    print("="*60)
    print(f"Falta una librería necesaria: {e}")
    print("\nEjecute el siguiente comando para instalar todo:")
    print("pip install -r requirements.txt")
    print("="*60 + "\n")
    sys.exit(1)

def main():
    InterfazConsola.mostrar_banner()
    gestor_duplicados = GestorDuplicados()

    while True:
        InterfazConsola.mostrar_menu()
        entrada = InterfazConsola.pedir_enlace().strip()

        if entrada.lower() in ['salir', '2', 'exit']:
            logger.info("[warning]Saliendo del programa...[/warning]")
            break

        plataforma = ValidadorUniversal.detectar_plataforma(entrada)

        # 🛡️ Control de Duplicados (Uso de ID simplificado por URL o hash en versiones futuras)
        if gestor_duplicados.existe(entrada):
            logger.warning(f"[warning]⚠️ El enlace ya ha sido procesado anteriormente.[/warning]")
            if console.input("[bold yellow]¿Desea descargar de nuevo? (s/n): [/bold yellow]").lower() != 's':
                continue

        if plataforma == "youtube":
            if ValidadorUniversal.es_canal_youtube(entrada):
                downloader = CanalProDownloader()
            else:
                downloader = YouTubeDownloader()
        elif plataforma == "tiktok":
            downloader = TikTokDownloader()
        elif plataforma == "instagram":
            downloader = InstagramDownloader()
        elif plataforma == "facebook":
            downloader = FacebookDownloader()
        else:
            logger.error("[error]Plataforma no soportada o enlace inválido[/error]")
            continue

        try:
            with console.status(f"[bold green]Descargando de {plataforma.capitalize()}...[/bold green]"):
                ok, mensaje = downloader.descargar(entrada)

            if ok:
                console.print(f"\n[bold green]✅ Éxito:[/bold green] {mensaje}")
                gestor_duplicados.registrar(entrada, mensaje, plataforma)
            else:
                console.print(f"\n[bold red]❌ Error:[/bold red] {mensaje}")
        except KeyboardInterrupt:
            logger.warning("\n[warning]Descarga cancelada por el usuario[/warning]")
        except Exception as e:
            logger.error(f"[error]Fallo crítico: {e}[/error]")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        logger.info("\n[warning]Programa cerrado.[/warning]")
