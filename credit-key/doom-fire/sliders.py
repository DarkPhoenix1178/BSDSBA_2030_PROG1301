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

from settings import FIRE_WIDTH, FIRE_HEIGHT, PANEL_HEIGHT
from words import (
    STRENGTH_LABEL, STRENGTH_LEFT, STRENGTH_RIGHT,
    WIND_LABEL, WIND_LEFT, WIND_RIGHT,
    LUMINOSITY_LABEL, LUMINOSITY_LEFT, LUMINOSITY_RIGHT,
    KEYS_HINT, PLATE_TEXT_COLOR, LCD_COLOR, SCALE_COLOR,
    draw_words, words_width,
)
from controls import STRENGTH, WIND, LUMINOSITY, handle_keys

PANEL_TOP = FIRE_HEIGHT

IRON = (36, 33, 31)
IRON_DARK = (18, 16, 15)
IRON_EDGE = (62, 57, 52)

RIVET = (90, 84, 76)
RIVET_SHINE = (150, 142, 130)

BRASS = (176, 140, 70)
BRASS_DARK = (110, 84, 38)

LCD_BACK = (14, 10, 4)
TUBE_BACK = (22, 12, 8)

EMBER_A = (255, 110, 10)
EMBER_B = (200, 50, 0)

POINTER = (235, 230, 220)

COLUMN_WIDTH = FIRE_WIDTH // 3
SIDE = 24

GAUGE_WIDTH = COLUMN_WIDTH - SIDE * 2
GAUGE_HEIGHT = 16
GAUGE_Y = PANEL_TOP + 96

_frame = 0
_was_pressed = False


def make_slider(data, label, left, right, column,
                centered=False, show=None):

    col_x = column * COLUMN_WIDTH

    return {
        "data": data,
        "label": label,
        "left": left,
        "right": right,
        "col_x": col_x,
        "x": col_x + SIDE,
        "centered": centered,
        "show": show,
        "dragging": False
    }


SLIDERS = [
    make_slider(
        STRENGTH, STRENGTH_LABEL,
        STRENGTH_LEFT, STRENGTH_RIGHT, 0,
        show=lambda v: f"{round(v * 100):3d}%"
    ),

    make_slider(
        WIND, WIND_LABEL,
        WIND_LEFT, WIND_RIGHT, 1,
        centered=True,
        show=lambda v: f"{v:+.1f}"
    ),

    make_slider(
        LUMINOSITY, LUMINOSITY_LABEL,
        LUMINOSITY_LEFT, LUMINOSITY_RIGHT, 2,
        show=lambda v: f"{round(v * 100):3d}%"
    ),
]


def slider_ratio(slider):
    data = slider["data"]

    return (
        (data["value"] - data["min"])
        / (data["max"] - data["min"])
    )


def move_slider(slider, mouse_x, mouse_y,
                pressed, just_pressed):

    column = pg.Rect(
        slider["col_x"],
        PANEL_TOP,
        COLUMN_WIDTH,
        PANEL_HEIGHT
    )

    if just_pressed and column.collidepoint(mouse_x, mouse_y):
        slider["dragging"] = True

    if not pressed:
        slider["dragging"] = False

    if slider["dragging"]:
        data = slider["data"]

        ratio = (mouse_x - slider["x"]) / GAUGE_WIDTH
        ratio = max(0.0, min(1.0, ratio))

        data["value"] = (
            data["min"]
            + ratio * (data["max"] - data["min"])
        )

        if slider["centered"] and abs(data["value"]) < 0.1:
            data["value"] = 0.0


def draw_rivet(screen, x, y):
    pg.draw.circle(screen, IRON_DARK, (x + 1, y + 1), 4)
    pg.draw.circle(screen, RIVET, (x, y), 4)
    pg.draw.circle(screen, RIVET_SHINE, (x - 1, y - 1), 1)


def draw_iron_plate(screen, slider):
    x = slider["col_x"] + 4
    w = COLUMN_WIDTH - 8

    plate = pg.Rect(
        x, PANEL_TOP + 22, w, PANEL_HEIGHT - 28
    )

    pg.draw.rect(screen, IRON, plate)
    pg.draw.rect(screen, IRON_EDGE, plate, 1)

    for rx in (plate.left + 9, plate.right - 10):
        for ry in (plate.top + 9, plate.bottom - 10):
            draw_rivet(screen, rx, ry)


def draw_nameplate(screen, slider):
    w = words_width(slider["label"], "plate") + 20

    plate = pg.Rect(
        slider["x"], PANEL_TOP + 36, w, 24
    )

    pg.draw.rect(screen, BRASS_DARK, plate.move(2, 2))
    pg.draw.rect(screen, BRASS, plate)

    pg.draw.line(
        screen, (220, 190, 120),
        plate.topleft, plate.topright
    )

    draw_words(
        screen, slider["label"],
        plate.x + 10, plate.y + 5,
        "plate", PLATE_TEXT_COLOR
    )


def draw_readout(screen, slider):
    text = slider["show"](slider["data"]["value"])

    w = words_width("8888", "lcd") + 16

    box = pg.Rect(
        slider["x"] + GAUGE_WIDTH - w,
        PANEL_TOP + 32, w, 32
    )

    pg.draw.rect(screen, LCD_BACK, box)
    pg.draw.rect(screen, IRON_EDGE, box, 1)

    draw_words(
        screen, text, box.right - 8,
        box.y + 3, "lcd", LCD_COLOR,
        right=True
    )


def blend_fire_color(color1, color2, ratio):
    return tuple(
        int(a + (b - a) * ratio)
        for a, b in zip(color1, color2)
    )


def fire_color(heat):
    colors = [
        (40, 5, 0),
        (130, 20, 0),
        (255, 65, 0),
        (255, 165, 0),
        (255, 230, 80),
        (255, 255, 220)
    ]

    heat = max(0.0, min(1.0, heat))

    position = heat * (len(colors) - 1)
    index = min(int(position), len(colors) - 2)

    return blend_fire_color(
        colors[index],
        colors[index + 1],
        position - index
    )


def draw_fire_gradient(screen, fill, slider):

    if slider["label"] == WIND_LABEL:
        intensity = abs(WIND["value"]) / WIND["max"]
    else:
        intensity = slider_ratio(slider)

    speed = 0.03 + intensity * 0.18

    for px in range(fill.width):

        wave1 = (
            m.sin(px * 0.06 - _frame * speed) + 1
        ) / 2

        wave2 = (
            m.sin(px * 0.12 - _frame * speed * 0.6) + 1
        ) / 2

        heat = intensity * (
            0.35 + wave1 * 0.45 + wave2 * 0.20
        )

        color = fire_color(heat)

        pg.draw.line(
            screen,
            color,
            (fill.x + px, fill.top),
            (fill.x + px, fill.bottom - 1)
        )


def draw_gauge(screen, slider):

    x = slider["x"]

    tube = pg.Rect(
        x, GAUGE_Y, GAUGE_WIDTH, GAUGE_HEIGHT
    )

    pg.draw.rect(screen, TUBE_BACK, tube)

    knob_x = int(
        x + slider_ratio(slider) * GAUGE_WIDTH
    )

    if slider["centered"]:
        middle = x + GAUGE_WIDTH // 2
        start, end = sorted((middle, knob_x))
    else:
        start, end = x, knob_x

    # Animated fire gradient
    if end > start:
        fill = pg.Rect(
            start,
            GAUGE_Y,
            end - start,
            GAUGE_HEIGHT
        )

        draw_fire_gradient(screen, fill, slider)

    pg.draw.rect(
        screen, IRON_DARK, tube.inflate(6, 6), 3
    )

    # Scale markings
    for i in range(11):
        tx = x + i * GAUGE_WIDTH // 10
        tall = 8 if i % 5 == 0 else 4

        pg.draw.line(
            screen, SCALE_COLOR,
            (tx, GAUGE_Y + GAUGE_HEIGHT + 5),
            (tx, GAUGE_Y + GAUGE_HEIGHT + 5 + tall)
        )

    # Dynamic pointer color
    if slider["label"] == WIND_LABEL:
        intensity = abs(WIND["value"]) / WIND["max"]
    else:
        intensity = slider_ratio(slider)

    if slider["dragging"]:
        color = fire_color(min(1.0, intensity + 0.2))
    else:
        color = fire_color(max(0.25, intensity))

    tip_y = GAUGE_Y - 4

    pg.draw.polygon(
        screen, IRON_DARK,
        [
            (knob_x - 8, tip_y - 12),
            (knob_x + 8, tip_y - 12),
            (knob_x, tip_y + 1)
        ]
    )

    pg.draw.polygon(
        screen, color,
        [
            (knob_x - 6, tip_y - 11),
            (knob_x + 6, tip_y - 11),
            (knob_x, tip_y - 1)
        ]
    )

    words_y = GAUGE_Y + GAUGE_HEIGHT + 16

    draw_words(
        screen, slider["left"],
        x, words_y, "small", SCALE_COLOR
    )

    draw_words(
        screen, slider["right"],
        x + GAUGE_WIDTH, words_y,
        "small", SCALE_COLOR, right=True
    )


def reset_sliders():

    STRENGTH["value"] = 1.0
    WIND["value"] = -1.0
    LUMINOSITY["value"] = 1.0


def update_controls():

    global _was_pressed

    mouse_x, mouse_y = pg.mouse.get_pos()

    pressed = pg.mouse.get_pressed()[0]
    just_pressed = pressed and not _was_pressed

    _was_pressed = pressed

    handle_keys()

    for slider in SLIDERS:
        move_slider(
            slider, mouse_x, mouse_y,
            pressed, just_pressed
        )

    if pg.key.get_pressed()[pg.K_r]:
        reset_sliders()


def draw_sliders(screen):

    global _frame

    _frame += 1

    pg.draw.rect(
        screen, IRON_DARK,
        (0, PANEL_TOP, FIRE_WIDTH, PANEL_HEIGHT)
    )

    pg.draw.line(
        screen, EMBER_B,
        (0, PANEL_TOP),
        (FIRE_WIDTH, PANEL_TOP), 3
    )

    draw_words(
        screen, KEYS_HINT,
        FIRE_WIDTH // 2, PANEL_TOP + 7,
        "small", SCALE_COLOR, center=True
    )

    for slider in SLIDERS:
        draw_iron_plate(screen, slider)
        draw_nameplate(screen, slider)
        draw_readout(screen, slider)
        draw_gauge(screen, slider)

