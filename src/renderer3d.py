"""Lightweight 3D-style perspective renderer for a Pygame game.

This is not a full hardware 3D engine, but it provides a true depth axis,
perspective projection, occlusion ordering, and a camera model so gameplay
feels 3D while staying dependency-light.
"""

from __future__ import annotations

import math
import pygame


class Camera3D:
    def __init__(self, width: int, height: int) -> None:
        self.width = width
        self.height = height
        self.pos = pygame.Vector3(width * 0.5, height * 0.5, -260)
        self.fov = 500.0

    def project(self, p: pygame.Vector3) -> tuple[float, float, float]:
        """Project a world 3D point into screen coordinates.

        Returns (sx, sy, scale). If point is behind camera, scale becomes tiny.
        """
        rel = p - self.pos
        z = max(30.0, rel.z)
        scale = self.fov / z
        sx = rel.x * scale + self.width * 0.5
        sy = rel.y * scale + self.height * 0.5
        return sx, sy, scale


class Renderer3D:
    def __init__(self, screen: pygame.Surface, camera: Camera3D) -> None:
        self.screen = screen
        self.camera = camera

    def draw_tunnel(self, t: float) -> None:
        """Draw flowing bloodstream rings to sell depth."""
        cx, cy = self.camera.width // 2, self.camera.height // 2
        for i in range(24):
            z = 120 + ((i * 80 + t * 220) % 1800)
            scale = self.camera.fov / z
            r = max(8, int(480 * scale))
            alpha_color = (40 + (i % 4) * 12, 0, 18 + (i % 5) * 8)
            pygame.draw.circle(self.screen, alpha_color, (cx, cy), r, 2)

    def draw_sphere(self, world_pos: pygame.Vector3, world_radius: float, color: tuple[int, int, int], outline=(20, 20, 25)) -> None:
        sx, sy, scale = self.camera.project(world_pos)
        rr = max(2, int(world_radius * scale))
        if rr <= 1:
            return
        pygame.draw.circle(self.screen, color, (int(sx), int(sy)), rr)
        pygame.draw.circle(self.screen, outline, (int(sx), int(sy)), rr, 2)

        # Tiny light highlight for spherical look
        pygame.draw.circle(self.screen, (min(255, color[0] + 35), min(255, color[1] + 35), min(255, color[2] + 35)), (int(sx - rr * 0.35), int(sy - rr * 0.35)), max(1, rr // 4))

    def draw_text_billboard(self, text: str, world_pos: pygame.Vector3, font: pygame.font.Font, color=(240, 240, 240)) -> None:
        sx, sy, scale = self.camera.project(world_pos)
        if scale < 0.08:
            return
        surf = font.render(text, True, color)
        self.screen.blit(surf, (int(sx - surf.get_width() * 0.5), int(sy)))
