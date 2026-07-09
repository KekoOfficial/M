import sys
import os
import time
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
from rich.align import Align

# Asegurar que el directorio raíz está en el path de Python
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from core.queue import DownloadQueue
from core.detector import Detector

console = Console()

def mostrar_banner():
    banner_text = Text("📥 M-PRO DOWNLOADER | GESTOR MULTIRED PROFESIONAL", style="bold white on blue")
    console.print(Panel(Align.center(banner_text), border_style="blue", subtitle="[bold yellow]Termux & PC Edition[/bold yellow]"))

def mostrar_ayuda():
    help_table = Table(show_header=False, box=None)
    help_table.add_row("[bold cyan]Pega un enlace[/bold cyan]", "Añade el enlace de forma automática a la cola de descarga.")
    help_table.add_row("[bold cyan]cola / status[/bold cyan]", "Ver descargas activas, pendientes y completadas.")
    help_table.add_row("[bold cyan]ayuda / help[/bold cyan]", "Mostrar esta guía de comandos.")
    help_table.add_row("[bold cyan]salir / exit[/bold cyan]", "Cerrar la aplicación de descargas.")
    console.print(Panel(help_table, title="Comandos Disponibles", border_style="cyan"))

def mostrar_cola(queue_manager: DownloadQueue):
    all_tasks = queue_manager.get_all()
    if not all_tasks:
        console.print("[yellow]La cola está vacía. Pega un enlace para comenzar.[/yellow]")
        return

    table = Table(title="📋 Historial y Estado de Descargas")
    table.add_column("ID", justify="center", style="dim")
    table.add_column("Plataforma", justify="center", style="bold")
    table.add_column("Estado", justify="center")
    table.add_column("Detalle / Título", justify="left")

    for task in all_tasks:
        status = task["status"]
        if status == "Completado":
            status_str = "[bold green]Completado[/bold green]"
            detail = task["title"] or "Descarga finalizada"
        elif status == "Descargando":
            status_str = "[bold yellow]Descargando...[/bold yellow]"
            detail = "[dim]Procesando video/audio[/dim]"
        elif status == "Fallido":
            status_str = f"[bold red]Fallido[/bold red]"
            detail = f"[red]{task['error']}[/red]"
        else:
            status_str = "[cyan]En cola[/cyan]"
            detail = task["url"]

        table.add_row(str(task["id"]), task["platform"].upper(), status_str, detail)

    console.print(table)

def main():
    mostrar_banner()
    mostrar_ayuda()

    # Callback para notificar cambios de estado en tiempo real
    def status_callback(task):
        status = task["status"]
        url = task["url"]
        platform = task["platform"].upper()
        if status == "Descargando":
            console.print(f"\n[bold yellow]⚡ Iniciando descarga de {platform}:[/bold yellow] [dim]{url}[/dim]")
        elif status == "Completado":
            console.print(f"\n[bold green]✅ Descarga completada ({platform}):[/bold green] {task['title']}")
        elif status == "Fallido":
            console.print(f"\n[bold red]❌ Descarga fallida ({platform}):[/bold red] {task['error']}")

    # Inicializar el gestor de la cola de descargas
    queue_manager = DownloadQueue(status_callback=status_callback)

    while True:
        try:
            entrada = console.input("\n[bold yellow]🔗 M-PRO > [/bold yellow]").strip()

            if not entrada:
                continue

            if entrada.lower() in ["salir", "exit", "quit"]:
                console.print("[bold red]Saliendo de M-PRO Downloader. ¡Hasta pronto![/bold red]")
                break
            elif entrada.lower() in ["cola", "status", "queue"]:
                mostrar_cola(queue_manager)
            elif entrada.lower() in ["ayuda", "help", "h"]:
                mostrar_ayuda()
            else:
                platform = Detector.detect(entrada)
                if platform == "unknown":
                    console.print("[bold red]❌ Error: Enlace inválido o plataforma no soportada.[/bold red]")
                else:
                    success, msg = queue_manager.add(entrada)
                    if success:
                        console.print(f"[bold green]📥 {msg}[/bold green]")
                    else:
                        console.print(f"[bold red]❌ Error: {msg}[/bold red]")
        except KeyboardInterrupt:
            console.print("\n[bold yellow]Escribe 'salir' para cerrar la aplicación.[/bold yellow]")
        except Exception as e:
            console.print(f"[bold red]Error: {e}[/bold red]")

if __name__ == "__main__":
    main()
