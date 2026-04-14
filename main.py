from libs.filter import *
from libs.customizable_text import *
from libs.shader import *
import pygame
import math
from PIL import Image
from sys import exit
import os

# window
os.system('cls' if os.name == 'nt' else 'clear')
pygame.mixer.init()
pygame.init()
pygame.display.set_icon(pygame.image.load("game_prese/icon.png"))
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Shippy - Sail infinitely!")

# fps (I guess...)
clock = pygame.time.Clock()

# fog
fog_img = pygame.image.load("assets/fog.png").convert_alpha()
fog_img.set_alpha(75)
FOG_W, FOG_H = fog_img.get_size()
fog_x = 0
fog_y = 0

# foghorn
foghorn_sound = pygame.mixer.Sound("assets/sound_effects/foghorn.ogg")
foghorn_start = pygame.mixer.Sound("assets/sound_effects/foghorn_start.ogg")

# colors
blue = (0, 0, 255)
red= (255, 0, 0)
black = (0, 0, 0)
white = (255, 255, 255)
yellow = (255, 255, 0)
light_yellow = (255, 255, 150)
orange = (255, 165, 0)
modern_gray = (40, 40, 40)
dark_red = (100, 0, 0)
sky_blue = (135, 206, 235)

# font
start_font = pygame.font.SysFont("Aseprite regular", 16, bold=True)

# ocean spritesheet
sheet = pygame.image.load("assets/ocean.png").convert()
sheet = saturation(sheet, 0.99)  # increase saturation for more vibrant ocean

# start_title
title = pygame.image.load("game_prese/shippy_title.png")
title = title.convert_alpha()
title_rect = title.get_rect(center=(400, 40))
icon_ = pygame.image.load("game_prese/icon2.png")
icon_ = icon_.convert_alpha()
icon_ = pygame.transform.scale(icon_, (48, 48))

# Create rounded corners with black border
radius = 8
border_size = 2
icon_size = 48
total_size = icon_size + border_size * 2

# Create border surface
rounded_icon = pygame.Surface((total_size, total_size), pygame.SRCALPHA)
pygame.draw.rect(rounded_icon, light_yellow, rounded_icon.get_rect(), border_radius=radius)

# Create inner surface for icon
inner_surface = pygame.Surface((icon_size, icon_size), pygame.SRCALPHA)
pygame.draw.rect(inner_surface, (255, 255, 255, 255), inner_surface.get_rect(), border_radius=radius)
inner_surface.blit(icon_, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)

# Blit inner surface onto border
rounded_icon.blit(inner_surface, (border_size, border_size))
icon_ = rounded_icon
icon__rect = icon_.get_rect(center=(320, 40))


# guide_text
guide_surface = text_border("Hold 'w' or 'up arrow' key to move.", start_font, orange, white, 2)
guide_rect = guide_surface.get_rect(center=(400, 40))
guide_surface = guide_surface.convert_alpha()
guide_surface2 = text_border("It can take a while to move the ship. Be patient!", start_font, red, white, 2)
guide_rect2 = guide_surface2.get_rect(center=(400, 40))
guide_surface2 = guide_surface2.convert_alpha()
guide_surface3 = text_border("Don't forget to give feedback!", start_font, modern_gray, white, 2)
guide_rect3 = guide_surface3.get_rect(center=(400, 40))
guide_surface3 = guide_surface3.convert_alpha()
guide_surface4 = text_border("Press Enter to skip ->", start_font, white, modern_gray, 2)
guide_rect4 = guide_surface4.get_rect(center=(700, 575))
guide_surface4 = guide_surface4.convert_alpha()

# -----------------------------
# START TEXT
# -----------------------------
start_time = pygame.time.get_ticks()

# -----------------------------
# LOAD SHIP GIF
# -----------------------------
def load_gif_frames(path, scale=2):
    frames = []
    gif = Image.open(path)

    try:
        while True:
            frame = gif.convert("RGBA")
            pygame_image = pygame.image.fromstring(
                frame.tobytes(), frame.size, "RGBA"
            )

            # 🔥 SCALE HERE
            if scale != 1:
                w = int(pygame_image.get_width() * scale)
                h = int(pygame_image.get_height() * scale)
                pygame_image = pygame.transform.scale(pygame_image, (w, h))

            frames.append(pygame_image)
            gif.seek(gif.tell() + 1)
    except EOFError:
        pass

    return frames


ship_frames = load_gif_frames("assets/ship.gif")
TOTAL_FRAMES = len(ship_frames)

# -----------------------------
# LOAD OCEAN SPRITESHEET
# -----------------------------
def load_ocean_spritesheet(w, h, scale=2):
    frames = []

    for i in range(16):  # 6 frames
        rect = pygame.Rect(i * w, 0, w, h)
        frames.append(sheet.subsurface(rect))
    
    frames = [pygame.transform.scale(frame, (w * scale, h * scale)) for frame in frames]

    return frames

ocean_frames = load_ocean_spritesheet(32, 32)
# -----------------------------
# DRAW & UPDATE FOG
# -----------------------------

def update_fog(ship):
    global fog_x, fog_y

    rad = math.radians(ship.angle)
    dx = -math.sin(rad) * ship.vel
    dy = -math.cos(rad) * ship.vel

    # base drift (wind)
    wind_x = 1
    wind_y = 1

    fog_x -= wind_x
    fog_y -= wind_y

    # ship influence (reverse direction)
    fog_x += dx * 0.5
    fog_y += dy * 0.5

    # camera influence (parallax)
    fog_x += dx * 0.2
    fog_y += dy * 0.2

    # wrap (infinite illusion)
    fog_x %= FOG_W
    fog_y %= FOG_H


def draw_fog(screen):
    x = -fog_x
    y = -fog_y

    screen.blit(fog_img, (x, y))
    screen.blit(fog_img, (x + FOG_W, y))
    screen.blit(fog_img, (x, y + FOG_H))
    screen.blit(fog_img, (x + FOG_W, y + FOG_H))

# -----------------------------
# BLACK BAR
# -----------------------------
class BlackBar:
    def __init__(self, width, height, stay_time=2, fade_time=1):
        self.width = width
        self.height = height

        self.stay_time = stay_time
        self.fade_time = fade_time

        self.timer = 0
        self.active = False

        self.surface = pygame.Surface((width, height))
        self.surface.fill(modern_gray)
        self.surface.set_alpha(0)

    def start(self):
        self.timer = 0
        self.active = True

    def update(self, dt):
        if not self.active:
            return None

        self.timer += dt

        total_time = self.fade_time * 2 + self.stay_time

        # Fade in
        if self.timer <= self.fade_time:
            alpha = int((self.timer / self.fade_time) * 255)

        # Stay
        elif self.timer <= self.fade_time + self.stay_time:
            alpha = 255

        # Fade out
        elif self.timer <= total_time:
            alpha = int(((total_time - self.timer) / self.fade_time) * 255)

        else:
            self.active = False
            return None

        self.surface.set_alpha(alpha)
        return self.surface

# -----------------------------
# CAMERA
# -----------------------------
class Camera:
    def __init__(self):
        self.x = 0
        self.y = 0

    def update(self, target):
        self.x = target.x - WIDTH // 2
        self.y = target.y - HEIGHT // 2

camera = Camera()

# -----------------------------
# SHIP
# -----------------------------
class Ship:
    def __init__(self, x, y):
        
        self.x = x
        self.y = y
        self.angle = 0
        self.vel = 0

        self.acc = 0.005  # reduced acceleration for slower speed increase
        self.max_speed = 4
        self.friction = 0.98
        self.rot_speed = 360 / len(ship_frames) / 2.5

    def update(self, keys):
        if keys[pygame.K_LEFT]:
            self.angle += self.rot_speed
        if keys[pygame.K_a]:
            self.angle += self.rot_speed
        if keys[pygame.K_RIGHT]:
            self.angle -= self.rot_speed
        if keys[pygame.K_d]:
            self.angle -= self.rot_speed

        if keys[pygame.K_UP] or keys[pygame.K_w]:
            self.vel = min(self.vel + self.acc, self.max_speed)
        else:
            self.vel *= self.friction

        rad = math.radians(self.angle)
        self.x += -math.sin(rad) * self.vel
        self.y += -math.cos(rad) * self.vel

    def draw(self, screen, camera):
        angle = self.angle % 360

        # -----------------------------
        # SHIP
        # -----------------------------
        frame_index = int((angle / 360) * TOTAL_FRAMES) % TOTAL_FRAMES
        ship_img = ship_frames[frame_index]

        # -----------------------------
        # 📍 POSITION
        # -----------------------------
        screen_x = self.x - camera.x
        screen_y = self.y - camera.y

        # ship
        ship = ship_img.get_rect(center=(screen_x, screen_y))
        screen.blit(ship_img, ship)

ship = Ship(0, 0)

# -----------------------------
# OCEAN
# -----------------------------
TILE_SIZE = 32
ocean_anim = 0

def draw_ocean():
    global ocean_anim

    frame = ocean_frames[int(ocean_anim)]
    frame = pygame.transform.scale(frame, (64, 64))

    start_x = int(camera.x // TILE_SIZE) * TILE_SIZE
    start_y = int(camera.y // TILE_SIZE) * TILE_SIZE

    for x in range(start_x, start_x + WIDTH + TILE_SIZE, TILE_SIZE):
        for y in range(start_y, start_y + HEIGHT + TILE_SIZE, TILE_SIZE):
            screen.blit(frame, (x - camera.x, y - camera.y))

    ocean_anim += 0.099
    if ocean_anim >= len(ocean_frames):
        ocean_anim = 0
black_bar = BlackBar(800, 70, stay_time=15, fade_time=1)
black_bar.start()
# -----------------------------
# GAME LOOP
# -----------------------------
show_text = True
running = True
show_fps = False
# weather
current_weather = 1

while running:
    dt = clock.tick(60) / 1000

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_F1:
                show_fps = not show_fps
            if event.key == pygame.K_F2:
                current_weather = 1
            if event.key == pygame.K_F3:
                current_weather = 2  
            if event.key == pygame.K_F4:
                current_weather = 3  
            if event.key == pygame.K_RETURN:
                show_text = False
            if event.key == pygame.K_SPACE:
                foghorn_sound.play(loops=-1, fade_ms=75)

        if event.type == pygame.KEYUP:
            if event.key == pygame.K_SPACE:
                foghorn_sound.fadeout(50)
            
    keys = pygame.key.get_pressed()
    

    ship.update(keys)
    camera.update(ship)

    update_fog(ship)
    draw_ocean()
    ship.draw(screen, camera)
    # start text
    current_time = pygame.time.get_ticks() - start_time
    time_to_wait = 1000 + 2000 + 1000

     
    fading_text(
        screen,
        guide_surface4.copy(),   # important!
        guide_rect4,
        start_time,
        1000,   # fade in (1 sec)
        3000,   # stay (2 sec)
        1000    # fade out (2 sec)
    )
    fps_pos = (10,10)
    wobble_offset = math.sin(pygame.time.get_ticks() * 0.0003) * 1
    fps_pos = (10+ (wobble_offset * 0.1), 10 + (wobble_offset * 0.1))

    if current_weather == 1:
        golden_shader(screen, WIDTH, HEIGHT)
    if current_weather == 2:
        dawn_shader(screen, WIDTH, HEIGHT)
    if current_weather == 3:
        dark_shader(screen, WIDTH, HEIGHT)
    if show_text:
        bar = black_bar.update(dt)
        if bar:
            screen.blit(bar, (0, 0))  # top of screen
        if current_time < time_to_wait:
            fading_text(
                screen,
                icon_.copy(),   # important!
                icon__rect,
                start_time,
                1000,   # fade in (1 sec)
                2000,   # stay (2 sec)
                1000    # fade out (2 sec)
            )
        if current_time < time_to_wait:
            fading_text(
                screen,
                title.copy(),   # important!
                title_rect,
                start_time,
                1000,   # fade in (1 sec)
                2000,   # stay (2 sec)
                1000    # fade out (2 sec)
            )
        elif current_time < time_to_wait * 2:
            fading_text(
                screen,
                guide_surface.copy(),   # important!
                guide_rect,
                start_time + time_to_wait,
                1000,   # fade in (1 sec)
                1000,   # stay (3 sec)
                1000    # fade out (2 sec)
            )
        elif current_time < time_to_wait * 3:
            fading_text(
                screen,
                guide_surface2.copy(),   # important!
                guide_rect2,
                start_time + time_to_wait * 2,
                1000,   # fade in (1 sec)
                1000,   # stay (3 sec)
                1000    # fade out (2 sec)
            )
        elif current_time < time_to_wait * 4:
            fading_text(
                screen,
                guide_surface3.copy(),   # important!
                guide_rect3,
                start_time + time_to_wait * 3,
                1000,   # fade in (1 sec)
                1000,   # stay (3 sec)
                1000    # fade out (2 sec)
            )
    if show_fps:
        fps = int(clock.get_fps())
        color = None
        if fps >= 50 and fps <= 60:
            color = sky_blue
        elif fps >= 40 and fps < 50:
            color = light_yellow
        elif fps >= 30 and fps < 40:
            color = yellow
        elif fps >= 20 and fps < 30:
            color = orange
        elif fps >= 10 and fps < 20:
            color = red
        else: color = white
        fps_text = text_border(f"FPS: {fps}", start_font, color, black, 2)
        screen.blit(fps_text, fps_pos)

    draw_fog(screen)

    pygame.display.flip()

pygame.quit()
exit()