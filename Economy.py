import random
import numpy as np
import config

class Economy:
    def __init__(self):
        self.GDP = 0.0                                      # Producto Interno Bruto
        self.inflation = config.INFLATION_RATE              # Inflación (2% inicial)
        self.unemployment = 0.05                            # Desempleo
        self.inequality = 0.0                               # Desigualdad (coeficiente Gini)
        self.debt = 0.0                                     # Deuda pública
        self.government_balance = 0.0                       # Superávit o déficit
        self.interest_rate = 0.03                           # Tasa de interés
        self.health = 1.0                                   # Salud económica global (1 = estable)
        self.tax_rate = config.TAX_RATE
        self.global_resources = 1000.0

        self.history = {
            "GDP": [], "inflation": [], "unemployment": [],
            "inequality": [], "debt": [], "health": []
        }

    def update(self, alive_agents):
        n = len(alive_agents)
        if n == 0:
            return

        total_resources = sum(a.resources for a in alive_agents)
        avg_resources = total_resources / n

        self.GDP = total_resources * self.health

        if avg_resources > 20:
            self.inflation += 0.01
        elif avg_resources < 5:
            self.inflation -= 0.01
        self.inflation = max(-0.02, min(0.2, self.inflation))

        poor_agents = sum(1 for a in alive_agents if a.resources < 3)
        self.unemployment = poor_agents / n

        self.inequality = self._calculate_gini([a.resources for a in alive_agents])


        spending = self.GDP * 0.05  
        taxes = sum(a.resources * self.tax_rate for a in alive_agents)
        self.government_balance = taxes - spending
        self.debt += -self.government_balance  

        self.interest_rate = 0.03 + (self.inflation - 0.02) * 0.5
        self.interest_rate = max(0.01, min(0.15, self.interest_rate))

        self.health = (
            1.0
            - 0.5 * self.unemployment
            - 0.3 * self.inequality
            + 0.1 * (0.02 - abs(self.inflation - 0.02))
        )
        self.health = max(0.2, min(2.0, self.health))

        for key in self.history:
            self.history[key].append(getattr(self, key))

    def apply_effects(self, agents):
        for a in agents:
            if not a.alive:
                continue

            a.resources *= (1 - config.INFLATION_RATE * 0.05)  # antes 0.1

            # Redistribución fiscal
            local_tax = a.barrio.local_tax if a.barrio else 0
            tax = a.resources * (self.tax_rate + local_tax)
            a.resources -= tax
            self.global_resources += tax

        for a in sorted(agents, key=lambda x: x.resources)[: len(agents)//10]:
            subsidy = min(2, self.global_resources * 0.005)
            a.resources += subsidy
            self.global_resources -= subsidy

        funcionarios = sum(1 for a in agents if a.role == "funcionario" and a.alive)
        if funcionarios:
            reduction = min(0.002 * funcionarios, self.inflation + 0.001)
            self.inflation = max(-0.02, self.inflation - reduction)

    def _calculate_gini(self, values):
        if len(values) == 0:
            return 0
        values = np.array(values)
        values = np.sort(values)
        n = len(values)
        index = np.arange(1, n + 1)
        return (2 * np.sum(index * values)) / (n * np.sum(values)) - (n + 1) / n

