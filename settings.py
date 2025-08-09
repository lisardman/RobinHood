# settings.py (v13)
WIDTH, HEIGHT = 1280, 720
FPS = 60
ARENA_W, ARENA_H = 2200, 1600
BOUND_MARGIN = 60
TILE = 80
PLAYER_SPEED = 240
PLAYER_SPRINT = 380
PLAYER_SIZE = 20
PLAYER_COLLISION_R = 18
DASH_SPEED = 720
DASH_DURATION = 0.22
DASH_COOLDOWN = 1.1
DASH_IFRAME = 0.25
ARROW_SPEED = 900
ARROW_LIFETIME = 1.8
ARROW_COOLDOWN = 0.26
SPAWN_MIN = 360
SPAWN_MAX = 740
SPAWN_COOLDOWN_MIN = 1.3
SPAWN_COOLDOWN_MAX = 2.4
DESPAWN_DIST = 1400
POINT_PER_HIT = 1
HEADSHOT_BONUS = {"Deer": 3, "Boar": 2, "Badger": 2, "Mole": 1}
DIFF_SCORE_MULT = {"Easy": 1.0, "Normal": 1.2, "Hard": 1.5}
ROUND_TIME = 120
WHITE = (255,255,255)
BLACK = (8,10,12)
GROUND1 = (52, 105, 75)
GROUND2 = (59, 115, 82)
SKY = (130, 170, 200)
DIFFICULTIES = {
    "Easy":   {"spawn_cd": 1.3, "max_alive": 12, "animal_spd": 0.90},
    "Normal": {"spawn_cd": 1.0, "max_alive": 18, "animal_spd": 1.00},
    "Hard":   {"spawn_cd": 0.7, "max_alive": 26, "animal_spd": 1.15},
}
