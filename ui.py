# ui.py (v13)
import pygame as pg
from settings import *
class Crosshair:
    def __init__(self):
        self.color = WHITE; self.radius = 6
    def set_on_target(self, on_target): self.color = (60,220,100) if on_target else WHITE
    def draw(self, surf):
        mx, my = pg.mouse.get_pos()
        pg.draw.circle(surf, self.color, (mx,my), self.radius, 2)
        pg.draw.line(surf, self.color, (mx-10,my), (mx-3,my), 2)
        pg.draw.line(surf, self.color, (mx+3,my), (mx+10,my), 2)
        pg.draw.line(surf, self.color, (mx,my-10), (mx,my-3), 2)
        pg.draw.line(surf, self.color, (mx,my+3), (mx,my+10), 2)
class Hitmarker:
    def __init__(self): self.t = 0.0; self.extra = 0.08
    def flash(self, headshot=False): self.t = 0.12 + (self.extra if headshot else 0.0)
    def draw(self, surf):
        if self.t <= 0: return
        self.t -= 1/60.0; mx, my = pg.mouse.get_pos()
        a = max(0, min(255, int(255 * (self.t / (0.12 + self.extra)))))
        s = pg.Surface((16,16), pg.SRCALPHA)
        pg.draw.line(s, (255,255,255,a), (0,0), (16,16), 3)
        pg.draw.line(s, (255,255,255,a), (16,0), (0,16), 3)
        surf.blit(s, (mx-8,my-8))
def draw_dash_meter(surf, x, y, w, h, ready01):
    pg.draw.rect(surf, (30,30,30), (x, y, w, h))
    pg.draw.rect(surf, (200,200,200), (x, y, int(w*ready01), h))
    pg.draw.rect(surf, (255,255,255), (x, y, w, h), 2)
