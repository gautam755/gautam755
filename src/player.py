"""Player-controlled white blood cell."""

from __future__ import annotations

import pygame

from settings import PLAYER_MAX_HEALTH, PLAYER_SPEED, PLAYER_FIRE_RATE, PHAGOCYTOSIS_RANGE


class Player:
    def __init__(self, pos: tuple[float, float]) -> None:
        self.pos3 = pygame.Vector3(pos[0], pos[1], 420)
        self.radius = 18
        self.health = float(PLAYER_MAX_HEALTH)
        self.max_health = float(PLAYER_MAX_HEALTH)
        self.speed = PLAYER_SPEED
        self.depth_speed = 130

        self.fire_cooldown = 0.0
        self.phagocytosis_cooldown = 0.0
        self.boost_cooldown = 0.0
        self.ultimate_cooldown = 0.0
        self.ultimate_uses = 2

        self.boost_timer = 0.0
        self.storm_timer = 0.0

    @property
    def pos2(self) -> pygame.Vector2:
        return pygame.Vector2(self.pos3.x, self.pos3.y)

    def update(self, dt: float, keys: pygame.key.ScancodeWrapper, world_rect: pygame.Rect) -> None:
        move = pygame.Vector2(0, 0)
        if keys[pygame.K_w] or keys[pygame.K_UP]:
            move.y -= 1
        if keys[pygame.K_s] or keys[pygame.K_DOWN]:
            move.y += 1
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            move.x -= 1
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            move.x += 1

        depth_dir = 0.0
        if keys[pygame.K_z]:
            depth_dir -= 1
        if keys[pygame.K_x]:
            depth_dir += 1

        current_speed = self.speed * (1.5 if self.boost_timer > 0 else 1.0)
        if move.length_squared() > 0:
            move = move.normalize()
        self.pos3.x += move.x * current_speed * dt
        self.pos3.y += move.y * current_speed * dt
        self.pos3.z += depth_dir * self.depth_speed * dt

        self.pos3.x = max(world_rect.left + self.radius, min(world_rect.right - self.radius, self.pos3.x))
        self.pos3.y = max(world_rect.top + self.radius, min(world_rect.bottom - self.radius, self.pos3.y))
        self.pos3.z = max(220, min(1250, self.pos3.z))

        self.fire_cooldown = max(0.0, self.fire_cooldown - dt)
        self.phagocytosis_cooldown = max(0.0, self.phagocytosis_cooldown - dt)
        self.boost_cooldown = max(0.0, self.boost_cooldown - dt)
        self.ultimate_cooldown = max(0.0, self.ultimate_cooldown - dt)
        self.boost_timer = max(0.0, self.boost_timer - dt)
        self.storm_timer = max(0.0, self.storm_timer - dt)

    def can_fire(self) -> bool:
        return self.fire_cooldown <= 0

    def fire(self, target: pygame.Vector2) -> dict | None:
        if not self.can_fire():
            return None
        self.fire_cooldown = PLAYER_FIRE_RATE
        direction = target - self.pos2
        if direction.length_squared() == 0:
            return None
        direction = direction.normalize()
        speed = 540
        if self.boost_timer > 0:
            speed *= 1.15
        return {
            "pos": pygame.Vector3(self.pos3.x, self.pos3.y, self.pos3.z),
            "vel": pygame.Vector3(direction.x * speed, direction.y * speed, 0),
            "damage": 18 if self.storm_timer > 0 else 12,
        }

    def phagocytosis(self) -> float:
        if self.phagocytosis_cooldown > 0:
            return 0.0
        self.phagocytosis_cooldown = 5.0
        return PHAGOCYTOSIS_RANGE

    def immune_boost(self) -> bool:
        if self.boost_cooldown > 0:
            return False
        self.boost_cooldown = 14.0
        self.boost_timer = 5.0
        return True

    def cytokine_storm(self) -> bool:
        if self.ultimate_cooldown > 0 or self.ultimate_uses <= 0:
            return False
        self.ultimate_cooldown = 25.0
        self.storm_timer = 7.0
        self.ultimate_uses -= 1
        return True
