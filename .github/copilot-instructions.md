# Copilot Instructions

## Running the Game

```bash
pip install -r requirements.txt
python main.py            # Normal play
python main.py --autoplay # Auto-play mode (basic distance-trigger, not reliable on harder levels)
```

No tests or linter configured.

## Architecture

Geometry Dash clone built with pygame. `main.py` is a thin entry point; all logic lives in the `game/` package.

### Module Responsibilities

- **`constants.py`** — All tuning knobs (physics, screen, colors, state enums). Imported by everything, imports nothing from `game/`.
- **`entities.py`** — `Player`, `Spike`, `Block` classes. Each has `get_rect()` for collision and `draw()` for rendering. Entities own their draw methods (simple pygame primitives).
- **`levels.py`** — `LEVELS` list of dicts + `build_obstacles()` factory. Each level dict defines obstacle layout, visual theme, soundtrack, and nightmare mode config.
- **`music.py`** — Procedural chiptune generator using numpy. Builds `pygame.Sound` objects from square/saw waves at init time. Three tracks: `"chill"`, `"intense"`, `"demonic"`.
- **`renderer.py`** — Stateless `draw_*` functions (HUD, screens, level select, nightmare announce). Take surface + data, return nothing.
- **`states.py`** — Game loop, state machine, event handling, collision, particle systems. This is the orchestrator that imports all other modules.

### Import Graph (no circular dependencies)

```
constants ← entities ← levels
    ↑           ↑         ↑
    └────── renderer ─────┘
                ↑
    music ← states ← main.py
```

## Key Conventions

### Coordinate Systems
- **Player position**: `player.x` is screen-space (fixed at 100). World position = `camera_x + player.x`.
- **Obstacles**: store `world_x` in world coordinates. Screen position for drawing = `world_x - camera_x`.
- **Camera**: `camera_x` advances by `SCROLL_SPEED` (6px) each frame. Progress % = `camera_x / level_end_x * 100`.

### Collision Rules
- **Spikes**: hitbox is inset 10px on each side and top for fairness (visual 40px → hitbox 20px wide). Always kill.
- **Blocks**: full-size hitbox (40×40). Landing on top = safe (detected via `was_above` check using previous-frame position). Hitting the side = death.

### Jump Physics
`GRAVITY=0.9`, `JUMP_SPEED=-15` → 33-frame arc, 198px horizontal travel, ~118px peak height. Double spike groups (60px apart, 120px danger zone) are clearable in one jump. Triple spikes were removed as impossible.

### Level Data Format
Each level in `LEVELS` is a dict with required keys:
```python
{
    "name": str,                    # Display name
    "data": [(type, world_x), ...], # type is "spike" or "block"
    "end_x": int,                   # World x where level ends
    "nightmare": bool,              # Enables chaos particles
    "chaos_rate": int,              # Particles spawned per frame (0 if not nightmare)
    "bg_color": (r, g, b),         # Level background color
    "ground_color": (r, g, b),     # Ground fill color
    "soundtrack": str,              # "chill", "intense", or "demonic"
}
```
Nightmare levels also have optional `"announce"` and `"announce_sub"` strings.

### State Machine
Integer constants `STATE_*` in `constants.py`. Flow:
```
LEVEL_SELECT → [NIGHTMARE_ANNOUNCE →] PLAYING → DEATH → DEAD_WAIT → PLAYING (retry)
                                      PLAYING → WIN → next level or LEVEL_SELECT
```
ESC from PLAYING/DEAD_WAIT/WIN returns to LEVEL_SELECT and stops music.

### Music System
`music.init()` must be called after `pygame.mixer.init()`. Tracks are generated once at startup. `music.play(name)` is a no-op if the same track is already playing — safe to call repeatedly.

### Adding a New Level
1. Add a dict to `LEVELS` in `levels.py` following the format above
2. Space obstacles ≥250px apart for solo, ≥60px within groups (doubles only)
3. Set `"soundtrack"` to one of the three track names
4. If nightmare: set `"nightmare": True`, `"chaos_rate"` (5-10), and add `"announce"`/`"announce_sub"`
