"""Main game orchestration and state management (3D-style edition)."""

from __future__ import annotations

import json
import random
import pygame

from settings import SCREEN_WIDTH, SCREEN_HEIGHT, FPS, TITLE, BG_COLOR, HIGH_SCORE_PATH
from player import Player
from organ_system import OrganSystem
from enemy import Enemy, BossEnemy
from infection_manager import InfectionManager
from immune_system import ImmuneSystem
from quiz_manager import QuizManager
from ui_manager import UIManager
from sound_manager import SoundManager
from renderer3d import Camera3D, Renderer3D


class Game:
    def __init__(self) -> None:
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption(TITLE + " - 3D Arena")
        self.clock = pygame.time.Clock()
        self.world_rect = pygame.Rect(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT)

        self.camera = Camera3D(SCREEN_WIDTH, SCREEN_HEIGHT)
        self.renderer = Renderer3D(self.screen, self.camera)

        self.ui = UIManager(self.screen)
        self.sound = SoundManager()
        self.state = "menu"
        self.high_score = self._load_high_score()
        self.restart()

    def _create_organs(self) -> dict[str, OrganSystem]:
        return {
            "Circulatory": OrganSystem("Circulatory", pygame.Rect(80, 260, 280, 160), (160, 55, 75), "Virus", "Circulatory transports oxygen and immune cells.", "Infection slows blood transport.", "WBC patrols bloodstream.", unlocked=True),
            "Respiratory": OrganSystem("Respiratory", pygame.Rect(400, 120, 270, 160), (110, 160, 235), "Virus", "Lungs exchange gases.", "Infection lowers oxygen exchange.", "Immune inflammation traps pathogens."),
            "Digestive": OrganSystem("Digestive", pygame.Rect(420, 340, 290, 165), (170, 130, 75), "Bacteria", "Digestive organs absorb nutrients.", "Infection disrupts absorption.", "Gut immune tissue attacks invaders."),
            "Nervous": OrganSystem("Nervous", pygame.Rect(760, 90, 280, 155), (150, 90, 210), "Parasite", "Nervous system coordinates reactions.", "Infection slows reaction speed.", "Neural immune monitoring limits damage."),
            "Immune": OrganSystem("Immune", pygame.Rect(780, 285, 280, 155), (110, 200, 170), "Bacteria", "Immune system identifies threats.", "Infection overload reduces precision.", "Adaptive response builds antibodies."),
            "Muscular": OrganSystem("Muscular", pygame.Rect(760, 485, 280, 145), (190, 100, 110), "Parasite", "Muscles produce movement.", "Infection causes fatigue.", "Immune signals support tissue repair."),
        }

    def _create_graph(self) -> dict[str, list[str]]:
        return {
            "Circulatory": ["Respiratory", "Digestive", "Immune"],
            "Respiratory": ["Circulatory", "Immune"],
            "Digestive": ["Circulatory", "Immune", "Muscular"],
            "Nervous": ["Immune", "Muscular"],
            "Immune": ["Circulatory", "Respiratory", "Digestive", "Nervous", "Muscular"],
            "Muscular": ["Digestive", "Nervous", "Immune"],
        }

    def restart(self) -> None:
        self.player = Player((240, 340))
        self.organs = self._create_organs()
        self.infection = InfectionManager(self.organs, self._create_graph())
        self.immune = ImmuneSystem()
        self.quiz = QuizManager()
        self.enemies: list[Enemy] = []
        self.boss: BossEnemy | None = None
        self.projectiles: list[dict] = []
        self.time_survived = 0.0
        self.enemy_spawn_timer = 0.0
        self.next_unlock_threshold = 1

    def _load_high_score(self) -> int:
        try:
            with open(HIGH_SCORE_PATH, "r", encoding="utf-8") as fp:
                return int(json.load(fp).get("high_score", 0))
        except (FileNotFoundError, json.JSONDecodeError, ValueError):
            return 0

    def _save_high_score(self, value: int) -> None:
        with open(HIGH_SCORE_PATH, "w", encoding="utf-8") as fp:
            json.dump({"high_score": value}, fp)

    def _current_organ(self) -> str:
        p = (self.player.pos3.x, self.player.pos3.y)
        for organ in self.organs.values():
            if organ.unlocked and organ.contains(p):
                return organ.name
        return "Bloodstream"

    def _spawn_enemy(self) -> None:
        candidates = [o for o in self.organs.values() if o.unlocked]
        if not candidates:
            return
        organ = random.choice(candidates)
        x = random.randint(organ.rect.left + 20, organ.rect.right - 20)
        y = random.randint(organ.rect.top + 20, organ.rect.bottom - 20)
        z = random.randint(260, 1200)
        e = Enemy(pygame.Vector3(x, y, z), organ.infection_type, organ.name, self.infection.mutation_level)
        if self.infection.mutation_level:
            e.mutate(self.infection.mutation_level)
        self.enemies.append(e)

    def _unlock_next_organ(self) -> None:
        order = ["Respiratory", "Digestive", "Nervous", "Immune", "Muscular"]
        idx = self.next_unlock_threshold - 1
        if idx < len(order):
            self.organs[order[idx]].unlocked = True
            self.ui.push_popup(f"New system unlocked: {order[idx]}")

    def _handle_input(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                raise SystemExit
            if event.type == pygame.KEYDOWN:
                if self.state == "menu" and event.key == pygame.K_RETURN:
                    self.state = "gameplay"
                elif self.state == "game_over" and event.key == pygame.K_RETURN:
                    self.restart(); self.state = "gameplay"
                elif event.key == pygame.K_p and self.state in {"gameplay", "paused"}:
                    self.state = "paused" if self.state == "gameplay" else "gameplay"

                if self.state == "gameplay":
                    if event.key == pygame.K_e:
                        r = self.player.phagocytosis()
                        if r > 0:
                            self._phagocytosis_attack(r)
                    elif event.key == pygame.K_q:
                        if self.player.immune_boost():
                            self.ui.push_popup("Immune boost active.")
                    elif event.key == pygame.K_r:
                        if self.player.cytokine_storm():
                            self.ui.push_popup("Cytokine storm active!")

                if self.quiz.active and event.key in (pygame.K_1, pygame.K_2, pygame.K_3):
                    self._apply_quiz_result(self.quiz.answer(int(event.unicode) - 1))

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.state == "gameplay":
                shot = self.player.fire(pygame.Vector2(event.pos))
                if shot:
                    self.projectiles.append(shot)

    def _apply_quiz_result(self, result: str | None) -> None:
        if result == "correct":
            self.ui.push_popup("Correct quiz answer: immunity surge.")
            for organ in self.organs.values():
                organ.apply_infection_delta(-8)
        elif result == "wrong":
            self.ui.push_popup("Wrong answer: infection spreads faster.")
            for organ in self.organs.values():
                organ.apply_infection_delta(6)

    def _phagocytosis_attack(self, radius: float) -> None:
        kept = []
        for e in self.enemies:
            if (e.pos3 - self.player.pos3).length() <= radius * 1.8:
                e.take_damage(999, "phagocytosis")
            if e.health > 0:
                kept.append(e)
        self.enemies = kept

    def _update_gameplay(self, dt: float) -> None:
        self.player.update(dt, pygame.key.get_pressed(), self.world_rect)
        self.ui.update(dt)

        if self.infection.update(dt):
            for e in self.enemies:
                e.mutate(self.infection.mutation_level)
            if self.boss:
                self.boss.mutate(self.infection.mutation_level)
            self.ui.push_popup("Mutation wave detected.")

        self.time_survived += dt
        if int(self.time_survived) // 50 >= self.next_unlock_threshold:
            self._unlock_next_organ(); self.next_unlock_threshold += 1

        gh = self.infection.global_health()
        self.immune.update(dt, gh)
        if self.immune.fever_mode:
            cur = self._current_organ()
            if cur in self.organs:
                self.infection.reduce_infection(cur, self.immune.fever_auto_cleanse() * dt)

        self.enemy_spawn_timer -= dt
        if self.enemy_spawn_timer <= 0:
            self.enemy_spawn_timer = max(0.4, 1.4 - self.infection.mutation_level * 0.05)
            self._spawn_enemy()

        if self.boss is None and self.time_survived > 25 and int(self.time_survived) % 60 < 1:
            target = self._current_organ()
            target = target if target in self.organs else "Circulatory"
            self.boss = BossEnemy(pygame.Vector3(SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2, 700), target, self.infection.mutation_level)
            self.quiz.start_quiz()
            self.ui.push_popup("Boss arrived! Answer quick quiz.")

        if self.quiz.update(dt):
            self._apply_quiz_result("wrong")

        self._update_projectiles(dt)
        self._update_enemies(dt)

        if gh <= 0 or self.player.health <= 0:
            self.state = "game_over"
            score = int(self.time_survived)
            if score > self.high_score:
                self.high_score = score
                self._save_high_score(score)

    def _update_projectiles(self, dt: float) -> None:
        alive = []
        for b in self.projectiles:
            b["pos"] += b["vel"] * dt
            if self.world_rect.collidepoint((b["pos"].x, b["pos"].y)):
                alive.append(b)
        self.projectiles = alive

    def _update_enemies(self, dt: float) -> None:
        pattern = {"mean_distance": 160 if self.player.boost_timer > 0 else 120}
        for e in self.enemies:
            e.adaptive_move(dt, self.player.pos3, pattern)
            if (e.pos3 - self.player.pos3).length() < (e.radius + self.player.radius) * 2.1:
                self.player.health -= e.damage * dt * 1.7
                self.infection.reduce_infection(e.target_organ, -e.damage * 0.015)

        if self.boss:
            if self.boss.update(dt, self.player.pos3, pattern):
                for o in self.organs.values():
                    if o.unlocked:
                        o.apply_infection_delta(4.5)

        self._resolve_bullet_hits()

    def _resolve_bullet_hits(self) -> None:
        dmg_mul = self.immune.fever_damage_bonus()
        for b in list(self.projectiles):
            hit = False
            for e in list(self.enemies):
                if (e.pos3 - b["pos"]).length() <= e.radius * 1.6:
                    if e.take_damage(b["damage"] * dmg_mul):
                        self.enemies.remove(e)
                        self.infection.reduce_infection(e.target_organ, 3.0)
                    hit = True
                    break
            if self.boss and (self.boss.pos3 - b["pos"]).length() <= self.boss.radius * 1.5:
                if self.boss.take_damage(b["damage"] * dmg_mul * 0.8):
                    self.infection.reduce_infection(self.boss.target_organ, 18)
                    self.boss = None
                    self.ui.push_popup("Boss neutralized.")
                hit = True
            if hit and b in self.projectiles:
                self.projectiles.remove(b)

    def draw(self) -> None:
        self.screen.fill(BG_COLOR)
        self.renderer.draw_tunnel(self.time_survived)

        cur = self._current_organ()
        for o in self.organs.values():
            if o.unlocked:
                o.draw(self.screen, self.ui.small_font, selected=(o.name == cur))

        drawables = []
        for b in self.projectiles:
            drawables.append((b["pos"].z, "bullet", b))
        for e in self.enemies:
            drawables.append((e.pos3.z, "enemy", e))
        if self.boss:
            drawables.append((self.boss.pos3.z, "boss", self.boss))
        drawables.append((self.player.pos3.z, "player", self.player))
        drawables.sort(reverse=True, key=lambda x: x[0])

        for _, kind, obj in drawables:
            if kind == "bullet":
                self.renderer.draw_sphere(obj["pos"], 4, (190, 230, 255))
            elif kind == "enemy":
                self.renderer.draw_sphere(obj.pos3, obj.radius, obj.color)
            elif kind == "boss":
                self.renderer.draw_sphere(obj.pos3, obj.radius, obj.color)
                self.renderer.draw_text_billboard("Boss", obj.pos3 + pygame.Vector3(0, -45, 0), self.ui.small_font)
            else:
                col = (120, 235, 255) if obj.storm_timer > 0 else (220, 220, 240)
                self.renderer.draw_sphere(obj.pos3, obj.radius, col, outline=(80, 120, 255))

        self.ui.draw_hud(self.player, self.infection.global_health(), cur + f"  Depth:{int(self.player.pos3.z)}", self.infection.mutation_level, self.state)

        if cur in self.organs:
            organ = self.organs[cur]
            if "basic" not in organ.popups_seen:
                self.ui.push_popup(f"{organ.name}: {organ.educational_text}"); organ.popups_seen.add("basic")
            elif organ.infection_level > 38 and "infection" not in organ.popups_seen:
                self.ui.push_popup(f"{organ.name} danger: {organ.infection_effect_text}"); organ.popups_seen.add("infection")
            elif organ.infection_level < 15 and "immune" not in organ.popups_seen:
                self.ui.push_popup(f"Immune response: {organ.immune_response_text}"); organ.popups_seen.add("immune")

        self.ui.draw_popup()
        self.quiz.draw(self.screen, self.ui.font, self.ui.large_font)
        self.screen.blit(self.ui.small_font.render(f"High Score: {self.high_score}s", True, (220, 220, 220)), (SCREEN_WIDTH - 180, 20))
        if self.state in {"menu", "paused", "game_over"}:
            self.ui.draw_state_overlay(self.state)
        pygame.display.flip()

    def run(self) -> None:
        while True:
            dt = self.clock.tick(FPS) / 1000.0
            self._handle_input()
            if self.state == "gameplay":
                self._update_gameplay(dt)
            self.draw()
