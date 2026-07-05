import sys
import os
import time

# Añadir el directorio raíz al path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    from interfaces.consola import InterfazConsola
    from nucleo.validador_universal import ValidadorUniversal
    from nucleo.logger_pro import logger, console
    from nucleo.gestor_duplicados import GestorDuplicados
    from nucleo.gestor_cola import GestorCola
    from configuracion.limites import MAX_CONEXIONES_SIMULTANEAS
except ImportError as e:
    print(f"❌ Error de dependencias: {e}")
    sys.exit(1)

def main():
    InterfazConsola.mostrar_banner()
    console.print("[bold cyan]🚀 MODO EXTREME SPEED ACTIVADO[/bold cyan]")
    console.print(f"[dim]Hilos de descarga: {MAX_CONEXIONES_SIMULTANEAS} | Caché de rutas: Activa | Descarga paralela: Activa[/dim]\n")

    gestor_duplicados = GestorDuplicados()
    gestor_cola = GestorCola(gestor_duplicados)

    while True:
        InterfazConsola.mostrar_menu()

        if gestor_cola.pendientes > 0:
            console.print(f"[bold yellow]⏳ DESCARGAS EN COLA: {gestor_cola.pendientes}[/bold yellow]")

        entrada = InterfazConsola.pedir_enlace().strip()

        if entrada.lower() in ['salir', '2', 'exit']:
            if gestor_cola.pendientes > 0:
                if input("⚠️ Hay descargas en curso. ¿Salir de todos modos? (s/n): ").lower() != 's':
                    continue
            break

        if not entrada.startswith("http"):
            logger.error("[error]Enlace inválido.[/error]")
            continue

        # Agregar a la cola y seguir pidiendo enlaces sin esperar
        if gestor_cola.agregar_tarea(entrada):
            console.print("[bold green]📥 ¡Enlace agregado! El sistema lo descargará a máxima velocidad.[/bold green]")

        time.sleep(0.1)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
    finally:
        logger.info("\n[warning]Cerrando sistema M-PRO...[/warning]")
