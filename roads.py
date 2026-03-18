# roads.py
# Lógica de arterias viales y tráfico

import math
from constants import GRID_HEIGHT, GRID_WIDTH

class RoadManager:
    def __init__(self, grid):
        self.grid = grid
        self.zone_manager = None  # Se asignará después
        
    def set_zone_manager(self, zone_manager):
        self.zone_manager = zone_manager
    
    def calculate_traffic(self):
        """Calcula el nivel de tráfico para todas las arterias."""
        new_traffic = {}
        
        for row in range(GRID_HEIGHT):
            for col in range(GRID_WIDTH):
                cell = self.grid.get_cell(row, col)
                if cell in ["===", " | ", " : "]:
                    traffic = self._calculate_cell_traffic(row, col)
                    new_traffic[(row, col)] = traffic
        
        self.grid.traffic_levels = new_traffic
        return new_traffic
    
    def _calculate_cell_traffic(self, row, col):
        """Calcula el tráfico para una celda de arteria específica."""
        traffic = 0
        
        # Revisar celdas adyacentes (arriba, abajo, izquierda, derecha)
        adjacent_positions = [
            (row - 1, col),  # arriba
            (row + 1, col),  # abajo
            (row, col - 1),  # izquierda
            (row, col + 1)   # derecha
        ]
        
        for r, c in adjacent_positions:
            if 0 <= r < GRID_HEIGHT and 0 <= c < GRID_WIDTH:
                zone_type = self.grid.get_zone_at(r, c)
                if zone_type:
                    level = self.grid.get_zone_level(r, c)
                    traffic += math.sqrt(level)
        
        return int(traffic)  # Redondear a entero
    
    def update_road_display(self):
        """Actualiza la visualización de las arterias según el tráfico."""
        # Esto se maneja en grid.display()
        pass