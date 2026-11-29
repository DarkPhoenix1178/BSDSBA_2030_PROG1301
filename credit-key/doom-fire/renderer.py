import math

import pygame as pg

from settings import FIRE_WIDTH, FIRE_HEIGHT, PIXEL_SIZE
from sliders import draw_sliders


class Renderer:
    # 🆕 NEW: Centralized background color
    BACKGROUND_COLOR = (18, 19, 24)

    def __init__(self, screen):
        self.screen = screen
        self.font = pg.font.Font(None, 23)
        self.small_font = pg.font.Font(None, 19)
        self.title_font = pg.font.Font(None, 28)

    def draw(self, colors):
        # 🔄 CHANGED: Use centralized background color
        self.screen.fill(self.BACKGROUND_COLOR)

        surface = pg.surfarray.make_surface(
            colors.swapaxes(0, 1)
        )

        surface = pg.transform.scale(
            surface, (FIRE_WIDTH, FIRE_HEIGHT)
        )

        self.screen.blit(surface, (0, 0))

        # 🆕 NEW: Draw sliders
        draw_sliders(self.screen)

        # 🆕 NEW: Draw title
        title = self.title_font.render(
            "Fire Simulation", True, (255, 255, 255)
        )

        self.screen.blit(title, (10, 10))

    def draw_flow(self, flow_x, flow_y, spacing=8, scale=4.0):
        """
        Draw the swirl velocity as small arrows on top of the fire.

        flow_x, flow_y : velocity grids from Fire (cells per frame),
                         x to the right, y downward (screen direction)
        spacing        : draw one arrow every `spacing` cells
        scale          : arrow length multiplier (1 cell/frame of speed
                         becomes `scale` cells long on screen)
        """
        rows, cols = flow_x.shape
        half = spacing // 2

        for row in range(half, rows, spacing):
            for col in range(half, cols, spacing):
                vx = float(flow_x[row, col])
                vy = float(flow_y[row, col])
                speed = math.hypot(vx, vy)
                if speed < 0.02:
                    continue

                # Arrow starts in the middle of the cell (in screen pixels)
                x0 = (col + 0.5) * PIXEL_SIZE
                y0 = (row + 0.5) * PIXEL_SIZE

                # Cap the length so arrows don't run into their neighbours
                length = min(speed * scale, spacing * 0.9) * PIXEL_SIZE
                dx, dy = vx / speed, vy / speed
                x1 = x0 + dx * length
                y1 = y0 + dy * length

                # Faster -> brighter (dim blue to bright cyan)
                t = min(1.0, speed / 1.5)
                color = (int(40 + 60 * t), int(120 + 135 * t), 255)

                pg.draw.line(self.screen, color, (x0, y0), (x1, y1), 1)

                # Arrowhead: two short lines angled back from the tip
                head = min(5.0, length * 0.4)
                for side in (-1, 1):
                    angle = math.atan2(dy, dx) + math.pi + side * 0.5
                    hx = x1 + math.cos(angle) * head
                    hy = y1 + math.sin(angle) * head
                    pg.draw.line(self.screen, color, (x1, y1), (hx, hy), 1)
