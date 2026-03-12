import random
from Agent import Agent
from Ciudad import Barrio, Ciudad
from Economy import Economy
from Visualizer import Visualizer
from SpatialGrid import SpatialGrid
import config


# Definición de barrios y ciudad
barrios = [
    Barrio(
        "Centro", 0, 0, 50, 50,
        riqueza_base=1.5,
        local_tax=0.12,
        role_action_modifiers={
            "trabajador": {"HELP": 0.05},
            "delincuente": {"ROB": -0.1, "KILL": -0.1}
        },
        conflict_bias=0.03
    ),
    Barrio(
        "Suburbio", 51, 0, 100, 50,
        riqueza_base=1.0,
        local_tax=0.08,
        role_action_modifiers={
            "empresario": {"COOPERATE": 0.05},
            "delincuente": {"ROB": 0.05}
        },
        conflict_bias=0.05
    ),
    Barrio(
        "Industrial", 0, 51, 50, 100,
        riqueza_base=0.8,
        local_tax=0.05,
        role_action_modifiers={
            "investigador": {"COOPERATE": 0.05},
            "delincuente": {"ROB": 0.1}
        },
        conflict_bias=0.08
    ),
    Barrio(
        "Margen", 51, 51, 100, 100,
        riqueza_base=0.5,
        local_tax=0.03,
        role_action_modifiers={
            "delincuente": {"ROB": 0.35, "KILL": 0.2},
            "trabajador": {"HELP": -0.05}
        },
        conflict_bias=0.2
    )
]

def crear_agentes_y_ciudad():
    """Crea una ciudad nueva con agentes asignados."""
    ciudad = Ciudad("Simulópolis", [
        Barrio(b.nombre, b.x1, b.y1, b.x2, b.y2,
               riqueza_base=b.riqueza_base, local_tax=b.local_tax,
               role_action_modifiers=b.role_action_modifiers,
               conflict_bias=b.conflict_bias)
        for b in barrios
    ])
    agents = [
        Agent(i, random.random(), random.random(), random.random(),
              random.randint(10, 20),
              random.uniform(0, config.WORLD_WIDTH),
              random.uniform(0, config.WORLD_HEIGHT))
        for i in range(config.NUM_AGENTS)
    ]
    for agent in agents:
        ciudad.asignar_agente(agent)
    return agents, ciudad

agents_anim, ciudad_anim = crear_agentes_y_ciudad()
economy_anim = Economy()

visual_anim = Visualizer(
    [],  # no se necesitan datos tabulares todavía
    agents=agents_anim,
    ciudad=ciudad_anim
)
visual_anim.animate_city(
    economy=economy_anim,
    interaction_radius=config.INTERACTION_RADIUS,
    num_rounds=config.NUM_ROUNDS,
    interval=200,
    # save_path="simulacion.gif"  # descomentar para guardar GIF
)

# Simulación estática y Gráficos
agents, ciudad = crear_agentes_y_ciudad()
economy = Economy()
grid = SpatialGrid(config.WORLD_WIDTH, config.WORLD_HEIGHT, config.INTERACTION_RADIUS)

city_history = {"round": [], "population": [], "avg_resources": []}
barrio_history = {
    b.nombre: {"round": [], "population": [], "resources": []}
    for b in ciudad.barrios
}

historial = []

for round in range(config.NUM_ROUNDS):
    alive_agents = [a for a in agents if a.alive]
    if not alive_agents:
        break

    # Construir grid espacial una vez por ronda -> O(n)
    grid.build(alive_agents)

    economy.update(alive_agents)
    economy.apply_effects(alive_agents)

    new_agents = []
    for agent in alive_agents:
        new_agents.extend(agent.actualizar_por_ronda(
            alive_agents, config.INTERACTION_RADIUS, round,
            spatial_grid=grid
        ))

    agents.extend(new_agents)
    for child in new_agents:
        ciudad.asignar_agente(child)

    alive_count = sum(a.alive for a in agents)
    total_alive_resources = sum(a.resources for a in agents if a.alive)
    avg_resources = total_alive_resources / alive_count if alive_count else 0

    city_history["round"].append(round + 1)
    city_history["population"].append(alive_count)
    city_history["avg_resources"].append(avg_resources)

    for barrio in ciudad.barrios:
        barrio_alive = sum(1 for a in barrio.agentes if a.alive)
        barrio_resources = sum(a.resources for a in barrio.agentes if a.alive)
        barrio_history[barrio.nombre]["round"].append(round + 1)
        barrio_history[barrio.nombre]["population"].append(barrio_alive)
        barrio_history[barrio.nombre]["resources"].append(barrio_resources)

    if alive_count > 0 and (round % 5 == 0 or round == config.NUM_ROUNDS - 1):
        avg_empathy = sum(a.empathy for a in agents if a.alive) / alive_count
        avg_coop = sum(a.cooperation for a in agents if a.alive) / alive_count
        print(f"Ronda {round+1}: Vivos={alive_count}, Recursos medios={avg_resources:.2f}, Empatía media={avg_empathy:.2f}, Cooperación media={avg_coop:.2f}")

        historial.append({
            "ronda": round + 1,
            "vivos": alive_count,
            "media_recursos": avg_resources,
            "media_empatia": avg_empathy*100,
            "media_cooperacion": avg_coop*100
        })

    elif alive_count == 0:
        print(f"Todos los agentes han muerto en la ronda {round+1}.")
        break

visual = Visualizer(historial, barrio_history=barrio_history, city_history=city_history)
visual.plot_evolution()
visual.plot_economy_stats(economy.history)
visual.plot_barrio_population()
visual.plot_barrio_resources()
visual.plot_city_overview()


