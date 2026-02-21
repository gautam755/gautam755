"""Learning mode and quick boss quiz support."""

from __future__ import annotations

import random
import pygame


class QuizManager:
    def __init__(self) -> None:
        self.questions = [
            {
                "q": "Which system is responsible for oxygen exchange?",
                "choices": ["Respiratory", "Digestive", "Muscular"],
                "answer": 0,
            },
            {
                "q": "Which immune action engulfs pathogens?",
                "choices": ["Diffusion", "Phagocytosis", "Synapse firing"],
                "answer": 1,
            },
            {
                "q": "Why are vaccines useful?",
                "choices": ["Increase infection speed", "Train immune memory", "Reduce oxygen instantly"],
                "answer": 1,
            },
        ]
        self.active = False
        self.timer = 0.0
        self.current: dict | None = None
        self.result: str | None = None

    def start_quiz(self) -> None:
        self.active = True
        self.timer = 5.0
        self.current = random.choice(self.questions)
        self.result = None

    def update(self, dt: float) -> bool:
        """Returns True when quiz times out unresolved."""
        if not self.active:
            return False
        self.timer -= dt
        if self.timer <= 0 and self.result is None:
            self.result = "wrong"
            self.active = False
            return True
        return False

    def answer(self, index: int) -> str | None:
        if not self.active or self.current is None:
            return None
        self.result = "correct" if index == self.current["answer"] else "wrong"
        self.active = False
        return self.result

    def draw(self, surface: pygame.Surface, font: pygame.font.Font, large_font: pygame.font.Font) -> None:
        if not self.active or self.current is None:
            return
        panel = pygame.Rect(230, 180, 820, 300)
        pygame.draw.rect(surface, (20, 22, 45), panel, border_radius=14)
        pygame.draw.rect(surface, (160, 200, 255), panel, 3, border_radius=14)

        title = large_font.render("Quick Immunology Quiz (5s)", True, (245, 245, 245))
        surface.blit(title, (panel.x + 24, panel.y + 18))
        question = font.render(self.current["q"], True, (240, 240, 220))
        surface.blit(question, (panel.x + 24, panel.y + 72))

        for idx, choice in enumerate(self.current["choices"], start=1):
            line = font.render(f"{idx}. {choice}", True, (180, 220, 255))
            surface.blit(line, (panel.x + 28, panel.y + 120 + (idx - 1) * 48))

        timer_txt = font.render(f"Time: {self.timer:0.1f}s", True, (255, 180, 180))
        surface.blit(timer_txt, (panel.right - 150, panel.y + 20))
