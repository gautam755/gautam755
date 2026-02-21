"""Enemy and boss pathogen logic."""

from __future__ import annotations

import random
from dataclasses import dataclass, field
import pygame


ENEMY_STATS = {
    "Virus": {"speed": 150, "health": 28, "damage": 7, "color": (220, 70, 120)},
    "Bacteria": {"speed": 95, "health": 52, "damage": 10, "color": (210, 170, 80)},
    "Parasite": {"speed": 70, "health": 68, "damage": 4, "color": (130, 200, 80)},
}


@dataclass
class Enemy:
    pos3: pygame.Vector3
    pathogen_type: str
    target_organ: str
    mutation_level: int = 0
    resistances: dict[str, float] = field(default_factory=dict)
    preferred_radius: float = 120.0

    def __post_init__(self) -> None:
        base = ENEMY_STATS[self.pathogen_type]
        self.speed = base["speed"]
        self.max_health = base["health"]
        self.health = float(self.max_health)
        self.damage = float(base["damage"])
        self.color = base["color"]
        self.radius = 14 if self.pathogen_type == "Virus" else 17

    def mutate(self, level: int) -> None:
        self.mutation_level = level
        self.speed *= 1.02
        self.max_health *= 1.06
        self.health = min(self.health + 8, self.max_health)
        self.damage *= 1.04
        self.resistances["antibody"] = min(0.6, 0.15 + 0.05 * level)

    def adaptive_move(self, dt: float, player_pos3: pygame.Vector3, player_pattern: dict[str, float]) -> None:
        preferred_player_range = player_pattern.get("mean_distance", 120.0)
        to_player = player_pos3 - self.pos3
        dist = max(1.0, to_player.length())
        direction = to_player.normalize()

        if preferred_player_range > 170:
            velocity = direction * self.speed * 1.15
        else:
            tangent = pygame.Vector3(-direction.y, direction.x, 0)
            velocity = (direction * (self.speed * 0.7)) + tangent * (self.speed * 0.55)

        if dist < self.preferred_radius:
            velocity *= -0.45
        self.pos3 += velocity * dt
        self.pos3.z = max(220, min(1300, self.pos3.z))

    def take_damage(self, raw_damage: float, attack_type: str = "antibody") -> bool:
        resistance = self.resistances.get(attack_type, 0.0)
        actual_damage = raw_damage * (1.0 - resistance)
        self.health -= actual_damage
        return self.health <= 0


class BossEnemy(Enemy):
    """Boss pathogens mutate repeatedly and spawn pressure waves."""

    def __init__(self, pos3: pygame.Vector3, target_organ: str, mutation_level: int = 0) -> None:
        super().__init__(pos3, "Bacteria", target_organ, mutation_level)
        self.max_health = 380 + mutation_level * 35
        self.health = float(self.max_health)
        self.speed = 110
        self.damage = 16
        self.radius = 30
        self.color = (165, 35, 210)
        self.name = "Boss Pathogen"
        self.wave_timer = random.uniform(2.0, 4.0)

    def update(self, dt: float, player_pos3: pygame.Vector3, player_pattern: dict[str, float]) -> bool:
        self.adaptive_move(dt, player_pos3, player_pattern)
        self.wave_timer -= dt
        if self.wave_timer <= 0:
            self.wave_timer = random.uniform(2.0, 4.0)
            return True
        return False

    def mutate(self, level: int) -> None:
        super().mutate(level)
        self.color = (min(255, self.color[0] + 7), 35, min(255, self.color[2] + 4))
        self.radius = min(45, self.radius + 1)
