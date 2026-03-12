import random
import math
import config

class Agent:
    def __init__(self, id, empathy, self_control, cooperation, resources, x, y, edad=None, relations=None, role=None):
        self.id = id
        self.role = role or random.choice(config.ROLE_OPTIONS)
        self.empathy = self._apply_role_bias("empathy", empathy)
        self.self_control = self._apply_role_bias("self_control", self_control)
        self.cooperation = self._apply_role_bias("cooperation", cooperation)
        self.resources = resources
        self.reputation = 0.5
        self.alive = True
        self.edad = edad if edad is not None else random.randint(18, 40)  # edad inicial
        self.x = x  # posición X
        self.y = y  # posición Y
        self.relations = relations if relations is not None else {}
        self.barrio = None
        self.ciudad = None

    def mover(self):
        """Aplica un pequeño movimiento aleatorio al agente, limitado al mundo."""
        dx = random.uniform(-1, 1)
        dy = random.uniform(-1, 1)
        self.x = max(0, min(config.WORLD_WIDTH, self.x + dx))
        self.y = max(0, min(config.WORLD_HEIGHT, self.y + dy))

    def actualizar_por_ronda(self, agents, interaction_radius, ronda,
                             spatial_grid=None):
        if not self.alive:
            return []

        # movimiento aleatorio
        self.mover()

        # envejecimiento
        self.edad += 1
        self.chequear_muerte_por_edad()
        if not self.alive:
            return []

        # regeneración de recursos con el multiplicador del barrio
        bonus_local = self.barrio.riqueza_base if self.barrio else 1.0
        gain = random.randint(0, 2) * bonus_local
        if self.role == "trabajador":
            gain += 1  # bonus adicional de trabajador
        self.resources += gain

        # interacción con un vecino cercano (usa grid espacial si está disponible)
        if spatial_grid is not None:
            nearby = spatial_grid.get_nearby(self, interaction_radius)
        else:
            nearby = [other for other in agents if other.id != self.id and other.alive and self.distance_to(other) <= interaction_radius]
        if nearby:
            other = random.choice(nearby)
            self.interact(other, ronda, nearby_agents=nearby)

        # reproducción (usa vecinos ya calculados en vez de recorrer toda la lista para mejorar la optimización)
        new_agents = self.intentar_reproducirse(agents, nearby=nearby)
        """
        new_agents = []
        if self.resources >= 20:
            child = Agent(
                id=len(agents)+len(new_agents),
                empathy=min(1, max(0, self.empathy + random.uniform(-0.05, 0.05))),
                self_control=min(1, max(0, self.self_control + random.uniform(-0.05, 0.05))),
                cooperation=min(1, max(0, self.cooperation + random.uniform(-0.05, 0.05))),
                edad=0,
                resources=5,
                x=self.x + random.uniform(-5,5),
                y=self.y + random.uniform(-5,5)
            )
            self.resources -= 5
            new_agents.append(child)
        """
        return new_agents

    def distance_to(self, other):
        return math.hypot(self.x - other.x, self.y - other.y)

    def decide_action(self, other=None, nearby_agents=None):
        p_help = self.empathy * 0.6 + self.cooperation * 0.3
        p_kill = (1 - self.empathy) * 0.5 * (1 - self.self_control) * (1 - self.reputation)
        p_cooperate = self.cooperation * 0.6 + self.self_control * 0.2
        p_rob = (1 - self.empathy) * 0.3 + (1 - self.self_control) * 0.3
        p_pass = 0.1 + (self.self_control * 0.2)

        base_modifiers = dict(config.ROLE_ACTION_MODIFIERS.get(self.role, {}))
        barrio_mods = {}
        if self.barrio and self.barrio.role_action_modifiers:
            barrio_mods = self.barrio.role_action_modifiers.get(self.role, {})
        merged_mods = base_modifiers.copy()
        for action, delta in barrio_mods.items():
            merged_mods[action] = merged_mods.get(action, 0) + delta

        p_help = max(0, p_help + merged_mods.get("HELP", 0))
        p_kill = max(0, p_kill + merged_mods.get("KILL", 0))
        p_cooperate = max(0, p_cooperate + merged_mods.get("COOPERATE", 0))
        p_rob = max(0, p_rob + merged_mods.get("ROB", 0))
        p_pass = max(0, p_pass + merged_mods.get("PASS", 0))

        if other and self.barrio and other.barrio and self.barrio != other.barrio:
            tension = self.barrio.conflict_bias + other.barrio.conflict_bias
            p_help = max(0, p_help - tension * 0.2)
            p_cooperate = max(0, p_cooperate - tension * 0.1)
            p_rob += tension * 0.35
            p_kill += tension * 0.25

        # funcionarios cercanos disuaden el crimen
        if nearby_agents:
            funcionarios_cerca = sum(
                1 for a in nearby_agents
                if a.alive and a.role == "funcionario" and a.id != self.id
            )
            if funcionarios_cerca > 0:
                disuasion = min(funcionarios_cerca * 0.15, 0.6)
                p_kill = max(0, p_kill - disuasion * 0.5)
                p_rob = max(0, p_rob - disuasion * 0.35)
                p_cooperate += disuasion * 0.15
                p_help += disuasion * 0.1

        total = p_help + p_cooperate + p_rob + p_kill + p_pass
        if total <= 0:
            probs = [0.2, 0.2, 0.2, 0.2, 0.2]
        else:
            probs = [p_help / total, p_cooperate / total, p_rob / total, p_kill / total, p_pass / total]
        actions = ["HELP", "COOPERATE", "ROB", "KILL", "PASS"]
        return random.choices(actions, probs)[0]

    def _apply_role_bias(self, stat, value):
        bias = config.ROLE_TRAIT_BIASES.get(self.role, {}).get(stat, 0)
        return min(1.0, max(0.0, value + bias))

    def interact(self, other, round, nearby_agents=None):
        if not self.alive or not other.alive:
            return None

        if round < 0:  # primeras 50 rondas
            action = random.choices(["HELP", "COOPERATE", "PASS"], [0.4, 0.4, 0.2])[0]
        else:
            action = self.decide_action(other, nearby_agents=nearby_agents)

        if action == "HELP":
            transfer = min(2, self.resources)
            self.resources -= transfer
            other.resources += transfer
            self.empathy = min(1, self.empathy + 0.05)
            self.reputation = min(1, self.reputation + 0.1)
            other.empathy = min(1, other.empathy + 0.03)
            self.self_control = min(1, self.self_control + 0.02)
            self.update_relation(other, +0.05)
            other.update_relation(self, +0.03)

        elif action == "COOPERATE":
            other_action = other.decide_action(self)
            if other_action == "COOPERATE":
                self.resources += 5
                other.resources += 5
                self.reputation = min(1, self.reputation + 0.1)
                other.reputation = min(1, other.reputation + 0.1)
                self.cooperation = min(1, self.cooperation + 0.05)
                other.cooperation = min(1, other.cooperation + 0.05)
                self.empathy = min(1, self.empathy + 0.02)
                other.empathy = min(1, other.empathy + 0.02)
                self.update_relation(other, +0.05)
                other.update_relation(self, +0.05)
            else:
                self.resources -= 1
                self.cooperation = max(0, self.cooperation - 0.02)
                other.reputation = max(0, other.reputation - 0.05)
                self.update_relation(other, -0.1)
                other.update_relation(self, -0.1)

        elif action == "ROB":
            base_steal = min(2, other.resources)
            multiplier = 1.5 if self.role == "delincuente" else 1.0
            steal = min(other.resources, base_steal * multiplier)
            other.resources -= steal
            other.empathy = max(0, other.empathy - 0.02)
            other.self_control = max(0, other.self_control - 0.02)
            self.resources += steal
            self.empathy = max(0, self.empathy - 0.1)
            self.self_control = max(0, self.self_control - 0.05)
            self.reputation = max(0, self.reputation - 0.15)

        elif action == "KILL":
            if random.random() < 0.2:
                self.resources += other.resources * 0.5
                other.alive = False
                other.resources = 0
            else:
                self.resources -= 3  # coste por intento fallido
                if random.random() < 0.3:
                    self.alive = False
            self.empathy = max(0, self.empathy - 0.25)
            self.self_control = max(0, self.self_control - 0.25)
            self.reputation = max(0, self.reputation - 0.7)  # penalización
            self.cooperation = max(0, self.cooperation - 0.1)

        elif action == "PASS":
            self.reputation = min(1, self.reputation + 0.01 * self.self_control)

        self.resources -= 0.2 + 0.01*(self.edad - 20)
        if self.resources <= 0:
            self.alive = False

        return action
    
    def chequear_muerte_por_edad(self):
        # 0 hasta 50 años muy baja, 50-80 aumenta linealmente, >80 muy alta
        if self.edad < config.MAX_AGE-30:
            prob = 0.0001
        elif self.edad < config.MAX_AGE:
            prob = 0.005 * (self.edad - 50)  # lineal: a los 79, prob = 0.29
        else:
            prob = min(1.0, 0.3 + 0.05*(self.edad-config.MAX_AGE)) # aumenta rápidamente después de MAX_AGE
        if random.random() < prob:
            self.alive = False

    def update_relation(self, other, delta):
        if other.id not in self.relations:
            self.relations[other.id] = 0.5  # valor neutro inicial
        self.relations[other.id] = min(1, max(0, self.relations[other.id] + delta))

    def intentar_reproducirse(self, agents, nearby=None):
        new_agents = []
        if self.resources < config.REPRODUCTION_THRESHOLD:
            return new_agents

        # buscar posibles parejas entre vecinos cercanos O(k)
        pool = nearby if nearby is not None else agents
        candidates = [a for a in pool if a.alive and a.id != self.id
                    and self.relations.get(a.id, 0) > 0.5
                    and a.resources >= 10]

        if candidates:
            partner = random.choice(candidates)
            self.resources -= config.REPRODUCTION_COST / 2
            partner.resources -= config.REPRODUCTION_COST / 2

            # hijo
            child = Agent(
                id=len(agents)+len(new_agents),
                empathy=min(1, max(0, (self.empathy + partner.empathy)/2 + random.uniform(-0.05,0.05))),
                self_control=min(1, max(0, (self.self_control + partner.self_control)/2 + random.uniform(-0.05,0.05))),
                cooperation=min(1, max(0, (self.cooperation + partner.cooperation)/2 + random.uniform(-0.05,0.05))),
                edad=0,
                resources=config.INITIAL_RESOURCES,
                x=self.x + random.uniform(-5,5),
                y=self.y + random.uniform(-5,5),
                relations={self.id: 0.7, partner.id: 0.7}  # relaciones iniciales con padres

            )
            if self.role == "investigador" or partner.role == "investigador":
                bonus = 0.03
                child.empathy = min(1, child.empathy + bonus)
                child.self_control = min(1, child.self_control + bonus)
                child.cooperation = min(1, child.cooperation + bonus)
            new_agents.append(child)
        self.intentar_migrar()
        return new_agents
    
    def intentar_migrar(self):
        if not self.ciudad or not self.barrio:
            return

        if self.resources < config.EXPULSION_THRESHOLD and self.barrio.riqueza_base >= config.RICH_BARRIO_MIN:
            destino = self.ciudad.obtener_barrio_mas_pobre()
            if destino and destino != self.barrio:
                self.ciudad.mover_agente(self, destino)
                return

        if self.resources >= config.MIGRATION_COST and self.resources < config.MIGRATION_POVERTY_THRESHOLD:
            if random.random() > config.MIGRATION_PROBABILITY:
                return
            candidatos = [
                b for b in self.ciudad.barrios
                if b.riqueza_base > self.barrio.riqueza_base
            ]
            if candidatos:
                destino = max(candidatos, key=lambda b: b.riqueza_base)
                self.resources -= config.MIGRATION_COST
                self.ciudad.mover_agente(self, destino)

