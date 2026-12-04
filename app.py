"""Cerrado Royale - battle royale 2D em Python (pygame).

Instalar:  pip install pygame
Rodar:     python cerrado_royale.py

Controles: WASD/setas movem, mouse mira, botão esquerdo atira, Esc sai.
"""
import math
import os
import random
import sys

import pygame

M = 2400
RAD = [1150, 800, 520, 300, 150, 30]
NAMES = ["Cangaço", "Tucano", "Jaguar", "Saci", "Boto", "Curupira", "Arara",
         "Capivara", "Onça", "Pirarucu", "Mandacaru", "Tatu", "Sucuri", "Lobo-guará"]
BEST_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cerrado_best.txt")


def rnd(a, b):
    return random.uniform(a, b)


def clamp(v, a, b):
    return a if v < a else b if v > b else v


class Ent:
    def __init__(self, x, y, bot, name, h):
        self.x, self.y, self.bot, self.n, self.h = x, y, bot, name, h
        self.hp, self.ammo, self.a, self.cd = 100.0, 30, rnd(0, 6.28), 0.0
        self.alive, self.k, self.tt = True, 0, 0.0
        self.tx, self.ty, self.mx, self.my = M / 2, M / 2, 0.0, 0.0
        c = pygame.Color(0)
        c.hsva = (h % 360, 55, 70, 100)
        self.color = (27, 79, 160) if not bot else (c.r, c.g, c.b)


class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((960, 640), pygame.RESIZABLE)
        pygame.display.set_caption("Cerrado Royale")
        self.clock = pygame.time.Clock()
        self.f_s = pygame.font.SysFont(None, 20)
        self.f_m = pygame.font.SysFont(None, 28)
        self.f_l = pygame.font.SysFont(None, 64)
        self.best = self.load_best()
        self.state = "menu"
        self.title, self.msg = "Cerrado Royale", "Pressione ENTER para jogar"
        self.new()

    # ---------- dados ----------
    def load_best(self):
        try:
            with open(BEST_FILE) as f:
                return int(f.read().strip())
        except Exception:
            return 0

    def save_best(self):
        try:
            with open(BEST_FILE, "w") as f:
                f.write(str(self.best))
        except Exception:
            pass

    def new(self):
        self.t = 0.0
        self.z = dict(cx=M / 2, cy=M / 2, r=1250.0, t=0.0, sh=False, ph=0)
        self.obs = [dict(x=rnd(60, M - 60), y=rnd(60, M - 60), r=rnd(18, 36),
                         k=0 if random.random() < .7 else 1) for _ in range(110)]
        self.ents = []
        for i in range(15):
            a, d = rnd(0, 6.28), math.sqrt(random.random()) * 1000
            self.ents.append(Ent(M / 2 + math.cos(a) * d, M / 2 + math.sin(a) * d,
                                 i > 0, "Você" if i == 0 else NAMES[i - 1], i * 47))
        self.cr = [dict(x=rnd(60, M - 60), y=rnd(60, M - 60), k=1 if i % 3 == 0 else 0)
                   for i in range(50)]
        self.bl = []
        self.p = self.ents[0]

    # ---------- lógica ----------
    def zone_update(self, dt):
        z = self.z
        if z["ph"] >= len(RAD):
            return
        z["t"] += dt
        if not z["sh"]:
            if z["t"] >= 20:
                z.update(sh=True, t=0.0, fx=z["cx"], fy=z["cy"], fr=z["r"], tr=RAD[z["ph"]])
                a, d = rnd(0, 6.28), rnd(0, max(0, z["r"] - z["tr"]) * .8)
                z["tx"], z["ty"] = z["cx"] + math.cos(a) * d, z["cy"] + math.sin(a) * d
        else:
            k = min(1.0, z["t"] / 14)
            z["cx"] = z["fx"] + (z["tx"] - z["fx"]) * k
            z["cy"] = z["fy"] + (z["ty"] - z["fy"]) * k
            z["r"] = z["fr"] + (z["tr"] - z["fr"]) * k
            if k >= 1:
                z["sh"], z["t"] = False, 0.0
                z["ph"] += 1

    def fire(self, e):
        if e.cd > 0 or e.ammo <= 0:
            return
        e.cd = .5 if e.bot else .2
        e.ammo -= 1
        a = e.a + (rnd(-.2, .2) if e.bot else rnd(-.03, .03))
        self.bl.append(dict(x=e.x + math.cos(a) * 20, y=e.y + math.sin(a) * 20,
                            vx=math.cos(a) * 720, vy=math.sin(a) * 720,
                            l=.75, o=e, d=12 if e.bot else 20))

    def ai(self, e, dt):
        t, bd = None, 360 * 360
        for o in self.ents:
            if o is e or not o.alive:
                continue
            d = (o.x - e.x) ** 2 + (o.y - e.y) ** 2
            if d < bd:
                bd, t = d, o
        z = self.z
        cx, cy, rr = (z["tx"], z["ty"], z["tr"]) if z["sh"] else (z["cx"], z["cy"], z["r"])
        e.tt -= dt
        if math.hypot(e.x - cx, e.y - cy) > rr - 90:
            gx, gy = cx, cy
        else:
            want = 1 if e.hp < 60 else (0 if e.ammo < 10 else -1)
            c, b2 = None, 600 * 600
            if want >= 0:
                for q in self.cr:
                    if q["k"] != want:
                        continue
                    d = (q["x"] - e.x) ** 2 + (q["y"] - e.y) ** 2
                    if d < b2:
                        b2, c = d, q
            if c:
                gx, gy = c["x"], c["y"]
            else:
                if e.tt <= 0:
                    e.tt = rnd(2, 4)
                    a, d = rnd(0, 6.28), rnd(80, 300)
                    e.tx = clamp(e.x + math.cos(a) * d, 60, M - 60)
                    e.ty = clamp(e.y + math.sin(a) * d, 60, M - 60)
                gx, gy = e.tx, e.ty
        mx, my = gx - e.x, gy - e.y
        m = math.hypot(mx, my) or 1
        mx, my = mx / m, my / m
        if t:
            ta = math.atan2(t.y - e.y, t.x - e.x)
            df = math.atan2(math.sin(ta - e.a), math.cos(ta - e.a))
            e.a += df * min(1.0, dt * 6)
            if abs(df) < .3:
                self.fire(e)
            s = math.sin(self.t * 1.5 + e.h)
            mx = mx * .5 + math.cos(ta + 1.57) * s * .6
            my = my * .5 + math.sin(ta + 1.57) * s * .6
        elif m > 20:
            e.a = math.atan2(my, mx)
        if m < 20 and not t:
            mx = my = 0
        e.mx, e.my = mx, my

    def kill(self, e, by):
        e.alive = False
        if by and by is not e:
            by.k += 1
        self.cr.append(dict(x=e.x, y=e.y, k=0))
        n = sum(1 for q in self.ents if q.alive)
        if e is self.p:
            self.finish(False, n + 1)
        elif n == 1 and self.p.alive:
            self.finish(True, 1)

    def finish(self, win, place):
        self.state = "over"
        if not self.best or place < self.best:
            self.best = place
            self.save_best()
        self.title = "Booyah! Você venceu" if win else f"Você ficou em #{place}"
        self.msg = f"Abates: {self.p.k}   Melhor colocação: #{self.best}   (ENTER para jogar de novo)"

    def step(self, dt):
        self.t += dt
        self.zone_update(dt)
        z = self.z
        keys = pygame.key.get_pressed()
        W, H = self.screen.get_size()
        for e in self.ents:
            if not e.alive:
                continue
            e.cd -= dt
            if not e.bot:
                mx = (keys[pygame.K_d] or keys[pygame.K_RIGHT]) - (keys[pygame.K_a] or keys[pygame.K_LEFT])
                my = (keys[pygame.K_s] or keys[pygame.K_DOWN]) - (keys[pygame.K_w] or keys[pygame.K_UP])
                m = math.hypot(mx, my)
                if m > 1:
                    mx, my = mx / m, my / m
                px, py = pygame.mouse.get_pos()
                e.a = math.atan2(py - H / 2, px - W / 2)
                if pygame.mouse.get_pressed()[0]:
                    self.fire(e)
            else:
                self.ai(e, dt)
                mx, my = e.mx, e.my
            sp = 140 if e.bot else 190
            e.x += mx * sp * dt
            e.y += my * sp * dt
            for o in self.obs:
                dx, dy = e.x - o["x"], e.y - o["y"]
                d, mm = math.hypot(dx, dy), o["r"] + 14
                if 0 < d < mm:
                    e.x, e.y = o["x"] + dx / d * mm, o["y"] + dy / d * mm
            e.x, e.y = clamp(e.x, 14, M - 14), clamp(e.y, 14, M - 14)
            if math.hypot(e.x - z["cx"], e.y - z["cy"]) > z["r"]:
                e.hp -= 6 * dt
                if e.hp <= 0:
                    self.kill(e, None)
                    continue
            for q in self.cr[:]:
                if math.hypot(q["x"] - e.x, q["y"] - e.y) < 26:
                    if q["k"]:
                        e.hp = min(100, e.hp + 35)
                    else:
                        e.ammo = min(90, e.ammo + 20)
                    self.cr.remove(q)
        for b in self.bl[:]:
            b["x"] += b["vx"] * dt
            b["y"] += b["vy"] * dt
            b["l"] -= dt
            dead = b["l"] <= 0
            if not dead:
                dead = any(math.hypot(b["x"] - o["x"], b["y"] - o["y"]) < o["r"] for o in self.obs)
            if not dead:
                for e in self.ents:
                    if not e.alive or e is b["o"]:
                        continue
                    if math.hypot(b["x"] - e.x, b["y"] - e.y) < 16:
                        e.hp -= b["d"]
                        dead = True
                        if e.hp <= 0:
                            self.kill(e, b["o"])
                        break
            if dead:
                self.bl.remove(b)

    # ---------- desenho ----------
    def text(self, s, font, color, pos, center=False):
        img = font.render(s, True, color)
        r = img.get_rect()
        if center:
            r.center = pos
        else:
            r.topleft = pos
        self.screen.blit(img, r)

    def draw(self):
        sc, p, z = self.screen, self.p, self.z
        W, H = sc.get_size()
        ox, oy = W / 2 - p.x, H / 2 - p.y
        P = lambda x, y: (int(x + ox), int(y + oy))
        sc.fill((23, 61, 42))
        pygame.draw.rect(sc, (58, 122, 71), (ox, oy, M, M))
        for i in range(0, M + 1, 120):
            pygame.draw.line(sc, (66, 130, 79), P(i, 0), P(i, M))
            pygame.draw.line(sc, (66, 130, 79), P(0, i), P(M, i))
        for o in self.obs:
            c1, c2 = ((125, 130, 119), (163, 168, 155)) if o["k"] else ((29, 90, 50), (47, 138, 76))
            pygame.draw.circle(sc, c1, P(o["x"], o["y"]), int(o["r"]))
            pygame.draw.circle(sc, c2, P(o["x"] - o["r"] * .2, o["y"] - o["r"] * .2), int(o["r"] * .55))
        for q in self.cr:
            x, y = P(q["x"], q["y"])
            pygame.draw.rect(sc, (46, 204, 113) if q["k"] else (245, 197, 24), (x - 9, y - 9, 18, 18))
            pygame.draw.rect(sc, (18, 38, 29), (x - 9, y - 9, 18, 18), 2)
            if q["k"]:
                pygame.draw.rect(sc, (255, 255, 255), (x - 1, y - 6, 3, 12))
                pygame.draw.rect(sc, (255, 255, 255), (x - 6, y - 1, 12, 3))
        for b in self.bl:
            pygame.draw.line(sc, (255, 226, 122), P(b["x"], b["y"]),
                             P(b["x"] - b["vx"] * .03, b["y"] - b["vy"] * .03), 3)
        for e in self.ents:
            if not e.alive:
                continue
            x, y = P(e.x, e.y)
            pygame.draw.line(sc, (34, 34, 34), (x, y),
                             (x + math.cos(e.a) * 24, y + math.sin(e.a) * 24), 6)
            pygame.draw.circle(sc, e.color, (x, y), 14)
            pygame.draw.circle(sc, (18, 38, 29) if e.bot else (245, 197, 24), (x, y), 14, 3)
            self.text(e.n, self.f_s, (255, 255, 255), (x, y - 28), True)
            if e.bot:
                pygame.draw.rect(sc, (20, 20, 20), (x - 16, y - 22, 32, 4))
                pygame.draw.rect(sc, (231, 76, 60), (x - 16, y - 22, 32 * max(0, e.hp) / 100, 4))
        ov = pygame.Surface((W, H), pygame.SRCALPHA)
        ov.fill((210, 30, 40, 80))
        zx, zy = P(z["cx"], z["cy"])
        pygame.draw.circle(ov, (0, 0, 0, 0), (zx, zy), max(1, int(z["r"])))
        sc.blit(ov, (0, 0))
        pygame.draw.circle(sc, (255, 255, 255), (zx, zy), max(1, int(z["r"])), 4)
        if z["sh"]:
            pygame.draw.circle(sc, (245, 197, 24), P(z["tx"], z["ty"]), int(z["tr"]), 2)
        # HUD
        alive = sum(1 for q in self.ents if q.alive)
        self.text(f"Vivos: {alive}   Abates: {p.k}", self.f_m, (255, 255, 255), (14, 12))
        if z["ph"] >= len(RAD):
            zt = "Zona final"
        elif z["sh"]:
            zt = "Zona fechando!"
        else:
            zt = f"Zona fecha em {math.ceil(20 - z['t'])}s"
        self.text(zt, self.f_m, (255, 255, 255), (W / 2, 24), True)
        pygame.draw.rect(sc, (20, 20, 20), (14, H - 44, 180, 16))
        pygame.draw.rect(sc, (46, 204, 113) if p.hp > 35 else (231, 76, 60),
                         (14, H - 44, 180 * max(0, p.hp) / 100, 16))
        self.text(f"Munição: {p.ammo}", self.f_m, (255, 255, 255), (14, H - 30))
        ms, k = 96, 96 / M
        mx0, my0 = W - ms - 12, 44
        pygame.draw.rect(sc, (10, 35, 22), (mx0, my0, ms, ms))
        pygame.draw.circle(sc, (255, 255, 255), (int(mx0 + z["cx"] * k), int(my0 + z["cy"] * k)),
                           max(1, int(z["r"] * k)), 1)
        pygame.draw.circle(sc, (245, 197, 24), (int(mx0 + p.x * k), int(my0 + p.y * k)), 3)
        if self.state != "play":
            shade = pygame.Surface((W, H), pygame.SRCALPHA)
            shade.fill((10, 30, 20, 150))
            sc.blit(shade, (0, 0))
            self.text(self.title, self.f_l, (245, 197, 24), (W / 2, H / 2 - 40), True)
            self.text(self.msg, self.f_m, (255, 255, 255), (W / 2, H / 2 + 10), True)
            if self.state == "menu":
                self.text("WASD move  |  mouse mira  |  clique atira  |  Esc sai",
                          self.f_s, (220, 230, 220), (W / 2, H / 2 + 50), True)

    def run(self):
        while True:
            dt = min(.05, self.clock.tick(60) / 1000)
            for ev in pygame.event.get():
                if ev.type == pygame.QUIT or (ev.type == pygame.KEYDOWN and ev.key == pygame.K_ESCAPE):
                    pygame.quit()
                    sys.exit()
                if ev.type == pygame.KEYDOWN and ev.key in (pygame.K_RETURN, pygame.K_SPACE) \
                        and self.state != "play":
                    self.new()
                    self.state = "play"
            if self.state == "play":
                self.step(dt)
            self.draw()
            pygame.display.flip()


if __name__ == "__main__":
    Game().run()