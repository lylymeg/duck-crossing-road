import pygame
import random
import math
import sys

pygame.init()

WIDTH, HEIGHT = 950, 650
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Voxel Duck Crossing — Crossy Road Style")
clock = pygame.time.Clock()

# Palette Voxel Nocturne & Pastel
SKY_BG = (14, 17, 34)
GRASS_TOP = (96, 176, 80)
GRASS_SIDE = (72, 138, 60)
ROAD_DARK = (38, 42, 58)
ROAD_LINE = (225, 232, 250)
CURB_LIGHT = (145, 155, 182)
DUCK_YELLOW = (255, 224, 72)
DUCK_WING = (242, 194, 46)
DUCK_BEAK = (255, 148, 56)
OUTLINE = (22, 20, 32)
TEXT_COLOR = (245, 246, 255)
GRAY = (138, 146, 172)

CAR_STYLES = [
    {"body": (255, 145, 185), "roof": (255, 195, 218), "w": 68, "h": 34},  # Voiture rose
    {"body": (125, 205, 252), "roof": (185, 232, 255), "w": 72, "h": 34},  # Voiture bleu ciel
    {"body": (185, 152, 252), "roof": (222, 202, 255), "w": 96, "h": 36},  # Camionnette lavande
    {"body": (255, 208, 115), "roof": (255, 235, 175), "w": 66, "h": 34},  # Taxi doré
    {"body": (132, 232, 178), "roof": (192, 250, 218), "w": 112, "h": 38}, # Petit bus menthe
]

font_medium = pygame.font.SysFont("Arial", 20, bold=True)
font_small = pygame.font.SysFont("Arial", 14)


class PixelSpark:
    def __init__(self, x, y, color):
        self.x = float(x)
        self.y = float(y)
        angle = random.uniform(0, math.pi * 2)
        speed = random.uniform(1.2, 3.0)
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        self.color = color
        self.life = 45
        self.max_life = 45

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.life -= 1

    def draw(self, surface):
        if self.life <= 0:
            return
        alpha = max(0, min(255, int((self.life / self.max_life) * 255)))
        s = pygame.Surface((8, 8), pygame.SRCALPHA)
        pygame.draw.rect(s, (*self.color, alpha), (1, 1, 6, 6))
        surface.blit(s, (int(self.x) - 4, int(self.y) - 4))


class VoxelVehicle:
    def __init__(self, x, lane_y, speed, direction, style):
        self.x = float(x)
        self.y = float(lane_y)
        self.speed = speed
        self.direction = direction  # 1 = droite, -1 = gauche
        self.style = style
        self.w = style["w"]
        self.h = style["h"]

    def update(self):
        self.x += self.speed * self.direction
        if self.direction == 1 and self.x - self.w // 2 > WIDTH + 80:
            self.x = -self.w
        elif self.direction == -1 and self.x + self.w // 2 < -80:
            self.x = WIDTH + self.w

    def get_rect(self):
        return pygame.Rect(int(self.x - self.w // 2 + 4), int(self.y - self.h // 2 + 4), self.w - 8, self.h - 8)

    def draw(self, surface):
        ix = int(self.x - self.w // 2)
        iy = int(self.y - self.h // 2)
        d = self.direction

        # Ombre au sol
        pygame.draw.rect(surface, (24, 26, 38), (ix + 2, iy + self.h - 4, self.w - 4, 8))

        # Roues cubiques
        pygame.draw.rect(surface, OUTLINE, (ix + 10, iy - 4, 14, 6))
        pygame.draw.rect(surface, OUTLINE, (ix + self.w - 24, iy - 4, 14, 6))
        pygame.draw.rect(surface, OUTLINE, (ix + 10, iy + self.h - 2, 14, 6))
        pygame.draw.rect(surface, OUTLINE, (ix + self.w - 24, iy + self.h - 2, 14, 6))

        # Carrosserie cubique principale
        pygame.draw.rect(surface, OUTLINE, (ix, iy, self.w, self.h))
        pygame.draw.rect(surface, self.style["body"], (ix + 2, iy + 2, self.w - 4, self.h - 4))

        # Toit et pare-brise cubique
        roof_w = int(self.w * 0.56)
        roof_x = ix + (10 if d == 1 else self.w - roof_w - 10)
        pygame.draw.rect(surface, OUTLINE, (roof_x, iy + 5, roof_w, self.h - 10))
        pygame.draw.rect(surface, self.style["roof"], (roof_x + 2, iy + 7, roof_w - 4, self.h - 14))

        # Phares lumineux à l'avant et feux rouges à l'arrière
        front_x = ix + self.w - 4 if d == 1 else ix
        back_x = ix if d == 1 else ix + self.w - 4
        pygame.draw.rect(surface, (255, 246, 165), (front_x, iy + 6, 4, 6))
        pygame.draw.rect(surface, (255, 246, 165), (front_x, iy + self.h - 12, 4, 6))
        pygame.draw.rect(surface, (255, 95, 115), (back_x, iy + 6, 4, 6))
        pygame.draw.rect(surface, (255, 95, 115), (back_x, iy + self.h - 12, 4, 6))


class VoxelDuck:
    def __init__(self, start_x, start_y):
        self.start_x = start_x
        self.start_y = start_y
        self.x = float(start_x)
        self.y = float(start_y)
        self.hop_timer = 0
        self.facing_right = True

    def reset_pos(self):
        self.x = float(self.start_x)
        self.y = float(self.start_y)
        self.hop_timer = 0

    def move(self, dx, dy):
        self.x = max(55, min(WIDTH - 55, self.x + dx))
        self.y = max(110, min(HEIGHT - 45, self.y + dy))
        if dx > 0:
            self.facing_right = True
        elif dx < 0:
            self.facing_right = False
        self.hop_timer = 8

    def get_rect(self):
        return pygame.Rect(int(self.x) - 13, int(self.y) - 13, 26, 26)

    def draw(self, surface):
        hop = -5 if self.hop_timer > 0 else 0
        if self.hop_timer > 0:
            self.hop_timer -= 1

        ix, iy = int(self.x), int(self.y + hop)
        d = 1 if self.facing_right else -1

        # Ombre au sol
        pygame.draw.ellipse(surface, (22, 24, 34), (ix - 14, int(self.y) + 8, 28, 8))

        # Pattes orange
        pygame.draw.rect(surface, DUCK_BEAK, (ix - 8, iy + 8, 6, 5))
        pygame.draw.rect(surface, DUCK_BEAK, (ix + 2, iy + 8, 6, 5))

        # Corps cubique jaune
        pygame.draw.rect(surface, OUTLINE, (ix - 15, iy - 12, 30, 22))
        pygame.draw.rect(surface, DUCK_YELLOW, (ix - 13, iy - 10, 26, 18))

        # Petite aile sur le côté
        pygame.draw.rect(surface, DUCK_WING, (ix - 7, iy - 4, 14, 8))

        # Tête cubique
        hx = ix + d * 4
        pygame.draw.rect(surface, OUTLINE, (hx - 12, iy - 26, 24, 18))
        pygame.draw.rect(surface, DUCK_YELLOW, (hx - 10, iy - 24, 20, 14))

        # Bec orange et œil pixelisé
        beak_x = hx + d * 10 if d == 1 else hx - 16
        pygame.draw.rect(surface, OUTLINE, (beak_x - 1, iy - 18, 8, 6))
        pygame.draw.rect(surface, DUCK_BEAK, (beak_x, iy - 17, 6, 4))

        eye_x = hx + d * 4
        pygame.draw.rect(surface, OUTLINE, (eye_x - 1, iy - 21, 4, 4))
        pygame.draw.rect(surface, (255, 255, 255), (eye_x, iy - 21, 2, 2))


# Configuration des voies de circulation (6 voies avec vitesses et directions alternées)
LANE_STEP = 56
START_Y = HEIGHT - 52
GOAL_Y = 122
LANE_YS = [START_Y - LANE_STEP * i for i in range(1, 8)]


def build_traffic(level):
    vehicles = []
    speed_mult = 1.0 + (level - 1) * 0.14
    for idx, ly in enumerate(LANE_YS):
        direction = 1 if idx % 2 == 0 else -1
        base_speed = random.uniform(2.1, 3.6) * speed_mult
        count = random.choice([3, 4])
        spacing = (WIDTH + 160) / count
        offset = random.uniform(0, spacing)
        for c in range(count):
            vx = offset + c * spacing - 80
            vehicles.append(VoxelVehicle(vx, ly, base_speed, direction, random.choice(CAR_STYLES)))
    return vehicles


duck = VoxelDuck(WIDTH // 2, START_Y)
level = 1
score = 0
best_score = 0
lives = 3
vehicles = build_traffic(level)
sparks = []

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_UP, pygame.K_w):
                duck.move(0, -LANE_STEP)
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                duck.move(0, LANE_STEP)
            elif event.key in (pygame.K_LEFT, pygame.K_a):
                duck.move(-56, 0)
            elif event.key in (pygame.K_RIGHT, pygame.K_d):
                duck.move(56, 0)
            elif event.key == pygame.K_r:
                level = 1
                score = 0
                lives = 3
                duck.reset_pos()
                vehicles = build_traffic(level)
                sparks.clear()

    for v in vehicles:
        v.update()

    # Vérification d'arrivée tout en haut (zone fleurie)
    if duck.y <= GOAL_Y + 12:
        score += 100 * level
        best_score = max(best_score, score)
        level += 1
        for _ in range(18):
            sparks.append(PixelSpark(duck.x, duck.y, DUCK_YELLOW))
        duck.reset_pos()
        vehicles = build_traffic(level)

    # Collision avec une voiture
    duck_rect = duck.get_rect()
    for v in vehicles:
        if duck_rect.colliderect(v.get_rect()):
            for _ in range(14):
                sparks.append(PixelSpark(duck.x, duck.y, (255, 115, 155)))
            lives -= 1
            duck.reset_pos()
            if lives <= 0:
                level = 1
                score = 0
                lives = 3
                vehicles = build_traffic(level)
            break

    for sp in sparks[:]:
        sp.update()
        if sp.life <= 0:
            sparks.remove(sp)

    # --- RENDU GRAPHIQUE ---
    screen.fill(SKY_BG)

    # Zone d'arrivée en haut (prairie sûre)
    pygame.draw.rect(screen, GRASS_TOP, (0, 82, WIDTH, 66))
    pygame.draw.rect(screen, GRASS_SIDE, (0, 142, WIDTH, 8))

    # Zone de départ en bas (prairie sûre)
    pygame.draw.rect(screen, GRASS_TOP, (0, HEIGHT - 84, WIDTH, 84))
    pygame.draw.rect(screen, CURB_LIGHT, (0, HEIGHT - 88, WIDTH, 6))

    # Chaussée multi-voies
    road_top = 150
    road_h = (HEIGHT - 88) - road_top
    pygame.draw.rect(screen, ROAD_DARK, (0, road_top, WIDTH, road_h))

    # Marquages pointillés entre les voies
    for idx in range(len(LANE_YS) - 1):
        line_y = (LANE_YS[idx] + LANE_YS[idx + 1]) // 2
        for lx in range(20, WIDTH, 68):
            pygame.draw.rect(screen, ROAD_LINE, (lx, line_y - 2, 34, 4))

    for v in vehicles:
        v.draw(screen)

    duck.draw(screen)

    for sp in sparks:
        sp.draw(screen)

    # --- HUD ET INSTRUCTIONS ---
    title_txt = font_medium.render("VOXEL DUCK CROSSING — TRAVERSE LA ROUTE", True, TEXT_COLOR)
    screen.blit(title_txt, (WIDTH // 2 - title_txt.get_width() // 2, 12))

    stats_txt = font_small.render(
        f"Score : {score} | Record : {best_score} | Niveau : {level} | Vies : {'♥' * lives}",
        True,
        DUCK_YELLOW,
    )
    screen.blit(stats_txt, (40, 42))

    inst_txt = font_small.render("Flèches / WASD : Bondir | Objectif : Atteindre l'herbe en haut | R : Reset", True, GRAY)
    screen.blit(inst_txt, (WIDTH - inst_txt.get_width() - 40, 42))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()