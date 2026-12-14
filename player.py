import math

import pygame

from settings import (
    ARMOR_ABSORPTION,
    COLORS,
    DEFAULT_TANK_ARMOR,
    DEFAULT_TANK_MAGAZINE_SIZE,
    DEFAULT_TANK_RELOAD_TIME,
    DEFAULT_TANK_SHOT_DAMAGE,
    DEFAULT_TANK_SHOT_DELAY,
    FIELD,
    MINE_ARM_DELAY,
    MINE_CORE_RADIUS,
    MINE_LIFETIME,
    MINE_MARKER_RADIUS,
    MINE_RADIUS,
    MINE_RING_WIDTH,
    PROJECTILE_LIFETIME,
    PROJECTILE_OTHER_SPEED,
    PROJECTILE_PLAYER_SPEED,
    PROJECTILE_RADIUS,
    SLOWED_MOVEMENT_FACTOR,
    TANK_DARKEN_AMOUNT,
    TANK_IMAGE_SIZE,
    TANK_LIGHTEN_AMOUNT,
    TANK_RADIUS,
)


class Tank(pygame.sprite.Sprite):
    def __init__(
        self,
        x,
        y,
        color,
        speed,
        health,
        armor=DEFAULT_TANK_ARMOR,
        shot_delay=DEFAULT_TANK_SHOT_DELAY,
        shot_damage=DEFAULT_TANK_SHOT_DAMAGE,
        magazine_size=DEFAULT_TANK_MAGAZINE_SIZE,
        reload_time=DEFAULT_TANK_RELOAD_TIME,
        is_player=False,
    ):
        super().__init__()
        self.pos = pygame.Vector2(x, y)
        self.image = pygame.Surface(TANK_IMAGE_SIZE, pygame.SRCALPHA)
        self.rect = self.image.get_rect(center=self.pos)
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
        self.radius = TANK_RADIUS
        self.angle = 0.0
        self.shot_cooldown = 0.0
        self.slow_until = 0.0

    def take_damage(self, damage):
        absorbed = min(self.armor, damage * ARMOR_ABSORPTION)
        self.armor -= absorbed
        self.health -= damage - absorbed

    def move(self, direction, dt, walls, others, now):
        if direction.length_squared() == 0:
            return
        direction = direction.normalize()
        speed = self.speed * (SLOWED_MOVEMENT_FACTOR if now < self.slow_until else 1.0)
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
            and next_pos.distance_squared_to(other.pos)
            < (self.radius + other.radius) ** 2
            for other in others
        ):
            return
        self.pos = next_pos
        self.rect.center = round(self.pos.x), round(self.pos.y)

    def draw(self, screen, font):
        sprite = pygame.Surface(TANK_IMAGE_SIZE, pygame.SRCALPHA)

        shadow = pygame.Surface(TANK_IMAGE_SIZE, pygame.SRCALPHA)
        pygame.draw.ellipse(shadow, COLORS["terrain_shadow"], (5, 8, 62, 40))
        screen_shadow = pygame.transform.rotate(shadow, -math.degrees(self.angle))
        screen.blit(
            screen_shadow,
            screen_shadow.get_rect(center=(round(self.pos.x), round(self.pos.y + 3))),
        )

        dark = tuple(max(0, value - TANK_DARKEN_AMOUNT) for value in self.color)
        light = tuple(min(255, value + TANK_LIGHTEN_AMOUNT) for value in self.color)

        # tracks
        pygame.draw.rect(sprite, COLORS["tank_track"], (8, 5, 48, 13), border_radius=6)
        pygame.draw.rect(sprite, COLORS["tank_track"], (8, 34, 48, 13), border_radius=6)
        for track_x in range(12, 53, 8):
            pygame.draw.rect(
                sprite, COLORS["tank_track_detail"], (track_x, 7, 5, 9), border_radius=2
            )
            pygame.draw.rect(
                sprite,
                COLORS["tank_track_detail"],
                (track_x, 36, 5, 9),
                border_radius=2,
            )

        # hull and front armor
        pygame.draw.polygon(
            sprite, dark, [(12, 15), (48, 11), (58, 18), (58, 34), (48, 41), (12, 37)]
        )
        pygame.draw.polygon(
            sprite,
            self.color,
            [(15, 17), (45, 14), (54, 20), (54, 32), (45, 38), (15, 35)],
        )
        pygame.draw.line(sprite, light, (18, 18), (43, 15), 3)
        pygame.draw.rect(sprite, dark, (48, 21, 10, 10), border_radius=3)

        # turret and barrel
        pygame.draw.rect(
            sprite, COLORS["tank_barrel"], (45, 22, 22, 8), border_radius=3
        )
        pygame.draw.circle(sprite, dark, (34, 26), 13)
        pygame.draw.circle(sprite, light, (34, 26), 10)
        pygame.draw.circle(sprite, self.color, (34, 26), 7)
        pygame.draw.rect(
            sprite, COLORS["tank_barrel_highlight"], (40, 23, 25, 6), border_radius=3
        )
        pygame.draw.rect(sprite, light, (43, 24, 19, 2))

        # small markings
        if self.is_player:
            pygame.draw.circle(sprite, COLORS["tank_player_marking"], (34, 26), 3)
        else:
            pygame.draw.rect(
                sprite, COLORS["tank_marking"], (30, 23, 8, 6), border_radius=2
            )

        rotated = pygame.transform.rotate(sprite, -math.degrees(self.angle))
        self.image = rotated
        self.rect = self.image.get_rect(center=(round(self.pos.x), round(self.pos.y)))
        screen.blit(self.image, self.rect)

        bar_width = 48
        bar_y = round(self.pos.y - 35)
        bar_x = round(self.pos.x - bar_width / 2)
        pygame.draw.rect(
            screen, COLORS["health_bar_background"], (bar_x, bar_y, bar_width, 6)
        )
        health_width = round(bar_width * max(0, self.health) / self.max_health)
        health_color = (
            COLORS["health_player"] if self.is_player else COLORS["health_enemy"]
        )
        if health_width:
            pygame.draw.rect(screen, health_color, (bar_x, bar_y, health_width, 6))
        if self.max_armor:
            armor_width = round(bar_width * max(0, self.armor) / self.max_armor)
            if armor_width:
                pygame.draw.rect(
                    screen, COLORS["armor"], (bar_x, bar_y + 7, armor_width, 4)
                )
        if self.is_player:
            label = font.render("ВЫ", True, COLORS["health_label"])
            screen.blit(label, label.get_rect(center=(round(self.pos.x), bar_y - 10)))


class Projectile(pygame.sprite.Sprite):
    def __init__(self, pos, direction, owner, damage, color):
        super().__init__()
        self.pos = pygame.Vector2(pos)
        speed = PROJECTILE_PLAYER_SPEED if owner.is_player else PROJECTILE_OTHER_SPEED
        self.velocity = direction.normalize() * speed
        self.owner = owner
        self.damage = damage
        self.color = color
        self.life = PROJECTILE_LIFETIME
        self.radius = PROJECTILE_RADIUS
        self.image = pygame.Surface((self.radius * 2, self.radius * 2), pygame.SRCALPHA)
        pygame.draw.circle(
            self.image,
            self.color,
            (self.radius, self.radius),
            self.radius,
        )
        self.rect = self.image.get_rect(center=self.pos)

    def update(self, dt):
        self.pos += self.velocity * dt
        self.life -= dt
        self.rect.center = round(self.pos.x), round(self.pos.y)

    def draw(self, screen):
        screen.blit(self.image, self.rect)


class Mine(pygame.sprite.Sprite):
    def __init__(self, pos, now):
        super().__init__()
        self.pos = pygame.Vector2(pos)
        self.armed_at = now + MINE_ARM_DELAY
        self.expires_at = now + MINE_LIFETIME
        self.radius = MINE_RADIUS
        self.image = pygame.Surface((self.radius * 2, self.radius * 2), pygame.SRCALPHA)
        self.rect = self.image.get_rect(center=self.pos)

    def draw(self, screen, now):
        armed = now >= self.armed_at
        color = COLORS["mine_armed"] if armed else COLORS["mine_unarmed"]
        self.image.fill(COLORS["transparent"])
        center = (self.radius, self.radius)
        pygame.draw.circle(self.image, COLORS["mine_base"], center, MINE_MARKER_RADIUS)
        pygame.draw.circle(self.image, color, center, MINE_CORE_RADIUS)
        pygame.draw.circle(self.image, color, center, self.radius, MINE_RING_WIDTH)
        screen.blit(self.image, self.rect)
