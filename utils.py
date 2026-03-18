# utils.py
# Funciones de utilidad para conversión de coordenadas

from constants import GRID_WIDTH, GRID_HEIGHT

def number_to_column_letters(num):
    """
    Convierte un número de columna (0-based) a letras estilo Excel.
    Ejemplo: 0 -> 'A', 25 -> 'Z', 26 -> 'AA', 27 -> 'AB', etc.
    """
    num += 1  # Convertir a 1-based
    letters = ''
    while num > 0:
        num -= 1
        letters = chr(ord('A') + (num % 26)) + letters
        num //= 26
    return letters

def coord_to_indices(coord):
    """
    Convierte coordenada estilo Excel (ej: 'C4') a índices de fila y columna.
    Retorna (fila, columna) en índices 0-based.
    """
    # Separar letras y número
    letters = ''
    number = ''
    
    for char in coord:
        if char.isalpha():
            letters += char.upper()
        else:
            number += char
    
    # Convertir letras a número de columna
    col = 0
    for i, letter in enumerate(reversed(letters)):
        col += (ord(letter) - ord('A') + 1) * (26 ** i)
    col -= 1  # Ajustar a 0-based
    
    # Convertir número a fila
    try:
        row = int(number) - 1  # 0-based
    except ValueError:
        raise ValueError(f"Coordenada inválida: {coord}")
    
    # Validar límites
    if row < 0 or row >= GRID_HEIGHT or col < 0 or col >= GRID_WIDTH:
        raise ValueError(f"Coordenada fuera de límites: {coord}")
    
    return row, col

def indices_to_coord(row, col):
    """Convierte índices a coordenada estilo Excel."""
    return f"{number_to_column_letters(col)}{row + 1}"

def is_valid_coord(coord):
    """Verifica si una coordenada es válida."""
    try:
        coord_to_indices(coord)
        return True
    except:
        return False

def calculate_distance(coord1, coord2):
    """Calcula la distancia Manhattan entre dos coordenadas."""
    row1, col1 = coord_to_indices(coord1)
    row2, col2 = coord_to_indices(coord2)
    return abs(row1 - row2) + abs(col1 - col2)