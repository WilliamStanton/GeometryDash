import math
import random
import pygame

from game.constants import (
    SCREEN_WIDTH, SCREEN_HEIGHT, GROUND_Y,
    WHITE, BLACK, BG_COLOR, GROUND_COLOR, GROUND_LINE_COLOR,
    PLAYER_COLOR, HUD_COLOR, PROGRESS_BG, PROGRESS_FG, FLASH_COLOR,
    PARALLAX_STAR_COUNT, PARALLAX_HILL_COUNT, PARALLAX_BUILDING_COUNT,
    PARALLAX_STAR_SPEED, PARALLAX_HILL_SPEED, PARALLAX_BUILDING_SPEED,
)
from game.levels import LEVELS


def pulse_color(color, pulse):
    """Brighten/dim an RGB tuple by pulse factor (0.0-1.0)."""
    factor = 0.85 + 0.15 * pulse
    return tuple(min(255, int(c * factor)) for c in color)


def generate_parallax(seed=0):
    """Generate random parallax layer data. Call once per level load."""
    rng = random.Random(seed)
    stars = [(rng.randint(0, 4000), rng.randint(10, GROUND_Y - 30), rng.randint(1, 2))
             for _ in range(PARALLAX_STAR_COUNT)]
    hills = []
    hx = rng.randint(0, 100)
    for _ in range(PARALLAX_HILL_COUNT):
        hw = rng.randint(120, 250)
        hh = rng.randint(40, 100)
        hills.append((hx, hw, hh))
        hx += rng.randint(200, 500)
    buildings = []
    bx = rng.randint(0, 80)
    for _ in range(PARALLAX_BUILDING_COUNT):
        bw = rng.randint(30, 60)
        bh = rng.randint(30, 80)
        buildings.append((bx, bw, bh))
        bx += rng.randint(80, 200)
    return {"stars": stars, "hills": hills, "buildings": buildings}


def draw_parallax(surface, camera_x, bg_color, parallax, pulse=0.0):
    """Draw 3 parallax layers behind the game."""
    # Star layer — faintest, slowest
    star_color = pulse_color(tuple(min(255, c + 40) for c in bg_color), pulse)
    for sx, sy, size in parallax["stars"]:
        px = (sx - camera_x * PARALLAX_STAR_SPEED) % (SCREEN_WIDTH + 200) - 100
        # Twinkle: randomly skip some stars
        if random.random() > 0.03:
            pygame.draw.circle(surface, star_color, (int(px), sy), size)

    # Hill layer — medium depth
    hill_color = pulse_color(tuple(min(255, c + 15) for c in bg_color), pulse)
    for hx, hw, hh in parallax["hills"]:
        px = (hx - camera_x * PARALLAX_HILL_SPEED) % (SCREEN_WIDTH + 400) - 200
        points = [
            (px, GROUND_Y),
            (px + hw * 0.3, GROUND_Y - hh),
            (px + hw * 0.6, GROUND_Y - hh * 0.7),
            (px + hw, GROUND_Y),
        ]
        pygame.draw.polygon(surface, hill_color, points)

    # Building layer — closest, fastest
    bld_color = pulse_color(tuple(min(255, c + 25) for c in bg_color), pulse)
    for bx, bw, bh in parallax["buildings"]:
        px = (bx - camera_x * PARALLAX_BUILDING_SPEED) % (SCREEN_WIDTH + 300) - 150
        rect = pygame.Rect(int(px), GROUND_Y - bh, bw, bh)
        pygame.draw.rect(surface, bld_color, rect)


def draw_background(surface):
    surface.fill(BG_COLOR)


def draw_ground(surface, camera_x):
    ground_rect = pygame.Rect(0, GROUND_Y, SCREEN_WIDTH, SCREEN_HEIGHT - GROUND_Y)
    pygame.draw.rect(surface, GROUND_COLOR, ground_rect)
    line_spacing = 50
    offset = -(camera_x % line_spacing)
    for lx in range(int(offset), SCREEN_WIDTH + line_spacing, line_spacing):
        pygame.draw.line(surface, GROUND_LINE_COLOR, (lx, GROUND_Y), (lx, SCREEN_HEIGHT), 2)
    pygame.draw.line(surface, WHITE, (0, GROUND_Y), (SCREEN_WIDTH, GROUND_Y), 2)


def draw_hud(surface, font, attempts, progress, best_progress, auto_play, death_message=None, shake_offset=0):
    attempt_text = font.render(f"Attempt #{attempts}", True, HUD_COLOR)
    surface.blit(attempt_text, (10 + shake_offset, 10 + shake_offset))

    bar_width = 200
    bar_height = 14
    bar_x = (SCREEN_WIDTH - bar_width) // 2 + shake_offset
    bar_y = 10 + shake_offset
    pygame.draw.rect(surface, PROGRESS_BG, (bar_x, bar_y, bar_width, bar_height))
    fill_w = int(bar_width * progress / 100)
    pygame.draw.rect(surface, PROGRESS_FG, (bar_x, bar_y, fill_w, bar_height))
    pygame.draw.rect(surface, WHITE, (bar_x, bar_y, bar_width, bar_height), 1)
    pct_text = font.render(f"{int(progress)}%", True, HUD_COLOR)
    surface.blit(pct_text, (bar_x + bar_width + 8, bar_y - 2))

    best_text = font.render(f"Best: {int(best_progress)}%", True, HUD_COLOR)
    surface.blit(best_text, (SCREEN_WIDTH - best_text.get_width() - 10 + shake_offset, 10 + shake_offset))

    if auto_play:
        auto_text = font.render("AUTO", True, PROGRESS_FG)
        surface.blit(auto_text, (10 + shake_offset, 34 + shake_offset))

    if death_message:
        msg_text = font.render(death_message, True, (255, 100, 100))
        surface.blit(msg_text, (SCREEN_WIDTH // 2 - msg_text.get_width() // 2, 50))


def draw_start_screen(surface, font_large, font_small):
    surface.fill(BG_COLOR)
    title = font_large.render("GEOMETRY DASH", True, PLAYER_COLOR)
    sub = font_small.render("Press SPACE to play", True, WHITE)
    surface.blit(title, ((SCREEN_WIDTH - title.get_width()) // 2, 120))
    surface.blit(sub, ((SCREEN_WIDTH - sub.get_width()) // 2, 220))


def draw_win_screen(surface, font_large, font_small, attempts, best_progress, has_next_level):
    surface.fill(BG_COLOR)
    title = font_large.render("LEVEL COMPLETE!", True, PROGRESS_FG)
    info = font_small.render(f"Attempts: {attempts}   Best: {int(best_progress)}%", True, WHITE)
    if has_next_level:
        sub = font_small.render("Press SPACE for next level  |  ESC for menu", True, WHITE)
    else:
        sub = font_small.render("ALL LEVELS COMPLETE! Press SPACE for menu", True, WHITE)
    surface.blit(title, ((SCREEN_WIDTH - title.get_width()) // 2, 100))
    surface.blit(info, ((SCREEN_WIDTH - info.get_width()) // 2, 200))
    surface.blit(sub, ((SCREEN_WIDTH - sub.get_width()) // 2, 250))


def draw_nightmare_announce(surface, font_large, font_small, level_info, timer):
    pulse = abs(math.sin(timer * 0.05))
    r = int(40 + pulse * 60)
    surface.fill((r, 0, 0))

    shake_x = random.randint(-4, 4)
    shake_y = random.randint(-4, 4)

    title_text = level_info.get("announce", "NIGHTMARE")
    title = font_large.render(title_text, True, (255, int(50 + pulse * 100), 0))
    tx = (SCREEN_WIDTH - title.get_width()) // 2 + shake_x
    ty = 100 + shake_y
    surface.blit(title, (tx, ty))

    sub_text = level_info.get("announce_sub", "Good luck.")
    sub = font_small.render(sub_text, True, (200, 200, 200))
    surface.blit(sub, ((SCREEN_WIDTH - sub.get_width()) // 2, 200))

    if int(timer * 0.1) % 2 == 0:
        go = font_small.render("Press SPACE if you dare...", True, (255, 0, 0))
        surface.blit(go, ((SCREEN_WIDTH - go.get_width()) // 2, 280))

    for _ in range(3):
        ex = random.randint(0, SCREEN_WIDTH)
        ey = random.randint(0, SCREEN_HEIGHT)
        sym = random.choice(["☠", "💀", "⚡", "🔥", "X", "!", "†"])
        sym_surf = font_small.render(sym, True, (180, 0, 0))
        surface.blit(sym_surf, (ex, ey))


def draw_level_select(surface, font_large, font_small, selected):
    surface.fill(BG_COLOR)
    title = font_large.render("SELECT LEVEL", True, PLAYER_COLOR)
    surface.blit(title, ((SCREEN_WIDTH - title.get_width()) // 2, 30))

    for i, level in enumerate(LEVELS):
        color = WHITE
        prefix = "  "
        if i == selected:
            color = PLAYER_COLOR
            prefix = "> "
        name = level["name"]
        if level["nightmare"]:
            color = (255, 60, 60) if i == selected else (180, 40, 40)
            name = "💀 " + name + " 💀"
        text = font_small.render(f"{prefix}{i + 1}. {name}", True, color)
        surface.blit(text, (200, 110 + i * 50))

    hint = font_small.render("↑/↓ to select, SPACE to play", True, (150, 150, 150))
    surface.blit(hint, ((SCREEN_WIDTH - hint.get_width()) // 2, 370))
