import matplotlib
matplotlib.use('TkAgg')
import matplotlib.pyplot as plt
import pandas as pd

class Visualizer:
    def __init__(self, data, barrio_history=None, city_history=None):
        """
        Recibe los datos de la simulación.
        - data puede ser una lista de diccionarios o un DataFrame.
        """
        if isinstance(data, list):
            self.df = pd.DataFrame(data)
        elif isinstance(data, pd.DataFrame):
            self.df = data.copy()
        else:
            raise TypeError("Los datos deben ser una lista de diccionarios o un DataFrame de pandas.")
        self.barrio_history = barrio_history or {}
        self.city_history = city_history or {}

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
