# grid.py
# Manejo de la cuadrícula

from constants import GRID_WIDTH, GRID_HEIGHT, EMPTY
from utils import number_to_column_letters, coord_to_indices, indices_to_coord
from constants import GRID_WIDTH, GRID_HEIGHT, EMPTY, MAX_LEVEL 


class Grid:
    def __init__(self):
        """Inicializa una cuadrícula vacía."""
        self.grid = [[EMPTY for _ in range(GRID_WIDTH)] for _ in range(GRID_HEIGHT)]
        self.zone_levels = {}  # Diccionario para almacenar niveles de zonas
        self.traffic_levels = {}  # Diccionario para almacenar niveles de tráfico
        
    def display(self):
        """Muestra la cuadrícula en consola."""
        # Mostrar encabezado de columnas
        print("\n    ", end="")
        for col in range(GRID_WIDTH):
            col_letter = number_to_column_letters(col)
            # Ajustar espaciado según longitud de la letra
            if len(col_letter) == 1:
                print(f" {col_letter}  ", end="")
            elif len(col_letter) == 2:
                print(f" {col_letter} ", end="")
            else:
                print(f"{col_letter} ", end="")
        print()
        
        # Mostrar filas
        for row in range(GRID_HEIGHT):
            # Número de fila (ajustar espaciado)
            if row + 1 < 10:
                print(f" {row + 1}  ", end="")
            else:
                print(f"{row + 1}  ", end="")
            
            # Contenido de celdas
            for col in range(GRID_WIDTH):
                print(self.grid[row][col], end="")
            print()
        print()
    
    def is_cell_empty(self, row, col):
        """Verifica si una celda está vacía."""
        return self.grid[row][col] == EMPTY
    
    def is_area_empty(self, start_row, start_col, height, width):
        """Verifica si un área rectangular está vacía."""
        for r in range(start_row, start_row + height):
            for c in range(start_col, start_col + width):
                if r >= GRID_HEIGHT or c >= GRID_WIDTH:
                    return False
                if not self.is_cell_empty(r, c):
                    return False
        return True
    
    def set_cell(self, row, col, value):
        """Establece el valor de una celda."""
        if 0 <= row < GRID_HEIGHT and 0 <= col < GRID_WIDTH:
            self.grid[row][col] = value
            return True
        return False
    
    def get_cell(self, row, col):
        """Obtiene el valor de una celda."""
        if 0 <= row < GRID_HEIGHT and 0 <= col < GRID_WIDTH:
            return self.grid[row][col]
        return None
    
    def add_zone(self, coord, zone_type):
        """Agrega una zona de 3x3 en la coordenada especificada."""
        try:
            start_row, start_col = coord_to_indices(coord)
            
            # Verificar que el área esté vacía
            if not self.is_area_empty(start_row, start_col, 3, 3):
                return False, "El área ya está ocupada"
            
            # Create display string for level 1
            display_str = zone_type.lower() * 9
            for r in range(start_row, start_row + 3):
                for i in range(3):
                    cell_str = display_str[i*3 : (i+1)*3]
                    self.set_cell(r, start_col + i, cell_str)
            
            self.zone_levels[(start_row, start_col)] = 1
            return True, f"Zona {zone_type} agregada en {coord}"
        except Exception as e:
            return False, str(e)
    
    def add_road(self, start_coord, end_coord):
        """Agrega una arteria vial."""
        try:
            start_row, start_col = coord_to_indices(start_coord)
            end_row, end_col = coord_to_indices(end_coord)
            
            # Determinar si es horizontal o vertical
            if start_row == end_row:  # Misma fila - horizontal
                return self._add_horizontal_road(start_row, start_col, end_col)
            elif start_col == end_col:  # Misma columna - vertical
                return self._add_vertical_road(start_col, start_row, end_row)
            else:
                return False, "Las arterias deben ser horizontales o verticales"
        except Exception as e:
            return False, str(e)
    
    def _add_horizontal_road(self, row, start_col, end_col):
        """Agrega una arteria horizontal."""
        if start_col > end_col:
            start_col, end_col = end_col, start_col
        
        for col in range(start_col, end_col + 1):
            current = self.grid[row][col]
            if current == EMPTY:
                self.grid[row][col] = "==="
            elif current == " | ":
                self.grid[row][col] = " : "
            elif current != "===" and current != " : ":
                return False, f"Celda {indices_to_coord(row, col)} ocupada"
            self.traffic_levels[(row, col)] = 0
        
        return True, f"Arteria horizontal agregada"
    
    def _add_vertical_road(self, col, start_row, end_row):
        """Agrega una arteria vertical."""
        if start_row > end_row:
            start_row, end_row = end_row, start_row
        
        for row in range(start_row, end_row + 1):
            current = self.grid[row][col]
            if current == EMPTY:
                self.grid[row][col] = " | "
            elif current == "===":
                self.grid[row][col] = " : "
            elif current != " | " and current != " : ":
                return False, f"Celda {indices_to_coord(row, col)} ocupada"
            self.traffic_levels[(row, col)] = 0
        
        return True, f"Arteria vertical agregada"
    
    def get_zone_at(self, row, col):
        """Obtiene el tipo de zona en una celda."""
        cell = self.grid[row][col]
        if len(cell) == 3 and cell[0].lower() in ['r', 'c', 'i']:
            return cell[0].lower()
        return None
    
    def get_zone_level(self, row, col):
        """Obtiene el nivel de una zona."""
        return self.zone_levels.get((row, col), 1)
    
    def set_zone_level(self, row, col, level):
        """Establece el nivel de una zona."""
        if 1 <= level <= MAX_LEVEL:
            self.zone_levels[(row, col)] = level
            return True
        return False
    
    def update_zone_display(self, start_row, start_col):
        """Actualiza la visualización de una zona según su nivel."""
        zone_type = self.get_zone_at(start_row, start_col)
        if not zone_type:
            return
        level = self.get_zone_level(start_row, start_col)
        upper_count = min(level, 9)
        lower_count = 9 - upper_count
        display_str = zone_type.upper() * upper_count + zone_type.lower() * lower_count
        for r in range(start_row, start_row + 3):
            for i in range(3):
                cell_str = display_str[i*3 : (i+1)*3]
                self.set_cell(r, start_col + i, cell_str)
    
    def update_road_display(self):
        """Actualiza la visualización de las arterias según el tráfico."""
        for (row, col), traffic in self.traffic_levels.items():
            cell = self.grid[row][col]
            if traffic <= 1:
                if "===" in cell or cell.isdigit():
                    self.set_cell(row, col, "===")
                elif "|" in cell:
                    self.set_cell(row, col, " | ")
                elif ":" in cell:
                    self.set_cell(row, col, " : ")
            else:
                if "===" in cell or cell.isdigit():
                    self.set_cell(row, col, f"{traffic}" * 3)
                elif "|" in cell:
                    self.set_cell(row, col, f"|{traffic}|")
                elif ":" in cell:
                    self.set_cell(row, col, f":{traffic}:")
    
    def update_all_displays(self):
        """Actualiza todas las visualizaciones."""
        for (row, col) in self.zone_levels:
            self.update_zone_display(row, col)
        self.update_road_display()