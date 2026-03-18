# main.py
# Punto de entrada principal del juego SimCity

from grid import Grid
from zones import ZoneManager
from roads import RoadManager
from commands import CommandProcessor
from file_handler import FileHandler
import sys

def main():
    """Función principal del juego."""
    print("=" * 60)
    print("BIENVENIDO A SIMCITY")
    print("Desarrollado por: Annabella Mendoza, Joel Gascon, Rodolfo Marin")
    print("=" * 60)
    print("\nComandos disponibles:")
    print("  r <celda>  - Agregar zona residencial (ej: r C4)")
    print("  c <celda>  - Agregar zona comercial (ej: c C4)")
    print("  i <celda>  - Agregar zona industrial (ej: i C4)")
    print("  a <inicio> <fin> - Agregar arteria (ej: a C7 P7 o a F4 F9)")
    print("  guardar <archivo> - Guardar partida")
    print("  cargar <archivo> - Cargar partida")
    print("  salir - Salir del juego")
    print("  [Enter] - Avanzar un tick de reloj")
    print("=" * 60)
    
    # Inicializar componentes
    grid = Grid()
    zone_manager = ZoneManager(grid)
    road_manager = RoadManager(grid)
    file_handler = FileHandler(grid)
    
    # Conectar zone_manager y road_manager
    road_manager.set_zone_manager(zone_manager)
    
    # Procesador de comandos
    command_processor = CommandProcessor(grid, zone_manager, road_manager, file_handler)
    
    # Mostrar cuadrícula inicial
    print("\nCuadrícula inicial:")
    grid.display()
    
    # Bucle principal
    while command_processor.is_running():
        try:
            # Mostrar prompt
            command = input("> ").strip()
            
            # Procesar comando
            success, message = command_processor.process(command)
            
            # Mostrar resultado
            if message:
                if success:
                    print(f"✓ {message}")
                else:
                    print(f"✗ {message}")
            
            # Mostrar cuadrícula actualizada
            print("\n" + "=" * 60)
            grid.display()
            print("=" * 60)
            
        except KeyboardInterrupt:
            print("\n\nSaliendo del juego...")
            break
        except Exception as e:
            print(f"✗ Error inesperado: {str(e)}")
    
    print("¡Gracias por jugar SimCity del Grupo G!")

if __name__ == "__main__":
    main()