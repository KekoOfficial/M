from rich.panel import Panel
from rich.table import Table
from rich.console import Console
from rich.align import Align
from rich.text import Text
from nucleo.logger_pro import console

class InterfazConsola:
    @staticmethod
    def mostrar_banner():
        banner = Text("📥 M-PRO | DESCARGADOR MULTIRED AVANZADO", style="bold magenta")
        console.print(Panel(Align.center(banner), border_style="magenta"))

    @staticmethod
    def mostrar_menu():
        table = Table(show_header=False, box=None)
        table.add_row("[bold cyan]1.[/bold cyan] Pegar enlace (YouTube, IG, TikTok, FB)")
        table.add_row("[bold cyan]2.[/bold cyan] Salir")
        console.print(Panel(table, title="Menú Principal", border_style="cyan"))

    @staticmethod
    def pedir_enlace():
        return console.input("\n[bold yellow]🔗 Pegue el enlace o escriba 'salir': [/bold yellow]")
