"""
Belousov-Zhabotinsky Reaction
"""

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.animation import FuncAnimation
from matplotlib.widgets import Button, Slider

GRID_SIZE = 300
ALPHA = 1.0
BETA = 1.0
GAMMA = 1.0

# UI
BG_COLOR = "#0e1117"
PANEL_COLOR = "#1c2030"
HOVER_COLOR = "#2a3045"
TEXT_COLOR = "#e6e6e6"

def neighbourhood_average(grid): 
    """this one basically just averages with the 8 neighbors(9 cells in total)""" 
    total = np.zeros_like(grid)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            total += np.roll(np.roll(grid, dy, axis=0), dx, axis=1)
    return total / 9.0


def step(a, b, c, alpha, beta, gamma):
    """
    This function does two things, it spreads the chemicals A, B, and C
    and it also does the reaction so whoever wins grows and the other two shrinks
    """
    a_avg = neighbourhood_average(a)
    b_avg = neighbourhood_average(b)
    c_avg = neighbourhood_average(c)

    new_a = a_avg + a_avg * (alpha * b_avg - gamma * c_avg)
    new_b = b_avg + b_avg * (beta * c_avg - alpha * a_avg)
    new_c = c_avg + c_avg * (gamma * a_avg - beta * b_avg)

    return (np.clip(new_a, 0, 1),
            np.clip(new_b, 0, 1),
            np.clip(new_c, 0, 1))


def main():
    """This part is the visualization and dstack so A represents as Red, B as green, and C as blue"""
    rng = np.random.default_rng()
    a, b, c = rng.random((3, GRID_SIZE, GRID_SIZE))

    fig = plt.figure(figsize=(7, 7.5), facecolor=BG_COLOR)

    ax = fig.add_axes([0.17,0.34,0.66,0.59])
    ax.set_facecolor(BG_COLOR)

    image = ax.imshow(
        np.dstack((a, b, c)),
        interpolation="bicubic"
    )

    ax.set_title("Belousov-Zhabotinsky reaction",
                 color=TEXT_COLOR,
                 fontsize=14,
                 fontweight="bold"
                 )
    ax.axis("off")

    slider_color = "#59627a"

    #sliders for alpha, beta, and gamma
    alpha_ax = fig.add_axes([0.23, 0.25, 0.64, 0.025])
    beta_ax = fig.add_axes([0.23, 0.19, 0.64, 0.025])
    gamma_ax = fig.add_axes([0.23, 0.13, 0.64, 0.025])

    alpha_slider = Slider(
        alpha_ax, "ALPHA",
        0.0, 3.0,
        valinit=ALPHA,
        valstep=0.1,
        color=slider_color,
        valfmt="%1.1f",
    )

    beta_slider = Slider(
        beta_ax, "BETA",
        0.0, 3.0,
        valinit=BETA,
        valstep=0.1,
        color=slider_color,
        valfmt="%1.1f"
    )

    gamma_slider = Slider(
        gamma_ax, "GAMMA",
        0.0, 3.0,
        valinit=GAMMA,
        valstep=0.1,
        color=slider_color,
        valfmt="%1.1f"
    )

    for slider in (alpha_slider, beta_slider, gamma_slider):
        slider.label.set_color(TEXT_COLOR)
        slider.label.set_fontsize(10)
        slider.valtext.set_color(TEXT_COLOR)
        slider.valtext.set_fontsize(10)
        slider.ax.set_facecolor(PANEL_COLOR)

    running = True


    def update(_frame):
        """It just updates the image"""
        nonlocal a, b, c
        if running:
            a, b, c = step(
                a, b, c,
                alpha_slider.val,
                beta_slider.val,
                gamma_slider.val
            )
            image.set_data(np.dstack((a, b, c)))
        return (image,)

    def toggle(_event):
        nonlocal running
        running = not running
        pause_button.label.set_text("Pause" if running else "Start")
        fig.canvas.draw_idle()

    def reset(_event):
        nonlocal a, b, c
        a, b, c = rng.random((3, GRID_SIZE, GRID_SIZE))
        image.set_data(np.dstack((a, b, c)))
        fig.canvas.draw_idle()

    button_w, button_h, gap, y = 0.16, 0.055, 0.03, 0.035
    left = 0.5 - (2 * button_w + gap) / 2

    pause_ax = fig.add_axes([left, y, button_w, button_h])
    reset_ax = fig.add_axes([left + button_w + gap, y, button_w, button_h])

    pause_button = Button(pause_ax, "Pause", color=PANEL_COLOR, hovercolor=HOVER_COLOR)
    reset_button = Button(reset_ax, "Reset", color=PANEL_COLOR, hovercolor=HOVER_COLOR)

    for button in (pause_button, reset_button):
        button.label.set_color(TEXT_COLOR)
        button.label.set_fontweight("bold")

    pause_button.on_clicked(toggle)
    reset_button.on_clicked(reset)

    def on_key(event):
        if event.key == " ":
            toggle(None)
        elif event.key == "r":
            reset(None)

    fig.canvas.mpl_connect("key_press_event", on_key)

    _anim = FuncAnimation(
        fig,
        update,
        interval=30,
        blit=False,
        cache_frame_data=False
    )

    fig.text(
        0.5, 0.01,
        "Space: Pause/Start      R: reset    ",
        ha="center",
        color="#8a92a8",
        fontsize=9
    )

    plt.show()


if __name__ == "__main__":
    main()
