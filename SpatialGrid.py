"""
Grid espacial para búsqueda eficiente de vecinos.

Divide el mundo en celdas de tamaño cell_size × cell_size.
Buscar vecinos en un radio r solo consulta las celdas adyacentes
→ O(n) total en vez de O(n²).
"""

from collections import defaultdict


class SpatialGrid:
    __slots__ = ('cell_size', 'grid', 'width', 'height')

    def __init__(self, width, height, cell_size):
        self.cell_size = cell_size
        self.width = width
        self.height = height
        self.grid = defaultdict(list)

    # utilidades
    def _key(self, x, y):
        """Devuelve la clave (col, row) de la celda que contiene (x, y)."""
        return (int(x // self.cell_size), int(y // self.cell_size))

    # construir / limpiar
    def clear(self):
        self.grid.clear()

    def insert(self, agent):
        self.grid[self._key(agent.x, agent.y)].append(agent)

    def build(self, agents):
        """Reconstruye el grid completo desde una lista de agentes vivos."""
        self.grid.clear()
        for a in agents:
            self.grid[self._key(a.x, a.y)].append(a)

    # consultas
    def get_nearby(self, agent, radius):
        """
        Devuelve los agentes vivos a distancia ≤ radius del agente dado.
        Solo examina las celdas que podrían contener vecinos.
        """
        cx, cy = self._key(agent.x, agent.y)
        # calcular celdas de margen
        margin = int(radius // self.cell_size) + 1
        r2 = radius * radius

        neighbours = []
        for dx in range(-margin, margin + 1):
            for dy in range(-margin, margin + 1):
                cell = self.grid.get((cx + dx, cy + dy))
                if cell is None:
                    continue
                for other in cell:
                    if other is agent or not other.alive:
                        continue
                    dist2 = (agent.x - other.x) ** 2 + (agent.y - other.y) ** 2
                    if dist2 <= r2:
                        neighbours.append(other)
        return neighbours

