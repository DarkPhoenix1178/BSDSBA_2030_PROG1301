import matplotlib.pyplot as plt
import numpy as np
import itertools
from matplotlib.animation import FuncAnimation
from matplotlib.widgets import RadioButtons

#Roll
def rot_x(theta):
    c, s = np.cos(theta), np.sin(theta)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])

#Pitch
def rot_y(theta):
    c, s = np.cos(theta), np.sin(theta)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])

#Yaw
def rot_z(theta): 
    c, s = np.cos(theta), np.sin(theta)
    return np.array ([[c, -s, 0], [s, c, 0], [0, 0, 1]])

def generate_maneuver(mode):
    # Phase 1: Half-Loop
    pos = np.array([0.0, 0.0, 0.0])
    R = np.eye(3)
    positions = [pos.copy()]
    orientations = [R.copy()]

    if mode == "Immelmann":
        #Phase 1: Half-Loop Upward
        for _ in range(80):
            R = R @ rot_y(-np.pi / 80)
            pos = pos + R[:, 0] * (40.0 * np.pi / 80)
            positions.append(pos.copy())
            orientations.append(R.copy())
    
        #Phase 2: Half-Roll 
        for _ in range(40):
            R = R @ rot_x(np.pi / 40)
            pos = pos + R[:, 0] * 2.0
            positions.append(pos.copy())
            orientations.append(R.copy())
            
    elif mode == "Loop":
        # Full loop: pitch through 360 degrees
        steps = 100
        radius = 40.0
        d_theta = 2 * np.pi / steps

        for _ in range(steps):
            R = R @ rot_y(-d_theta)
            pos = pos + R[:, 0] * (radius * d_theta)
            positions.append(pos.copy())
            orientations.append(R.copy())
    elif mode == "Split-S":
        for _ in range(40):
            R = R @ rot_x(np.pi / 40)
            pos = pos - R[:, 0] * 2.0
            positions.append(pos.copy())
            orientations.append(R.copy())

        for _ in range(80):
            R = R @ rot_y(np.pi / 80)
            pos = pos + R[:, 0] * (40.0 * np.pi / 80)
            positions.append(pos.copy())
            orientations.append(R.copy())
            
    elif mode == "S-turn": 
        turn_radius = 100.0 
        steps = 60 
        turn_angle = np.pi 
        d_theta = turn_angle / steps 

        for direction in [1, -1]:
            for _ in range(steps): 
                R = R @ rot_z(direction * d_theta) 
                pos = pos +R[:, 0] * 2.0
                positions.append(pos.copy())
                orientations.append(R.copy())

    elif mode == "Barrel Roll":
        # Simplified barrel roll: combine pitching and rolling
        steps = 100
        start_R = R.copy()
        tilt = rot_z(-np.deg2rad(25))
        
        for _ in range(steps):
            R = R @ rot_x(2 * np.pi / steps)
            pos = pos + R[:, 0] * 2.0
            positions.append(pos.copy())
            orientations.append(R.copy())

    positions = np.array(positions)
    orientations = np.array(orientations)
    
    #creates points per trail
    trail_x1 = positions + orientations @ np.array([0.0, -8.0, 0.0])
    trail_x2 = positions + orientations @ np.array([0.0, 8.0, 0.0])
    trail_line = np.stack([trail_x1, trail_x2],axis=1).reshape(-1,3)

    return positions, orientations, trail_line
        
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

#Initialize the default turn
current_mode = "Immelmann"
positions, orientations, trail_line = generate_maneuver(current_mode)
pad = 100
fig = plt.figure(figsize=(20, 15))
ax = fig.add_subplot(111, projection='3d')
lo, hi = positions.min(axis=0) - pad, positions.max(axis=0) + pad
ax.set_xlim(lo[0], hi[0]);
ax.set_ylim(lo[1], hi[1]);
ax.set_zlim(lo[2], hi[2])


#pairs of 2 point indexes and creates lines per edge pair
# Render plot
edges = [(0,1), (0,2), (0,3), (0,4), (1,5), (2, 8), (3,6), (4,7)]
ax.set_xlabel("X position")
ax.set_ylabel("Y position")
ax.set_zlabel("Altitude (Z)")
ax.set_title("Aircraft Maneuvers")
trail, = ax.plot([], [], [], color="royalblue", lw=4)
path_line, = ax.plot(positions[:, 0], positions[:, 1], positions[:, 2], color='royalblue', label=current_mode)
real_edges = [ax.plot([], [], [], color="black", lw=4)[0] for _ in edges]

# Render plot to Pygame surface
ax.legend(loc="upper right")

frame = [0]
#animation per frame
def animate(i):
    i = frame[0]
    plane = (orientations[i] @ points.T).T + positions[i]
    for line, (a,b) in zip(real_edges, edges):
        line.set_data_3d(plane[[a,b],0], plane[[a,b],1], plane[[a,b],2])

    trail.set_data_3d(trail_line[:2*i+1, 0], trail_line[:2*i+1, 1], trail_line[:2*i+1, 2])
    frame[0] = (i + 1) % len(positions)
    return real_edges + [trail]

ax_radio = plt.axes([0.03, 0.72, 0.15, 0.18], facecolor='#f0f0f0')
radio = RadioButtons(ax_radio, ("Immelmann", "Loop", "Split-S", "Barrel Roll", "S-turn"))

def select_maneuver(label):
    global positions, orientations, trail_line
    positions, orientations, trail_line = generate_maneuver(label)
    
    #Update the static guide path and legend label
    path_line.set_data_3d(positions[:, 0], positions[:, 1], positions[:, 2])
    path_line.set_label(label)
    ax.legend(loc="upper right")
    
    lo, hi = positions.min(axis=0) - pad, positions.max(axis=0) + pad
    ax.set_xlim(lo[0], hi[0]);
    ax.set_ylim(lo[1], hi[1]);
    ax.set_zlim(lo[2], hi[2])

    frame[0] = 0
    fig.canvas.draw_idle()

radio.on_clicked(select_maneuver)
ani = FuncAnimation(fig, animate, frames=itertools.count(), interval=20, repeat=True)
plt.show()

