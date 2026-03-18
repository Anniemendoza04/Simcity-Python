# constants.py
# Constantes del juego

# Dimensiones de la cuadrícula
GRID_WIDTH = 88  # columnas
GRID_HEIGHT = 16  # filas

# Símbolos para celdas
EMPTY = "   "
RESIDENTIAL = "r"
COMMERCIAL = "c"
INDUSTRIAL = "i"
ROAD_HORIZONTAL = "==="
ROAD_VERTICAL = " | "
INTERSECTION = " : "

# No definir COLUMN_LETTERS fija, se generará dinámicamente

# Comandos válidos
VALID_COMMANDS = ['r', 'c', 'i', 'a', 'guardar', 'cargar', 'salir']

# Radio para efectos de zonas
ZONE_RADIUS = 10

# Niveles máximos
MAX_LEVEL = 27