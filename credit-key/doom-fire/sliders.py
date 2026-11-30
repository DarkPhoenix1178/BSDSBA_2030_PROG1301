import pygame as pg

from fire import Fire

STRENGTH_LABEL = "STRENGTH"
STRENGTH_LEFT = "OFF"
STRENGTH_RIGHT = "FULL"

WIND_LABEL = "WIND"
WIND_LEFT = "<< LEFT"
WIND_RIGHT = "RIGHT >>"

LUMINOSITY_LABEL = "LUMINOSITY"
LUMINOSITY_LEFT = "DIM"
LUMINOSITY_RIGHT = "BRIGHT"

KEYS_HINT = "[UP/DOWN] STRENGTH   [LEFT/RIGHT] WIND   [, .] LUMINOSITY"

PLATE_TEXT_COLOR = (40, 28, 12)     
LCD_COLOR = (255, 176, 0)          
SCALE_COLOR = (150, 140, 128)

_fonts = {}


def get_fonts():
   
    if not _fonts:
        _fonts["lcd"] = pg.font.SysFont("courier", 26, bold=True)
        _fonts["plate"] = pg.font.SysFont("courier", 17, bold=True)
        _fonts["small"] = pg.font.SysFont("courier", 12, bold=True)
    return _fonts


def draw_words(screen, text, x, y, size, color, center=False, right=False):
    image = get_fonts()[size].render(text, False, color)
    if center:
        x -= image.get_width() // 2
    elif right:
        x -= image.get_width()
    screen.blit(image, (x, y))


def words_width(text, size):
    return get_fonts()[size].size(text)[0]


STRENGTH = {"value": 1.0, "min": 0.0, "max": 1.0}
WIND = {"value": -1.0, "min": -2.0, "max": 2.0}
LUMINOSITY = {"value": 1.0, "min": 0.0, "max": 2.0}

STRENGTH_STEP = 0.1
WIND_SPEED = 0.03
LIGHT_SPEED = 0.02

_keys_before = {}

def clamp(data):
    data["value"] = max(
       data["min"], 
       min(data["max"], data["value"])
    )

def handle_keys():
    keys = pg.key.get_pressed()

    for key, amount in (
       (pg.K_UP, STRENGTH_STEP), 
       (pg.K_DOWN, -STRENGTH_STEP)
    ):
        was_down = _keys_before.get(key, False)
       
        if keys[key] and not was_down:
            STRENGTH["value"] = round(
               STRENGTH["value"] + amount, 2
            )
            clamp(STRENGTH)
           
        _keys_before[key] = keys[key]

  if keys[pg.K_LEFT]:
        WIND["value"] -= WIND_SPEED
       
    if keys[pg.K_RIGHT]:
        WIND["value"] += WIND_SPEED
       
    clamp(WIND)

    if keys[pg.K_COMMA]:
        LUMINOSITY["value"] -= LIGHT_SPEED
       
    if keys[pg.K_PERIOD]:
        LUMINOSITY["value"] += LIGHT_SPEED
       
    clamp(LUMINOSITY)
