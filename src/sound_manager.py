"""Simple procedural sound manager with safe mixer fallback."""

from __future__ import annotations

import math
import array
import pygame


class SoundManager:
    def __init__(self) -> None:
        self.enabled = False
        self.heartbeat_timer = 0.0
        self.alert_played = False
        self._heartbeat = None
        self._alert = None
        self._boss = None

        try:
            pygame.mixer.init(frequency=22050, size=-16, channels=1)
            self.enabled = True
            self._heartbeat = self._tone(95, 0.08, volume=0.25)
            self._alert = self._tone(630, 0.15, volume=0.25)
            self._boss = self._tone(230, 0.22, volume=0.25)
        except pygame.error:
            self.enabled = False

    def _tone(self, hz: int, duration: float, volume: float = 0.2) -> pygame.mixer.Sound:
        sample_rate = 22050
        n_samples = int(sample_rate * duration)
        buf = array.array("h")
        for i in range(n_samples):
            t = i / sample_rate
            sample = int(volume * 32767 * math.sin(2 * math.pi * hz * t))
            buf.append(sample)
        return pygame.mixer.Sound(buffer=buf)

    def update(self, dt: float, global_health: float, boss_active: bool) -> None:
        if not self.enabled:
            return
        self.heartbeat_timer -= dt
        if self.heartbeat_timer <= 0:
            self._heartbeat.play()
            self.heartbeat_timer = 0.85 if global_health > 40 else 0.55

        if global_health < 30 and not self.alert_played:
            self._alert.play()
            self.alert_played = True
        if global_health >= 30:
            self.alert_played = False

        if boss_active:
            self._boss.play()

    def play_shot(self) -> None:
        if self.enabled:
            self._heartbeat.play()

    def play_absorb(self) -> None:
        if self.enabled:
            self._alert.play()
