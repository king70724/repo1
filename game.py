import math
import random
import warnings

import pygame

from enemy import Enemy
from player import Mine, Projectile, Tank
from settings import (
    ALLY_ARMOR,
    ALLY_COLOR,
    ALLY_FIRE_DELAY_RANGE,
    ALLY_FIRE_RANGE,
    ALLY_HEALTH,
    ALLY_RETARGET_DELAY,
    ALLY_SHOT_DAMAGE,
    ALLY_SHOT_DELAY,
    ALLY_SPEED,
    ALLY_STUCK_DELAY,
    ALLY_VIEW_RANGE,
    ASSET_DIR,
    BOT_ARMOR,
    BOT_COLORS,
    BOT_HEALTH,
    BOT_SHOT_DAMAGE,
    BOT_SHOT_DELAY,
    BOT_SLOW_DURATION,
    BOT_SPEED_RANGE,
    CAPTURE_NEUTRAL_RATE,
    CAPTURE_PROGRESS_LIMIT,
    CAPTURE_RADIUS,
    CAPTURE_RATE,
    COLORS,
    CONTROL_OVERLAY_BORDER_RADIUS,
    CONTROL_OVERLAY_BORDER_WIDTH,
    CONTROL_OVERLAY_DURATION,
    CONTROL_OVERLAY_LINE_GAP,
    CONTROL_OVERLAY_LINES,
    CONTROL_OVERLAY_RECT,
    CONTROL_OVERLAY_TITLE,
    CRITICAL_HEALTH_RATIO,
    ENEMY_FIRE_DELAY_RANGE,
    ENEMY_FIRE_RANGE,
    ENEMY_PATROL_TIME_RANGE,
    ENEMY_PURSUIT_DISTANCE,
    ENEMY_VIEW_RANGE,
    FIELD,
    FONT_NAME,
    FONT_SIZE,
    FPS,
    GAMEPLAY_FRAME_DELTA_LIMIT,
    HEIGHT,
    MAP_OPTIONS,
    MAP_PREVIEW_BORDER_RADIUS,
    MAP_PREVIEW_CAPTURE_BORDER,
    MAP_PREVIEW_ENEMY_COUNT,
    MAP_PREVIEW_GRID_SPACING,
    MAP_PREVIEW_SIZE,
    MAP_PREVIEW_TANK_RADIUS,
    MAP_PREVIEW_TURRET_LENGTH,
    MAP_PREVIEW_WALL_BORDER,
    MENU_CARD_BORDER_RADIUS,
    MENU_MAIN_DESCRIPTION_CENTERS,
    MENU_MAIN_DESCRIPTION_LINES,
    MENU_MAIN_HINT_CENTER,
    MENU_MAIN_SUBTITLE_CENTER,
    MENU_PLAY_RECT,
    MENU_SELECTED_BORDER_WIDTH,
    MENU_SETUP_BACK_RECT,
    MENU_SETUP_DESCRIPTION_GAP,
    MENU_SETUP_DESCRIPTION_WIDTH,
    MENU_SETUP_HINT_CENTER,
    MENU_SETUP_INDEX_START,
    MENU_SETUP_MAP_DESCRIPTION_OFFSET,
    MENU_SETUP_MAP_LABEL_OFFSET,
    MENU_SETUP_MAP_NAME_OFFSET,
    MENU_SETUP_MAP_RECTS,
    MENU_SETUP_MODE_DESCRIPTION_OFFSET,
    MENU_SETUP_MODE_NAME_OFFSET,
    MENU_SETUP_MODE_RECTS,
    MENU_SETUP_NEXT_RECT,
    MENU_SETUP_PREVIEW_MARGIN,
    MENU_SETUP_PREVIEW_TOP,
    MENU_SETUP_SUBTITLE_CENTER,
    MENU_SETUP_TITLE_CENTER,
    MENU_TITLE_CENTER,
    MENU_UNSELECTED_BORDER_WIDTH,
    MINE_COOLDOWN,
    MINE_LIMIT,
    MODE_OPTIONS,
    MOVEMENT_EPSILON,
    MUSIC_TRACKS,
    MUSIC_VOLUME,
    REPAIR_AMOUNT,
    REPAIR_DELAY,
    SLOW_FIELD_DURATION,
    SLOW_FIELD_RADIUS,
    SMALL_FONT_SIZE,
    SURVIVAL_BOT_COUNT,
    SURVIVAL_DURATION,
    TANK_OPTIONS,
    TANK_PREVIEW_SIZE,
    TITLE_FONT_SIZE,
    WIDTH,
    WINDOW_SIZE,
)
from state_manager import GameStateManager


class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode(WINDOW_SIZE, pygame.FULLSCREEN)
        pygame.display.set_caption("Танковый бой")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont(FONT_NAME, FONT_SIZE, bold=True)
        self.small_font = pygame.font.SysFont(FONT_NAME, SMALL_FONT_SIZE)
        self.title_font = pygame.font.SysFont(FONT_NAME, TITLE_FONT_SIZE, bold=True)
        self.music_tracks = MUSIC_TRACKS
        self.current_music_index = 0
        self.background_music_path = self.music_tracks[self.current_music_index]
        self.state = GameStateManager()
        self.start_background_music()
        self.background_surface = None
        self.menu_surface = None
        self.asset_dir = ASSET_DIR
        self.menu_background_asset = self.load_optional_image(
            self.asset_dir + "\\images\\menu_background.png", (WIDTH, HEIGHT)
        )
        self.tank_assets = {
            "scout": self.load_optional_image(
                self.asset_dir + "\\images\\tanks\\scout.png",
                TANK_PREVIEW_SIZE,
            ),
            "assault": self.load_optional_image(
                self.asset_dir + "\\images\\tanks\\assault.png",
                TANK_PREVIEW_SIZE,
            ),
            "heavy": self.load_optional_image(
                self.asset_dir + "\\images\\tanks\\heavy.png",
                TANK_PREVIEW_SIZE,
            ),
        }
        self.running = True
        self.selected_tank = 1
        self.selected_mode = 0
        self.selected_map = 0
        self.map_previews = {
            option["id"]: self.build_map_preview(option) for option in MAP_OPTIONS
        }
        self.reset()

    @staticmethod
    def load_optional_image(path, size=None):
        try:
            with open(path, "rb"):
                pass
        except FileNotFoundError:
            return None
        image = pygame.image.load(path).convert_alpha()
        return pygame.transform.smoothscale(image, size) if size else image

    def start_background_music(self):
        try:
            with open(self.background_music_path, "rb"):
                pass
        except FileNotFoundError:
            warnings.warn(
                f"Фоновая музыка пропущена: файл не найден: "
                f"{self.background_music_path}",
                RuntimeWarning,
                stacklevel=2,
            )
            return
        if pygame.mixer.get_init() is None:
            pygame.mixer.init()
        pygame.mixer.music.load(self.background_music_path)
        pygame.mixer.music.set_volume(MUSIC_VOLUME)
        pygame.mixer.music.play(loops=-1)

    def switch_music(self):
        was_paused = self.state.paused
        self.current_music_index = (self.current_music_index + 1) % len(
            self.music_tracks
        )
        self.background_music_path = self.music_tracks[self.current_music_index]
        self.start_background_music()
        if was_paused and pygame.mixer.get_init() is not None:
            pygame.mixer.music.pause()

    def set_paused(self, paused):
        if self.state.paused == paused:
            return
        self.state.set_paused(paused)
        if pygame.mixer.get_init() is None:
            return
        if paused:
            pygame.mixer.music.pause()
        else:
            pygame.mixer.music.unpause()

    def reset(self):
        self.time = 0.0
        self.mode_config = MODE_OPTIONS[self.selected_mode]
        self.map_config = MAP_OPTIONS[self.selected_map]
        self.walls = [pygame.Rect(wall) for wall in self.map_config["walls"]]
        self.background_surface = None
        self.controls_overlay_remaining = CONTROL_OVERLAY_DURATION
        self.tank_options = TANK_OPTIONS
        stats = self.tank_options[self.selected_tank]
        self.player = Tank(
            *self.map_config["player_start"],
            stats["color"],
            stats["speed"],
            stats["health"],
            stats["armor"],
            stats["shot_delay"],
            stats["shot_damage"],
            stats["magazine_size"],
            stats["reload_time"],
            is_player=True,
        )
        self.repair_timer = 0.0
        bot_spawns = self.map_config["bot_spawns"]
        bot_count = (
            SURVIVAL_BOT_COUNT
            if self.mode_config["id"] == "survival"
            else len(bot_spawns)
        )
        self.bots = [
            Enemy(
                x,
                y,
                random.choice(BOT_COLORS),
                random.randint(*BOT_SPEED_RANGE),
                BOT_HEALTH,
                armor=BOT_ARMOR,
                shot_delay=BOT_SHOT_DELAY,
                shot_damage=BOT_SHOT_DAMAGE,
            )
            for x, y in (
                bot_spawns[index % len(bot_spawns)] for index in range(bot_count)
            )
        ]
        self.allies = [] if self.mode_config["id"] == "survival" else [
            Tank(
                x,
                y,
                ALLY_COLOR,
                ALLY_SPEED,
                ALLY_HEALTH,
                armor=ALLY_ARMOR,
                shot_delay=ALLY_SHOT_DELAY,
                shot_damage=ALLY_SHOT_DAMAGE,
            )
            for x, y in self.map_config["ally_spawns"]
        ]
        self.ally_states = {
            ally: {
                "target": None,
                "retarget": 0.0,
                "stuck": 0.0,
                "angle": random.uniform(-math.pi, math.pi),
            }
            for ally in self.allies
        }
        self.capture_point = pygame.Vector2(self.map_config["capture_point"])
        self.capture_radius = CAPTURE_RADIUS
        self.capture_progress = 0.0
        self.projectiles = []
        self.mines = []
        self.slow_fields = []
        self.kills = 0
        self.mine_cooldown = 0.0
        self.state.reset_game()

    def build_map_preview(self, map_config):
        preview = pygame.Surface(MAP_PREVIEW_SIZE)
        preview.fill(map_config["background"])
        scale_x = MAP_PREVIEW_SIZE[0] / FIELD.width
        scale_y = MAP_PREVIEW_SIZE[1] / FIELD.height

        for x in range(0, MAP_PREVIEW_SIZE[0], MAP_PREVIEW_GRID_SPACING):
            pygame.draw.line(
                preview,
                map_config["grid"],
                (x, 0),
                (x, MAP_PREVIEW_SIZE[1]),
            )
        for y in range(0, MAP_PREVIEW_SIZE[1], MAP_PREVIEW_GRID_SPACING):
            pygame.draw.line(
                preview,
                map_config["grid"],
                (0, y),
                (MAP_PREVIEW_SIZE[0], y),
            )

        def preview_point(point):
            return (
                round((point[0] - FIELD.left) * scale_x),
                round((point[1] - FIELD.top) * scale_y),
            )

        capture_center = preview_point(map_config["capture_point"])
        pygame.draw.circle(
            preview,
            COLORS["capture"],
            capture_center,
            round(CAPTURE_RADIUS * scale_x),
            MAP_PREVIEW_CAPTURE_BORDER,
        )
        for wall in map_config["walls"]:
            wall_rect = pygame.Rect(wall)
            preview_rect = pygame.Rect(
                round((wall_rect.left - FIELD.left) * scale_x),
                round((wall_rect.top - FIELD.top) * scale_y),
                round(wall_rect.width * scale_x),
                round(wall_rect.height * scale_y),
            )
            pygame.draw.rect(
                preview,
                map_config["wall"],
                preview_rect,
                border_radius=MAP_PREVIEW_BORDER_RADIUS,
            )
            pygame.draw.rect(
                preview,
                map_config["wall_highlight"],
                preview_rect,
                MAP_PREVIEW_WALL_BORDER,
                border_radius=MAP_PREVIEW_BORDER_RADIUS,
            )

        player_center = preview_point(map_config["player_start"])
        pygame.draw.circle(
            preview, COLORS["player"], player_center, MAP_PREVIEW_TANK_RADIUS
        )
        pygame.draw.line(
            preview,
            COLORS["tank_barrel"],
            player_center,
            (player_center[0] + MAP_PREVIEW_TURRET_LENGTH, player_center[1]),
            MAP_PREVIEW_TANK_RADIUS,
        )
        for spawn in map_config["bot_spawns"][:MAP_PREVIEW_ENEMY_COUNT]:
            pygame.draw.circle(
                preview,
                COLORS["enemy"],
                preview_point(spawn),
                MAP_PREVIEW_TANK_RADIUS,
            )
        return preview

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif (
                event.type == pygame.MOUSEBUTTONDOWN
                and event.button == 1
                and self.state.paused
            ):
                if pygame.Rect(760, 570, 400, 82).collidepoint(event.pos):
                    self.set_paused(False)
            elif (
                event.type == pygame.MOUSEBUTTONDOWN
                and event.button == 1
                and self.state.in_menu
            ):
                if self.state.menu_page == "main":
                    if pygame.Rect(MENU_PLAY_RECT).collidepoint(event.pos):
                        self.state.show_setup()
                elif self.state.menu_page == "setup":
                    for index, rect in enumerate(MENU_SETUP_MODE_RECTS):
                        if pygame.Rect(rect).collidepoint(event.pos):
                            self.selected_mode = index
                    for index, rect in enumerate(MENU_SETUP_MAP_RECTS):
                        if pygame.Rect(rect).collidepoint(event.pos):
                            self.selected_map = index
                    if pygame.Rect(MENU_SETUP_NEXT_RECT).collidepoint(event.pos):
                        self.state.show_tank_selection()
                    elif pygame.Rect(MENU_SETUP_BACK_RECT).collidepoint(event.pos):
                        self.state.show_main_menu()
                else:
                    first_x = (WIDTH - (380 * 3 + 36 * 2)) // 2
                    for index in range(len(self.tank_options)):
                        card = pygame.Rect(first_x + index * 416, 390, 380, 380)
                        if card.collidepoint(event.pos):
                            self.selected_tank = index
                    if pygame.Rect(770, 850, 380, 82).collidepoint(event.pos):
                        self.reset()
                        self.state.start_game()
                    elif pygame.Rect(1170, 850, 240, 82).collidepoint(event.pos):
                        self.state.show_setup()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if self.state.paused:
                        self.set_paused(False)
                    elif self.state.in_menu and self.state.menu_page == "tanks":
                        self.state.show_setup()
                    elif self.state.in_menu and self.state.menu_page == "setup":
                        self.state.show_main_menu()
                    else:
                        self.running = False
                elif event.key == pygame.K_m:
                    self.switch_music()
                elif (
                    event.key in (pygame.K_p, pygame.K_SPACE)
                    and not self.state.in_menu
                    and not self.state.result
                ):
                    self.set_paused(not self.state.paused)
                elif self.state.paused:
                    continue
                elif (
                    self.state.in_menu
                    and self.state.menu_page == "setup"
                    and event.key in (pygame.K_1, pygame.K_2, pygame.K_3)
                ):
                    self.selected_mode = event.key - pygame.K_1
                elif (
                    self.state.in_menu
                    and self.state.menu_page == "setup"
                    and event.key in (pygame.K_4, pygame.K_5, pygame.K_6)
                ):
                    self.selected_map = event.key - pygame.K_4
                elif (
                    self.state.in_menu
                    and self.state.menu_page == "tanks"
                    and event.key in (pygame.K_1, pygame.K_2, pygame.K_3)
                ):
                    self.selected_tank = event.key - pygame.K_1
                elif self.state.in_menu and event.key in (
                    pygame.K_RETURN,
                    pygame.K_KP_ENTER,
                ):
                    if self.state.menu_page == "main":
                        self.state.show_setup()
                    elif self.state.menu_page == "setup":
                        self.state.show_tank_selection()
                    else:
                        self.reset()
                        self.state.start_game()
                elif event.key == pygame.K_r and self.state.result:
                    self.reset()
                elif event.key == pygame.K_r and not self.state.in_menu:
                    self.reload_weapon()
                elif event.key == pygame.K_q and not self.state.result:
                    self.drop_mine()

    def reload_weapon(self):
        if (
            self.player.reload_remaining == 0
            and self.player.ammo < self.player.magazine_size
        ):
            self.player.reload_remaining = self.player.reload_time

    def drop_mine(self):
        if self.mine_cooldown > 0 or self.state.result:
            return
        self.mines.append(Mine(self.player.pos, self.time))
        if len(self.mines) > MINE_LIMIT:
            self.mines.pop(0)
        self.mine_cooldown = MINE_COOLDOWN

    def has_line_of_sight(self, start, end):
        start_point = (round(start.x), round(start.y))
        end_point = (round(end.x), round(end.y))
        return not any(wall.clipline(start_point, end_point) for wall in self.walls)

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
        immobilized = (
            self.player.health <= self.player.max_health * CRITICAL_HEALTH_RATIO
        )
        if immobilized:
            direction.update(0, 0)
        old_pos = self.player.pos.copy()
        self.player.move(
            direction,
            dt,
            self.walls,
            [self.player] + self.bots + getattr(self, "allies", []),
            self.time,
        )
        if self.player.pos.distance_squared_to(old_pos) < MOVEMENT_EPSILON:
            self.repair_timer += dt
            if (
                self.repair_timer >= REPAIR_DELAY
                and self.player.health < self.player.max_health
            ):
                self.player.health = min(
                    self.player.max_health, self.player.health + REPAIR_AMOUNT
                )
                self.repair_timer -= REPAIR_DELAY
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
            self.fire(
                self.player,
                mouse_pos,
                self.player.shot_damage,
                COLORS["player_projectile"],
            )
            self.player.ammo -= 1
            self.player.shot_cooldown = self.player.shot_delay
            if self.player.ammo == 0:
                self.reload_weapon()

    def update_bots(self, dt):
        for bot in self.bots:
            state = bot.ai_state
            nearest_target = min(
                [self.player] + getattr(self, "allies", []),
                key=lambda target: bot.pos.distance_squared_to(target.pos),
            )
            distance = bot.pos.distance_to(nearest_target.pos)
            visible = distance < ENEMY_VIEW_RANGE and self.has_line_of_sight(
                bot.pos, nearest_target.pos
            )
            state["timer"] -= dt

            if visible:
                state["mode"] = (
                    "pursue" if distance > ENEMY_PURSUIT_DISTANCE else "retreat"
                )
            elif state["timer"] <= 0 or state["mode"] != "patrol":
                state["mode"] = "capture"
                state["turn"] = random.uniform(-math.pi, math.pi)
                state["timer"] = random.uniform(*ENEMY_PATROL_TIME_RANGE)

            if state["mode"] == "pursue":
                direction = nearest_target.pos - bot.pos
            elif state["mode"] == "retreat":
                direction = bot.pos - nearest_target.pos
            elif state["mode"] == "capture":
                direction = self.capture_point - bot.pos
            else:
                direction = pygame.Vector2(
                    math.cos(state["turn"]), math.sin(state["turn"])
                )

            old_pos = bot.pos.copy()
            bot.move(
                direction,
                dt,
                self.walls,
                self.bots + [self.player] + getattr(self, "allies", []),
                self.time,
            )
            if bot.pos == old_pos and direction.length_squared():
                state["turn"] = random.uniform(-math.pi, math.pi)
                state["mode"] = "capture"

            bot.shot_cooldown = max(0, bot.shot_cooldown - dt)
            if visible and distance < ENEMY_FIRE_RANGE and bot.shot_cooldown == 0:
                self.fire(
                    bot,
                    nearest_target.pos,
                    BOT_SHOT_DAMAGE,
                    COLORS["enemy_projectile"],
                )
                bot.shot_cooldown = random.uniform(*ENEMY_FIRE_DELAY_RANGE)

    def update_allies(self, dt):
        all_movement = [self.player] + self.allies + self.bots
        for ally in self.allies:
            state = self.ally_states.setdefault(
                ally,
                {
                    "target": None,
                    "retarget": 0.0,
                    "stuck": 0.0,
                    "angle": random.uniform(-math.pi, math.pi),
                },
            )
            state["retarget"] = max(0.0, state["retarget"] - dt)

            target = state["target"]
            if state["retarget"] <= 0 or target not in self.bots:
                target = min(
                    self.bots,
                    key=lambda bot: ally.pos.distance_squared_to(bot.pos),
                    default=None,
                )
                state["target"] = target
                state["retarget"] = ALLY_RETARGET_DELAY

            if target is not None:
                distance = ally.pos.distance_to(target.pos)
                visible = distance < ALLY_VIEW_RANGE and self.has_line_of_sight(
                    ally.pos, target.pos
                )
                if visible:
                    direction = target.pos - ally.pos
                else:
                    direction = self.capture_point - ally.pos

                old_pos = ally.pos.copy()
                ally.move(direction, dt, self.walls, all_movement, self.time)
                if ally.pos.distance_squared_to(old_pos) < MOVEMENT_EPSILON:
                    state["stuck"] += dt
                    if state["stuck"] >= ALLY_STUCK_DELAY:
                        state["angle"] = random.uniform(-math.pi, math.pi)
                        fallback = pygame.Vector2(
                            math.cos(state["angle"]), math.sin(state["angle"])
                        )
                        ally.move(fallback, dt, self.walls, all_movement, self.time)
                        state["stuck"] = 0.0
                else:
                    state["stuck"] = 0.0
                ally.shot_cooldown = max(0, ally.shot_cooldown - dt)
                if visible and distance < ALLY_FIRE_RANGE and ally.shot_cooldown == 0:
                    self.fire(
                        ally, target.pos, ally.shot_damage, COLORS["ally_projectile"]
                    )
                    ally.shot_cooldown = random.uniform(*ALLY_FIRE_DELAY_RANGE)
            else:
                ally.move(
                    self.capture_point - ally.pos,
                    dt,
                    self.walls,
                    all_movement,
                    self.time,
                )

    def update_capture_point(self, dt):
        if self.mode_config["id"] != "capture":
            return
        player_inside = (
            self.player.pos.distance_to(self.capture_point) <= self.capture_radius
        )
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
            self.capture_progress = min(
                float(CAPTURE_PROGRESS_LIMIT), self.capture_progress + dt * CAPTURE_RATE
            )
        elif enemies_inside > team_presence:
            self.capture_progress = max(
                -float(CAPTURE_PROGRESS_LIMIT),
                self.capture_progress - dt * CAPTURE_RATE,
            )
        elif team_presence == 0 and enemies_inside == 0:
            self.capture_progress += (
                (-self.capture_progress) * dt * CAPTURE_NEUTRAL_RATE
            )

    def update_mines(self):
        remaining = []
        for mine in self.mines:
            triggered = self.time >= mine.armed_at and any(
                bot.pos.distance_to(mine.pos) <= mine.radius for bot in self.bots
            )
            if triggered or self.time >= mine.expires_at:
                self.slow_fields.append(
                    (
                        mine.pos.copy(),
                        SLOW_FIELD_RADIUS,
                        self.time + SLOW_FIELD_DURATION,
                    )
                )
            else:
                remaining.append(mine)
        self.mines = remaining
        self.slow_fields = [field for field in self.slow_fields if field[2] > self.time]
        for bot in self.bots:
            if any(
                bot.pos.distance_to(pos) <= radius
                for pos, radius, _ in self.slow_fields
            ):
                bot.slow_until = self.time + BOT_SLOW_DURATION

    def update_projectiles(self, dt):
        active = []
        for projectile in self.projectiles:
            projectile.update(dt)
            if projectile.life <= 0 or not FIELD.collidepoint(projectile.pos):
                continue
            if any(wall.collidepoint(projectile.pos) for wall in self.walls):
                continue

            if projectile.owner is self.player or projectile.owner in getattr(
                self, "allies", []
            ):
                targets = self.bots
            else:
                targets = [self.player] + getattr(self, "allies", [])
            hit = False
            for target in targets:
                if (
                    projectile.pos.distance_squared_to(target.pos)
                    <= (projectile.radius + target.radius) ** 2
                ):
                    target.take_damage(projectile.damage)
                    hit = True
                    if target.health <= 0 and target in self.bots:
                        self.bots.remove(target)
                        self.kills += 1
                    elif target.health <= 0 and target in getattr(self, "allies", []):
                        self.allies.remove(target)
                        self.ally_states.pop(target, None)
                    break
            if not hit:
                active.append(projectile)
        self.projectiles = active

    def update(self, dt):
        if self.state.in_menu or self.state.paused or self.state.result:
            return
        self.controls_overlay_remaining = max(
            0.0, self.controls_overlay_remaining - dt
        )
        self.time += dt
        self.update_player(dt)
        self.update_bots(dt)
        self.update_allies(dt)
        self.update_mines()
        self.update_projectiles(dt)
        self.update_capture_point(dt)
        if self.player.health <= 0:
            self.state.finish_game("Поражение")
        elif (
            (
                self.mode_config["id"] == "survival"
                and self.time >= SURVIVAL_DURATION
            )
            or (
                self.mode_config["id"] == "capture"
                and (
                    not self.bots
                    or self.capture_progress >= CAPTURE_PROGRESS_LIMIT
                )
            )
            or (
                self.mode_config["id"] == "elimination"
                and not self.bots
            )
        ):
            self.state.finish_game("Победа!")
        elif (
            self.mode_config["id"] == "capture"
            and self.capture_progress <= -CAPTURE_PROGRESS_LIMIT
        ):
            self.state.finish_game("Поражение")

    def draw_background(self):
        if self.background_surface is None:
            battlefield = pygame.Surface((WIDTH, HEIGHT))
            battlefield.fill(self.map_config["background"])
            rng = random.Random(24701)

            for _ in range(120):
                x = rng.randint(FIELD.left - 20, FIELD.right + 20)
                y = rng.randint(FIELD.top - 20, FIELD.bottom + 20)
                radius = rng.randint(12, 45)
                patch_color = rng.choice(self.map_config["texture"])
                pygame.draw.ellipse(
                    battlefield,
                    patch_color,
                    (x - radius, y - radius // 2, radius * 2, radius),
                )

            for x in range(FIELD.left, FIELD.right, 64):
                pygame.draw.line(
                    battlefield,
                    self.map_config["grid"],
                    (x, FIELD.top),
                    (x, FIELD.bottom),
                    1,
                )
            for y in range(FIELD.top, FIELD.bottom, 64):
                pygame.draw.line(
                    battlefield,
                    self.map_config["grid"],
                    (FIELD.left, y),
                    (FIELD.right, y),
                    1,
                )

            for _ in range(900):
                x = rng.randint(FIELD.left, FIELD.right)
                y = rng.randint(FIELD.top, FIELD.bottom)
                grain = rng.choice(self.map_config["grain"])
                battlefield.set_at((x, y), grain)

            for _ in range(70):
                x = rng.randint(FIELD.left + 12, FIELD.right - 12)
                y = rng.randint(FIELD.top + 12, FIELD.bottom - 12)
                if any(wall.collidepoint(x, y) for wall in self.walls):
                    continue
                radius = rng.randint(2, 7)
                pygame.draw.circle(
                    battlefield,
                    self.map_config["wall_shadow"],
                    (x + 2, y + 3),
                    radius,
                )
                pygame.draw.circle(
                    battlefield,
                    self.map_config["wall_highlight"],
                    (x, y),
                    radius,
                )

            pygame.draw.rect(
                battlefield, COLORS["field_border"], (0, 0, WIDTH, FIELD.top)
            )
            pygame.draw.rect(
                battlefield,
                COLORS["field_border"],
                (0, FIELD.bottom, WIDTH, HEIGHT - FIELD.bottom),
            )
            pygame.draw.rect(battlefield, COLORS["dark_green"], FIELD, 8)
            pygame.draw.rect(battlefield, COLORS["field_outline"], FIELD, 2)

            for wall in self.walls:
                pygame.draw.rect(
                    battlefield, self.map_config["wall"], wall, border_radius=5
                )
                pygame.draw.rect(
                    battlefield,
                    self.map_config["wall_highlight"],
                    wall,
                    3,
                    border_radius=5,
                )
                pygame.draw.line(
                    battlefield,
                    self.map_config["wall_detail"],
                    (wall.left + 8, wall.top + 8),
                    (wall.right - 8, wall.top + 8),
                    2,
                )
                for offset in range(wall.left + 14, wall.right - 8, 24):
                    pygame.draw.line(
                        battlefield,
                        self.map_config["wall_shadow"],
                        (offset, wall.top + 14),
                        (offset, wall.bottom - 14),
                        2,
                    )

            self.background_surface = battlefield

        self.screen.blit(self.background_surface, (0, 0))

    def draw_hud_icon(self, kind, center):
        x, y = center
        if kind == "health":
            pygame.draw.polygon(
                self.screen,
                COLORS["red"],
                [
                    (x, y + 13),
                    (x - 14, y),
                    (x - 14, y - 6),
                    (x - 9, y - 12),
                    (x - 4, y - 12),
                    (x, y - 7),
                    (x + 4, y - 12),
                    (x + 9, y - 12),
                    (x + 14, y - 6),
                    (x + 14, y),
                ],
            )
        elif kind == "armor":
            pygame.draw.polygon(
                self.screen,
                COLORS["armor_icon"],
                [
                    (x, y - 14),
                    (x + 13, y - 9),
                    (x + 11, y + 4),
                    (x, y + 14),
                    (x - 11, y + 4),
                    (x - 13, y - 9),
                ],
            )
            pygame.draw.line(
                self.screen, COLORS["armor_icon_highlight"], (x, y - 8), (x, y + 8), 2
            )
        elif kind == "ammo":
            pygame.draw.polygon(
                self.screen,
                COLORS["ammo_icon"],
                [
                    (x - 7, y + 12),
                    (x - 7, y - 5),
                    (x, y - 14),
                    (x + 7, y - 5),
                    (x + 7, y + 12),
                ],
            )
            pygame.draw.rect(
                self.screen, COLORS["ammo_icon_shadow"], (x - 8, y + 7, 16, 5)
            )
        elif kind in ("enemy", "ally"):
            color = COLORS["enemy"] if kind == "enemy" else COLORS["ally"]
            pygame.draw.rect(
                self.screen,
                COLORS["hud_icon_dark"],
                (x - 15, y - 10, 30, 20),
                border_radius=5,
            )
            pygame.draw.rect(
                self.screen, color, (x - 11, y - 7, 22, 14), border_radius=4
            )
            pygame.draw.rect(self.screen, color, (x + 2, y - 3, 16, 6), border_radius=2)
            pygame.draw.circle(self.screen, COLORS["hud_icon_dark"], (x - 1, y), 5)
        elif kind == "kills":
            pygame.draw.circle(self.screen, COLORS["skull"], (x, y - 3), 12)
            pygame.draw.rect(
                self.screen, COLORS["skull"], (x - 10, y + 4, 20, 8), border_radius=3
            )
            pygame.draw.circle(self.screen, COLORS["skull_shadow"], (x - 4, y - 4), 2)
            pygame.draw.circle(self.screen, COLORS["skull_shadow"], (x + 4, y - 4), 2)
            pygame.draw.line(
                self.screen, COLORS["skull_shadow"], (x - 5, y + 7), (x + 5, y + 7), 2
            )

    def draw_hud(self):
        pygame.draw.rect(self.screen, COLORS["panel"], (0, 0, WIDTH, 96))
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
            text = self.font.render(value, True, COLORS["text"])
            self.screen.blit(text, (x + 38, 7))
            x += 38 + text.get_width() + 34
        reload_text = (
            f"ПЕРЕЗАРЯДКА {self.player.reload_remaining:.1f} с"
            if self.player.reload_remaining > 0
            else "R — перезарядка"
        )
        mine_text = (
            "МИНА: готова"
            if self.mine_cooldown == 0
            else f"МИНА: {self.mine_cooldown:.1f} с"
        )
        if self.player.health <= self.player.max_health * CRITICAL_HEALTH_RATIO:
            repair_text = "КРИТИЧЕСКОЕ HP — ДВИЖЕНИЕ ЗАБЛОКИРОВАНО"
        elif self.repair_timer > 0:
            repair_text = f"ПОЧИНКА {min(10, int(self.repair_timer))}/10 с"
        else:
            repair_text = "ПОЧИНКА: стойте на месте 10 с"
        controls = self.small_font.render(
            f"WASD / стрелки — движение    Мышь + ЛКМ — огонь    {reload_text}"
            f"    Q — замедляющая мина ({mine_text})    P — пауза"
            f"    M — следующий трек    ESC — выход",
            True,
            COLORS["text_muted"],
        )
        self.screen.blit(controls, (42, 54))
        repair = self.small_font.render(repair_text, True, COLORS["repair_text"])
        self.screen.blit(repair, repair.get_rect(topright=(WIDTH - 42, 54)))
        mode_text = self.mode_config["name"]
        if self.mode_config["id"] == "survival":
            remaining = max(0, int(SURVIVAL_DURATION - self.time))
            mode_text = f"ВЫЖИВАНИЕ: {remaining} с"
        mode_label = self.small_font.render(mode_text, True, COLORS["title"])
        self.screen.blit(
            mode_label, mode_label.get_rect(topright=(WIDTH - 42, 12))
        )

    def draw_wrapped_text(self, text, font, color, center, max_width):
        lines = []
        current_line = ""
        for word in text.split():
            candidate = f"{current_line} {word}".strip()
            if current_line and font.size(candidate)[0] > max_width:
                lines.append(current_line)
                current_line = word
            else:
                current_line = candidate
        if current_line:
            lines.append(current_line)

        line_height = font.get_linesize() + MENU_SETUP_DESCRIPTION_GAP
        first_y = center[1] - (len(lines) - 1) * line_height // 2
        for index, line_text in enumerate(lines):
            rendered = font.render(line_text, True, color)
            self.screen.blit(
                rendered,
                rendered.get_rect(
                    center=(center[0], first_y + index * line_height)
                ),
            )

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
            shade.fill(COLORS["menu_shade"])
            self.menu_surface.blit(shade, (0, 0))

            pygame.draw.polygon(
                self.menu_surface,
                COLORS["panel_dark"],
                [
                    (0, 230),
                    (0, 560),
                    (200, 560),
                    (200, 300),
                    (430, 180),
                    (1490, 180),
                    (1720, 300),
                    (1720, 560),
                    (WIDTH, 560),
                    (WIDTH, 230),
                ],
            )
            pygame.draw.rect(
                self.menu_surface, COLORS["green_dark"], (180, 280, 1560, 300)
            )
            pygame.draw.line(
                self.menu_surface, COLORS["panel_border"], (300, 280), (1620, 280), 5
            )
            pygame.draw.line(
                self.menu_surface, COLORS["panel_border"], (300, 580), (1620, 580), 5
            )
            for x in range(260, 1660, 180):
                pygame.draw.line(
                    self.menu_surface, COLORS["panel_line"], (x, 280), (x - 100, 580), 3
                )

        self.screen.blit(self.menu_surface, (0, 0))
        title = self.title_font.render("ТАНКОВЫЙ БОЙ", True, COLORS["title"])
        title_center = (
            MENU_SETUP_TITLE_CENTER
            if self.state.menu_page == "setup"
            else MENU_TITLE_CENTER
        )
        self.screen.blit(title, title.get_rect(center=title_center))

        if self.state.menu_page == "main":
            subtitle = self.font.render(
                "Твоя тактика решает исход сражения", True, COLORS["text_panel"]
            )
            self.screen.blit(
                subtitle, subtitle.get_rect(center=MENU_MAIN_SUBTITLE_CENTER)
            )
            for text, center in zip(
                MENU_MAIN_DESCRIPTION_LINES, MENU_MAIN_DESCRIPTION_CENTERS
            ):
                description = self.small_font.render(
                    text, True, COLORS["text_muted"]
                )
                self.screen.blit(description, description.get_rect(center=center))
            play_button = pygame.Rect(MENU_PLAY_RECT)
            pygame.draw.rect(
                self.screen, COLORS["green"], play_button, border_radius=18
            )
            pygame.draw.rect(
                self.screen, COLORS["button_border"], play_button, 4, border_radius=18
            )
            play_text = self.font.render("ИГРАТЬ", True, COLORS["button_text"])
            self.screen.blit(play_text, play_text.get_rect(center=play_button.center))
            hint = self.small_font.render(
                "ENTER / ИГРАТЬ   •   M — следующий трек   •   ESC — выход",
                True,
                COLORS["text_hint"],
            )
            self.screen.blit(hint, hint.get_rect(center=MENU_MAIN_HINT_CENTER))
        elif self.state.menu_page == "setup":
            subtitle = self.font.render(
                "Выберите режим боя и арену", True, COLORS["text_panel"]
            )
            self.screen.blit(
                subtitle, subtitle.get_rect(center=MENU_SETUP_SUBTITLE_CENTER)
            )
            for index, (option, rect_values) in enumerate(
                zip(MODE_OPTIONS, MENU_SETUP_MODE_RECTS),
                start=MENU_SETUP_INDEX_START,
            ):
                card = pygame.Rect(rect_values)
                selected = index - MENU_SETUP_INDEX_START == self.selected_mode
                pygame.draw.rect(
                    self.screen,
                    COLORS["panel_card"],
                    card,
                    border_radius=MENU_CARD_BORDER_RADIUS,
                )
                pygame.draw.rect(
                    self.screen,
                    COLORS["button_border"]
                    if selected
                    else COLORS["panel_card_border"],
                    card,
                    MENU_SELECTED_BORDER_WIDTH
                    if selected
                    else MENU_UNSELECTED_BORDER_WIDTH,
                    border_radius=MENU_CARD_BORDER_RADIUS,
                )
                name = self.font.render(
                    f"{index}. {option['name']}", True, COLORS["text_card_light"]
                )
                self.screen.blit(
                    name,
                    name.get_rect(
                        center=(
                            card.centerx,
                            card.top + MENU_SETUP_MODE_NAME_OFFSET,
                        )
                    ),
                )
                self.draw_wrapped_text(
                    option["description"],
                    self.small_font,
                    COLORS["text_card"],
                    (
                        card.centerx,
                        card.top + MENU_SETUP_MODE_DESCRIPTION_OFFSET,
                    ),
                    MENU_SETUP_DESCRIPTION_WIDTH,
                )

            for index, (option, rect_values) in enumerate(
                zip(MAP_OPTIONS, MENU_SETUP_MAP_RECTS),
                start=MENU_SETUP_INDEX_START,
            ):
                card = pygame.Rect(rect_values)
                selected = index - MENU_SETUP_INDEX_START == self.selected_map
                pygame.draw.rect(
                    self.screen,
                    COLORS["panel_card"],
                    card,
                    border_radius=MENU_CARD_BORDER_RADIUS,
                )
                pygame.draw.rect(
                    self.screen,
                    COLORS["button_border"]
                    if selected
                    else COLORS["panel_card_border"],
                    card,
                    MENU_SELECTED_BORDER_WIDTH
                    if selected
                    else MENU_UNSELECTED_BORDER_WIDTH,
                    border_radius=MENU_CARD_BORDER_RADIUS,
                )
                preview = self.map_previews[option["id"]]
                self.screen.blit(
                    preview,
                    (
                        card.left + MENU_SETUP_PREVIEW_MARGIN,
                        card.top + MENU_SETUP_PREVIEW_TOP,
                    ),
                )
                name = self.font.render(
                    f"{index + MENU_SETUP_MAP_LABEL_OFFSET}. {option['name']}",
                    True,
                    COLORS["text_card_light"],
                )
                self.screen.blit(
                    name,
                    name.get_rect(
                        center=(card.centerx, card.top + MENU_SETUP_MAP_NAME_OFFSET)
                    ),
                )
                self.draw_wrapped_text(
                    option["description"],
                    self.small_font,
                    COLORS["text_card"],
                    (
                        card.centerx,
                        card.top + MENU_SETUP_MAP_DESCRIPTION_OFFSET,
                    ),
                    MENU_SETUP_DESCRIPTION_WIDTH,
                )

            next_button = pygame.Rect(MENU_SETUP_NEXT_RECT)
            back_button = pygame.Rect(MENU_SETUP_BACK_RECT)
            pygame.draw.rect(
                self.screen, COLORS["green"], next_button, border_radius=14
            )
            pygame.draw.rect(
                self.screen,
                COLORS["button_border"],
                next_button,
                MENU_UNSELECTED_BORDER_WIDTH,
                border_radius=14,
            )
            next_text = self.font.render("ВЫБРАТЬ ТАНК", True, COLORS["button_text"])
            self.screen.blit(
                next_text, next_text.get_rect(center=next_button.center)
            )
            pygame.draw.rect(
                self.screen,
                COLORS["button_background"],
                back_button,
                border_radius=14,
            )
            pygame.draw.rect(
                self.screen,
                COLORS["button_border_muted"],
                back_button,
                MENU_UNSELECTED_BORDER_WIDTH,
                border_radius=14,
            )
            back_text = self.font.render("НАЗАД", True, COLORS["button_back_text"])
            self.screen.blit(back_text, back_text.get_rect(center=back_button.center))
            hint = self.small_font.render(
                "1–3 — режим   •   4–6 — карта   •   ENTER — дальше   •   ESC — назад",
                True,
                COLORS["text_hint"],
            )
            self.screen.blit(hint, hint.get_rect(center=MENU_SETUP_HINT_CENTER))
        else:
            subtitle = self.font.render(
                "Выберите танк: нажмите на карточку или клавишу 1–3",
                True,
                COLORS["text_panel"],
            )
            self.screen.blit(subtitle, subtitle.get_rect(center=(WIDTH // 2, 330)))
            card_width, card_height, gap = 380, 380, 36
            first_x = (WIDTH - (card_width * 3 + gap * 2)) // 2
            for index, option in enumerate(self.tank_options):
                x = first_x + index * (card_width + gap)
                card = pygame.Rect(x, 390, card_width, card_height)
                selected = index == self.selected_tank
                pygame.draw.rect(
                    self.screen, COLORS["panel_card"], card, border_radius=18
                )
                pygame.draw.rect(
                    self.screen,
                    COLORS["button_border"]
                    if selected
                    else COLORS["panel_card_border"],
                    card,
                    4 if selected else 2,
                    border_radius=18,
                )
                name = self.font.render(
                    f"{index + 1}. {option['name']}", True, COLORS["text_card_light"]
                )
                self.screen.blit(
                    name, name.get_rect(center=(card.centerx, card.top + 55))
                )
                portrait = self.tank_assets[option["asset"]]
                if portrait is None:
                    preview = Tank(
                        card.centerx,
                        card.top + 135,
                        option["color"],
                        option["speed"],
                        option["health"],
                        option["armor"],
                    )
                    preview.draw(self.screen, self.small_font)
                else:
                    self.screen.blit(
                        portrait,
                        portrait.get_rect(center=(card.centerx, card.top + 135)),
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
                    line = self.small_font.render(text, True, COLORS["text_card"])
                    self.screen.blit(
                        line,
                        line.get_rect(
                            center=(card.centerx, card.top + 210 + line_index * 26)
                        ),
                    )
            start_button = pygame.Rect(770, 850, 380, 82)
            back_button = pygame.Rect(1170, 850, 240, 82)
            pygame.draw.rect(
                self.screen, COLORS["green"], start_button, border_radius=14
            )
            pygame.draw.rect(
                self.screen, COLORS["button_border"], start_button, 3, border_radius=14
            )
            start_text = self.font.render("НАЧАТЬ БОЙ", True, COLORS["button_text"])
            self.screen.blit(
                start_text, start_text.get_rect(center=start_button.center)
            )
            pygame.draw.rect(
                self.screen, COLORS["button_background"], back_button, border_radius=14
            )
            pygame.draw.rect(
                self.screen,
                COLORS["button_border_muted"],
                back_button,
                2,
                border_radius=14,
            )
            back_text = self.font.render("НАЗАД", True, COLORS["button_back_text"])
            self.screen.blit(back_text, back_text.get_rect(center=back_button.center))
            footer = self.small_font.render(
                "WASD / стрелки — движение   •   Мышь + ЛКМ — огонь   •   Q — мина",
                True,
                COLORS["text_hint"],
            )
            self.screen.blit(footer, footer.get_rect(center=(WIDTH // 2, 1010)))
        pygame.display.flip()

    def draw(self):
        if self.state.in_menu:
            self.draw_menu()
            return
        self.draw_background()
        for pos, radius, _ in self.slow_fields:
            alpha_surface = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
            pygame.draw.circle(
                alpha_surface, COLORS["slow_field"], (radius, radius), radius
            )
            pygame.draw.circle(
                alpha_surface, COLORS["slow_field_outline"], (radius, radius), radius, 3
            )
            self.screen.blit(
                alpha_surface, (round(pos.x - radius), round(pos.y - radius))
            )
        for mine in self.mines:
            mine.draw(self.screen, self.time)
        for projectile in self.projectiles:
            projectile.draw(self.screen)
        if self.mode_config["id"] == "capture":
            pygame.draw.circle(
                self.screen,
                COLORS["capture"],
                (round(self.capture_point.x), round(self.capture_point.y)),
                self.capture_radius,
                4,
            )
            pygame.draw.arc(
                self.screen,
                COLORS["capture_progress"],
                pygame.Rect(
                    round(self.capture_point.x - self.capture_radius),
                    round(self.capture_point.y - self.capture_radius),
                    self.capture_radius * 2,
                    self.capture_radius * 2,
                ),
                0,
                math.pi
                * 2
                * max(
                    0.0,
                    min(
                        1.0,
                        abs(self.capture_progress) / CAPTURE_PROGRESS_LIMIT,
                    ),
                ),
                8,
            )
            capture_text = self.small_font.render(
                f"ЗАХВАТ ТОЧКИ  {int(abs(self.capture_progress))}%",
                True,
                COLORS["text_capture"],
            )
            self.screen.blit(
                capture_text,
                capture_text.get_rect(
                    center=(
                        round(self.capture_point.x),
                        round(self.capture_point.y - self.capture_radius - 20),
                    )
                ),
            )
        for ally in self.allies:
            ally.draw(self.screen, self.small_font)
        for bot in self.bots:
            bot.draw(self.screen, self.small_font)
        self.player.draw(self.screen, self.small_font)
        self.draw_hud()

        if (
            self.controls_overlay_remaining > 0
            and not self.state.paused
            and not self.state.result
        ):
            overlay_rect = pygame.Rect(CONTROL_OVERLAY_RECT)
            overlay = pygame.Surface(overlay_rect.size, pygame.SRCALPHA)
            overlay.fill(COLORS["menu_shade"])
            pygame.draw.rect(
                overlay,
                COLORS["button_border"],
                overlay.get_rect(),
                CONTROL_OVERLAY_BORDER_WIDTH,
                border_radius=CONTROL_OVERLAY_BORDER_RADIUS,
            )
            self.screen.blit(overlay, overlay_rect)
            title = self.font.render(
                CONTROL_OVERLAY_TITLE, True, COLORS["title_overlay"]
            )
            self.screen.blit(
                title,
                title.get_rect(
                    center=(
                        overlay_rect.centerx,
                        overlay_rect.top + CONTROL_OVERLAY_LINE_GAP,
                    )
                ),
            )
            for index, line_text in enumerate(CONTROL_OVERLAY_LINES, start=1):
                line = self.small_font.render(line_text, True, COLORS["text_light"])
                self.screen.blit(
                    line,
                    line.get_rect(
                        center=(
                            overlay_rect.centerx,
                            overlay_rect.top
                            + CONTROL_OVERLAY_LINE_GAP * (index + 1),
                        )
                    ),
                )

        if self.state.paused:
            shade = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            shade.fill(COLORS["pause_shade"])
            self.screen.blit(shade, (0, 0))
            title = self.title_font.render("ПАУЗА", True, COLORS["title_overlay"])
            self.screen.blit(title, title.get_rect(center=(WIDTH // 2, 470)))
            resume_button = pygame.Rect(760, 570, 400, 82)
            pygame.draw.rect(
                self.screen, COLORS["green"], resume_button, border_radius=14
            )
            pygame.draw.rect(
                self.screen, COLORS["button_border"], resume_button, 3, border_radius=14
            )
            resume_text = self.font.render("ПРОДОЛЖИТЬ", True, COLORS["button_text"])
            self.screen.blit(
                resume_text, resume_text.get_rect(center=resume_button.center)
            )
            hint = self.small_font.render(
                "P / ПРОБЕЛ / ESC — продолжить", True, COLORS["hint_light"]
            )
            self.screen.blit(hint, hint.get_rect(center=(WIDTH // 2, 700)))

        if self.state.result:
            shade = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            shade.fill(COLORS["result_shade"])
            self.screen.blit(shade, (0, 0))
            title = self.title_font.render(
                self.state.result, True, COLORS["title_overlay"]
            )
            hint = self.font.render(
                "Нажмите R, чтобы сыграть ещё раз, или ESC для выхода",
                True,
                COLORS["text_light"],
            )
            self.screen.blit(
                title, title.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 35))
            )
            self.screen.blit(hint, hint.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 40)))

        pygame.display.flip()

    def run(self):
        while self.running:
            dt = min(self.clock.tick(FPS) / 1000, GAMEPLAY_FRAME_DELTA_LIMIT)
            self.handle_events()
            self.update(dt)
            self.draw()
        pygame.quit()
