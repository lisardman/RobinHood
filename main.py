# main.py (v13)
import sys, math, random, os, json, time
import pygame as pg
from settings import *
from entities import Player, Arrow, Spawner
from ui import Crosshair, Hitmarker, draw_dash_meter
STATE_INTRO, STATE_MENU, STATE_GAME, STATE_PAUSE, STATE_GAMEOVER = 5,0,1,2,3
SAVE_FILE = "save.json"
def find_music_file():
    for p in (os.path.join("assets","music","intro.flac"), os.path.join("assets","music","intro.wav")):
        if os.path.exists(p): return p
    return None
class Game:
    def __init__(self):
        pg.init(); pg.display.set_caption("Robin Hood - Pygame")
        self.screen = pg.display.set_mode((WIDTH, HEIGHT)); self.clock = pg.time.Clock()
        self.font = pg.font.SysFont("consolas", 26); self.bigfont = pg.font.SysFont("georgia", 58, bold=True)
        self.smallfont = pg.font.SysFont("consolas", 20)
        self.sounds = {}; self.audio_ok=False; self.music_ok=False; self.load_audio()
        self.highscores=[]; self.load_save()
        self.diff_names = list(DIFFICULTIES.keys()); self.diff_index = self.diff_names.index("Normal") if "Normal" in self.diff_names else 0
        self.diff = DIFFICULTIES[self.diff_names[self.diff_index]]
        self.reset_world(); self.make_bg(); self.make_mask()
        self.intro_time = 0.0; self.intro_len = 4.5; self.state = STATE_INTRO
        if self.music_ok:
            m = find_music_file()
            if m:
                try: pg.mixer.music.load(m); pg.mixer.music.set_volume(0.4); pg.mixer.music.play(-1)
                except Exception as e: print("Music failed:", e)
    def load_save(self):
        try:
            if os.path.exists(SAVE_FILE):
                with open(SAVE_FILE,"r",encoding="utf-8") as f: self.highscores = json.load(f).get("highscores", [])
        except Exception as e: print("Could not load save:", e); self.highscores=[]
    def save_save(self):
        try:
            with open(SAVE_FILE,"w",encoding="utf-8") as f: json.dump({"highscores": self.highscores}, f)
        except Exception as e: print("Could not save:", e)
    def load_audio(self):
        try:
            pg.mixer.init(); base = os.path.join("assets","sfx")
            def load(name):
                p = os.path.join(base, name)
                if os.path.exists(p): self.sounds[name.split(".")[0]] = pg.mixer.Sound(p)
            for nm in ["ui_select.wav","shoot.wav","step.wav","hit.wav","death.wav"]: load(nm)
            self.audio_ok=True; self.music_ok=True
        except Exception as e: print("Audio disabled:", e); self.audio_ok=False; self.music_ok=False
    def play_sound(self,key):
        if not self.audio_ok: return
        s=self.sounds.get(key); 
        if s: s.set_volume(0.6 if key!="step" else 0.25); s.play()
    def set_difficulty(self, idx):
        self.diff_index = idx % len(self.diff_names); self.diff = DIFFICULTIES[self.diff_names[self.diff_index]]
    def reset_world(self):
        self.player = Player(pg.Vector2(0,0)); self.arrows = []; self.animals = []; self.spawner = Spawner()
        self.crosshair = Crosshair(); self.hitmarker = Hitmarker(); self.score = 0; self.fx = []; self.time_left = ROUND_TIME; self.float_texts = []
    def add_score(self, base_points, headshot=False, at_pos=None):
        mult = DIFF_SCORE_MULT.get(self.diff_names[self.diff_index], 1.0); pts = int(round(base_points * mult)); self.score += pts
        if at_pos is not None:
            txt = f"+{pts}" if not headshot else f"HEAD! +{pts}"; col = (255,255,140) if headshot else (200,255,200)
            self.spawn_float_text(at_pos, txt, col)
    def push_highscore(self):
        self.highscores.append({"score": int(self.score), "when": int(time.time()), "difficulty": self.diff_names[self.diff_index]})
        self.highscores = sorted(self.highscores, key=lambda e: e["score"], reverse=True)[:10]; self.save_save()
    def spawn_float_text(self, world_pos, text, color): self.float_texts.append([pg.Vector2(world_pos), pg.Vector2(0,-40), 0.9, text, color])
    def hitmarker_flash(self, headshot): self.hitmarker.flash(headshot)
    def spawn_hit_fx(self, pos): self.fx.append([pg.Vector2(pos), 0.2])
    def distance_from_player(self, pos): return (pos - self.player.pos).length()
    def cam(self, world_pos):
        cx,cy = WIDTH//2, HEIGHT//2; rel = world_pos - self.player.pos; return pg.Vector2(cx+rel.x, cy+rel.y)
    def run(self):
        running=True
        while running:
            dt = self.clock.tick(FPS)/1000.0
            if self.state==STATE_INTRO: running=self.loop_intro(dt)
            elif self.state==STATE_MENU: running=self.loop_menu(dt)
            elif self.state==STATE_GAME: running=self.loop_game(dt)
            elif self.state==STATE_PAUSE: running=self.loop_pause(dt)
            elif self.state==STATE_GAMEOVER: running=self.loop_gameover(dt)
        self.save_save(); pg.quit(); sys.exit()
    def loop_intro(self, dt):
        for e in pg.event.get():
            if e.type==pg.QUIT: return False
            if e.type==pg.KEYDOWN or e.type==pg.MOUSEBUTTONDOWN: self.state = STATE_MENU
        self.intro_time += dt
        if self.intro_time >= self.intro_len: self.state = STATE_MENU
        self.draw_intro(); return True
    def loop_menu(self, dt):
        for e in pg.event.get():
            if e.type==pg.QUIT: return False
            if e.type==pg.KEYDOWN:
                if e.key in (pg.K_RETURN, pg.K_SPACE):
                    self.play_sound("ui_select"); self.reset_world(); self.state=STATE_GAME
                    try: pg.mixer.music.fadeout(800)
                    except: pass
                elif e.key==pg.K_ESCAPE: return False
                elif e.key in (pg.K_LEFT, pg.K_a): self.play_sound("ui_select"); self.set_difficulty(self.diff_index-1)
                elif e.key in (pg.K_RIGHT, pg.K_d): self.play_sound("ui_select"); self.set_difficulty(self.diff_index+1)
        self.draw_menu(); return True
    def loop_pause(self, dt):
        for e in pg.event.get():
            if e.type==pg.QUIT: return False
            if e.type==pg.KEYDOWN:
                if e.key in (pg.K_p, pg.K_ESCAPE): self.play_sound("ui_select"); self.state=STATE_GAME
                elif e.key==pg.K_RETURN: self.play_sound("ui_select"); self.reset_world(); self.state=STATE_GAME
        self.draw_pause(); return True
    def loop_game(self, dt):
        for e in pg.event.get():
            if e.type==pg.QUIT: return False
            elif e.type==pg.KEYDOWN and e.key in (pg.K_p, pg.K_ESCAPE): self.play_sound("ui_select"); self.state=STATE_PAUSE
            elif e.type==pg.MOUSEBUTTONDOWN and e.button==1:
                if self.player.can_shoot():
                    mx,my = pg.mouse.get_pos()
                    mouse_world = self.player.pos + pg.Vector2(mx-WIDTH//2, my-HEIGHT//2)
                    dirv = (mouse_world - self.player.pos)
                    if dirv.length_squared()>0.001:
                        self.arrows.append(Arrow(self.player.pos + dirv.normalize()*22, dirv))
                        self.player.shot_fired(); self.play_sound("shoot")
        keys = pg.key.get_pressed()
        self.player.update(dt, keys, self); self.player.tick(dt)
        mx,my = pg.mouse.get_pos(); mouse_world = self.player.pos + pg.Vector2(mx-WIDTH//2, my-HEIGHT//2)
        self.player.face_mouse(mouse_world)
        for a in self.arrows: a.update(dt, self.animals, self)
        self.arrows = [a for a in self.arrows if not a.dead]
        for an in self.animals: an.update(dt, self)
        self.spawner.update(dt, self)
        for f in self.fx: f[1]-=dt
        self.fx = [f for f in self.fx if f[1]>0]
        for ft in self.float_texts:
            ft[0] += ft[1]*dt; ft[2] -= dt; ft[1].y -= 10*dt
        self.float_texts = [ft for ft in self.float_texts if ft[2] > 0]
        if self.player.iframe <= 0:
            for an in self.animals:
                if an.dead: continue
                if (self.player.pos - an.pos).length() <= (self.player.collision_r + an.body_r*0.7):
                    self.push_highscore(); self.state = STATE_GAMEOVER; break
        self.time_left -= dt
        if self.time_left<=0: self.time_left=0; self.push_highscore(); self.state=STATE_GAMEOVER
        self.draw_game(); return True
    def loop_gameover(self, dt):
        for e in pg.event.get():
            if e.type==pg.QUIT: return False
            if e.type==pg.KEYDOWN:
                if e.key in (pg.K_RETURN, pg.K_SPACE): self.play_sound("ui_select"); self.reset_world(); self.state=STATE_GAME
                elif e.key==pg.K_ESCAPE): self.play_sound("ui_select"); self.state=STATE_MENU
        self.draw_gameover(); return True
    def make_bg(self):
        self.tile = pg.Surface((TILE, TILE)); self.tile.fill(GROUND1); pg.draw.rect(self.tile, GROUND2, (0,0,TILE,TILE), 2)
        self.tree_dark = pg.image.load("assets/sprites/tree_dark.png").convert_alpha()
        self.tree_light = pg.image.load("assets/sprites/tree_light.png").convert_alpha()
    def make_mask(self):
        self.mask = pg.Surface((WIDTH, HEIGHT), pg.SRCALPHA); self.mask.fill((0,0,0,220))
        self.mask_cut = pg.Surface((WIDTH, HEIGHT), pg.SRCALPHA); self.mask_enabled = True
    def draw_bg(self):
        self.screen.fill((8,10,12))
        half_w, half_h = ARENA_W//2, ARENA_H//2
        tl = self.cam(pg.Vector2(-half_w, -half_h)); br = self.cam(pg.Vector2(half_w, half_h))
        rect = pg.Rect(int(tl.x), int(tl.y), int(br.x - tl.x), int(br.y - tl.y))
        prev_clip = self.screen.get_clip(); self.screen.set_clip(rect)
        ox = int(-self.player.pos.x) % TILE; oy = int(-self.player.pos.y) % TILE
        for x in range(-TILE, WIDTH+TILE, TILE):
            for y in range(-TILE, HEIGHT+TILE, TILE):
                self.screen.blit(self.tile, (x+ox, y+oy))
        self.screen.set_clip(prev_clip); pg.draw.rect(self.screen, (90,60,30), rect, 6)
        if self.mask_enabled:
            self.mask_cut.fill((0,0,0,0)); self.mask_cut.blit(self.mask, (0,0))
            pg.draw.rect(self.mask_cut, (0,0,0,0), rect); self.screen.blit(self.mask_cut, (0,0))
    def draw_minimap(self):
        map_w, map_h = 220, 160; margin = 16
        rect = pg.Rect(WIDTH - map_w - margin, margin, map_w, map_h)
        pg.draw.rect(self.screen, (20,30,25), rect); pg.draw.rect(self.screen, (60,90,70), rect, 2)
        def to_map(pos):
            x = (pos.x + ARENA_W/2) / ARENA_W; y = (pos.y + ARENA_H/2) / ARENA_H
            return pg.Vector2(rect.left + x*map_w, rect.top + y*map_h)
        for an in self.animals:
            if an.dead: continue
            p = to_map(an.pos); pg.draw.circle(self.screen, (220,70,70), (int(p.x), int(p.y)), 3)
        pp = to_map(self.player.pos); pg.draw.circle(self.screen, (240,240,240), (int(pp.x), int(pp.y)), 4)
    def draw_hud(self):
        txt = self.font.render(f"Score: {self.score}", True, (255,255,255)); self.screen.blit(txt, (18,16))
        t = int(self.time_left + 0.999); tm = self.bigfont.render(f"{t:>3}", True, (255,255,220))
        self.screen.blit(tm, (WIDTH//2 - tm.get_width()//2, 12))
        ready01 = 1.0 - max(0.0, self.player.dash_cd)/max(0.0001, 1.1)
        draw_dash_meter(self.screen, WIDTH//2 - 100, HEIGHT - 36, 200, 12, ready01)
    def draw_menu(self):
        self.screen.fill((8,10,12))
        title = self.bigfont.render("Robin Hood", True, (255,255,255))
        sub = self.font.render("Timed Mode: 120s  |  Dash: Space", True, (255,255,160))
        tip = self.font.render("ENTER: Start  |  ESC: Quit  |  ←/→: Difficulty", True, (230,230,230))
        diff_name = self.diff_names[self.diff_index]; from settings import DIFF_SCORE_MULT
        diff_txt = self.font.render(f"Difficulty: < {diff_name} >  (score x{DIFF_SCORE_MULT.get(diff_name,1.0)})", True, (255,255,160))
        self.screen.blit(title, (WIDTH//2 - title.get_width()//2, HEIGHT//2 - 160))
        self.screen.blit(sub, (WIDTH//2 - sub.get_width()//2, HEIGHT//2 - 100))
        self.screen.blit(tip, (WIDTH//2 - tip.get_width()//2, HEIGHT//2 - 40))
        self.screen.blit(diff_txt, (WIDTH//2 - diff_txt.get_width()//2, HEIGHT//2 + 20))
        pg.display.flip()
    def draw_pause(self):
        self.draw_game(background_only=True)
        overlay = pg.Surface((WIDTH, HEIGHT), pg.SRCALPHA); overlay.fill((0,0,0,140)); self.screen.blit(overlay, (0,0))
        title = self.bigfont.render("Paused", True, (255,255,255))
        sub = self.font.render("P/ESC: Resume  |  ENTER: Restart", True, (230,230,230))
        self.screen.blit(title, (WIDTH//2 - title.get_width()//2, HEIGHT//2 - 80))
        self.screen.blit(sub, (WIDTH//2 - sub.get_width()//2, HEIGHT//2 + 10)); pg.display.flip()
    def draw_game(self, background_only=False):
        self.draw_bg()
        if not background_only:
            for an in self.animals: an.draw(self.screen, self.cam)
            for a in self.arrows: a.draw(self.screen, self.cam)
            self.player.draw(self.screen, self.cam)
            for pos, tl in self.fx:
                s = max(2, int(18 * (tl/0.2))); center = self.cam(pg.Vector2(pos))
                pg.draw.circle(self.screen, (255,255,255), (int(center.x),int(center.y)), s, 2)
            self.draw_hud(); self.draw_minimap(); self.hitmarker.draw(self.screen); self.crosshair.draw(self.screen)
        pg.display.flip()
    def draw_gameover(self):
        self.draw_game(background_only=True)
        overlay = pg.Surface((WIDTH, HEIGHT), pg.SRCALPHA); overlay.fill((0,0,0,200)); self.screen.blit(overlay, (0,0))
        title = self.bigfont.render("Game Over", True, (255,255,255))
        score_txt = self.font.render(f"Your Score: {self.score}", True, (255,255,220))
        self.screen.blit(title, (WIDTH//2 - title.get_width()//2, 80))
        self.screen.blit(score_txt, (WIDTH//2 - score_txt.get_width()//2, 160))
        y = 220; header = self.font.render("Highscores (Top 10)", True, (200,255,200))
        self.screen.blit(header, (WIDTH//2 - header.get_width()//2, y)); y+=40
        if not self.highscores:
            none = self.smallfont.render("No scores yet.", True, (220,220,220))
            self.screen.blit(none, (WIDTH//2 - none.get_width()//2, y))
        else:
            for i, e in enumerate(self.highscores):
                when = time.strftime("%Y-%m-%d", time.localtime(e["when"]))
                line = self.smallfont.render(f"{i+1:2d}. {e['score']:4d}  [{e['difficulty']}]  {when}", True, (230,230,230))
                self.screen.blit(line, (WIDTH//2 - line.get_width()//2, y)); y+=26
        tip = self.font.render("ENTER: Restart  |  ESC: Menu", True, (220,220,220))
        self.screen.blit(tip, (WIDTH//2 - tip.get_width()//2, HEIGHT - 80)); pg.display.flip()
    def draw_intro(self):
        t = self.intro_time; L = self.intro_len; self.screen.fill((8,10,12))
        base_y = HEIGHT//2 + 80
        for x in range(-80, WIDTH+80, 160): self.screen.blit(self.tree_dark, (x, base_y-180))
        offset = int(20*math.sin(t*1.5))
        for x in range(-120, WIDTH+120, 200): self.screen.blit(self.tree_light, (x+offset, base_y-140))
        shade = max(0, min(120, int(120*(t/L)))) ; ground = pg.Surface((WIDTH, HEIGHT//2), pg.SRCALPHA)
        ground.fill((30+shade,50+shade,30+shade,255)); self.screen.blit(ground, (0, HEIGHT//2))
        start_x = -120; end_x = WIDTH//2 - 180; x = int(start_x + (end_x - start_x) * min(1.0, t/L)); y = HEIGHT//2 + 40
        if L - t < 1.2:
            frame = pg.image.load("assets/sprites/intro_robin_aim.png").convert_alpha()
        else:
            frame = pg.image.load(f"assets/sprites/intro_robin_walk_{int(t*8)%4}.png").convert_alpha()
        pg.draw.ellipse(self.screen, (0,0,0,100), (x-18, y+16, 60, 16)); self.screen.blit(frame, (x, y-40))
        alpha = int(255 * min(1.0, t / 1.2)); title = self.bigfont.render("Robin Hood", True, (255,255,255))
        title_surf = title.copy(); title_surf.set_alpha(alpha); self.screen.blit(title_surf, (WIDTH//2 - title.get_width()//2, 120))
        tip = self.font.render("Press any key to skip", True, (230,230,230)); tip_s = tip.copy(); tip_s.set_alpha(max(0, int(255 * (t/L))))
        self.screen.blit(tip_s, (WIDTH//2 - tip.get_width()//2, HEIGHT - 80)); pg.display.flip()
if __name__ == "__main__":
    Game().run()
