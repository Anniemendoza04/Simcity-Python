# zones.py
# Lógica de zonas y crecimiento

import math
from constants import GRID_HEIGHT, GRID_WIDTH, ZONE_RADIUS, MAX_LEVEL
from utils import calculate_distance, coord_to_indices, indices_to_coord

class ZoneManager:
    def __init__(self, grid):
        self.grid = grid
        self.previous_levels = {}  # Almacenar niveles del tick anterior
        self.previous_traffic = {}  # Almacenar tráfico del tick anterior
        
    def process_tick(self):
        """Procesa un tick de reloj."""
        # Guardar estados anteriores
        self._save_previous_state()
        
        # Calcular nuevos niveles para cada zona
        zones_to_update = self._get_all_zones()
        
        for row, col, zone_type in zones_to_update:
            new_level = self._calculate_new_level(row, col, zone_type)
            self.grid.set_zone_level(row, col, new_level)
        
        return True
    
    def _save_previous_state(self):
        """Guarda el estado anterior de niveles y tráfico."""
        # Guardar niveles de zonas
        for (row, col), level in self.grid.zone_levels.items():
            self.previous_levels[(row, col)] = level
        
        # Guardar niveles de tráfico
        for (row, col), traffic in self.grid.traffic_levels.items():
            self.previous_traffic[(row, col)] = traffic
    
    def _get_all_zones(self):
        """Obtiene todas las zonas de la cuadrícula."""
        zones = []
        for row in range(GRID_HEIGHT):
            for col in range(GRID_WIDTH):
                zone_type = self.grid.get_zone_at(row, col)
                if zone_type:
                    zones.append((row, col, zone_type))
        return zones
    
    def _calculate_new_level(self, row, col, zone_type):
        """Calcula el nuevo nivel para una zona según su tipo."""
        current_level = self.grid.get_zone_level(row, col)
        
        if zone_type == 'r':
            votes_for, votes_against = self._calculate_residential_votes(row, col, current_level)
        elif zone_type == 'c':
            votes_for, votes_against = self._calculate_commercial_votes(row, col, current_level)
        elif zone_type == 'i':
            votes_for, votes_against = self._calculate_industrial_votes(row, col, current_level)
        else:
            return current_level
        
        # Aplicar cambio
        if votes_for > votes_against:
            return min(current_level + 1, MAX_LEVEL)
        elif votes_against > votes_for:
            return max(current_level - 1, 1)
        else:
            return current_level
    
    def _calculate_residential_votes(self, row, col, current_level):
        """Calcula votos para zona residencial."""
        votes_for = 0
        votes_against = 0
        
        coord = indices_to_coord(row, col)
        
        # Revisar todas las celdas en radio 10
        for r in range(max(0, row - ZONE_RADIUS), min(GRID_HEIGHT, row + ZONE_RADIUS + 1)):
            for c in range(max(0, col - ZONE_RADIUS), min(GRID_WIDTH, col + ZONE_RADIUS + 1)):
                if r == row and c == col:
                    continue
                
                cell_type = self.grid.get_zone_at(r, c)
                if not cell_type:
                    continue
                
                distance = abs(r - row) + abs(c - col)
                if distance > ZONE_RADIUS:
                    continue
                
                # Votos por crecimiento
                # Arterias adyacentes
                if self._is_adjacent_road(r, c, row, col):
                    votes_for += 1
                
                # Zonas industriales a ≤10 celdas con nivel < 18
                if cell_type == 'i' and distance <= 10:
                    ind_level = self.grid.get_zone_level(r, c)
                    if ind_level < 18:
                        votes_for += 1
                
                # Zonas comerciales con nivel > sqrt(actual)
                if cell_type == 'c' and distance <= 10:
                    com_level = self.grid.get_zone_level(r, c)
                    if com_level > math.sqrt(current_level):
                        votes_for += 1
                
                # Votos por decrecimiento
                # Arterias adyacentes con tráfico > 5
                if self._is_adjacent_road(r, c, row, col):
                    traffic = self.grid.traffic_levels.get((r, c), 0)
                    if traffic > 5:
                        votes_against += 2
                
                # Zonas industriales a partir de la 11ª (simplificado: >10 industrias)
                if cell_type == 'i' and distance <= 10:
                    # Contar industrias en el área (simplificado)
                    votes_against += 2
                
                # Zonas comerciales que decrecieron en tick anterior
                if cell_type == 'c' and distance <= 10:
                    prev_level = self.previous_levels.get((r, c), self.grid.get_zone_level(r, c))
                    if prev_level > self.grid.get_zone_level(r, c):
                        votes_against += 2
        
        return votes_for, votes_against
    
    def _calculate_commercial_votes(self, row, col, current_level):
        """Calcula votos para zona comercial."""
        votes_for = 0
        votes_against = 0
        
        for r in range(max(0, row - ZONE_RADIUS), min(GRID_HEIGHT, row + ZONE_RADIUS + 1)):
            for c in range(max(0, col - ZONE_RADIUS), min(GRID_WIDTH, col + ZONE_RADIUS + 1)):
                if r == row and c == col:
                    continue
                
                cell_type = self.grid.get_zone_at(r, c)
                if not cell_type:
                    continue
                
                distance = abs(r - row) + abs(c - col)
                if distance > ZONE_RADIUS:
                    continue
                
                # Votos por crecimiento
                # Arterias adyacentes con tráfico > 5
                if self._is_adjacent_road(r, c, row, col):
                    traffic = self.grid.traffic_levels.get((r, c), 0)
                    if traffic > 5:
                        votes_for += 1
                
                # Zonas residenciales a ≤10 celdas
                if cell_type == 'r' and distance <= 10:
                    votes_for += 1
                
                # Zonas industriales con nivel > sqrt(actual)
                if cell_type == 'i' and distance <= 10:
                    ind_level = self.grid.get_zone_level(r, c)
                    if ind_level > math.sqrt(current_level):
                        votes_for += 1
                
                # Votos por decrecimiento
                # Arterias cuyo tráfico decreció
                if self._is_road(r, c):
                    prev_traffic = self.previous_traffic.get((r, c), 0)
                    curr_traffic = self.grid.traffic_levels.get((r, c), 0)
                    if prev_traffic > curr_traffic:
                        votes_against += 2
                
                # Zonas residenciales que decrecieron
                if cell_type == 'r' and distance <= 10:
                    prev_level = self.previous_levels.get((r, c), self.grid.get_zone_level(r, c))
                    if prev_level > self.grid.get_zone_level(r, c):
                        votes_against += 2
                
                # Zonas industriales que decrecieron
                if cell_type == 'i' and distance <= 10:
                    prev_level = self.previous_levels.get((r, c), self.grid.get_zone_level(r, c))
                    if prev_level > self.grid.get_zone_level(r, c):
                        votes_against += 2
        
        return votes_for, votes_against
    
    def _calculate_industrial_votes(self, row, col, current_level):
        """Calcula votos para zona industrial."""
        votes_for = 0
        votes_against = 0
        
        for r in range(max(0, row - ZONE_RADIUS), min(GRID_HEIGHT, row + ZONE_RADIUS + 1)):
            for c in range(max(0, col - ZONE_RADIUS), min(GRID_WIDTH, col + ZONE_RADIUS + 1)):
                if r == row and c == col:
                    continue
                
                cell_type = self.grid.get_zone_at(r, c)
                if not cell_type:
                    continue
                
                distance = abs(r - row) + abs(c - col)
                if distance > ZONE_RADIUS:
                    continue
                
                # Votos por crecimiento
                # Arterias adyacentes
                if self._is_adjacent_road(r, c, row, col):
                    votes_for += 1
                
                # Zonas residenciales a ≤10 celdas
                if cell_type == 'r' and distance <= 10:
                    votes_for += 1
                
                # Zonas comerciales con nivel > sqrt(actual)
                if cell_type == 'c' and distance <= 10:
                    com_level = self.grid.get_zone_level(r, c)
                    if com_level > math.sqrt(current_level):
                        votes_for += 1
                
                # Votos por decrecimiento
                # Zonas residenciales que decrecieron
                if cell_type == 'r' and distance <= 10:
                    prev_level = self.previous_levels.get((r, c), self.grid.get_zone_level(r, c))
                    if prev_level > self.grid.get_zone_level(r, c):
                        votes_against += 2
                
                # Zonas comerciales que decrecieron
                if cell_type == 'c' and distance <= 10:
                    prev_level = self.previous_levels.get((r, c), self.grid.get_zone_level(r, c))
                    if prev_level > self.grid.get_zone_level(r, c):
                        votes_against += 2
                
                # Zonas industriales que decrecieron
                if cell_type == 'i' and distance <= 10:
                    prev_level = self.previous_levels.get((r, c), self.grid.get_zone_level(r, c))
                    if prev_level > self.grid.get_zone_level(r, c):
                        votes_against += 2
        
        return votes_for, votes_against
    
    def _is_adjacent_road(self, r1, c1, r2, c2):
        """Verifica si la celda (r1,c1) es una carretera adyacente a (r2,c2)."""
        if abs(r1 - r2) + abs(c1 - c2) != 1:
            return False
        return self._is_road(r1, c1)
    
    def _is_road(self, row, col):
        """Verifica si una celda es una carretera."""
        cell = self.grid.get_cell(row, col)
        return cell in ["===", " | ", " : "]