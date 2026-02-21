"""Organ system domain model and behavior."""

from __future__ import annotations

from dataclasses import dataclass, field
import pygame

from settings import ORGAN_HEALTH_MAX


@dataclass
class OrganSystem:
    """Represents a single organ system zone on the body map."""

    name: str
    rect: pygame.Rect
    color: tuple[int, int, int]
    infection_type: str
    educational_text: str
    infection_effect_text: str
    immune_response_text: str
    unlocked: bool = False
    health: float = ORGAN_HEALTH_MAX
    infection_level: float = 5.0
    popup_cooldown: float = 0.0
    popups_seen: set[str] = field(default_factory=set)

    def update(self, dt: float, global_mutation_level: int) -> None:
        """Degrade organ health when infection is active."""
        if self.infection_level <= 0:
            self.health = min(ORGAN_HEALTH_MAX, self.health + 2.5 * dt)
            return

        damage_scale = 0.8 + 0.15 * global_mutation_level
        damage = self.infection_level * 0.045 * damage_scale * dt
        self.health = max(0.0, self.health - damage)

    def contains(self, pos: tuple[float, float]) -> bool:
        return self.rect.collidepoint(pos)

    def apply_infection_delta(self, delta: float) -> None:
        self.infection_level = max(0.0, min(100.0, self.infection_level + delta))

    def draw(self, surface: pygame.Surface, font: pygame.font.Font, selected: bool) -> None:
        glow_strength = int(80 + self.infection_level * 1.7)
        zone_color = (
            min(255, self.color[0] + glow_strength // 3),
            max(0, self.color[1] - glow_strength // 5),
            min(255, self.color[2] + glow_strength // 4),
        )
        pygame.draw.rect(surface, zone_color, self.rect, border_radius=18)
        border_color = (255, 255, 255) if selected else (30, 30, 30)
        pygame.draw.rect(surface, border_color, self.rect, 3, border_radius=18)

        label = font.render(f"{self.name} ({int(self.health)}%)", True, (250, 250, 250))
        surface.blit(label, (self.rect.x + 10, self.rect.y + 8))
