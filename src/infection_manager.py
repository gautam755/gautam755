"""Infection spread algorithm across organ systems using a graph body map."""

from __future__ import annotations

import random
from collections import defaultdict

from organ_system import OrganSystem
from settings import MUTATION_INTERVAL


class InfectionManager:
    def __init__(self, organs: dict[str, OrganSystem], graph: dict[str, list[str]]) -> None:
        self.organs = organs
        self.graph = graph
        self.mutation_level = 0
        self.mutation_timer = MUTATION_INTERVAL
        self.spread_timer = 2.0
        self.infection_pressure = defaultdict(float)

    def update(self, dt: float) -> bool:
        """Returns True if mutation wave triggered."""
        self.mutation_timer -= dt
        mutation_happened = False
        if self.mutation_timer <= 0:
            self.mutation_timer += MUTATION_INTERVAL
            self.mutation_level += 1
            mutation_happened = True

        self.spread_timer -= dt
        if self.spread_timer <= 0:
            self.spread_timer = max(0.8, 2.0 - self.mutation_level * 0.08)
            self._spread_once()

        for organ in self.organs.values():
            organ.update(dt, self.mutation_level)

        return mutation_happened

    def _spread_once(self) -> None:
        for name, organ in self.organs.items():
            if organ.infection_level <= 5:
                continue
            for neighbor in self.graph[name]:
                if random.random() < 0.22 + (self.mutation_level * 0.015):
                    self.organs[neighbor].apply_infection_delta(1.5 + self.mutation_level * 0.25)
            organ.apply_infection_delta(random.uniform(-0.8, 1.4 + self.mutation_level * 0.35))

    def reduce_infection(self, organ_name: str, amount: float) -> None:
        if organ_name in self.organs:
            self.organs[organ_name].apply_infection_delta(-abs(amount))

    def global_health(self) -> float:
        return sum(o.health for o in self.organs.values()) / max(1, len(self.organs))
