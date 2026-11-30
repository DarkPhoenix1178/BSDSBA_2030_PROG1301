import sys, pygame, config, physics, renderer, numpy as np

def main():
    rng = np.random.default_rng()
    screen, clock = renderer.setup()
    points, vel, is_active, v0, alpha_arr, sigma_arr = physics.init_crowd(rng)

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

        points, vel = physics.step(points, vel, v0, alpha_arr, sigma_arr, rng)
        renderer.mosher(screen, points, is_active)
        clock.tick(config.fps)

if __name__ == "__main__":
    main()