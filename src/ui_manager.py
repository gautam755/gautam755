"""User interface and educational popups."""

from __future__ import annotations

import pygame


class UIManager:
    def __init__(self, screen: pygame.Surface) -> None:
        self.screen = screen
        self.font = pygame.font.SysFont("arial", 20)
        self.large_font = pygame.font.SysFont("arial", 32, bold=True)
        self.small_font = pygame.font.SysFont("arial", 16)
        self.popup_text = ""
        self.popup_timer = 0.0

    def push_popup(self, text: str, duration: float = 4.0) -> None:
        self.popup_text = text
        self.popup_timer = duration

    def update(self, dt: float) -> None:
        self.popup_timer = max(0.0, self.popup_timer - dt)

    def draw_health_bar(self, x: int, y: int, w: int, h: int, ratio: float, color: tuple[int, int, int], label: str) -> None:
        pygame.draw.rect(self.screen, (20, 20, 20), (x, y, w, h), border_radius=6)
        pygame.draw.rect(self.screen, color, (x, y, int(w * max(0.0, min(1.0, ratio))), h), border_radius=6)
        txt = self.small_font.render(label, True, (240, 240, 240))
        self.screen.blit(txt, (x + 6, y + 2))

    def draw_hud(self, player, global_health: float, current_organ: str, mutation_level: int, state: str) -> None:
        self.draw_health_bar(20, 16, 260, 20, player.health / player.max_health, (70, 220, 220), "WBC Health")
        self.draw_health_bar(20, 44, 260, 20, global_health / 100.0, (90, 230, 120), "Body Health")
        status = self.small_font.render(f"Location: {current_organ} | Mutation Wave: {mutation_level} | State: {state}", True, (245, 240, 220))
        self.screen.blit(status, (20, 72))

        ability = self.small_font.render(
            f"[LMB] Antibody [E] Phagocytosis [Q] Boost [R] Storm({player.ultimate_uses}) [Z/X] Depth",
            True,
            (220, 200, 240),
        )
        self.screen.blit(ability, (20, 96))

    def draw_popup(self) -> None:
        if self.popup_timer <= 0:
            return
        panel = pygame.Rect(260, 18, 760, 80)
        pygame.draw.rect(self.screen, (26, 26, 50), panel, border_radius=10)
        pygame.draw.rect(self.screen, (170, 200, 255), panel, 2, border_radius=10)
        text = self.small_font.render(self.popup_text, True, (245, 245, 230))
        self.screen.blit(text, (panel.x + 12, panel.y + 30))

    def draw_state_overlay(self, state: str) -> None:
        if state == "menu":
            title = self.large_font.render("Virus Invasion: Human Body Edition", True, (255, 245, 245))
            info = self.font.render("Press ENTER to begin immune defense.", True, (210, 210, 255))
            self.screen.blit(title, (290, 250))
            self.screen.blit(info, (430, 315))
        elif state == "paused":
            label = self.large_font.render("Paused - Press P to Resume", True, (255, 255, 230))
            self.screen.blit(label, (410, 300))
        elif state == "game_over":
            label = self.large_font.render("Body Failure - Press ENTER to Restart", True, (255, 130, 130))
            self.screen.blit(label, (330, 300))
