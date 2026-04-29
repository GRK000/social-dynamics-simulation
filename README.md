# Social Dynamics Simulation
Simulacion Leyes es una simulacion multiagente en Python que modela una ciudad dividida en barrios, donde agentes con distintos roles interactuan, cooperan, roban, ayudan, migran, se reproducen y envejecen bajo condiciones economicas cambiantes.

El proyecto combina comportamiento social, dinamica economica y visualizacion espacial para observar como pequenas reglas individuales pueden producir patrones colectivos de poblacion, desigualdad, recursos y convivencia.

## Caracteristicas

- Ciudad 2D dividida en barrios con riqueza, impuestos locales y sesgos de conflicto propios.
- Agentes con rasgos de empatia, autocontrol, cooperacion, reputacion, edad, recursos y relaciones.
- Roles sociales con comportamientos diferenciados:
  - `trabajador`
  - `empresario`
  - `delincuente`
  - `funcionario`
  - `investigador`
- Interacciones entre agentes:
  - ayuda
  - cooperacion
  - robo
  - asesinato
  - inaccion
- Economia global con PIB, inflacion, desempleo, desigualdad, deuda, impuestos y subsidios.
- Migracion entre barrios segun pobreza, riqueza local y coste de traslado.
- Reproduccion basada en recursos y relaciones positivas.
- Grid espacial para buscar vecinos cercanos de forma eficiente.
- Animacion de la ciudad y graficas de evolucion.

## Estructura del proyecto

```text
.
|-- Agent.py        # Modelo de agente, decisiones, interacciones, reproduccion y migracion
|-- Ciudad.py       # Barrios y ciudad; asignacion y movimiento de agentes
|-- Economy.py      # Indicadores macroeconomicos y efectos fiscales
|-- SpatialGrid.py  # Busqueda eficiente de vecinos por celdas espaciales
|-- Visualizer.py   # Animacion y graficas con matplotlib
|-- config.py       # Parametros principales de la simulacion
`-- main.py         # Punto de entrada de la simulacion
```

## Requisitos

- Python 3.10 o superior
- `numpy`
- `pandas`
- `matplotlib`

En Windows, la animacion usa el backend `TkAgg` de Matplotlib. Normalmente viene incluido con las instalaciones habituales de Python, pero si aparece un error relacionado con Tkinter, instala una distribucion de Python que lo incluya.

## Instalacion

Desde la carpeta del proyecto:

```bash
python -m venv .venv
```

En Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Instala las dependencias:

```bash
pip install numpy pandas matplotlib
```

## Ejecucion

Ejecuta:

```bash
python main.py
```

El programa realiza dos fases:

1. Abre una animacion espacial de la ciudad, con los agentes coloreados por rol.
2. Ejecuta una simulacion estatica y muestra graficas de evolucion poblacional, recursos, economia y barrios.

Durante la simulacion se imprimen resumenes cada varias rondas con poblacion viva, recursos medios, empatia media y cooperacion media.

## Configuracion

La mayor parte del comportamiento se ajusta en `config.py`.

Parametros principales:

```python
NUM_AGENTS = 1000
NUM_ROUNDS = 100
INTERACTION_RADIUS = 10
WORLD_WIDTH = 100
WORLD_HEIGHT = 100
```

Parametros sociales:

```python
ROLE_OPTIONS
ROLE_TRAIT_BIASES
ROLE_ACTION_MODIFIERS
```

Parametros economicos:

```python
INITIAL_RESOURCES
TAX_RATE
SUBSIDY
INFLATION_RATE
REDISTRIBUTION_INTERVAL
```

Parametros de migracion y reproduccion:

```python
MIGRATION_COST
MIGRATION_POVERTY_THRESHOLD
EXPULSION_THRESHOLD
RICH_BARRIO_MIN
MIGRATION_PROBABILITY
REPRODUCTION_THRESHOLD
REPRODUCTION_COST
MAX_AGE
```

## Barrios

Los barrios se definen en `main.py`. Cada barrio tiene:

- nombre
- coordenadas dentro del mundo
- riqueza base
- impuesto local
- modificadores de comportamiento por rol
- sesgo de conflicto

Ejemplo:

```python
Barrio(
    "Centro", 0, 0, 50, 50,
    riqueza_base=1.5,
    local_tax=0.12,
    role_action_modifiers={
        "trabajador": {"HELP": 0.05},
        "delincuente": {"ROB": -0.1, "KILL": -0.1}
    },
    conflict_bias=0.03
)
```

## Como funciona la simulacion

En cada ronda:

1. Se filtran los agentes vivos.
2. Se reconstruye el `SpatialGrid` para consultar vecinos cercanos.
3. La economia actualiza indicadores globales.
4. La economia aplica inflacion, impuestos y subsidios.
5. Cada agente se mueve, envejece y gana recursos.
6. Cada agente puede interactuar con vecinos cercanos.
7. Los agentes con recursos suficientes pueden reproducirse.
8. Algunos agentes pueden migrar entre barrios.
9. Se registran metricas para graficas.

## Visualizacion

`Visualizer.py` genera:

- animacion espacial por barrios y roles
- evolucion de empatia, cooperacion y recursos
- indicadores economicos
- poblacion por barrio
- recursos por barrio
- resumen urbano de poblacion y recursos medios

Para guardar la animacion como GIF, descomenta esta linea en `main.py`:

```python
# save_path="simulacion.gif"
```

Y dejala asi:

```python
save_path="simulacion.gif"
```

## Consejos de experimentacion

- Reduce `NUM_AGENTS` si la animacion va lenta.
- Aumenta `INTERACTION_RADIUS` para crear sociedades mas conectadas.
- Sube `conflict_bias` en un barrio para observar mas tension entre zonas.
- Modifica `ROLE_ACTION_MODIFIERS` para probar leyes, normas o incentivos sociales.
- Cambia `TAX_RATE` y `SUBSIDY` para estudiar redistribucion y desigualdad.
- Ajusta `REPRODUCTION_THRESHOLD` para controlar el crecimiento poblacional.

## Limitaciones actuales

- La semilla `SEED` esta definida, pero no se aplica automaticamente en `main.py`.
- La simulacion se ejecuta al importar `main.py`, porque el codigo principal no esta protegido con `if __name__ == "__main__":`.
- No hay archivo `requirements.txt`; las dependencias deben instalarse manualmente.
- Algunas constantes de comportamiento estan declaradas en `config.py`, pero no todas se usan directamente en las formulas actuales.

## Posibles mejoras

- Aplicar `random.seed(config.SEED)` y `numpy.random.seed(config.SEED)` para resultados reproducibles.
- Separar la ejecucion principal en una funcion `main()`.
- Anadir argumentos de linea de comandos para rondas, agentes y radio de interaccion.
- Exportar resultados a CSV.
- Crear pruebas unitarias para agentes, economia, barrios y grid espacial.
- Anadir un `requirements.txt` o `pyproject.toml`.

## Licencia

Este proyecto no incluye una licencia explicita. Si vas a publicarlo o compartirlo, anade una licencia adecuada, como MIT, Apache-2.0 o GPL-3.0.
