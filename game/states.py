import sys
import math
import random
import pygame

from game.constants import (
    SCREEN_WIDTH, SCREEN_HEIGHT, DEFAULT_WINDOW_WIDTH, DEFAULT_WINDOW_HEIGHT,
    FPS, SCROLL_SPEED, CUBE_SIZE,
    AUTO_JUMP_DISTANCE, NEAR_MISS_DISTANCE, SHAKE_AMOUNT, PARTICLE_COUNT,
    SILLY_MESSAGES, WHITE, BLACK, PLAYER_COLOR, FLASH_COLOR,
    STATE_START, STATE_PLAYING, STATE_DEATH, STATE_WIN,
    STATE_DEAD_WAIT, STATE_NIGHTMARE_ANNOUNCE, STATE_LEVEL_SELECT, GROUND_Y,
    TRACK_BPM,
)
from game.entities import Player, Spike
from game.levels import LEVELS, build_obstacles
from game.renderer import (
    draw_hud, draw_start_screen, draw_win_screen,
    draw_nightmare_announce, draw_level_select,
    draw_parallax, generate_parallax, pulse_color,
)
from game import music


def main():
    pygame.init()
    pygame.mixer.init(frequency=44100, size=-16, channels=2)
    music.init()
    screen = pygame.display.set_mode(
        (DEFAULT_WINDOW_WIDTH, DEFAULT_WINDOW_HEIGHT), pygame.RESIZABLE
    )
    canvas = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
    win_w, win_h = DEFAULT_WINDOW_WIDTH, DEFAULT_WINDOW_HEIGHT
    pygame.display.set_caption("Geometry Dash Clone")
    clock = pygame.time.Clock()

    font_large = pygame.font.SysFont("arial", 48, bold=True)
    font_small = pygame.font.SysFont("arial", 22)
    auto_play = "--autoplay" in sys.argv or "-a" in sys.argv

    # Game state
    state = STATE_LEVEL_SELECT
    current_level = 0
    selected_level = 0
    level_info = LEVELS[current_level]
    player = Player()
    obstacles = build_obstacles(level_info["data"])
    level_end_x = level_info["end_x"]
    camera_x = 0.0
    attempts = 1
    best_progress = 0.0
    death_timer = 0
    shake_offset = 0
    particles = []
    death_message = None
    death_message_timer = 0
    chaos_particles = []
    announce_timer = 0
    frame_count = 0
    parallax = generate_parallax(seed=current_level)

    def load_level(idx):
        nonlocal current_level, level_info, obstacles, level_end_x, parallax
        current_level = idx
        level_info = LEVELS[idx]
        obstacles = build_obstacles(level_info["data"])
        level_end_x = level_info["end_x"]
        parallax = generate_parallax(seed=idx)

    def reset_run():
        nonlocal camera_x, death_timer, chaos_particles, particles, frame_count
        player.reset()
        camera_x = 0.0
        death_timer = 0
        chaos_particles = []
        particles = []
        frame_count = 0

    if auto_play:
        state = STATE_PLAYING
        load_level(0)
        reset_run()
        music.play(level_info["soundtrack"])

    running = True
    while running:
        dt = clock.tick(FPS)

        # --- Events ---
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            if event.type == pygame.VIDEORESIZE:
                win_w, win_h = event.w, event.h
                screen = pygame.display.set_mode((win_w, win_h), pygame.RESIZABLE)

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if state in (STATE_PLAYING, STATE_DEAD_WAIT, STATE_WIN):
                        state = STATE_LEVEL_SELECT
                        music.stop()
                        chaos_particles = []
                        particles = []
                        continue
                    else:
                        running = False

                if state == STATE_LEVEL_SELECT:
                    if event.key == pygame.K_UP:
                        selected_level = (selected_level - 1) % len(LEVELS)
                    elif event.key == pygame.K_DOWN:
                        selected_level = (selected_level + 1) % len(LEVELS)
                    elif event.key == pygame.K_SPACE or event.key == pygame.K_RETURN:
                        load_level(selected_level)
                        attempts = 1
                        best_progress = 0.0
                        reset_run()
                        if level_info["nightmare"]:
                            state = STATE_NIGHTMARE_ANNOUNCE
                            announce_timer = 0
                            music.play(level_info["soundtrack"])
                        else:
                            state = STATE_PLAYING
                            music.play(level_info["soundtrack"])

                elif state == STATE_START:
                    if event.key == pygame.K_SPACE:
                        state = STATE_LEVEL_SELECT

                elif state == STATE_NIGHTMARE_ANNOUNCE:
                    if event.key == pygame.K_SPACE:
                        state = STATE_PLAYING
                        reset_run()

                elif state == STATE_PLAYING:
                    if event.key == pygame.K_SPACE or event.key == pygame.K_UP:
                        player.jump()

                elif state == STATE_DEAD_WAIT:
                    if event.key == pygame.K_SPACE:
                        attempts += 1
                        reset_run()
                        state = STATE_PLAYING

                elif state == STATE_WIN:
                    if event.key == pygame.K_SPACE:
                        if current_level + 1 < len(LEVELS):
                            load_level(current_level + 1)
                            selected_level = current_level
                            attempts = 1
                            best_progress = 0.0
                            reset_run()
                            if level_info["nightmare"]:
                                state = STATE_NIGHTMARE_ANNOUNCE
                                announce_timer = 0
                                music.play(level_info["soundtrack"])
                            else:
                                state = STATE_PLAYING
                                music.play(level_info["soundtrack"])
                        else:
                            state = STATE_LEVEL_SELECT
                            music.stop()

        # --- Update ---
        if state == STATE_NIGHTMARE_ANNOUNCE:
            announce_timer += 1

        elif state == STATE_PLAYING:
            camera_x += SCROLL_SPEED * level_info["speed"]
            frame_count += 1

            # Chaos particles only on nightmare levels
            if level_info["nightmare"]:
                for _ in range(level_info["chaos_rate"]):
                    cx = random.randint(0, SCREEN_WIDTH)
                    cy = random.randint(0, SCREEN_HEIGHT)
                    vx = random.uniform(-2, 2)
                    vy = random.uniform(-3, 3)
                    life = random.randint(20, 60)
                    size = random.randint(1, 5)
                    color = (random.randint(50, 255), random.randint(50, 255), random.randint(50, 255))
                    chaos_particles.append([cx, cy, vx, vy, life, size, color])

            # Auto-play
            if auto_play and player.on_ground:
                player_world_rect = pygame.Rect(
                    camera_x + player.x, player.y, CUBE_SIZE, CUBE_SIZE)
                player_right = player_world_rect.right
                next_dist = None
                for obs in obstacles:
                    obs_rect = obs.get_rect()
                    if obs_rect.right < player_right:
                        continue
                    dist = obs_rect.left - player_right
                    if dist >= 0 and (next_dist is None or dist < next_dist):
                        next_dist = dist
                if next_dist is not None and next_dist <= AUTO_JUMP_DISTANCE:
                    player.jump()

            player.update()

            # Trail
            player.trail.append((camera_x + player.x + player.size // 2, player.y + player.size // 2))
            if len(player.trail) > 20:
                player.trail.pop(0)

            # Progress
            progress = min(camera_x / level_end_x * 100, 100)
            if progress > best_progress:
                best_progress = progress

            # Collision
            player_world_rect = pygame.Rect(
                camera_x + player.x, player.y, CUBE_SIZE, CUBE_SIZE)
            hit = False
            for obs in obstacles:
                obs_rect = obs.get_rect()
                if not player_world_rect.colliderect(obs_rect):
                    continue
                if isinstance(obs, Spike):
                    hit = True
                    break
                player_bottom = player.y + CUBE_SIZE
                block_top = obs_rect.top
                was_above = (player_bottom - player.vel_y) <= block_top + 4
                if player.vel_y >= 0 and was_above:
                    player.y = block_top - CUBE_SIZE
                    player.vel_y = 0
                    player.on_ground = True
                    player.jumps_in_a_row += 1
                    player.size = min(CUBE_SIZE + player.jumps_in_a_row * 2, CUBE_SIZE * 2)
                else:
                    hit = True
                    break

            if hit:
                for _ in range(PARTICLE_COUNT):
                    vx = random.uniform(-3, 3)
                    vy = random.uniform(-8, 0)
                    particles.append([camera_x + player.x + player.size // 2, player.y + player.size // 2, vx, vy, 30])
                death_message = random.choice(SILLY_MESSAGES)
                death_message_timer = 30
                shake_offset = random.randint(-SHAKE_AMOUNT, SHAKE_AMOUNT)
                state = STATE_DEATH
                death_timer = 15
                player.jumps_in_a_row = 0

            # Near-miss shake
            for obs in obstacles:
                obs_rect = obs.get_rect()
                if player_world_rect.x < obs_rect.right and player_world_rect.right > obs_rect.left:
                    continue
                dist = min(abs(player_world_rect.right - obs_rect.left), abs(obs_rect.right - player_world_rect.left))
                if 0 < dist < NEAR_MISS_DISTANCE:
                    shake_offset = random.randint(-3, 3)

            if camera_x >= level_end_x:
                state = STATE_WIN

        elif state == STATE_DEATH:
            death_timer -= 1
            if death_timer <= 0:
                state = STATE_DEAD_WAIT
            death_message_timer -= 1

        # Update particles
        for p in particles:
            p[0] += p[2]
            p[1] += p[3]
            p[3] += 0.5
            p[4] -= 1
        particles = [p for p in particles if p[4] > 0]

        for cp in chaos_particles:
            cp[0] += cp[2]
            cp[1] += cp[3]
            cp[2] += random.uniform(-0.5, 0.5)
            cp[3] += random.uniform(-0.5, 0.5)
            cp[4] -= 1
        chaos_particles = [cp for cp in chaos_particles if cp[4] > 0]

        # --- Draw (all rendering goes to virtual canvas) ---
        if state == STATE_START:
            draw_start_screen(canvas, font_large, font_small)

        elif state == STATE_LEVEL_SELECT:
            draw_level_select(canvas, font_large, font_small, selected_level)

        elif state == STATE_NIGHTMARE_ANNOUNCE:
            draw_nightmare_announce(canvas, font_large, font_small, level_info, announce_timer)

        elif state in (STATE_PLAYING, STATE_DEATH, STATE_DEAD_WAIT):
            # Compute music pulse
            bpm = TRACK_BPM.get(level_info.get("soundtrack", "chill"), 120)
            beat_freq = bpm / 60.0  # beats per second
            pulse = abs(math.sin(frame_count / FPS * beat_freq * math.pi))

            # Background with pulse
            canvas.fill(pulse_color(level_info["bg_color"], pulse))

            # Parallax layers
            draw_parallax(canvas, camera_x, level_info["bg_color"], parallax, pulse)

            # Ground with pulse
            ground_rect = pygame.Rect(0, GROUND_Y, SCREEN_WIDTH, SCREEN_HEIGHT - GROUND_Y)
            gc = pulse_color(level_info["ground_color"], pulse)
            pygame.draw.rect(canvas, gc, ground_rect)
            line_spacing = 50
            offset = -(camera_x % line_spacing)
            darker = (max(0, gc[0] - 10), max(0, gc[1] - 30), max(0, gc[2] - 10))
            for lx in range(int(offset), SCREEN_WIDTH + line_spacing, line_spacing):
                pygame.draw.line(canvas, darker, (lx, GROUND_Y), (lx, SCREEN_HEIGHT), 2)
            pygame.draw.line(canvas, WHITE, (0, GROUND_Y), (SCREEN_WIDTH, GROUND_Y), 2)

            # Obstacles
            for obs in obstacles:
                sx = obs.world_x - camera_x
                if -CUBE_SIZE < sx < SCREEN_WIDTH + CUBE_SIZE:
                    obs.draw(canvas, camera_x)

            # Player
            player.draw(canvas)

            # Death particles
            for p in particles:
                pygame.draw.circle(canvas, PLAYER_COLOR, (int(p[0] - camera_x), int(p[1])), 3)

            # Chaos particles
            for cp in chaos_particles:
                col = tuple(min(255, c) for c in cp[6])
                pygame.draw.circle(canvas, col, (int(cp[0]), int(cp[1])), cp[5])

            # Level name in corner
            lvl_text = font_small.render(level_info["name"], True, (150, 150, 150))
            canvas.blit(lvl_text, (SCREEN_WIDTH - lvl_text.get_width() - 10, SCREEN_HEIGHT - 30))

            # HUD
            progress = min(camera_x / level_end_x * 100, 100)
            shake = shake_offset if state == STATE_DEATH else 0
            msg = death_message if death_message_timer > 0 else None
            draw_hud(canvas, font_small, attempts, progress, best_progress, auto_play, msg, shake)

            if state == STATE_DEATH:
                flash_alpha = int(255 * (death_timer / 15))
                flash_surf = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
                flash_surf.fill(FLASH_COLOR)
                flash_surf.set_alpha(flash_alpha)
                canvas.blit(flash_surf, (0, 0))

            if state == STATE_DEAD_WAIT:
                overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
                overlay.fill(BLACK)
                overlay.set_alpha(120)
                canvas.blit(overlay, (0, 0))
                retry_text = font_small.render("Press SPACE to retry  |  ESC for menu", True, WHITE)
                canvas.blit(retry_text, ((SCREEN_WIDTH - retry_text.get_width()) // 2, SCREEN_HEIGHT // 2))

        elif state == STATE_WIN:
            has_next = current_level + 1 < len(LEVELS)
            draw_win_screen(canvas, font_large, font_small, attempts, best_progress, has_next)

        # --- Scale canvas to window with letterboxing ---
        scale = min(win_w / SCREEN_WIDTH, win_h / SCREEN_HEIGHT)
        scaled_w = int(SCREEN_WIDTH * scale)
        scaled_h = int(SCREEN_HEIGHT * scale)
        offset_x = (win_w - scaled_w) // 2
        offset_y = (win_h - scaled_h) // 2
        screen.fill(BLACK)
        scaled = pygame.transform.smoothscale(canvas, (scaled_w, scaled_h))
        screen.blit(scaled, (offset_x, offset_y))

        pygame.display.flip()

    pygame.quit()
    sys.exit()
