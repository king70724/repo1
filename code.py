import pygame

import math
import random
from pathlib import Path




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
        sprite = pygame.Surface((72, 52), pygame.SRCALPHA)

        shadow = pygame.Surface((72, 52), pygame.SRCALPHA)
        pygame.draw.ellipse(shadow, (0, 0, 0, 88), (5, 8, 62, 40))
        screen_shadow = pygame.transform.rotate(shadow, -math.degrees(self.angle))
        screen.blit(screen_shadow, screen_shadow.get_rect(center=(round(self.pos.x), round(self.pos.y + 3))))

        dark = tuple(max(0, value - 48) for value in self.color)
        light = tuple(min(255, value + 38) for value in self.color)

        # tracks
        pygame.draw.rect(sprite, (20, 24, 22), (8, 5, 48, 13), border_radius=6)
        pygame.draw.rect(sprite, (20, 24, 22), (8, 34, 48, 13), border_radius=6)
        for track_x in range(12, 53, 8):
            pygame.draw.rect(sprite, (67, 71, 64), (track_x, 7, 5, 9), border_radius=2)
            pygame.draw.rect(sprite, (67, 71, 64), (track_x, 36, 5, 9), border_radius=2)

        # hull and front armor
        pygame.draw.polygon(sprite, dark, [(12, 15), (48, 11), (58, 18), (58, 34), (48, 41), (12, 37)])
        pygame.draw.polygon(sprite, self.color, [(15, 17), (45, 14), (54, 20), (54, 32), (45, 38), (15, 35)])
        pygame.draw.line(sprite, light, (18, 18), (43, 15), 3)
        pygame.draw.rect(sprite, dark, (48, 21, 10, 10), border_radius=3)

        # turret and barrel
        pygame.draw.rect(sprite, (22, 27, 25), (45, 22, 22, 8), border_radius=3)
        pygame.draw.circle(sprite, dark, (34, 26), 13)
        pygame.draw.circle(sprite, light, (34, 26), 10)
        pygame.draw.circle(sprite, self.color, (34, 26), 7)
        pygame.draw.rect(sprite, (28, 33, 30), (40, 23, 25, 6), border_radius=3)
        pygame.draw.rect(sprite, light, (43, 24, 19, 2))

        # small markings
        if self.is_player:
            pygame.draw.circle(sprite, (238, 214, 132), (34, 26), 3)
        else:
            pygame.draw.rect(sprite, (225, 226, 204), (30, 23, 8, 6), border_radius=2)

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
        self.music_tracks = [
            Path.home() / "Downloads" / "Ozoda_Nursaidova_Ko_k_jiguli.mp3",
            Path.home() / "Downloads" / "Asxat_Targyn_Mariia_Magdalena_Toi_xit.mp3",
        ]
        self.current_music_index = 0
        self.background_music_path = self.music_tracks[self.current_music_index]
        self.paused = False
        self.start_background_music()
        self.background_surface = None
        self.menu_surface = None
        self.asset_dir = Path(__file__).resolve().parent / "assets"
        self.menu_background_asset = self.load_optional_image(
            self.asset_dir / "menu_background.png", (WIDTH, HEIGHT)
        )
        self.tank_assets = {
            "scout": self.load_optional_image(
                self.asset_dir / "tanks" / "scout.png", (190, 110)
            ),
            "assault": self.load_optional_image(
                self.asset_dir / "tanks" / "assault.png", (190, 110)
            ),
            "heavy": self.load_optional_image(
                self.asset_dir / "tanks" / "heavy.png", (190, 110)
            ),
        }
        self.running = True
        self.selected_tank = 1
        self.in_menu = True
        self.menu_page = "main"
        self.reset()

    @staticmethod
    def load_optional_image(path, size=None):
        if not path.is_file():
            return None
        image = pygame.image.load(str(path)).convert_alpha()
        return pygame.transform.smoothscale(image, size) if size else image

    def start_background_music(self):
        if not self.background_music_path.is_file():
            raise FileNotFoundError(
                f"Файл фоновой музыки не найден: {self.background_music_path}"
            )
        if pygame.mixer.get_init() is None:
            pygame.mixer.init()
        pygame.mixer.music.load(str(self.background_music_path))
        pygame.mixer.music.set_volume(0.35)
        pygame.mixer.music.play(loops=-1)

    def switch_music(self):
        was_paused = self.paused
        self.current_music_index = (self.current_music_index + 1) % len(self.music_tracks)
        self.background_music_path = self.music_tracks[self.current_music_index]
        self.start_background_music()
        if was_paused:
            pygame.mixer.music.pause()

    def set_paused(self, paused):
        if self.paused == paused:
            return
        self.paused = paused
        if paused:
            pygame.mixer.music.pause()
        else:
            pygame.mixer.music.unpause()

    def reset(self):
        self.time = 0.0
        tank_options = [
            {"name": "Разведчик", "color": (79, 181, 133), "speed": 350,
             "health": 80, "armor": 30, "shot_delay": 0.24, "shot_damage": 31,
             "magazine_size": 8, "reload_time": 3.0, "asset": "scout"},
            {"name": "Штурмовик", "color": (83, 180, 122), "speed": 270,
             "health": 110, "armor": 55, "shot_delay": 0.32, "shot_damage": 38,
             "magazine_size": 6, "reload_time": 5.0, "asset": "assault"},
            {"name": "Тяжёлый", "color": (91, 145, 183), "speed": 215,
             "health": 145, "armor": 85, "shot_delay": 0.43, "shot_damage": 48,
             "magazine_size": 4, "reload_time": 7.5, "asset": "heavy"},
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
                 random.randint(130, 170), 220, armor=50, shot_delay=1.6,
                 shot_damage=9)
            for x, y in spawn_points
        ]
        allied_points = [(860, 650), (1060, 650)]
        self.allies = [
            Tank(x, y, (74, 158, 196), 180, 120, armor=40,
                 shot_delay=1.25, shot_damage=20)
            for x, y in allied_points
        ]
        self.ally_states = {
            ally: {
                "target": None,
                "retarget": 0.0,
                "stuck": 0.0,
                "angle": random.uniform(-math.pi, math.pi)
            }
            for ally in self.allies
        }
        self.capture_point = pygame.Vector2(960, 540)
        self.capture_radius = 150
        self.capture_progress = 0.0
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
        self.paused = False
        self.result = None

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif (
                event.type == pygame.MOUSEBUTTONDOWN and event.button == 1
                and self.paused
            ):
                if pygame.Rect(760, 570, 400, 82).collidepoint(event.pos):
                    self.set_paused(False)
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.in_menu:
                if self.menu_page == "main":
                    if pygame.Rect(760, 500, 400, 100).collidepoint(event.pos):
                        self.menu_page = "tanks"
                else:
                    first_x = (WIDTH - (380 * 3 + 36 * 2)) // 2
                    for index in range(len(self.tank_options)):
                        card = pygame.Rect(first_x + index * 416, 390, 380, 380)
                        if card.collidepoint(event.pos):
                            self.selected_tank = index
                    if pygame.Rect(770, 850, 380, 82).collidepoint(event.pos):
                        self.reset()
                        self.in_menu = False
                    elif pygame.Rect(1170, 850, 240, 82).collidepoint(event.pos):
                        self.menu_page = "main"
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if self.paused:
                        self.set_paused(False)
                    elif self.in_menu and self.menu_page == "tanks":
                        self.menu_page = "main"
                    else:
                        self.running = False
                elif event.key == pygame.K_m:
                    self.switch_music()
                elif (
                    event.key in (pygame.K_p, pygame.K_SPACE)
                    and not self.in_menu and not self.result
                ):
                    self.set_paused(not self.paused)
                elif self.paused:
                    continue
                elif (
                    self.in_menu and self.menu_page == "tanks"
                    and event.key in (pygame.K_1, pygame.K_2, pygame.K_3)
                ):
                    self.selected_tank = event.key - pygame.K_1
                elif self.in_menu and event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                    if self.menu_page == "main":
                        self.menu_page = "tanks"
                    else:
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
        self.player.move(
            direction, dt, WALLS,
            [self.player] + self.bots + getattr(self, "allies", []),
            self.time
        )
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
            nearest_target = min(
                [self.player] + getattr(self, "allies", []),
                key=lambda target: bot.pos.distance_squared_to(target.pos)
            )
            distance = bot.pos.distance_to(nearest_target.pos)
            visible = distance < 650 and self.has_line_of_sight(
                bot.pos, nearest_target.pos
            )
            state["timer"] -= dt

            if visible:
                state["mode"] = "pursue" if distance > 170 else "retreat"
            elif state["timer"] <= 0 or state["mode"] != "patrol":
                state["mode"] = "capture"
                state["turn"] = random.uniform(-math.pi, math.pi)
                state["timer"] = random.uniform(1.0, 2.8)

            if state["mode"] == "pursue":
                direction = nearest_target.pos - bot.pos
            elif state["mode"] == "retreat":
                direction = bot.pos - nearest_target.pos
            elif state["mode"] == "capture":
                direction = self.capture_point - bot.pos
            else:
                direction = pygame.Vector2(math.cos(state["turn"]), math.sin(state["turn"]))

            old_pos = bot.pos.copy()
            bot.move(
                direction, dt, WALLS,
                self.bots + [self.player] + getattr(self, "allies", []),
                self.time
            )
            if bot.pos == old_pos and direction.length_squared():
                state["turn"] = random.uniform(-math.pi, math.pi)
                state["mode"] = "capture"

            bot.shot_cooldown = max(0, bot.shot_cooldown - dt)
            if visible and distance < 600 and bot.shot_cooldown == 0:
                self.fire(bot, nearest_target.pos, 9, (255, 140, 105))
                bot.shot_cooldown = random.uniform(1.35, 2.0)

    def update_allies(self, dt):
        all_movement = [self.player] + self.allies + self.bots
        for ally in self.allies:
            state = self.ally_states.setdefault(
                ally, {
                    "target": None,
                    "retarget": 0.0,
                    "stuck": 0.0,
                    "angle": random.uniform(-math.pi, math.pi)
                }
            )
            state["retarget"] = max(0.0, state["retarget"] - dt)

            target = state["target"]
            if (
                state["retarget"] <= 0
                or target not in self.bots
            ):
                target = min(
                    self.bots,
                    key=lambda bot: ally.pos.distance_squared_to(bot.pos),
                    default=None
                )
                state["target"] = target
                state["retarget"] = 1.0

            if target is not None:
                distance = ally.pos.distance_to(target.pos)
                visible = (
                    distance < 700
                    and self.has_line_of_sight(ally.pos, target.pos)
                )
                if visible:
                    direction = target.pos - ally.pos
                else:
                    direction = self.capture_point - ally.pos

                old_pos = ally.pos.copy()
                ally.move(direction, dt, WALLS, all_movement, self.time)
                if ally.pos.distance_squared_to(old_pos) < 0.01:
                    state["stuck"] += dt
                    if state["stuck"] >= 0.25:
                        state["angle"] = random.uniform(-math.pi, math.pi)
                        fallback = pygame.Vector2(
                            math.cos(state["angle"]),
                            math.sin(state["angle"])
                        )
                        ally.move(fallback, dt, WALLS, all_movement, self.time)
                        state["stuck"] = 0.0
                else:
                    state["stuck"] = 0.0
                ally.shot_cooldown = max(0, ally.shot_cooldown - dt)
                if visible and distance < 620 and ally.shot_cooldown == 0:
                    self.fire(ally, target.pos, ally.shot_damage, (150, 210, 255))
                    ally.shot_cooldown = random.uniform(1.0, 1.5)
            else:
                ally.move(
                    self.capture_point - ally.pos, dt,
                    WALLS, all_movement, self.time
                )

    def update_capture_point(self, dt):
        player_inside = self.player.pos.distance_to(self.capture_point) <= self.capture_radius
        allies_inside = sum(
            ally.pos.distance_to(self.capture_point) <= self.capture_radius
            for ally in self.allies
        )
        enemies_inside = sum(
            bot.pos.distance_to(self.capture_point) <= self.capture_radius
            for bot in self.bots
        )
        team_presence = player_inside + allies_inside

        if team_presence > enemies_inside:
            self.capture_progress = min(100.0, self.capture_progress + dt * 2.5)
        elif enemies_inside > team_presence:
            self.capture_progress = max(-100.0, self.capture_progress - dt * 2.5)
        elif team_presence == 0 and enemies_inside == 0:
            self.capture_progress += (-self.capture_progress) * dt * 0.5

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

            if projectile.owner is self.player or projectile.owner in getattr(self, "allies", []):
                targets = self.bots
            else:
                targets = [self.player] + getattr(self, "allies", [])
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
                    elif target.health <= 0 and target in getattr(self, "allies", []):
                        self.allies.remove(target)
                        self.ally_states.pop(target, None)
                    break
            if not hit:
                active.append(projectile)
        self.projectiles = active

    def update(self, dt):
        if self.in_menu or self.paused or self.result:
            return
        self.time += dt
        self.update_player(dt)
        self.update_bots(dt)
        self.update_allies(dt)
        self.update_mines()
        self.update_projectiles(dt)
        self.update_capture_point(dt)
        if self.player.health <= 0:
            self.result = "Поражение"
        elif not self.bots or self.capture_progress >= 100:
            self.result = "Победа!"
        elif self.capture_progress <= -100:
            self.result = "Поражение"

    def draw_background(self):
        if self.background_surface is None:
            battlefield = pygame.Surface((WIDTH, HEIGHT))
            battlefield.fill(BG_COLOR)
            rng = random.Random(24701)

            for _ in range(120):
                x = rng.randint(FIELD.left - 20, FIELD.right + 20)
                y = rng.randint(FIELD.top - 20, FIELD.bottom + 20)
                radius = rng.randint(12, 45)
                patch_color = rng.choice(
                    ((79, 91, 67), (65, 83, 58), (91, 98, 70), (56, 76, 55))
                )
                pygame.draw.ellipse(
                    battlefield, patch_color,
                    (x - radius, y - radius // 2, radius * 2, radius)
                )

            for x in range(FIELD.left, FIELD.right, 64):
                pygame.draw.line(
                    battlefield, (45, 73, 58),
                    (x, FIELD.top), (x, FIELD.bottom), 1
                )
            for y in range(FIELD.top, FIELD.bottom, 64):
                pygame.draw.line(
                    battlefield, (45, 73, 58),
                    (FIELD.left, y), (FIELD.right, y), 1
                )

            for _ in range(900):
                x = rng.randint(FIELD.left, FIELD.right)
                y = rng.randint(FIELD.top, FIELD.bottom)
                grain = rng.choice(
                    ((99, 112, 78), (48, 68, 49),
                     (116, 124, 88), (38, 59, 45))
                )
                battlefield.set_at((x, y), grain)

            for _ in range(70):
                x = rng.randint(FIELD.left + 12, FIELD.right - 12)
                y = rng.randint(FIELD.top + 12, FIELD.bottom - 12)
                if any(wall.collidepoint(x, y) for wall in WALLS):
                    continue
                radius = rng.randint(2, 7)
                pygame.draw.circle(
                    battlefield, (52, 58, 48), (x + 2, y + 3), radius
                )
                pygame.draw.circle(
                    battlefield, (126, 131, 103), (x, y), radius
                )

            pygame.draw.rect(
                battlefield, (30, 45, 34), (0, 0, WIDTH, FIELD.top)
            )
            pygame.draw.rect(
                battlefield, (30, 45, 34),
                (0, FIELD.bottom, WIDTH, HEIGHT - FIELD.bottom)
            )
            pygame.draw.rect(battlefield, (18, 30, 23), FIELD, 8)
            pygame.draw.rect(battlefield, (133, 145, 105), FIELD, 2)

            for wall in WALLS:
                pygame.draw.rect(
                    battlefield, (72, 84, 70), wall, border_radius=5
                )
                pygame.draw.rect(
                    battlefield, (121, 135, 105), wall, 3, border_radius=5
                )
                pygame.draw.line(
                    battlefield, (91, 104, 82),
                    (wall.left + 8, wall.top + 8),
                    (wall.right - 8, wall.top + 8), 2
                )
                for offset in range(wall.left + 14, wall.right - 8, 24):
                    pygame.draw.line(
                        battlefield, (50, 61, 50),
                        (offset, wall.top + 14),
                        (offset, wall.bottom - 14), 2
                    )

            self.background_surface = battlefield

        self.screen.blit(self.background_surface, (0, 0))

    def draw_hud_icon(self, kind, center):
        x, y = center
        if kind == "health":
            pygame.draw.polygon(
                self.screen, (226, 83, 75),
                [(x, y + 13), (x - 14, y), (x - 14, y - 6),
                 (x - 9, y - 12), (x - 4, y - 12), (x, y - 7),
                 (x + 4, y - 12), (x + 9, y - 12),
                 (x + 14, y - 6), (x + 14, y)]
            )
        elif kind == "armor":
            pygame.draw.polygon(
                self.screen, (106, 188, 226),
                [(x, y - 14), (x + 13, y - 9), (x + 11, y + 4),
                 (x, y + 14), (x - 11, y + 4), (x - 13, y - 9)]
            )
            pygame.draw.line(self.screen, (220, 244, 250), (x, y - 8), (x, y + 8), 2)
        elif kind == "ammo":
            pygame.draw.polygon(
                self.screen, (235, 190, 92),
                [(x - 7, y + 12), (x - 7, y - 5), (x, y - 14),
                 (x + 7, y - 5), (x + 7, y + 12)]
            )
            pygame.draw.rect(self.screen, (95, 78, 49), (x - 8, y + 7, 16, 5))
        elif kind in ("enemy", "ally"):
            color = (226, 111, 84) if kind == "enemy" else (104, 190, 220)
            pygame.draw.rect(self.screen, (29, 34, 30), (x - 15, y - 10, 30, 20), border_radius=5)
            pygame.draw.rect(self.screen, color, (x - 11, y - 7, 22, 14), border_radius=4)
            pygame.draw.rect(self.screen, color, (x + 2, y - 3, 16, 6), border_radius=2)
            pygame.draw.circle(self.screen, (29, 34, 30), (x - 1, y), 5)
        elif kind == "kills":
            pygame.draw.circle(self.screen, (233, 220, 190), (x, y - 3), 12)
            pygame.draw.rect(self.screen, (233, 220, 190), (x - 10, y + 4, 20, 8), border_radius=3)
            pygame.draw.circle(self.screen, (45, 48, 41), (x - 4, y - 4), 2)
            pygame.draw.circle(self.screen, (45, 48, 41), (x + 4, y - 4), 2)
            pygame.draw.line(self.screen, (45, 48, 41), (x - 5, y + 7), (x + 5, y + 7), 2)

    def draw_hud(self):
        pygame.draw.rect(self.screen, (20, 32, 27), (0, 0, WIDTH, 96))
        metrics = [
            ("health", f"{max(0, int(self.player.health))}/{self.player.max_health}"),
            ("armor", f"{max(0, int(self.player.armor))}/{self.player.max_armor}"),
            ("ammo", f"{self.player.ammo}/{self.player.magazine_size}"),
            ("enemy", str(len(self.bots))),
            ("ally", str(len(self.allies))),
            ("kills", str(self.kills)),
        ]
        x = 42
        for kind, value in metrics:
            self.draw_hud_icon(kind, (x + 16, 31))
            text = self.font.render(value, True, (240, 238, 213))
            self.screen.blit(text, (x + 38, 7))
            x += 38 + text.get_width() + 34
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
            f"    Q — замедляющая мина ({mine_text})    P — пауза"
            f"    M — следующий трек    ESC — выход",
            True, (205, 215, 192)
        )
        self.screen.blit(controls, (42, 54))
        repair = self.small_font.render(repair_text, True, (242, 206, 126))
        self.screen.blit(repair, repair.get_rect(topright=(WIDTH - 42, 54)))

    def draw_menu(self):
        if self.menu_surface is None:
            self.menu_surface = pygame.Surface((WIDTH, HEIGHT))
            if self.menu_background_asset is not None:
                background = pygame.transform.smoothscale(
                    self.menu_background_asset, (WIDTH, HEIGHT)
                )
                self.menu_surface.blit(background, (0, 0))
            else:
                self.draw_background()
                self.menu_surface.blit(self.screen, (0, 0))
            shade = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            shade.fill((5, 12, 9, 215))
            self.menu_surface.blit(shade, (0, 0))

            pygame.draw.polygon(
                self.menu_surface, (12, 18, 16),
                [(0, 230), (0, 560), (200, 560), (200, 300),
                 (430, 180), (1490, 180), (1720, 300),
                 (1720, 560), (WIDTH, 560), (WIDTH, 230)]
            )
            pygame.draw.rect(
                self.menu_surface, (22, 31, 27), (180, 280, 1560, 300)
            )
            pygame.draw.line(
                self.menu_surface, (82, 96, 83),
                (300, 280), (1620, 280), 5
            )
            pygame.draw.line(
                self.menu_surface, (82, 96, 83),
                (300, 580), (1620, 580), 5
            )
            for x in range(260, 1660, 180):
                pygame.draw.line(
                    self.menu_surface, (62, 74, 64),
                    (x, 280), (x - 100, 580), 3
                )

        self.screen.blit(self.menu_surface, (0, 0))
        title = self.title_font.render("ТАНКОВЫЙ БОЙ", True, (238, 224, 172))
        self.screen.blit(title, title.get_rect(center=(WIDTH // 2, 250)))

        if self.menu_page == "main":
            subtitle = self.font.render(
                "Захвати точку и одержи победу", True, (235, 239, 223)
            )
            self.screen.blit(subtitle, subtitle.get_rect(center=(WIDTH // 2, 365)))
            play_button = pygame.Rect(760, 500, 400, 100)
            pygame.draw.rect(self.screen, (44, 91, 64), play_button, border_radius=18)
            pygame.draw.rect(
                self.screen, (236, 214, 137), play_button, 4, border_radius=18
            )
            play_text = self.font.render("ИГРАТЬ", True, (250, 245, 220))
            self.screen.blit(play_text, play_text.get_rect(center=play_button.center))
            hint = self.small_font.render(
                "ENTER / ИГРАТЬ   •   M — следующий трек   •   ESC — выход",
                True, (195, 207, 183)
            )
            self.screen.blit(hint, hint.get_rect(center=(WIDTH // 2, 680)))
        else:
            subtitle = self.font.render(
                "Выберите танк: нажмите на карточку или клавишу 1–3",
                True, (235, 239, 223)
            )
            self.screen.blit(subtitle, subtitle.get_rect(center=(WIDTH // 2, 330)))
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
                name = self.font.render(
                    f"{index + 1}. {option['name']}", True, (245, 240, 218)
                )
                self.screen.blit(name, name.get_rect(center=(card.centerx, card.top + 55)))
                portrait = self.tank_assets[option["asset"]]
                if portrait is None:
                    preview = Tank(
                        card.centerx, card.top + 135, option["color"], option["speed"],
                        option["health"], option["armor"]
                    )
                    preview.draw(self.screen, self.small_font)
                else:
                    self.screen.blit(
                        portrait, portrait.get_rect(center=(card.centerx, card.top + 135))
                    )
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
                        line, line.get_rect(
                            center=(card.centerx, card.top + 210 + line_index * 26)
                        )
                    )
            start_button = pygame.Rect(770, 850, 380, 82)
            back_button = pygame.Rect(1170, 850, 240, 82)
            pygame.draw.rect(self.screen, (44, 91, 64), start_button, border_radius=14)
            pygame.draw.rect(
                self.screen, (236, 214, 137), start_button, 3, border_radius=14
            )
            start_text = self.font.render("НАЧАТЬ БОЙ", True, (250, 245, 220))
            self.screen.blit(start_text, start_text.get_rect(center=start_button.center))
            pygame.draw.rect(self.screen, (46, 58, 48), back_button, border_radius=14)
            pygame.draw.rect(self.screen, (120, 139, 112), back_button, 2, border_radius=14)
            back_text = self.font.render("НАЗАД", True, (230, 233, 215))
            self.screen.blit(back_text, back_text.get_rect(center=back_button.center))
            footer = self.small_font.render(
                "WASD / стрелки — движение   •   Мышь + ЛКМ — огонь   •   Q — мина",
                True, (195, 207, 183)
            )
            self.screen.blit(footer, footer.get_rect(center=(WIDTH // 2, 1010)))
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
        pygame.draw.circle(
            self.screen, (44, 190, 232),
            (round(self.capture_point.x), round(self.capture_point.y)),
            self.capture_radius, 4
        )
        pygame.draw.arc(
            self.screen, (238, 210, 124),
            pygame.Rect(
                round(self.capture_point.x - self.capture_radius),
                round(self.capture_point.y - self.capture_radius),
                self.capture_radius * 2,
                self.capture_radius * 2
            ),
            0,
            math.pi * 2 * max(0.0, min(1.0, abs(self.capture_progress) / 100)),
            8
        )
        capture_text = self.small_font.render(
            f"ЗАХВАТ ТОЧКИ  {int(abs(self.capture_progress))}%",
            True, (245, 238, 196)
        )
        self.screen.blit(
            capture_text,
            capture_text.get_rect(
                center=(round(self.capture_point.x),
                        round(self.capture_point.y - self.capture_radius - 20))
            )
        )
        for ally in self.allies:
            ally.draw(self.screen, self.small_font)
        for bot in self.bots:
            bot.draw(self.screen, self.small_font)
        self.player.draw(self.screen, self.small_font)
        self.draw_hud()

        if self.paused:
            shade = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            shade.fill((0, 0, 0, 170))
            self.screen.blit(shade, (0, 0))
            title = self.title_font.render("ПАУЗА", True, (248, 231, 167))
            self.screen.blit(title, title.get_rect(center=(WIDTH // 2, 470)))
            resume_button = pygame.Rect(760, 570, 400, 82)
            pygame.draw.rect(self.screen, (44, 91, 64), resume_button, border_radius=14)
            pygame.draw.rect(
                self.screen, (236, 214, 137), resume_button, 3, border_radius=14
            )
            resume_text = self.font.render("ПРОДОЛЖИТЬ", True, (250, 245, 220))
            self.screen.blit(
                resume_text, resume_text.get_rect(center=resume_button.center)
            )
            hint = self.small_font.render(
                "P / ПРОБЕЛ / ESC — продолжить",
                True, (225, 228, 210)
            )
            self.screen.blit(hint, hint.get_rect(center=(WIDTH // 2, 700)))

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
