import matplotlib
matplotlib.use('TkAgg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.animation import FuncAnimation
import numpy as np
import pandas as pd
import config
from SpatialGrid import SpatialGrid

# Colores por rol
ROLE_COLORS = {
    "trabajador": "blue",
    "empresario": "green",
    "delincuente": "red",
    "funcionario": "purple",
    "investigador": "orange",
}

class Visualizer:
    def __init__(self, data, barrio_history=None, city_history=None,
                 agents=None, ciudad=None):
        """
        Recibe los datos de la simulación.
        - data puede ser una lista de diccionarios o un DataFrame.
        - agents: lista completa de agentes (para animación espacial).
        - ciudad: objeto Ciudad con barrios (para animación espacial).
        """
        if isinstance(data, list):
            self.df = pd.DataFrame(data)
        elif isinstance(data, pd.DataFrame):
            self.df = data.copy()
        else:
            raise TypeError("Los datos deben ser una lista de diccionarios o un DataFrame de pandas.")
        self.barrio_history = barrio_history or {}
        self.city_history = city_history or {}
        self.agents = agents
        self.ciudad = ciudad

    def plot_evolution(self):
        self.df['media_empatia_suave'] = self.df['media_empatia'].rolling(window=10).mean()

        """Muestra la evolución temporal de vivos, empatía, cooperación y recursos medios."""
        plt.figure(figsize=(12, 6))
        #plt.plot(self.df['ronda'], self.df['vivos'], label='Vivos', linewidth=2)
        plt.plot(self.df['ronda'], self.df['media_empatia'], label='Empatía media', linewidth=2)
        plt.plot(self.df['ronda'], self.df['media_cooperacion'], label='Cooperación media', linewidth=2)
        plt.plot(self.df['ronda'], self.df['media_recursos'], label='Recursos medios', linewidth=2)
        plt.xlabel("Ronda")
        plt.ylabel("Valor")
        plt.title("Evolución del ecosistema")
        plt.legend()
        plt.grid(True, linestyle='--', alpha=0.5)
        plt.show()

    def plot_correlation(self, var1='media_empatia', var2='vivos'):
        """Grafica la correlación entre dos variables."""
        plt.figure(figsize=(7, 5))
        plt.scatter(self.df[var1], self.df[var2], alpha=0.6)
        plt.xlabel(var1.replace('_', ' ').capitalize())
        plt.ylabel(var2.replace('_', ' ').capitalize())
        plt.title(f"Correlación entre {var1} y {var2}")
        plt.grid(True, linestyle='--', alpha=0.5)
        plt.show()

    def plot_distribution(self, column='media_recursos'):
        """Muestra la distribución de una variable."""
        plt.figure(figsize=(7, 5))
        self.df[column].plot(kind='hist', bins=30, alpha=0.7, color='skyblue', edgecolor='black')
        plt.title(f"Distribución de {column.replace('_', ' ').capitalize()}")
        plt.xlabel(column.replace('_', ' ').capitalize())
        plt.ylabel("Frecuencia")
        plt.grid(True, linestyle='--', alpha=0.5)
        plt.show()

    def plot_economy_stats(self, stats):
        plt.plot(stats["health"], label="Salud económica")
        plt.plot(stats["GDP"], label="PIB")
        plt.plot(stats["inequality"], label="Desigualdad (Gini)")
        plt.plot(stats["unemployment"], label="Desempleo")
        plt.legend()
        plt.show()

    def plot_barrio_population(self):
        if not self.barrio_history:
            return
        plt.figure(figsize=(12, 6))
        for barrio, history in self.barrio_history.items():
            plt.plot(history["round"], history["population"], label=barrio)
        plt.xlabel("Ronda")
        plt.ylabel("Población viva")
        plt.title("Población viva por barrio")
        plt.legend()
        plt.grid(True, linestyle='--', alpha=0.5)
        plt.show()

    def plot_barrio_resources(self):
        if not self.barrio_history:
            return
        plt.figure(figsize=(12, 6))
        for barrio, history in self.barrio_history.items():
            plt.plot(history["round"], history["resources"], label=barrio)
        plt.xlabel("Ronda")
        plt.ylabel("Recursos vivos")
        plt.title("Recursos totales por barrio")
        plt.legend()
        plt.grid(True, linestyle='--', alpha=0.5)
        plt.show()

    def plot_city_overview(self):
        if not self.city_history:
            return
        plt.figure(figsize=(10, 6))
        plt.plot(self.city_history["round"], self.city_history["population"], label="Población total", linewidth=2)
        plt.plot(self.city_history["round"], self.city_history["avg_resources"], label="Recursos medios", linewidth=2)
        plt.xlabel("Ronda")
        plt.title("Resumen urbano: población y recursos")
        plt.legend()
        plt.grid(True, linestyle='--', alpha=0.5)
        plt.show()


    #  Animación espacial de la ciudad
    def animate_city(self, economy, interaction_radius, num_rounds=None,
                     interval=200, save_path=None):
        """
        Abre una ventana con animación en tiempo real:
          - Barrios como rectángulos etiquetados.
          - Agentes como puntos coloreados por rol.
          - Estadísticas superpuestas (ronda, población).
        Cada frame ejecuta una ronda completa de la simulación.
        """
        if self.agents is None or self.ciudad is None:
            raise ValueError("Se necesitan 'agents' y 'ciudad' para la animación.")

        num_rounds = num_rounds or config.NUM_ROUNDS

        fig, ax = plt.subplots(figsize=(10, 10))
        ax.set_xlim(0, config.WORLD_WIDTH)
        ax.set_ylim(0, config.WORLD_HEIGHT)
        ax.set_aspect('equal')
        ax.set_title(f"{self.ciudad.nombre} — Mapa espacial", fontsize=14)
        ax.set_xlabel("X")
        ax.set_ylabel("Y")

        # Dibujar barrios
        barrio_colors = ['#d0e8ff', '#d0ffd0', '#fff0d0', '#ffd0d0']
        for idx, barrio in enumerate(self.ciudad.barrios):
            color = barrio_colors[idx % len(barrio_colors)]
            rect = plt.Rectangle(
                (barrio.x1, barrio.y1),
                barrio.x2 - barrio.x1,
                barrio.y2 - barrio.y1,
                linewidth=1.5, edgecolor='black',
                facecolor=color, alpha=0.3, zorder=0
            )
            ax.add_patch(rect)
            cx = (barrio.x1 + barrio.x2) / 2
            cy = (barrio.y1 + barrio.y2) / 2
            ax.text(cx, cy, barrio.nombre, ha='center', va='center',
                    fontsize=11, fontweight='bold', alpha=0.6, zorder=1)

        # Scatter vacío para cada rol
        scatters = {}
        for role, color in ROLE_COLORS.items():
            scatters[role] = ax.scatter([], [], s=8, c=color, label=role,
                                        alpha=0.7, zorder=2)

        # Leyenda de roles
        ax.legend(loc='upper right', fontsize=8, framealpha=0.8,
                  markerscale=2, title="Roles")

        # Texto de estadísticas
        stats_text = ax.text(
            0.01, 0.99, '', transform=ax.transAxes,
            fontsize=10, verticalalignment='top',
            bbox=dict(boxstyle='round', facecolor='white', alpha=0.8),
            zorder=5
        )

        # Estado mutable compartido con el closure
        state = {"round": 0, "finished": False}
        anim_grid = SpatialGrid(config.WORLD_WIDTH, config.WORLD_HEIGHT,
                                interaction_radius)

        def _update(frame):
            if state["finished"]:
                return list(scatters.values()) + [stats_text]

            rnd = state["round"]
            alive_agents = [a for a in self.agents if a.alive]

            if not alive_agents:
                state["finished"] = True
                stats_text.set_text(f"Ronda {rnd}: ¡Todos muertos!")
                return list(scatters.values()) + [stats_text]

            # construir grid espacial O(n)
            anim_grid.build(alive_agents)

            # ejecutar una ronda de simulación
            economy.update(alive_agents)
            economy.apply_effects(alive_agents)

            new_agents = []
            for agent in alive_agents:
                new_agents.extend(
                    agent.actualizar_por_ronda(
                        alive_agents, interaction_radius, rnd,
                        spatial_grid=anim_grid
                    )
                )
            self.agents.extend(new_agents)
            for child in new_agents:
                self.ciudad.asignar_agente(child)

            # actualizar scatter por rol
            alive_agents = [a for a in self.agents if a.alive]
            role_positions = {role: ([], []) for role in ROLE_COLORS}
            for a in alive_agents:
                role = a.role if a.role in ROLE_COLORS else "trabajador"
                role_positions[role][0].append(a.x)
                role_positions[role][1].append(a.y)

            for role, sc in scatters.items():
                xs, ys = role_positions[role]
                if xs:
                    sc.set_offsets(np.column_stack((xs, ys)))
                else:
                    sc.set_offsets(np.empty((0, 2)))

            alive_count = len(alive_agents)
            avg_res = (sum(a.resources for a in alive_agents) / alive_count
                       if alive_count else 0)
            stats_text.set_text(
                f"Ronda: {rnd + 1}/{num_rounds}\n"
                f"Población: {alive_count}\n"
                f"Recursos medios: {avg_res:.1f}"
            )

            state["round"] += 1
            if state["round"] >= num_rounds:
                state["finished"] = True

            return list(scatters.values()) + [stats_text]

        anim = FuncAnimation(
            fig, _update,
            frames=num_rounds,
            interval=interval,
            blit=False,
            repeat=False
        )

        if save_path:
            anim.save(save_path, writer='pillow', fps=1000 // interval)
            print(f"Animación guardada en {save_path}")

        plt.tight_layout()
        plt.show()

