import math

#box parameters
N = 500 #total num of moshers
N_active = 150 #num of active moshers
r0 = 1.0 #radius
b = 1.03 #crowd-tightness multiplier
L = b * math.sqrt(math.pi * r0 ** 2 * N) #box size

#physics parameters
epsilon = 100.0 #strength of the "don't overlap" push
mu = 0.05 #how quickly someone returns to their preferred speed
v0_active = 1.0 #speed of an active mosher
r_flock = 4.0 #radius within which someone notices neighbors
alpha = 0.5 #flocking strength. varies from 0-5
sigma = 2.0 #noise strength. varies from 0-3
dt = 0.05 #delta time

#display
window_size = 800
scale = window_size / L
fps = 60

white = (255, 255, 255) #bg color
light_pink = (255, 200, 200) #passive_mosher
dark_pink = (255, 230, 230) #active_mosher


