import  pygame

# colors
blue = (0, 0, 255)
red= (255, 0, 0)
black = (0, 0, 0)
white = (255, 255, 255)
yellow = (255, 255, 0)
light_yellow = (255, 255, 150)
orange = (255, 180, 0)
modern_gray = (40, 40, 40)
dark_red = (100, 0, 0)
sky_blue = (135, 206, 235)

# -----------------------------
# SHADERS
# -----------------------------
def shaders(screen, WIDTH: int, HEIGHT: int, color=(0, 0, 0), alpha: int = 100):
    shader_surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    shader_surf.fill((*color, alpha))

    screen.blit(shader_surf, (0, 0))

# -----------------------------
# SHADER PRESETS
# -----------------------------
def golden_shader(screen, WIDTH, HEIGHT):
    shaders(screen, WIDTH, HEIGHT, white, 10)
    shaders(screen, WIDTH, HEIGHT, light_yellow, 10)
    shaders(screen, WIDTH, HEIGHT, blue, 10)
    shaders(screen, WIDTH, HEIGHT, light_yellow, 30)

def dark_shader(screen, WIDTH, HEIGHT):
    shaders(screen, WIDTH, HEIGHT, blue, 30)
    shaders(screen, WIDTH, HEIGHT, black, 30)
    shaders(screen, WIDTH, HEIGHT, black, 60)
    shaders(screen, WIDTH, HEIGHT, modern_gray, 30)
def dawn_shader(screen, WIDTH, HEIGHT):
    shaders(screen, WIDTH, HEIGHT, white, 10)
    shaders(screen, WIDTH, HEIGHT, modern_gray, 10)
    shaders(screen, WIDTH, HEIGHT, orange, 30)
    shaders(screen, WIDTH, HEIGHT, red, 30)

