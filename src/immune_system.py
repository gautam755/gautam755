"""Immune and fever mechanics."""

from __future__ import annotations

from settings import FEVER_THRESHOLD


class ImmuneSystem:
    def __init__(self) -> None:
        self.fever_mode = False
        self.fever_timer = 0.0

    def update(self, dt: float, global_health: float) -> None:
        if global_health < FEVER_THRESHOLD and not self.fever_mode:
            self.fever_mode = True
            self.fever_timer = 8.0

        if self.fever_mode:
            self.fever_timer -= dt
            if self.fever_timer <= 0:
                self.fever_mode = False

    def fever_damage_bonus(self) -> float:
        return 1.35 if self.fever_mode else 1.0

    def fever_auto_cleanse(self) -> float:
        return 4.2 if self.fever_mode else 0.0
