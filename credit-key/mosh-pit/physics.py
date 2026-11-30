import numpy as np
from scipy.spatial import KDTree
import config

def init_crowd(rng):
    #genereate N num of points in with varying locations inside box
    x = np.linspace(0, config.L, config.N, endpoint=False)
    y = rng.permutation(x)
    points = np.column_stack((x, y)) #(N, 2)

    #active moshers
    center = np.array([config.L / 2, config.L /2]) #find the center of the box
    dist_to_center = np.linalg.norm(points - center, axis=1) #find the distance from the center of each point
    active_idx = np.argsort(dist_to_center)[:config.N_active] #sort points by distance and only pick the top N_active amount
    is_active = np.zeros(config.N, dtype=bool) #create a grid of all passive moshers
    is_active[active_idx] = True #replace True for values in active_idx

    #initializing velocities
    vel = np.zeros((config.N, 2), dtype=float) #placeholder for velocities
    angles = rng.uniform(0, 2 * np.pi, size=config.N_active) #random angles between 0 and 2*pi 
    vel[is_active, 0] = config.v0_active * np.cos(angles) 
    vel[is_active, 1] = config.v0_active * np.sin(angles)

    #pre-mosher
    mask = is_active[:, None].astype(float)
    v0 = mask * config.v0_active
    alpha_arr = mask * config.alpha
    sigma_arr = mask * config.sigma

    return points, vel, is_active, v0, alpha_arr, sigma_arr

def wrap_position(points):
    points = np.mod(points, config.L)
    points[points >= config.L] = 0.0
    return points

def repulsion_force(points, tree):
    total_forces = np.zeros_like(points) #(N, 2)
    close_moshers = tree.query_pairs(config.r0 * 2, output_type='ndarray') #indices of the pair of pts that are close

    if len(close_moshers) == 0:
        return total_forces
    
    idx_1, idx_2 = close_moshers[:, 0], close_moshers[:, 1]
    p1, p2 = points[idx_1], points[idx_2] #exact coordinates of pts 1 & 2

    #determining nearby moshers to apply hertzian force
    wrapped_displacement = (p2 - p1) - config.L * np.round((p2 - p1) / config.L) 
    distance = np.linalg.norm(wrapped_displacement, axis=1, keepdims=True)
    unit_vec = np.divide(wrapped_displacement, distance, out=np.zeros_like(wrapped_displacement), where=distance>0)

    #push
    overlap = np.maximum(0.0, 1.0 - distance / (2 * config.r0))
    pair_forces = config.epsilon * (overlap ** 2.5) * unit_vec

    np.add.at(total_forces, idx_1, -pair_forces)
    np.add.at(total_forces, idx_2, +pair_forces)

    return total_forces

def propulsion_force(vel, v0):
    speed = np.linalg.norm(vel, axis=1, keepdims=True) #(N, 1)
    v_hat = np.divide(vel, speed, out=np.zeros_like(vel), where=speed>0)
    return config.mu * (v0 - speed) * v_hat #(N, 2)

def flocking_force(vel, tree, alpha_arr):
    vel_sum = vel.copy()
    pairs = tree.query_pairs(config.r_flock, output_type="ndarray")

    if len(pairs) > 0:
        idx_1, idx_2 = pairs[:, 0], pairs[:, 1]
        np.add.at(vel_sum, idx_1, vel[idx_2])
        np.add.at(vel_sum, idx_2, vel[idx_1])

    norm = np.linalg.norm(vel_sum, axis=1, keepdims=True) #(N, 1)
    flock_dir = np.divide(vel_sum, norm, out=np.zeros_like(vel_sum), where=norm > 0)
    return alpha_arr * flock_dir #(N, 2)

def noise_force(sigma_arr, rng):
    return rng.normal(loc=0.0, scale=sigma_arr, size=(config.N, 2))

def compute_forces(points, vel, v0, alpha_arr, sigma_arr, rng):
    tree = KDTree(points, boxsize=config.L)
    return(repulsion_force(points, tree) + propulsion_force(vel, v0) + flocking_force(vel, tree, alpha_arr) + noise_force(sigma_arr, rng))

def step(points, vel, v0, alpha_arr, sigma_arr, rng):
    acc = compute_forces(points, vel, v0, alpha_arr, sigma_arr, rng)
    vel = vel + acc * config.dt
    points = wrap_position(points + vel * config.dt)
    return points, vel

if __name__ == "__main__":
    rng = np.random.default_rng()
    points, vel, is_active, v0, alpha_arr, sigma_arr = init_crowd(rng)
    points, vel = step(points, vel, v0, alpha_arr, sigma_arr, rng)
    print("points:", points.shape, "active_count:", is_active.sum())