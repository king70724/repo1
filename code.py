import pygame

import math
import random




WIDTH = 1920
HEIGHT = 1080
FPS = 60
BG_COLOR = (30, 55, 43)
FIELD = pygame.Rect(36, 104, WIDTH - 72, HEIGHT - 140)

WALLS = [
    pygame.Rect(360, 220, 230, 58),
    pygame.Rect(760, 220, 400, 58),
    pygame.Rect(1330, 220, 230, 58),
    pygame.Rect(360, 802, 230, 58),
    pygame.Rect(760, 802, 400, 58),
    pygame.Rect(1330, 802, 230, 58),
    pygame.Rect(260, 390, 66, 260),
    pygame.Rect(1594, 390, 66, 260),
    pygame.Rect(700, 410, 110, 150),
    pygame.Rect(1110, 520, 110, 150),
    pygame.Rect(910, 360, 100, 72),
    pygame.Rect(910, 648, 100, 72),
]


class Tank:
    def __init__(
        self, x, y, color, speed, health, armor=0, shot_delay=0.32,
        shot_damage=38, magazine_size=6, reload_time=5.0, is_player=False
    ):
        self.pos = pygame.Vector2(x, y)
        self.color = color
        self.speed = speed
        self.health = health
        self.max_health = health
        self.armor = armor
        self.max_armor = armor
        self.shot_delay = shot_delay
        self.shot_damage = shot_damage
        self.magazine_size = magazine_size
        self.ammo = magazine_size
        self.reload_time = reload_time
        self.reload_remaining = 0.0
        self.is_player = is_player
        self.radius = 21
        self.angle = 0.0
        self.shot_cooldown = 0.0
        self.slow_until = 0.0

    def take_damage(self, damage):
        absorbed = min(self.armor, damage * 0.65)
        self.armor -= absorbed
        self.health -= damage - absorbed

    def move(self, direction, dt, walls, others, now):
        if direction.length_squared() == 0:
            return
        direction = direction.normalize()
        speed = self.speed * (0.48 if now < self.slow_until else 1.0)
        movement = direction * speed * dt
        self._move_axis(movement.x, 0, walls, others)
        self._move_axis(0, movement.y, walls, others)

    def _move_axis(self, dx, dy, walls, others):
        next_pos = self.pos + pygame.Vector2(dx, dy)
        body = pygame.Rect(
            round(next_pos.x - self.radius),
            round(next_pos.y - self.radius),
            self.radius * 2,
            self.radius * 2,
        )
        if not FIELD.contains(body) or any(body.colliderect(wall) for wall in walls):
            return
        if any(
            other is not self
            and next_pos.distance_squared_to(other.pos) < (self.radius + other.radius) ** 2
            for other in others
        ):
            return
        self.pos = next_pos

    def draw(self, screen, font):
        sprite = pygame.Surface((64, 48), pygame.SRCALPHA)
        pygame.draw.rect(sprite, (25, 30, 28), (7, 4, 44, 40), border_radius=8)
        pygame.draw.rect(sprite, self.color, (10, 7, 38, 34), border_radius=7)
        pygame.draw.line(sprite, (35, 38, 35), (32, 24), (60, 24), 8)
        pygame.draw.circle(sprite, (188, 195, 164), (32, 24), 12)
        pygame.draw.circle(sprite, self.color, (32, 24), 8)
        rotated = pygame.transform.rotate(sprite, -math.degrees(self.angle))
        screen.blit(rotated, rotated.get_rect(center=(round(self.pos.x), round(self.pos.y))))

        bar_width = 48
        bar_y = round(self.pos.y - 35)
        bar_x = round(self.pos.x - bar_width / 2)
        pygame.draw.rect(screen, (35, 35, 35), (bar_x, bar_y, bar_width, 6))
        health_width = round(bar_width * max(0, self.health) / self.max_health)
        health_color = (87, 220, 112) if self.is_player else (230, 92, 75)
        if health_width:
            pygame.draw.rect(screen, health_color, (bar_x, bar_y, health_width, 6))
        if self.max_armor:
            armor_width = round(bar_width * max(0, self.armor) / self.max_armor)
            if armor_width:
                pygame.draw.rect(screen, (101, 190, 235), (bar_x, bar_y + 7, armor_width, 4))
        if self.is_player:
            label = font.render("ВЫ", True, (245, 245, 220))
            screen.blit(label, label.get_rect(center=(round(self.pos.x), bar_y - 10)))


class Projectile:
    def __init__(self, pos, direction, owner, damage, color):
        self.pos = pygame.Vector2(pos)
        self.velocity = direction.normalize() * (820 if owner.is_player else 560)
        self.owner = owner
        self.damage = damage
        self.color = color
        self.life = 1.8
        self.radius = 5

    def update(self, dt):
        self.pos += self.velocity * dt
        self.life -= dt

    def draw(self, screen):
        pygame.draw.circle(
            screen, self.color, (round(self.pos.x), round(self.pos.y)), self.radius
        )


class Mine:
    def __init__(self, pos, now):
        self.pos = pygame.Vector2(pos)
        self.armed_at = now + 0.7
        self.expires_at = now + 9.0
        self.radius = 112

    def draw(self, screen, now):
        armed = now >= self.armed_at
        color = (245, 90, 62) if armed else (225, 190, 75)
        pygame.draw.circle(screen, (35, 38, 34), self.pos, 14)
        pygame.draw.circle(screen, color, self.pos, 8)
        pygame.draw.circle(screen, color, self.pos, self.radius, 1)


class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.FULLSCREEN)
        pygame.display.set_caption("Танковый бой")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("arial", 26, bold=True)
        self.small_font = pygame.font.SysFont("arial", 20)
        self.title_font = pygame.font.SysFont("arial", 72, bold=True)
        self.running = True
        self.selected_tank = 1
        self.in_menu = True
        self.reset()

    def reset(self):
        self.time = 0.0
        tank_options = [
            {"name": "Разведчик", "color": (79, 181, 133), "speed": 350,
             "health": 80, "armor": 30, "shot_delay": 0.24, "shot_damage": 31,
             "magazine_size": 8, "reload_time": 3.0},
            {"name": "Штурмовик", "color": (83, 180, 122), "speed": 270,
             "health": 110, "armor": 55, "shot_delay": 0.32, "shot_damage": 38,
             "magazine_size": 6, "reload_time": 5.0},
            {"name": "Тяжёлый", "color": (91, 145, 183), "speed": 215,
             "health": 145, "armor": 85, "shot_delay": 0.43, "shot_damage": 48,
             "magazine_size": 4, "reload_time": 7.5},
        ]
        self.tank_options = tank_options
        stats = tank_options[self.selected_tank]
        self.player = Tank(
            960, 540, stats["color"], stats["speed"], stats["health"],
            stats["armor"], stats["shot_delay"], stats["shot_damage"],
            stats["magazine_size"], stats["reload_time"],
            is_player=True
        )
        self.repair_timer = 0.0
        spawn_points = [
            (180, 160), (1740, 160), (180, 920), (1740, 920), (960, 145), (960, 960)
        ]
        self.bots = [
            Tank(x, y, random.choice([(194, 104, 78), (201, 157, 73), (153, 113, 181)]),
                 random.randint(130, 170), 100, armor=20, shot_delay=1.6,
                 shot_damage=9)
            for x, y in spawn_points
        ]
        self.bot_states = {
            bot: {"mode": "patrol", "turn": random.uniform(-math.pi, math.pi),
                  "timer": random.uniform(0.7, 2.4)}
            for bot in self.bots
        }
        self.projectiles = []
        self.mines = []
        self.slow_fields = []
        self.kills = 0
        self.mine_cooldown = 0.0
        self.result = None

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.running = False
                elif self.in_menu and event.key in (pygame.K_1, pygame.K_2, pygame.K_3):
                    self.selected_tank = event.key - pygame.K_1
                elif self.in_menu and event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                    self.reset()
                    self.in_menu = False
                elif event.key == pygame.K_r and self.result:
                    self.reset()
                elif event.key == pygame.K_r and not self.in_menu:
                    self.reload_weapon()
                elif event.key == pygame.K_q and not self.result:
                    self.drop_mine()

    def reload_weapon(self):
        if self.player.reload_remaining == 0 and self.player.ammo < self.player.magazine_size:
            self.player.reload_remaining = self.player.reload_time

    def drop_mine(self):
        if self.mine_cooldown > 0 or self.result:
            return
        self.mines.append(Mine(self.player.pos, self.time))
        if len(self.mines) > 4:
            self.mines.pop(0)
        self.mine_cooldown = 1.2

    def has_line_of_sight(self, start, end):
        start_point = (round(start.x), round(start.y))
        end_point = (round(end.x), round(end.y))
        return not any(wall.clipline(start_point, end_point) for wall in WALLS)

    def fire(self, tank, target, damage, color):
        direction = pygame.Vector2(target) - tank.pos
        if direction.length_squared() == 0:
            return
        tank.angle = math.atan2(direction.y, direction.x)
        muzzle = tank.pos + direction.normalize() * 32
        self.projectiles.append(Projectile(muzzle, direction, tank, damage, color))

    def update_player(self, dt):
        keys = pygame.key.get_pressed()
        direction = pygame.Vector2(
            int(keys[pygame.K_d] or keys[pygame.K_RIGHT])
            - int(keys[pygame.K_a] or keys[pygame.K_LEFT]),
            int(keys[pygame.K_s] or keys[pygame.K_DOWN])
            - int(keys[pygame.K_w] or keys[pygame.K_UP]),
        )
        immobilized = self.player.health <= self.player.max_health * 0.2
        if immobilized:
            direction.update(0, 0)
        old_pos = self.player.pos.copy()
        self.player.move(direction, dt, WALLS, [self.player] + self.bots, self.time)
        if self.player.pos.distance_squared_to(old_pos) < 0.01:
            self.repair_timer += dt
            if self.repair_timer >= 10 and self.player.health < self.player.max_health:
                self.player.health = min(self.player.max_health, self.player.health + 25)
                self.repair_timer -= 10
        else:
            self.repair_timer = 0.0
        if self.player.health >= self.player.max_health:
            self.repair_timer = 0.0
        mouse_pos = pygame.Vector2(pygame.mouse.get_pos())
        aim = mouse_pos - self.player.pos
        if aim.length_squared():
            self.player.angle = math.atan2(aim.y, aim.x)

        self.player.shot_cooldown = max(0, self.player.shot_cooldown - dt)
        if self.player.reload_remaining > 0:
            self.player.reload_remaining = max(0, self.player.reload_remaining - dt)
            if self.player.reload_remaining == 0:
                self.player.ammo = self.player.magazine_size
        self.mine_cooldown = max(0, self.mine_cooldown - dt)
        if (
            self.player.reload_remaining == 0
            and self.player.ammo == 0
            and self.player.shot_cooldown == 0
        ):
            self.reload_weapon()
        if (
            pygame.mouse.get_pressed()[0]
            and self.player.shot_cooldown == 0
            and self.player.reload_remaining == 0
            and self.player.ammo > 0
        ):
            self.fire(self.player, mouse_pos, self.player.shot_damage, (255, 232, 153))
            self.player.ammo -= 1
            self.player.shot_cooldown = self.player.shot_delay
            if self.player.ammo == 0:
                self.reload_weapon()

    def update_bots(self, dt):
        for bot in self.bots:
            state = self.bot_states[bot]
            distance = bot.pos.distance_to(self.player.pos)
            visible = distance < 650 and self.has_line_of_sight(bot.pos, self.player.pos)
            state["timer"] -= dt

            if visible:
                state["mode"] = "pursue" if distance > 170 else "retreat"
            elif state["timer"] <= 0 or state["mode"] != "patrol":
                state["mode"] = "patrol"
                state["turn"] = random.uniform(-math.pi, math.pi)
                state["timer"] = random.uniform(1.0, 2.8)

            if state["mode"] == "pursue":
                direction = self.player.pos - bot.pos
            elif state["mode"] == "retreat":
                direction = bot.pos - self.player.pos
            else:
                direction = pygame.Vector2(math.cos(state["turn"]), math.sin(state["turn"]))

            old_pos = bot.pos.copy()
            bot.move(direction, dt, WALLS, self.bots + [self.player], self.time)
            if bot.pos == old_pos and direction.length_squared():
                state["turn"] = random.uniform(-math.pi, math.pi)

            bot.shot_cooldown = max(0, bot.shot_cooldown - dt)
            if visible and distance < 600 and bot.shot_cooldown == 0:
                self.fire(bot, self.player.pos, 9, (255, 140, 105))
                bot.shot_cooldown = random.uniform(1.35, 2.0)

    def update_mines(self):
        remaining = []
        for mine in self.mines:
            triggered = (
                self.time >= mine.armed_at
                and any(bot.pos.distance_to(mine.pos) <= mine.radius for bot in self.bots)
            )
            if triggered or self.time >= mine.expires_at:
                self.slow_fields.append((mine.pos.copy(), 190, self.time + 3.8))
            else:
                remaining.append(mine)
        self.mines = remaining
        self.slow_fields = [field for field in self.slow_fields if field[2] > self.time]
        for bot in self.bots:
            if any(bot.pos.distance_to(pos) <= radius for pos, radius, _ in self.slow_fields):
                bot.slow_until = self.time + 0.15

    def update_projectiles(self, dt):
        active = []
        for projectile in self.projectiles:
            projectile.update(dt)
            if projectile.life <= 0 or not FIELD.collidepoint(projectile.pos):
                continue
            if any(wall.collidepoint(projectile.pos) for wall in WALLS):
                continue

            targets = self.bots if projectile.owner is self.player else [self.player]
            hit = False
            for target in targets:
                if projectile.pos.distance_squared_to(target.pos) <= (
                    projectile.radius + target.radius
                ) ** 2:
                    target.take_damage(projectile.damage)
                    hit = True
                    if target.health <= 0 and target in self.bots:
                        self.bots.remove(target)
                        self.bot_states.pop(target)
                        self.kills += 1
                    break
            if not hit:
                active.append(projectile)
        self.projectiles = active

    def update(self, dt):
        if self.in_menu or self.result:
            return
        self.time += dt
        self.update_player(dt)
        self.update_bots(dt)
        self.update_mines()
        self.update_projectiles(dt)
        if self.player.health <= 0:
            self.result = "Поражение"
        elif not self.bots:
            self.result = "Победа!"

    def draw_background(self):
        self.screen.fill(BG_COLOR)
        for x in range(FIELD.left, FIELD.right, 64):
            pygame.draw.line(self.screen, (36, 63, 49), (x, FIELD.top), (x, FIELD.bottom), 1)
        for y in range(FIELD.top, FIELD.bottom, 64):
            pygame.draw.line(self.screen, (36, 63, 49), (FIELD.left, y), (FIELD.right, y), 1)
        pygame.draw.rect(self.screen, (97, 127, 93), FIELD, 3)
        for wall in WALLS:
            pygame.draw.rect(self.screen, (72, 84, 70), wall, border_radius=5)
            pygame.draw.rect(self.screen, (121, 135, 105), wall, 3, border_radius=5)
            pygame.draw.line(
                self.screen, (91, 104, 82),
                (wall.left + 8, wall.top + 8), (wall.right - 8, wall.top + 8), 2
            )

    def draw_hud(self):
        pygame.draw.rect(self.screen, (20, 32, 27), (0, 0, WIDTH, 96))
        status = self.font.render(
            f"HP {max(0, int(self.player.health))}/{self.player.max_health}"
            f"   БРОНЯ {max(0, int(self.player.armor))}/{self.player.max_armor}"
            f"   |   СНАРЯДЫ {self.player.ammo}/{self.player.magazine_size}"
            f"   |   ПРОТИВНИКИ  {len(self.bots)}"
            f"   |   УНИЧТОЖЕНО  {self.kills}",
            True, (240, 238, 213)
        )
        self.screen.blit(status, (42, 7))
        reload_text = (
            f"ПЕРЕЗАРЯДКА {self.player.reload_remaining:.1f} с"
            if self.player.reload_remaining > 0 else "R — перезарядка"
        )
        mine_text = "МИНА: готова" if self.mine_cooldown == 0 else f"МИНА: {self.mine_cooldown:.1f} с"
        if self.player.health <= self.player.max_health * 0.2:
            repair_text = "КРИТИЧЕСКОЕ HP — ДВИЖЕНИЕ ЗАБЛОКИРОВАНО"
        elif self.repair_timer > 0:
            repair_text = f"ПОЧИНКА {min(10, int(self.repair_timer))}/10 с"
        else:
            repair_text = "ПОЧИНКА: стойте на месте 10 с"
        controls = self.small_font.render(
            f"WASD / стрелки — движение    Мышь + ЛКМ — огонь    {reload_text}"
            f"    Q — замедляющая мина ({mine_text})    ESC — выход",
            True, (205, 215, 192)
        )
        self.screen.blit(controls, (42, 54))
        repair = self.small_font.render(repair_text, True, (242, 206, 126))
        self.screen.blit(repair, repair.get_rect(topright=(WIDTH - 42, 54)))

    def draw_menu(self):
        self.draw_background()
        shade = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        shade.fill((5, 12, 9, 215))
        self.screen.blit(shade, (0, 0))
        title = self.title_font.render("ТАНКОВЫЙ БОЙ", True, (238, 224, 172))
        subtitle = self.font.render("Выберите танк клавишами 1–3, затем нажмите ENTER", True, (235, 239, 223))
        self.screen.blit(title, title.get_rect(center=(WIDTH // 2, 220)))
        self.screen.blit(subtitle, subtitle.get_rect(center=(WIDTH // 2, 320)))
        card_width, card_height, gap = 380, 380, 36
        first_x = (WIDTH - (card_width * 3 + gap * 2)) // 2
        for index, option in enumerate(self.tank_options):
            x = first_x + index * (card_width + gap)
            card = pygame.Rect(x, 390, card_width, card_height)
            selected = index == self.selected_tank
            pygame.draw.rect(self.screen, (34, 52, 42), card, border_radius=18)
            pygame.draw.rect(
                self.screen, (236, 214, 137) if selected else (91, 118, 91),
                card, 4 if selected else 2, border_radius=18
            )
            name = self.font.render(f"{index + 1}. {option['name']}", True, (245, 240, 218))
            self.screen.blit(name, name.get_rect(center=(card.centerx, card.top + 55)))
            preview = Tank(
                card.centerx, card.top + 135, option["color"], option["speed"],
                option["health"], option["armor"]
            )
            preview.draw(self.screen, self.small_font)
            details = [
                f"Скорость: {option['speed']}",
                f"Здоровье: {option['health']}",
                f"Броня: {option['armor']}",
                f"Урон: {option['shot_damage']}",
                f"Боезапас: {option['magazine_size']} снарядов",
                f"Перезарядка: {option['reload_time']:.1f} с",
            ]
            for line_index, text in enumerate(details):
                line = self.small_font.render(text, True, (220, 228, 209))
                self.screen.blit(
                    line, line.get_rect(center=(card.centerx, card.top + 210 + line_index * 26))
                )
        footer = self.small_font.render("WASD / стрелки — движение   •   Мышь + ЛКМ — огонь   •   Q — мина   •   ESC — выход",
                                        True, (195, 207, 183))
        self.screen.blit(footer, footer.get_rect(center=(WIDTH // 2, 820)))
        pygame.display.flip()

    def draw(self):
        if self.in_menu:
            self.draw_menu()
            return
        self.draw_background()
        for pos, radius, _ in self.slow_fields:
            alpha_surface = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
            pygame.draw.circle(
                alpha_surface, (89, 180, 231, 42), (radius, radius), radius
            )
            pygame.draw.circle(
                alpha_surface, (123, 211, 255, 185), (radius, radius), radius, 3
            )
            self.screen.blit(alpha_surface, (round(pos.x - radius), round(pos.y - radius)))
        for mine in self.mines:
            mine.draw(self.screen, self.time)
        for projectile in self.projectiles:
            projectile.draw(self.screen)
        for bot in self.bots:
            bot.draw(self.screen, self.small_font)
        self.player.draw(self.screen, self.small_font)
        self.draw_hud()

        if self.result:
            shade = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            shade.fill((0, 0, 0, 155))
            self.screen.blit(shade, (0, 0))
            title = self.title_font.render(self.result, True, (248, 231, 167))
            hint = self.font.render("Нажмите R, чтобы сыграть ещё раз, или ESC для выхода", True, (245, 245, 230))
            self.screen.blit(title, title.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 35)))
            self.screen.blit(hint, hint.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 40)))

        pygame.display.flip()

    def run(self):
        while self.running:
            dt = min(self.clock.tick(FPS) / 1000, 0.05)
            self.handle_events()
            self.update(dt)
            self.draw()
        pygame.quit()


if __name__ == "__main__":
    Game().run()
