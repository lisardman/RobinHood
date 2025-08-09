# entities.py (v13)
import math, random
import pygame as pg
from settings import *
SPRITES = {}
def load_sprite(path):
    if path in SPRITES: return SPRITES[path]
    img = pg.image.load(path).convert_alpha(); SPRITES[path] = img; return img
def vec2(x, y=None):
    if y is None: return pg.math.Vector2(x)
    return pg.math.Vector2(x, y)
ANIMAL_STATS = {
    "Deer":   {"spd": 120, "hp": 3, "body": 22, "head": 12},
    "Boar":   {"spd": 95,  "hp": 3, "body": 24, "head": 12},
    "Badger": {"spd": 80,  "hp": 2, "body": 20, "head": 10},
    "Mole":   {"spd": 65,  "hp": 1, "body": 18, "head": 9 },
}
KINDS = list(ANIMAL_STATS.keys())
class AnimSprite:
    def __init__(self, paths, fps=8):
        self.frames = [load_sprite(p) for p in paths]
        self.fps = fps; self.t = 0.0; self.i = 0
    def update(self, dt, moving=True, speed_factor=1.0):
        if not moving: return
        fps = self.fps * max(0.5, min(2.0, speed_factor))
        self.t += dt
        if self.t >= 1/max(1e-6,fps):
            self.t -= 1/max(1e-6,fps); self.i = (self.i + 1) % len(self.frames)
    def get(self): return self.frames[self.i]
class Player:
    def __init__(self, pos):
        self.pos = vec2(pos); self.vel = vec2(0,0)
        self.angle = 0; self.cooldown = 0.0; self.step_timer = 0.0
        self.collision_r = PLAYER_COLLISION_R
        self.dash_time = 0.0; self.dash_cd = 0.0; self.iframe = 0.0
        paths = [f"assets/sprites/player_robin_{i}.png" for i in range(4)]
        self.anim = AnimSprite(paths, fps=8)
    def start_dash(self):
        if self.dash_cd <= 0.0 and self.dash_time <= 0.0:
            self.dash_time = 0.22; self.dash_cd = 1.1; self.iframe = max(self.iframe, 0.25)
    def update(self, dt, keys, game=None):
        if keys[pg.K_SPACE]: self.start_dash()
        spd = 380 if keys[pg.K_LSHIFT] else 240
        move = vec2(0,0); move.x = (keys[pg.K_d]-keys[pg.K_a]); move.y = (keys[pg.K_s]-keys[pg.K_w])
        moving = move.length_squared()>0
        if self.dash_time > 0:
            dirv = pg.Vector2(1,0).rotate(self.angle); self.vel = dirv * 720; self.dash_time -= dt
        else:
            if moving: move = move.normalize()*spd; self.vel = move
        if self.dash_cd > 0: self.dash_cd -= dt
        if self.iframe > 0: self.iframe -= dt
        self.pos += self.vel*dt
        half_w, half_h = ARENA_W/2, ARENA_H/2
        self.pos.x = max(-half_w+BOUND_MARGIN, min(half_w-BOUND_MARGIN, self.pos.x))
        self.pos.y = max(-half_h+BOUND_MARGIN, min(half_h-BOUND_MARGIN, self.pos.y))
        speed = self.vel.length()
        if speed > 10 and self.dash_time<=0:
            self.step_timer -= dt; interval = 0.45 * (240 / max(240, speed))
            if self.step_timer <= 0 and game is not None:
                game.play_sound("step"); self.step_timer = interval
        else: self.step_timer = 0
        self.anim.update(dt, moving=(speed>10), speed_factor=1.0 + (1.0 if self.dash_time>0 else 0.0))
    def face_mouse(self, mouse_world):
        d = mouse_world - self.pos
        if d.length_squared()>0.001: self.angle = math.degrees(math.atan2(d.y, d.x))
    def can_shoot(self): return self.cooldown<=0 and self.dash_time<=0
    def shot_fired(self): self.cooldown = 0.26
    def tick(self, dt): 
        if self.cooldown>0: self.cooldown -= dt
    def draw(self, surf, cam):
        p = cam(self.pos); frame = self.anim.get()
        rot = pg.transform.rotate(frame, -self.angle); rect = rot.get_rect(center=(int(p.x), int(p.y)))
        surf.blit(rot, rect)
class Arrow:
    def __init__(self, pos, dir_vec):
        self.pos = vec2(pos); self.vel = vec2(dir_vec).normalize()*900
        self.life = 1.8; self.dead = False; self.sprite = load_sprite("assets/sprites/arrow.png")
    def update(self, dt, animals, game):
        if self.dead: return
        self.pos += self.vel*dt; self.life -= dt
        if self.life<=0: self.dead = True; return
        for a in animals:
            if a.dead: continue
            if (self.pos - a.pos).length_squared() <= (a.body_r * a.body_r):
                head_center = a.head_center(); head_r2 = a.head_r**2
                headshot = (self.pos - head_center).length_squared() <= head_r2
                base_points = 1 + ({'Deer':3,'Boar':2,'Badger':2,'Mole':1}[a.kind] if headshot else 0)
                a.take_hit(2 if headshot else 1, game)
                game.add_score(base_points, headshot=headshot, at_pos=self.pos)
                game.hitmarker_flash(headshot); game.play_sound("hit"); self.dead = True; break
    def draw(self, surf, cam):
        if self.dead: return
        p = cam(self.pos); ang = -math.degrees(math.atan2(self.vel.y, self.vel.x))
        rot = pg.transform.rotate(self.sprite, ang); rect = rot.get_rect(center=(int(p.x), int(p.y)))
        surf.blit(rot, rect)
class Animal:
    def __init__(self, kind, pos, game):
        st = {'Deer':(120,3,22,12),'Boar':(95,3,24,12),'Badger':(80,2,20,10),'Mole':(65,1,18,9)}[kind]
        self.kind = kind; self.pos = vec2(pos)
        self.base_spd = st[0] * game.diff["animal_spd"]; self.spd = self.base_spd
        self.max_hp = st[1]; self.hp = st[1]; self.body_r = st[2]; self.head_r = st[3]
        self.dead = False; self.dir = vec2(1,0).rotate(random.uniform(0,360)); self.target = self.random_target()
        self.chase_timer = 0.0; paths = [f"assets/sprites/{kind.lower()}_{i}.png" for i in range(4)]
        self.anim = AnimSprite(paths, fps=8)
    def random_target(self):
        ang = random.uniform(0, math.tau); dist = random.uniform(80, 260)
        dest = self.pos + vec2(math.cos(ang), math.sin(ang)) * dist
        half_w, half_h = ARENA_W/2-BOUND_MARGIN, ARENA_H/2-BOUND_MARGIN
        dest.x = max(-half_w, min(half_w, dest.x)); dest.y = max(-half_h, min(half_h, dest.y)); return dest
    def head_center(self):
        forward = self.dir.normalize() if self.dir.length_squared()>0 else vec2(1,0)
        return self.pos + forward * (self.body_r * 0.9)
    def update(self, dt, game):
        if self.dead: return
        self.anim.update(dt, moving=True, speed_factor=self.spd/self.base_spd)
        if self.chase_timer > 0:
            self.chase_timer -= dt; self.target = game.player.pos
        else:
            to = self.target - self.pos
            if to.length() < 10: self.target = self.random_target()
        to = self.target - self.pos; d = to.length()
        if d > 0.001: self.dir = to / d; self.pos += self.dir * self.spd * dt
        half_w, half_h = ARENA_W/2-BOUND_MARGIN, ARENA_H/2-BOUND_MARGIN
        self.pos.x = max(-half_w, min(half_w, self.pos.x)); self.pos.y = max(-half_h, min(half_h, self.pos.y))
    def take_hit(self, dmg, game):
        if self.dead: return
        self.hp -= dmg; game.spawn_hit_fx(self.pos)
        if self.hp <= 0: self.dead = True; game.play_sound("death")
        else:
            if self.max_hp > 1:
                self.spd *= 1.10; self.chase_timer = max(self.chase_timer, 4.0); self.target = game.player.pos
    def draw(self, surf, cam):
        if self.dead: return
        p = cam(self.pos); ang = -math.degrees(math.atan2(self.dir.y, self.dir.x))
        rot = pg.transform.rotate(self.anim.get(), ang); rect = rot.get_rect(center=(int(p.x), int(p.y)))
        surf.blit(rot, rect)
class Spawner:
    def __init__(self): self.timer = 0.0
    def update(self, dt, game):
        self.timer -= dt
        game.animals = [a for a in game.animals if not (a.dead and game.distance_from_player(a.pos) > 60)]
        game.animals = [a for a in game.animals if game.distance_from_player(a.pos) < DESPAWN_DIST]
        if len(game.animals) >= game.diff["max_alive"]: return
        if self.timer > 0: return
        for _ in range(20):
            ang = random.uniform(0, math.tau); r = random.uniform(SPAWN_MIN, SPAWN_MAX)
            pos = game.player.pos + vec2(math.cos(ang), math.sin(ang)) * r
            half_w, half_h = ARENA_W/2-BOUND_MARGIN, ARENA_H/2-BOUND_MARGIN
            pos.x = max(-half_w, min(half_w, pos.x)); pos.y = max(-half_h, min(half_h, pos.y))
            kind = random.choice(list(ANIMAL_STATS.keys())); game.animals.append(Animal(kind, pos, game)); break
        cd_min = SPAWN_COOLDOWN_MIN * game.diff["spawn_cd"]; cd_max = SPAWN_COOLDOWN_MAX * game.diff["spawn_cd"]
        self.timer = random.uniform(cd_min, cd_max)
