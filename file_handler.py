# file_handler.py
# Manejo de guardado y carga de archivos

from constants import GRID_WIDTH, GRID_HEIGHT
from utils import coord_to_indices, indices_to_coord
import os

class FileHandler:
    def __init__(self, grid):
        self.grid = grid
    
    def save(self, filepath):
        """Guarda la cuadrícula actual en un archivo."""
        try:
            with open(filepath, 'w') as f:
                # Escribir dimensiones
                f.write(f"{GRID_HEIGHT} {GRID_WIDTH}\n")
                
                # Escribir la cuadrícula
                for row in range(GRID_HEIGHT):
                    for col in range(GRID_WIDTH):
                        cell = self.grid.get_cell(row, col)
                        f.write(cell)
                        if col < GRID_WIDTH - 1:
                            f.write("|")
                    f.write("\n")
                
                # Escribir niveles de zonas
                f.write("ZONE_LEVELS\n")
                for (row, col), level in self.grid.zone_levels.items():
                    coord = indices_to_coord(row, col)
                    zone_type = self.grid.get_zone_at(row, col)
                    f.write(f"{coord}:{zone_type}:{level}\n")
                
                # Escribir niveles de tráfico
                f.write("TRAFFIC_LEVELS\n")
                for (row, col), traffic in self.grid.traffic_levels.items():
                    coord = indices_to_coord(row, col)
                    f.write(f"{coord}:{traffic}\n")
            
            return True, f"Guardado en {filepath}"
        except Exception as e:
            return False, f"Error al guardar: {str(e)}"
    
    def load(self, filepath):
        """Carga una cuadrícula desde un archivo."""
        try:
            if not os.path.exists(filepath):
                return False, f"Archivo no encontrado: {filepath}"
            
            with open(filepath, 'r') as f:
                lines = f.readlines()
            
            # Limpiar líneas
            lines = [line.strip() for line in lines if line.strip()]
            
            # Leer dimensiones
            height, width = map(int, lines[0].split())
            if height != GRID_HEIGHT or width != GRID_WIDTH:
                return False, "Dimensiones de archivo no coinciden"
            
            # Limpiar grid actual
            self._clear_grid()
            
            # Leer cuadrícula
            line_idx = 1
            for row in range(GRID_HEIGHT):
                if line_idx >= len(lines):
                    break
                    
                cells = lines[line_idx].split('|')
                for col, cell in enumerate(cells):
                    if col < GRID_WIDTH:
                        self.grid.set_cell(row, col, cell)
                line_idx += 1
            
            # Buscar sección de niveles de zonas
            self.grid.zone_levels = {}
            while line_idx < len(lines) and "ZONE_LEVELS" not in lines[line_idx]:
                line_idx += 1
            line_idx += 1  # Saltar la línea ZONE_LEVELS
            
            while line_idx < len(lines) and "TRAFFIC_LEVELS" not in lines[line_idx]:
                if line_idx < len(lines):
                    parts = lines[line_idx].split(':')
                    if len(parts) == 3:
                        coord, zone_type, level = parts
                        row, col = coord_to_indices(coord)
                        self.grid.zone_levels[(row, col)] = int(level)
                line_idx += 1
            
            # Buscar sección de niveles de tráfico
            self.grid.traffic_levels = {}
            while line_idx < len(lines) and "TRAFFIC_LEVELS" not in lines[line_idx]:
                line_idx += 1
            line_idx += 1  # Saltar la línea TRAFFIC_LEVELS
            
            while line_idx < len(lines):
                if line_idx < len(lines):
                    parts = lines[line_idx].split(':')
                    if len(parts) == 2:
                        coord, traffic = parts
                        row, col = coord_to_indices(coord)
                        self.grid.traffic_levels[(row, col)] = int(traffic)
                line_idx += 1
            
            return True, f"Cargado desde {filepath}"
        except Exception as e:
            return False, f"Error al cargar: {str(e)}"
    
    def _clear_grid(self):
        """Limpia la cuadrícula."""
        from constants import EMPTY
        for row in range(GRID_HEIGHT):
            for col in range(GRID_WIDTH):
                self.grid.set_cell(row, col, EMPTY)
        self.grid.zone_levels = {}
        self.grid.traffic_levels = {}