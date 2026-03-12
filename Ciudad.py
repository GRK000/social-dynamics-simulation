class Barrio:
    def __init__(
        self, nombre, x1, y1, x2, y2,
        riqueza_base=1.0, local_tax=0.0,
        role_action_modifiers=None, conflict_bias=0.0
    ):
        self.nombre = nombre
        self.x1 = min(x1, x2)
        self.y1 = min(y1, y2)
        self.x2 = max(x1, x2)
        self.y2 = max(y1, y2)
        self.riqueza_base = riqueza_base
        self.local_tax = local_tax
        self.role_action_modifiers = role_action_modifiers or {}
        self.conflict_bias = conflict_bias
        self.agentes = []
        self._agentes_set = set()  # búsqueda O(1)
        self.ciudad = None

    def contiene(self, x, y):
        return self.x1 <= x <= self.x2 and self.y1 <= y <= self.y2

    def agregar_agente(self, agente):
        if agente.id not in self._agentes_set:
            self.agentes.append(agente)
            self._agentes_set.add(agente.id)
        agente.barrio = self
        if self.ciudad:
            agente.ciudad = self.ciudad

    def remover_agente(self, agente):
        if agente.id in self._agentes_set:
            self.agentes.remove(agente)
            self._agentes_set.discard(agente.id)
        if agente.barrio is self:
            agente.barrio = None


class Ciudad:
    def __init__(self, nombre, barrios=None):
        self.nombre = nombre
        self.barrios = barrios or []
        for barrio in self.barrios:
            barrio.ciudad = self

    def asignar_agente(self, agente):
        for barrio in self.barrios:
            if barrio.contiene(agente.x, agente.y):
                self.mover_agente(agente, barrio)
                return barrio
        return None

    def mover_agente(self, agente, barrio):
        if not barrio:
            return None
        if agente.barrio is barrio:
            return barrio
        if agente.barrio:
            agente.barrio.remover_agente(agente)
        barrio.agregar_agente(agente)
        return barrio

    def obtener_barrio_mas_pobre(self):
        if not self.barrios:
            return None
        return min(self.barrios, key=lambda b: b.riqueza_base)

    def obtener_barrio_mas_rico(self):
        if not self.barrios:
            return None
        return max(self.barrios, key=lambda b: b.riqueza_base)
