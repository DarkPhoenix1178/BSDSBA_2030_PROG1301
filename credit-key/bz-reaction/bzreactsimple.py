"""
Disclaimer: what happened here is that this
commit is just the foundation of the BZ reaction
so basically it can improve more such as better UI, smoother reaction, etc.
"""

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.animation import FuncAnimation
from matplotlib.widgets import Button, Slider

GRID_SIZE = 300
ALPHA = 1.0
BETA = 1.0
GAMMA = 1.0
# UI colours (dark theme)
BG_COLOR = "#0e1117"
PANEL_COLOR = "#1c2030"
HOVER_COLOR = "#2a3045"
TEXT_COLOR = "#e6e6e6"

def neighbourhood_average(grid): 
    """"this one basically just averages with the 8 neighbors""" 
    """"8 since 3x3 grid so that is 9 squares in total"""
    total = np.zeros_like(grid)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            total += np.roll(np.roll(grid, dy, axis=0), dx, axis=1)
    return total / 9.0


def step(a, b, c, alpha, beta, gamma):
    """This function does two things, it spreads the chemicals ALPHA, BETA, GAMMA"""
    """and it also does the reaction so whoever wins grows and the other two shrinks"""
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
    """This part is the visualization and I made the cmap to plasma because I referred it to the BZ reaction shown in google"""
    rng = np.random.default_rng()
    a, b, c = rng.random((3, GRID_SIZE, GRID_SIZE))

    fig = plt.figure(figsize=(8, 9), facecolor=BG_COLOR)

    ax = fig.add_axes([0.17,0.34,0.66,0.59])
    ax.set_facecolor(BG_COLOR)

   # bicubic blends neighbouring cells so zooming in looks smooth, not boxy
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
        button.label.set_text("Pause" if running else "Start")
        fig.canvas.draw_idle()

    button_ax = fig.add_axes([0.41, 0.035, 0.18, 0.055])

    button = Button(
        button_ax,
        "Pause",
        color=PANEL_COLOR,
        hovercolor=HOVER_COLOR
    )

    button.label.set_color(TEXT_COLOR)
    button.label.set_fontweight("bold")
    button.on_clicked(toggle)

    _anim = FuncAnimation(
        fig,
        update,
        interval=30,
        blit=False,
        cache_frame_data=False
    )

    plt.show()


if __name__ == "__main__":
    main()
