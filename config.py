# config.py

# General simulation settings
NUM_AGENTS = 1000
NUM_ROUNDS = 100
INTERACTION_RADIUS = 10
REPRODUCTION_THRESHOLD = 20
MAX_AGE = 80

# World dimensions
WORLD_WIDTH = 100
WORLD_HEIGHT = 100

# Agent role definitions
ROLE_OPTIONS = [
    "trabajador",     # enfocado en la comunidad y la cooperación
    "empresario",     # orientado al crecimiento y la competencia
    "delincuente",    # propenso a las faltas y conflictos
    "funcionario",    # sirve al bien común con disciplina
    "investigador"    # curioso, racional y más neutral
]

ROLE_TRAIT_BIASES = {
    "trabajador": {"empathy": 0.08, "self_control": 0.05, "cooperation": 0.1},
    "empresario": {"empathy": -0.05, "self_control": 0.1, "cooperation": 0.04},
    "delincuente": {"empathy": -0.25, "self_control": -0.1, "cooperation": -0.3},
    "funcionario": {"empathy": 0.1, "self_control": 0.15, "cooperation": 0.08},
    "investigador": {"empathy": 0.0, "self_control": 0.12, "cooperation": 0.05}
}

ROLE_ACTION_MODIFIERS = {
    "trabajador": {"HELP": 0.1, "COOPERATE": 0.05, "ROB": -0.15, "KILL": -0.1, "PASS": 0.05},
    "empresario": {"HELP": 0.0, "COOPERATE": 0.1, "ROB": 0.05, "KILL": -0.05, "PASS": 0.02},
    "delincuente": {"HELP": -0.15, "COOPERATE": -0.1, "ROB": 0.2, "KILL": 0.15, "PASS": -0.05},
    "funcionario": {"HELP": 0.15, "COOPERATE": 0.15, "ROB": -0.2, "KILL": -0.15, "PASS": 0.1},
    "investigador": {"HELP": 0.05, "COOPERATE": 0.08, "ROB": -0.1, "KILL": -0.05, "PASS": 0.0}
}

# Economy settings
INITIAL_RESOURCES = 20
TAX_RATE = 0.1
SUBSIDY = 1
INFLATION_RATE = 0.02
REDISTRIBUTION_INTERVAL = 5

# Agent behavior
HELP_COST = 2
HELP_REWARD = 5
COOPERATE_COST = 2
COOPERATE_REWARD = 5
ROB_REWARD = 8
KILL_REWARD = 10
KILL_COST = 5
PASS_PENALTY = 1

# Migration & barrio rules
MIGRATION_COST = 3
MIGRATION_POVERTY_THRESHOLD = 4
EXPULSION_THRESHOLD = 2
RICH_BARRIO_MIN = 1.2
MIGRATION_PROBABILITY = 0.4
# Reproduction & death
MUTATION_RATE = 0.1
REPRODUCTION_COST = 10
MIN_REPRODUCE_AGE = 16

# Random seed (optional for reproducibility)
SEED = 42
