import pygame

WIDTH = 1920
HEIGHT = 1080
WINDOW_SIZE = (WIDTH, HEIGHT)
FPS = 60
FONT_NAME = "arial"
FONT_SIZE = 26
SMALL_FONT_SIZE = 20
TITLE_FONT_SIZE = 72
TANK_PREVIEW_SIZE = (190, 110)
TANK_IMAGE_SIZE = (72, 52)

BG_COLOR = (30, 55, 43)
COLORS = {
    "black": (0, 0, 0),
    "transparent": (0, 0, 0, 0),
    "background_dark": (5, 12, 9),
    "menu_shade": (5, 12, 9, 215),
    "panel_dark": (12, 18, 16),
    "panel": (20, 32, 27),
    "panel_card": (34, 52, 42),
    "panel_card_border": (91, 118, 91),
    "dark_green": (18, 30, 23),
    "green_dark": (22, 31, 27),
    "green": (44, 91, 64),
    "green_grid": (45, 73, 58),
    "green_texture": (48, 68, 49),
    "green_texture_light": (56, 76, 55),
    "green_texture_dark": (65, 83, 58),
    "green_texture_mid": (79, 91, 67),
    "green_texture_bright": (91, 98, 70),
    "green_grain_light": (99, 112, 78),
    "green_grain": (116, 124, 88),
    "green_grain_dark": (38, 59, 45),
    "green_grain_shadow": (52, 58, 48),
    "green_grain_highlight": (126, 131, 103),
    "wall": (72, 84, 70),
    "wall_highlight": (121, 135, 105),
    "wall_detail": (91, 104, 82),
    "wall_shadow": (50, 61, 50),
    "field_border": (30, 45, 34),
    "field_outline": (133, 145, 105),
    "panel_border": (82, 96, 83),
    "panel_line": (62, 74, 64),
    "button_border": (236, 214, 137),
    "button_border_muted": (120, 139, 112),
    "button_background": (46, 58, 48),
    "button_text": (250, 245, 220),
    "repair_text": (242, 206, 126),
    "text": (240, 238, 213),
    "text_light": (245, 245, 230),
    "text_muted": (205, 215, 192),
    "text_hint": (195, 207, 183),
    "text_panel": (235, 239, 223),
    "text_card": (220, 228, 209),
    "text_card_light": (245, 240, 218),
    "text_card_muted": (230, 233, 215),
    "text_capture": (245, 238, 196),
    "title": (238, 224, 172),
    "title_overlay": (248, 231, 167),
    "red": (226, 83, 75),
    "enemy": (226, 111, 84),
    "enemy_projectile": (255, 140, 105),
    "health_player": (87, 220, 112),
    "health_enemy": (230, 92, 75),
    "armor": (101, 190, 235),
    "armor_icon": (106, 188, 226),
    "armor_icon_highlight": (220, 244, 250),
    "ammo_icon": (235, 190, 92),
    "ammo_icon_shadow": (95, 78, 49),
    "ally": (104, 190, 220),
    "player": (79, 181, 133),
    "ally_projectile": (150, 210, 255),
    "capture": (44, 190, 232),
    "capture_progress": (238, 210, 124),
    "slow_field": (89, 180, 231, 42),
    "slow_field_outline": (123, 211, 255, 185),
    "mine_armed": (245, 90, 62),
    "mine_unarmed": (225, 190, 75),
    "mine_base": (35, 38, 34),
    "tank_track": (20, 24, 22),
    "tank_track_detail": (67, 71, 64),
    "tank_barrel": (22, 27, 25),
    "tank_barrel_highlight": (28, 33, 30),
    "tank_marking": (225, 226, 204),
    "tank_player_marking": (238, 214, 132),
    "health_bar_background": (35, 35, 35),
    "health_label": (245, 245, 220),
    "hud_icon_dark": (29, 34, 30),
    "skull": (233, 220, 190),
    "skull_shadow": (45, 48, 41),
    "terrain": (30, 55, 43),
    "terrain_shadow": (0, 0, 0, 88),
    "pause_shade": (0, 0, 0, 170),
    "result_shade": (0, 0, 0, 155),
    "player_projectile": (255, 232, 153),
    "button_back_text": (230, 233, 215),
    "hint_light": (225, 228, 210),
    "repair_accent": (242, 206, 126),
    "sand": (112, 91, 56),
    "sand_grid": (137, 113, 72),
    "sand_texture": (151, 122, 76),
    "sand_texture_light": (177, 148, 97),
    "sand_texture_dark": (126, 101, 63),
    "sand_grain": (191, 157, 101),
    "sand_grain_dark": (100, 79, 49),
    "sand_wall": (121, 104, 76),
    "sand_wall_highlight": (187, 162, 116),
    "sand_wall_detail": (151, 130, 95),
    "sand_wall_shadow": (86, 74, 55),
    "ice": (45, 70, 83),
    "ice_grid": (73, 102, 116),
    "ice_texture": (67, 101, 117),
    "ice_texture_light": (93, 131, 146),
    "ice_texture_dark": (48, 77, 91),
    "ice_grain": (127, 165, 177),
    "ice_grain_dark": (38, 63, 76),
    "ice_wall": (91, 119, 130),
    "ice_wall_highlight": (170, 197, 200),
    "ice_wall_detail": (124, 152, 162),
    "ice_wall_shadow": (61, 83, 91),
}

ASSET_DIR = "assets"
MUSIC_TRACKS = (
    "assets\\sounds\\Ozoda_Nursaidova_Ko_k_jiguli.mp3",
    "assets\\sounds\\Asxat_Targyn_Mariia_Magdalena_Toi_xit.mp3",
)

FIELD = pygame.Rect(36, 104, WIDTH - 72, HEIGHT - 140)
MAP_OPTIONS = (
    {
        "id": "forest",
        "name": "Лесная база",
        "description": "Укреплённая база с длинными укрытиями и несколькими путями к центру.",
        "background": BG_COLOR,
        "grid": COLORS["green_grid"],
        "texture": (
            COLORS["green_texture"],
            COLORS["green_texture_light"],
            COLORS["green_texture_dark"],
        ),
        "grain": (
            COLORS["green_grain_light"],
            COLORS["green_grain"],
            COLORS["green_grain_dark"],
        ),
        "wall": COLORS["wall"],
        "wall_highlight": COLORS["wall_highlight"],
        "wall_detail": COLORS["wall_detail"],
        "wall_shadow": COLORS["wall_shadow"],
        "player_start": (960, 540),
        "bot_spawns": (
            (180, 160),
            (1740, 160),
            (180, 920),
            (1740, 920),
            (960, 145),
            (960, 960),
        ),
        "ally_spawns": ((860, 650), (1060, 650)),
        "capture_point": (960, 540),
        "walls": (
            (360, 220, 230, 58),
            (760, 220, 400, 58),
            (1330, 220, 230, 58),
            (360, 802, 230, 58),
            (760, 802, 400, 58),
            (1330, 802, 230, 58),
            (260, 390, 66, 260),
            (1594, 390, 66, 260),
            (700, 410, 110, 150),
            (1110, 520, 110, 150),
            (910, 360, 100, 72),
            (910, 648, 100, 72),
        ),
    },
    {
        "id": "desert",
        "name": "Пустынный рубеж",
        "description": "Открытые песчаные прострелы, редкие баррикады и рискованные обходы.",
        "background": COLORS["sand"],
        "grid": COLORS["sand_grid"],
        "texture": (
            COLORS["sand_texture"],
            COLORS["sand_texture_light"],
            COLORS["sand_texture_dark"],
        ),
        "grain": (
            COLORS["sand_grain"],
            COLORS["sand_texture_light"],
            COLORS["sand_grain_dark"],
        ),
        "wall": COLORS["sand_wall"],
        "wall_highlight": COLORS["sand_wall_highlight"],
        "wall_detail": COLORS["sand_wall_detail"],
        "wall_shadow": COLORS["sand_wall_shadow"],
        "player_start": (960, 540),
        "bot_spawns": (
            (180, 160),
            (1740, 160),
            (180, 920),
            (1740, 920),
            (960, 145),
            (960, 960),
        ),
        "ally_spawns": ((860, 650), (1060, 650)),
        "capture_point": (960, 540),
        "walls": (
            (400, 250, 260, 58),
            (1260, 250, 260, 58),
            (400, 770, 260, 58),
            (1260, 770, 260, 58),
            (720, 390, 110, 250),
            (1090, 440, 110, 250),
            (900, 300, 120, 55),
            (900, 725, 120, 55),
        ),
    },
    {
        "id": "arctic",
        "name": "Ледяной перевал",
        "description": "Холодная арена с узкими проходами: занимайте укрытия и контролируйте центр.",
        "background": COLORS["ice"],
        "grid": COLORS["ice_grid"],
        "texture": (
            COLORS["ice_texture"],
            COLORS["ice_texture_light"],
            COLORS["ice_texture_dark"],
        ),
        "grain": (
            COLORS["ice_grain"],
            COLORS["ice_texture_light"],
            COLORS["ice_grain_dark"],
        ),
        "wall": COLORS["ice_wall"],
        "wall_highlight": COLORS["ice_wall_highlight"],
        "wall_detail": COLORS["ice_wall_detail"],
        "wall_shadow": COLORS["ice_wall_shadow"],
        "player_start": (960, 540),
        "bot_spawns": (
            (180, 160),
            (1740, 160),
            (180, 920),
            (1740, 920),
            (960, 145),
            (960, 960),
        ),
        "ally_spawns": ((860, 650), (1060, 650)),
        "capture_point": (960, 540),
        "walls": (
            (340, 235, 330, 58),
            (1250, 235, 330, 58),
            (340, 790, 330, 58),
            (1250, 790, 330, 58),
            (720, 380, 72, 220),
            (1128, 480, 72, 220),
            (880, 315, 160, 62),
            (880, 705, 160, 62),
            (560, 500, 90, 90),
            (1270, 500, 90, 90),
        ),
    },
)

MODE_OPTIONS = (
    {
        "id": "capture",
        "name": "Захват точки",
        "description": "Вместе с союзниками удерживайте центральную зону. Победа — захват или уничтожение врагов.",
    },
    {
        "id": "elimination",
        "name": "Командный бой",
        "description": "Сражайтесь бок о бок с союзниками. Чтобы победить, уничтожьте все вражеские танки.",
    },
    {
        "id": "survival",
        "name": "Выживание",
        "description": "Останьтесь один на один с противниками и продержитесь до конца таймера.",
    },
)

SURVIVAL_DURATION = 90
SURVIVAL_BOT_COUNT = 4
CONTROL_OVERLAY_DURATION = 7.0
CONTROL_OVERLAY_RECT = (WIDTH // 2 - 320, HEIGHT // 2 - 150, 640, 300)
CONTROL_OVERLAY_CLOSE_RECT = (WIDTH // 2 - 90, HEIGHT // 2 + 102, 180, 40)
CONTROL_OVERLAY_LINE_GAP = 42
CONTROL_OVERLAY_TITLE = "УПРАВЛЕНИЕ"
CONTROL_OVERLAY_LINES = (
    "WASD / стрелки — движение",
    "Мышь + левая кнопка — прицел и огонь",
    "R — перезарядка   •   Q — мина",
    "P / пробел — пауза   •   M — музыка",
)
END_MATCH_BUTTON_RECT = (WIDTH - 320, HEIGHT // 2 - 36, 280, 72)
MENU_PLAY_RECT = (760, 500, 400, 100)
MENU_TITLE_CENTER = (WIDTH // 2, 250)
MENU_MAIN_SUBTITLE_CENTER = (WIDTH // 2, 365)
MENU_MAIN_DESCRIPTION_CENTERS = ((WIDTH // 2, 415), (WIDTH // 2, 455))
MENU_MAIN_DESCRIPTION_LINES = (
    "Выбирайте танк, объединяйтесь с союзниками и меняйте тактику под арену.",
    "Три игровых режима, три уникальные карты и динамичный бой без остановок.",
)
MENU_MAIN_HINT_CENTER = (WIDTH // 2, 680)
MENU_SETUP_TITLE_CENTER = (WIDTH // 2, 250)
MENU_SETUP_SUBTITLE_CENTER = (WIDTH // 2, 300)
MENU_SETUP_HINT_CENTER = (WIDTH // 2, 980)

MENU_SETUP_MODE_RECTS = (
    (190, 335, 500, 145),
    (710, 335, 500, 145),
    (1230, 335, 500, 145),
)
MENU_SETUP_MAP_RECTS = (
    (190, 500, 500, 335),
    (710, 500, 500, 335),
    (1230, 500, 500, 335),
)
MENU_SETUP_NEXT_RECT = (770, 875, 380, 78)
MENU_SETUP_BACK_RECT = (1170, 875, 240, 78)
MENU_SETUP_MODE_NAME_OFFSET = 38
MENU_SETUP_MODE_DESCRIPTION_OFFSET = 82
MENU_SETUP_MAP_NAME_OFFSET = 273
MENU_SETUP_MAP_DESCRIPTION_OFFSET = 300
MENU_SETUP_PREVIEW_MARGIN = 14
MENU_SETUP_PREVIEW_TOP = 52
MAP_PREVIEW_SIZE = (472, 205)
MAP_PREVIEW_GRID_SPACING = 36
MAP_PREVIEW_TANK_RADIUS = 9
MAP_PREVIEW_TURRET_LENGTH = 16
MAP_PREVIEW_CAPTURE_BORDER = 2
MAP_PREVIEW_WALL_BORDER = 1
MAP_PREVIEW_BORDER_RADIUS = 2
MAP_PREVIEW_ENEMY_COUNT = 3
MENU_CARD_BORDER_RADIUS = 16
MENU_SELECTED_BORDER_WIDTH = 4
MENU_UNSELECTED_BORDER_WIDTH = 2
MENU_SETUP_DESCRIPTION_WIDTH = 460
MENU_SETUP_DESCRIPTION_GAP = 6
MENU_SETUP_MAP_LABEL_OFFSET = 3
MENU_SETUP_INDEX_START = 1
CONTROL_OVERLAY_BORDER_WIDTH = 3
CONTROL_OVERLAY_BORDER_RADIUS = 18

TANK_OPTIONS = (
    {
        "name": "Разведчик",
        "color": (79, 181, 133),
        "speed": 350,
        "health": 80,
        "armor": 30,
        "shot_delay": 0.24,
        "shot_damage": 31,
        "magazine_size": 8,
        "reload_time": 3.0,
        "asset": "scout",
    },
    {
        "name": "Штурмовик",
        "color": (83, 180, 122),
        "speed": 270,
        "health": 110,
        "armor": 55,
        "shot_delay": 0.32,
        "shot_damage": 38,
        "magazine_size": 6,
        "reload_time": 5.0,
        "asset": "assault",
    },
    {
        "name": "Тяжёлый",
        "color": (91, 145, 183),
        "speed": 215,
        "health": 145,
        "armor": 85,
        "shot_delay": 0.43,
        "shot_damage": 48,
        "magazine_size": 4,
        "reload_time": 7.5,
        "asset": "heavy",
    },
)

BOT_COLORS = ((194, 104, 78), (201, 157, 73), (153, 113, 181))
ALLY_COLOR = (74, 158, 196)

BOT_SPEED_RANGE = (130, 170)
BOT_HEALTH = 220
BOT_ARMOR = 50
BOT_SHOT_DELAY = 1.6
BOT_SHOT_DAMAGE = 9
BOT_PATROL_INITIAL_TIME_RANGE = (0.7, 2.4)
ALLY_SPEED = 180
ALLY_HEALTH = 120
ALLY_ARMOR = 40
ALLY_SHOT_DELAY = 1.25
ALLY_SHOT_DAMAGE = 20
CAPTURE_RADIUS = 150
CAPTURE_RATE = 2.5
MINE_LIMIT = 4
MINE_COOLDOWN = 1.2
REPAIR_DELAY = 10
REPAIR_AMOUNT = 25
ARMOR_ABSORPTION = 0.65
TANK_RADIUS = 21
PROJECTILE_PLAYER_SPEED = 820
PROJECTILE_OTHER_SPEED = 560
PROJECTILE_LIFETIME = 1.8
PROJECTILE_RADIUS = 5
MINE_ARM_DELAY = 0.7
MINE_LIFETIME = 9.0
MINE_RADIUS = 112
MUSIC_VOLUME = 0.35
DEFAULT_TANK_ARMOR = 0
DEFAULT_TANK_SHOT_DELAY = 0.32
DEFAULT_TANK_SHOT_DAMAGE = 38
DEFAULT_TANK_MAGAZINE_SIZE = 6
DEFAULT_TANK_RELOAD_TIME = 5.0
SLOWED_MOVEMENT_FACTOR = 0.48
TANK_DARKEN_AMOUNT = 48
TANK_LIGHTEN_AMOUNT = 38
MINE_MARKER_RADIUS = 14
MINE_CORE_RADIUS = 8
MINE_RING_WIDTH = 1
CRITICAL_HEALTH_RATIO = 0.2
MOVEMENT_EPSILON = 0.01
ENEMY_VIEW_RANGE = 650
ENEMY_PURSUIT_DISTANCE = 170
ENEMY_FIRE_RANGE = 600
ENEMY_PATROL_TIME_RANGE = (1.0, 2.8)
ENEMY_FIRE_DELAY_RANGE = (1.35, 2.0)
ALLY_VIEW_RANGE = 700
ALLY_FIRE_RANGE = 620
ALLY_RETARGET_DELAY = 1.0
ALLY_STUCK_DELAY = 0.25
ALLY_FIRE_DELAY_RANGE = (1.0, 1.5)
SLOW_FIELD_RADIUS = 190
SLOW_FIELD_DURATION = 3.8
BOT_SLOW_DURATION = 0.15
CAPTURE_PROGRESS_LIMIT = 100
CAPTURE_NEUTRAL_RATE = 0.5
GAMEPLAY_FRAME_DELTA_LIMIT = 0.05
