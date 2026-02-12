import math
import random
import pygame

from game.constants import (
    CUBE_SIZE, GRAVITY, GROUND_Y, JUMP_SPEED,
    PLAYER_COLOR, PLAYER_OUTLINE, BLOCK_OUTLINE,
)


class Player:
    def __init__(self):
        self.reset()

    def reset(self):
        self.x = 100
        self.y = GROUND_Y - CUBE_SIZE
        self.vel_y = 0.0
        self.on_ground = True
        self.angle = 0.0
        self.alive = True
        self.jumps_in_a_row = 0
        self.size = CUBE_SIZE
        self.trail = []

    def jump(self):
        if self.on_ground:
            self.vel_y = JUMP_SPEED
            self.on_ground = False

    def update(self):
        self.vel_y += GRAVITY
        self.y += self.vel_y

        if self.y >= GROUND_Y - CUBE_SIZE:
            self.y = GROUND_Y - CUBE_SIZE
            self.vel_y = 0
            self.on_ground = True

        if not self.on_ground:
            self.angle -= 5
        else:
            self.angle = round(self.angle / 90) * 90

    def get_rect(self):
        return pygame.Rect(self.x, self.y, CUBE_SIZE, CUBE_SIZE)

    def draw(self, surface):
        if len(self.trail) > 1:
            try:
                pygame.draw.lines(surface, (0, 180, 255), self.trail, 2)
            except (TypeError, ValueError):
                pass

        cx = self.x + self.size / 2
        cy = self.y + self.size / 2
        rad = math.radians(self.angle)
        half = self.size / 2
        corners = []
        for dx, dy in [(-half, -half), (half, -half), (half, half), (-half, half)]:
            rx = dx * math.cos(rad) - dy * math.sin(rad)
            ry = dx * math.sin(rad) + dy * math.cos(rad)
            corners.append((cx + rx, cy + ry))
        pygame.draw.polygon(surface, PLAYER_COLOR, corners)
        pygame.draw.polygon(surface, PLAYER_OUTLINE, corners, 3)


class Spike:
    """Triangular spike obstacle sitting on the ground."""

    def __init__(self, world_x):
        self.world_x = world_x
        self.width = CUBE_SIZE
        self.height = CUBE_SIZE
        self.color = (random.randint(150, 255), random.randint(0, 100), random.randint(0, 100))

    def get_rect(self):
        inset = 10
        return pygame.Rect(
            self.world_x + inset,
            GROUND_Y - self.height + inset,
            self.width - inset * 2,
            self.height - inset,
        )

    def draw(self, surface, camera_x):
        sx = self.world_x - camera_x
        base_y = GROUND_Y
        wobble = math.sin(camera_x * 0.01) * 3
        points = [
            (sx + self.width / 2 + wobble, base_y - self.height),
            (sx + wobble, base_y),
            (sx + self.width + wobble, base_y),
        ]
        pygame.draw.polygon(surface, self.color, points)


class Block:
    """Solid block obstacle. Supports arbitrary Y position for parkour."""

    def __init__(self, world_x, world_y=None):
        self.world_x = world_x
        self.world_y = world_y if world_y is not None else GROUND_Y - CUBE_SIZE
        self.width = CUBE_SIZE
        self.height = CUBE_SIZE
        self.color = (random.randint(80, 150), random.randint(80, 150), random.randint(80, 150))

    def get_rect(self):
        return pygame.Rect(self.world_x, self.world_y, self.width, self.height)

    def draw(self, surface, camera_x):
        sx = self.world_x - camera_x
        wobble = math.sin(camera_x * 0.01) * 2
        rect = pygame.Rect(sx + wobble, self.world_y, self.width, self.height)
        pygame.draw.rect(surface, self.color, rect)
        pygame.draw.rect(surface, BLOCK_OUTLINE, rect, 2)
