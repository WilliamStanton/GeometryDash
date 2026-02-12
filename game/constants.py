import pygame

# ---------------------------------------------------------------------------
# Screen / Physics
# ---------------------------------------------------------------------------
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 400
DEFAULT_WINDOW_WIDTH = 1024
DEFAULT_WINDOW_HEIGHT = 512
FPS = 60

GRAVITY = 0.9
JUMP_SPEED = -15
SCROLL_SPEED = 6
GROUND_Y = 320
CUBE_SIZE = 40
AUTO_JUMP_DISTANCE = 170

# ---------------------------------------------------------------------------
# Silly features
# ---------------------------------------------------------------------------
NEAR_MISS_DISTANCE = 50
SHAKE_AMOUNT = 8
PARTICLE_COUNT = 6
SILLY_MESSAGES = [
    "skills issue",
    "get good",
    "try again",
    "ouch",
    "unlucky",
    "so close!",
    "rekt",
    "L",
    "press F",
]
CHAOS_PARTICLE_SPAWN_RATE = 5

# ---------------------------------------------------------------------------
# Colors
# ---------------------------------------------------------------------------
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
BG_COLOR = (40, 40, 80)
GROUND_COLOR = (50, 180, 50)
GROUND_LINE_COLOR = (40, 150, 40)
PLAYER_COLOR = (0, 230, 255)
PLAYER_OUTLINE = (0, 180, 220)
SPIKE_COLOR = (255, 60, 60)
BLOCK_COLOR = (100, 100, 100)
BLOCK_OUTLINE = (70, 70, 70)
HUD_COLOR = WHITE
PROGRESS_BG = (80, 80, 80)
PROGRESS_FG = (0, 200, 100)
FLASH_COLOR = (255, 255, 255)

# ---------------------------------------------------------------------------
# Game states
# ---------------------------------------------------------------------------
STATE_START = 0
STATE_PLAYING = 1
STATE_DEATH = 2
STATE_WIN = 3
STATE_DEAD_WAIT = 4
STATE_NIGHTMARE_ANNOUNCE = 5
STATE_LEVEL_SELECT = 6

# ---------------------------------------------------------------------------
# Parallax background
# ---------------------------------------------------------------------------
PARALLAX_STAR_COUNT = 60
PARALLAX_HILL_COUNT = 8
PARALLAX_BUILDING_COUNT = 12
PARALLAX_STAR_SPEED = 0.05
PARALLAX_HILL_SPEED = 0.15
PARALLAX_BUILDING_SPEED = 0.30

# ---------------------------------------------------------------------------
# Music pulse
# ---------------------------------------------------------------------------
TRACK_BPM = {"chill": 120, "intense": 150, "demonic": 180}
