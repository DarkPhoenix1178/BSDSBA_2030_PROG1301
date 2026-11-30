import pygame, config

def setup():
    pygame.init()
    clock = pygame.time.Clock()
    screen = pygame.display.set_mode((config.window_size, config.window_size))

    return screen, clock

def mosher(screen, points, is_active):
    screen.fill(config.white)
    r0_px = max(1, int(config.r0 * config.scale))

    for (px, py), active in zip(points, is_active):
        if active:
            color = config.dark_pink
        else: 
            color = config.light_pink

        center = (int(px * config.scale), int(py * config.scale))
        pygame.draw.circle(screen, color, center, r0_px)

    pygame.display.update()
