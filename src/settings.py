"""Global settings and constants for Virus Invasion: Human Body Edition."""

from __future__ import annotations

SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
FPS = 60

TITLE = "Virus Invasion: Human Body Edition"

# Core colors
BG_COLOR = (12, 8, 20)
BLOOD_COLOR = (120, 0, 20)
WHITE = (245, 245, 245)
BLACK = (0, 0, 0)
GREEN = (60, 220, 120)
YELLOW = (255, 220, 70)
RED = (220, 40, 70)
PURPLE = (170, 80, 220)
CYAN = (90, 230, 255)

# Gameplay tuning
PLAYER_SPEED = 250
PLAYER_MAX_HEALTH = 100
PLAYER_FIRE_RATE = 0.25
PHAGOCYTOSIS_RANGE = 45

GLOBAL_HEALTH_MAX = 100
ORGAN_HEALTH_MAX = 100

MUTATION_INTERVAL = 60.0
FEVER_THRESHOLD = 45

HIGH_SCORE_PATH = "high_score.json"
