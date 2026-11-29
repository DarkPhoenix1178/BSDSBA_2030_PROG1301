import matplotlib.pyplot as plt
import numpy as np
from matplotlib.animation import FuncAnimation

def rot_x(theta):
    c, s = np.cos(theta), np.sin(theta)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])

def rot_y(theta):
    c, s = np.cos(theta), np.sin(theta)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])

# Phase 1: Half-Loop
pos = np.array([0.0, 0.0, 0.0])
R = np.eye(3)
positions = [pos.copy()]
orientations = [R.copy()]

for _ in range(80):
    R = R @ rot_y(-np.pi / 80)
    pos = pos + R[:, 0] * (40.0 * np.pi / 80)
    positions.append(pos.copy())
    orientations.append(R.copy())

# TODO: Add Phase 2 & other maneuvers here

#Phase 2: Half-Roll
for _ in range(40):
    R = R @ rot_x(np.pi / 40)
    pos = pos + R[:, 0] * 2.0
    positions.append(pos.copy())
    orientations.append(R.copy())

positions = np.array(positions)
orientations = np.array(orientations)

#creates points per trail
trail_x1 = positions + orientations @ np.array([0.0, -8.0, 0.0])
trail_x2 = positions + orientations @ np.array([0.0, 8.0, 0.0])
trail_line = np.stack([trail_x1, trail_x2],axis=1).reshape(-1,3)

#test line for animations
scale = 10
points = scale * np.array([
    [0.0, 0.0, 0.0],
    [0.0, 1.0, 1.0],
    [0.0, -1.0, 1.0],
    [0.0, -1.0, -1.0],
    [0.0, 1.0, -1.0],
    [0.0, 2.0, 0.0],
    [0.0, -2.0, 0.0],
    [0.0, 0.0, -2.0],
    [0.0, 0.0, 2.0]
])

#pairs of 2 point indexes and creates lines per edge pair
# Render plot
fig = plt.figure(figsize=(20, 15))
edges = [(0,1), (0,2), (0,3), (0,4), (1,5), (2, 8), (3,6), (4,7)]
ax = fig.add_subplot(111, projection='3d')
trail, = ax.plot([], [], [], color="royalblue", lw=4, label='Half-Loop')
real_edges = [ax.plot([], [], [], color="black", lw=4)[0] for _ in edges]

# Render plot to Pygame surface
pad = 100
lo, hi = positions.min(axis=0) - pad, positions.max(axis=0) + pad
ax.set_xlim(lo[0],hi[0]); ax.set_ylim(lo[1], hi[1]); ax.set_zlim(lo[2],hi[2])
ax.plot(positions[:, 0], positions[:, 1], positions[:, 2], color='royalblue', label='Half-Loop')
ax.legend()

#animation per frame
def animate(i):
    plane = (orientations[i] @ points.T).T + positions[i]
    for line, (a,b) in zip(real_edges, edges):
        line.set_data_3d(plane[[a,b],0], plane[[a,b],1], plane[[a,b],2])

    trail.set_data_3d(trail_line[:2*i+1, 0], trail_line[:2*i+1, 1], trail_line[:2*i+1, 2])
    return real_edges + [trail]

ani = FuncAnimation(fig, animate, frames=len(positions), interval=20, repeat=True)
plt.show()

