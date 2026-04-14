import pygame
import numpy as np

# colors
blue = (0, 0, 255)
red= (255, 0, 0)
black = (0, 0, 0)
white = (255, 255, 255)
yellow = (255, 255, 0)
light_yellow = (255, 255, 150)
orange = (255, 180, 0)
modern_gray = (40, 40, 40, 255)
dark_red = (100, 0, 0)
sky_blue = (135, 206, 235)

# -----------------------------
# SATURATION
# -----------------------------
def saturation(surface, saturation):
    width, height = surface.get_size()
    new_surface = pygame.Surface((width, height)).convert_alpha()

    for x in range(width):
        for y in range(height):
            r, g, b, a = surface.get_at((x, y))

            # Convert to grayscale (luminance)
            gray = int(0.299*r + 0.587*g + 0.114*b)

            # Blend grayscale with original
            r = int(gray + (r - gray) * saturation)
            g = int(gray + (g - gray) * saturation)
            b = int(gray + (b - gray) * saturation)

            # Clamp values
            r = max(0, min(255, r))
            g = max(0, min(255, g))
            b = max(0, min(255, b))

            new_surface.set_at((x, y), (r, g, b, a))

    return new_surface
