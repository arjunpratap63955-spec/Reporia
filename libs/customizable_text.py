import pygame
import time

def text_border(text, font, text_color, border_color, border_width):
    # Render main text
    base = font.render(text, True, text_color)

    # Create surface slightly bigger for border
    size = (base.get_width() + border_width * 2, base.get_height() + border_width * 2)
    img = pygame.Surface(size, pygame.SRCALPHA)

    # Draw border (by offsetting text)
    for dx in range(-border_width, border_width + 1):
        for dy in range(-border_width, border_width + 1):
            if dx != 0 or dy != 0:
                img.blit(font.render(text, True, border_color), (dx + border_width, dy + border_width))

    # Draw main text on top
    img.blit(base, (border_width, border_width))

    return img

def fading_text(screen, text_surf, pos, start_time, fade_in_time, show_time, fade_out_time):
    current_time = pygame.time.get_ticks() - start_time

    # Phase 1: Fade In
    if current_time < fade_in_time:
        progress = current_time / fade_in_time
        alpha = int(255 * progress)

    # Phase 2: Fully Visible
    elif current_time < fade_in_time + show_time:
        alpha = 255

    # Phase 3: Fade Out
    elif current_time < fade_in_time + show_time + fade_out_time:
        progress = (current_time - fade_in_time - show_time) / fade_out_time
        alpha = int(255 * (1 - progress))

    else:
        return  # Done, don't draw

    text_surf.set_alpha(alpha)
    screen.blit(text_surf, pos)
