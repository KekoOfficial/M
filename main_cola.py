import sys
import os
import time
from rich.panel import Panel
from rich.table import Table

# Añadir el directorio raíz al path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    from interfaces.consola import InterfazConsola
    from nucleo.validador_universal import ValidadorUniversal
    from nucleo.logger_pro import logger, console
    from nucleo.gestor_duplicados import GestorDuplicados
    from nucleo.gestor_cola import GestorCola
except ImportError as e:
    print(f"❌ Error: {e}")
    sys.exit(1)

def main():
    InterfazConsola.mostrar_banner()
    gestor_duplicados = GestorDuplicados()
    gestor_cola = GestorCola(gestor_duplicados)

    # Preguntar si continuar si hay pendientes
    if gestor_cola.pendientes > 0:
        console.print(f"[bold yellow]🔄 Hay {gestor_cola.pendientes} tareas pendientes. ¿Continuar? (s/n): [/bold yellow]", end="")
        if input().lower() == 's':
            gestor_cola.iniciar_worker()

    while True:
        table = Table(show_header=False, box=None)
        table.add_row(f"[bold cyan]⏳ Pendientes:[/bold cyan] {gestor_cola.pendientes}  |  [bold green]✅ Completados:[/bold green] {gestor_cola.completados}")
        console.print(Panel(table, border_style="blue"))

        console.print("\n[bold white]🔗 Pegá enlace → Agregar a la cola[/bold white]")
        console.print("[dim]Escribe 'lista' para ver todo, 'iniciar' para empezar, 'salir' para cerrar[/dim]")

        entrada = console.input("\n[bold magenta]M-PRO > [/bold magenta]").strip()

        if entrada.lower() == 'salir':
            logger.info("[warning]Guardando y cerrando...[/warning]")
            gestor_cola.detener()
            break

        if entrada.lower() == 'lista':
            items = gestor_cola.ver_cola()
            if not items:
                console.print("[yellow]La cola está vacía.[/yellow]")
            for i, (url, plat) in enumerate(items, 1):
                console.print(f"{i}. [{plat.upper()}] {url[:60]}...")
            continue

        if entrada.lower() == 'iniciar':
            gestor_cola.iniciar_worker()
            continue

        if not entrada.startswith("http"):
            logger.error("[error]Enlace inválido.[/error]")
            continue

        if gestor_cola.agregar_tarea(entrada):
            console.print(f"[bold green]✅ Agregado a la cola | Posición {gestor_cola.pendientes}[/bold green]")
        else:
            logger.error("[error]No se pudo agregar el enlace.[/error]")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
