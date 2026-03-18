# commands.py
# Procesamiento de comandos

from constants import VALID_COMMANDS
from utils import is_valid_coord

class CommandProcessor:
    def __init__(self, grid, zone_manager, road_manager, file_handler):
        self.grid = grid
        self.zone_manager = zone_manager
        self.road_manager = road_manager
        self.file_handler = file_handler
        self.running = True
        
    def process(self, command_line):
        """Procesa una línea de comando."""
        if not command_line.strip():
            # Enter vacío - tick de reloj
            return self._process_tick()
        
        parts = command_line.strip().split()
        command = parts[0].lower()
        
        if command not in VALID_COMMANDS:
            return False, f"Comando desconocido: {command}"
        
        if command == 'salir':
            self.running = False
            return True, "Saliendo del juego..."
        
        elif command in ['r', 'c', 'i']:
            return self._process_zone_command(command, parts)
        
        elif command == 'a':
            return self._process_road_command(parts)
        
        elif command == 'guardar':
            return self._process_save_command(parts)
        
        elif command == 'cargar':
            return self._process_load_command(parts)
        
        return False, "Comando no implementado"
    
    def _process_zone_command(self, zone_type, parts):
        """Procesa comando de zona (r, c, i)."""
        if len(parts) != 2:
            return False, f"Uso: {zone_type} <celda>"
        
        coord = parts[1].upper()
        if not is_valid_coord(coord):
            return False, f"Coordenada inválida: {coord}"
        
        # Mapear tipo de zona
        zone_map = {'r': 'r', 'c': 'c', 'i': 'i'}
        return self.grid.add_zone(coord, zone_map[zone_type])
    
    def _process_road_command(self, parts):
        """Procesa comando de arteria (a)."""
        if len(parts) != 3:
            return False, "Uso: a <inicio> <fin>"
        
        start = parts[1].upper()
        end = parts[2].upper()
        
        if not is_valid_coord(start) or not is_valid_coord(end):
            return False, "Coordenadas inválidas"
        
        return self.grid.add_road(start, end)
    
    def _process_save_command(self, parts):
        """Procesa comando guardar."""
        if len(parts) != 2:
            return False, "Uso: guardar <ruta_archivo>"
        
        return self.file_handler.save(parts[1])
    
    def _process_load_command(self, parts):
        """Procesa comando cargar."""
        if len(parts) != 2:
            return False, "Uso: cargar <ruta_archivo>"
        
        return self.file_handler.load(parts[1])
    
    def _process_tick(self):
        """Procesa un tick de reloj."""
        # Calcular tráfico primero
        self.road_manager.calculate_traffic()
        
        # Procesar crecimiento de zonas
        self.zone_manager.process_tick()
        
        # Recalcular tráfico después de cambios
        self.road_manager.calculate_traffic()
        
        return True, "Tick completado"
    
    def is_running(self):
        return self.running