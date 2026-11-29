import numpy as np

from settings import FIRE_PALETTE


class Fire:
    def __init__(self, width, height, seed=None):
        self.width = width
        self.height = height

        self.intensity = np.zeros((height, width), dtype=np.float32)
        self.palette = np.array(FIRE_PALETTE, dtype=np.uint8)
        self.max_heat = len(self.palette) - 1

        self.rng = np.random.default_rng(seed)

        self.anchor_x = np.linspace(0, width - 1, max(2, width // 9 + 1))
        self.fuel = self.rng.uniform(0.0, 1.0, self.anchor_x.size)
        self.target_fuel = self.fuel.copy()
        self.frame = 0

        # Last swirl velocity used (for drawing arrows). None in classic mode.
        self.flow_x = None
        self.flow_y = None

        # Sparks: small embers that fly up out of the fire.
        # Each spark is one slot in these arrays.
        # temp is the spark's temperature: 1.0 = white hot, 0 = dead.
        # A slot with temp <= 0 is empty and can be reused.
        self.max_sparks = 300
        self.spark_x = np.zeros(self.max_sparks, dtype=np.float32)
        self.spark_y = np.zeros(self.max_sparks, dtype=np.float32)
        self.spark_vx = np.zeros(self.max_sparks, dtype=np.float32)
        self.spark_vy = np.zeros(self.max_sparks, dtype=np.float32)
        self.spark_temp = np.zeros(self.max_sparks, dtype=np.float32)
        # How fast each spark cools in cold air (hardy embers cool slowly)
        self.spark_cool = np.zeros(self.max_sparks, dtype=np.float32)
        # Steps since birth (for the white flash when a spark is born)
        self.spark_age = np.zeros(self.max_sparks, dtype=np.float32)
        # Last movement step (for drawing the trail) and flicker phase
        self.spark_dx = np.zeros(self.max_sparks, dtype=np.float32)
        self.spark_dy = np.zeros(self.max_sparks, dtype=np.float32)
        self.spark_phase = np.zeros(self.max_sparks, dtype=np.float32)
        self.render_tick = 0

        # Curl mode setup (only used by update_curl)
        # Cell coordinates for every row except the bottom (fuel) row
        self.swirl_y, self.swirl_x = np.mgrid[
            0:height - 1, 0:width
        ].astype(np.float32)

        # 0.0 at the bottom of the fire, 1.0 at the top.
        # Eddies are weak near the fuel and grow stronger as the flame rises.
        height_norm = 1.0 - self.swirl_y / max(1, height - 1)
        self.swirl_height_factor = 0.3 + 0.7 * height_norm

        # Layered eddies, from big slow curls to small fast ones.
        # Each layer is one sine/cosine wave pattern in the stream function.
        # (wavelength in cells, max speed in cells per frame)
        layer_specs = [(56, 1.3), (32, 0.9), (18, 0.6), (10, 0.35)]
        self.swirl_layers = []
        for wavelength, speed in layer_specs:
            k = 2 * np.pi / wavelength
            self.swirl_layers.append({
                # Slightly different x and y scales so eddies aren't round
                'kx': k * self.rng.uniform(0.7, 1.3),
                'ky': k * self.rng.uniform(0.7, 1.3),
                'amp': speed / k,
                'phase_x': self.rng.uniform(0, 2 * np.pi),
                'phase_y': self.rng.uniform(0, 2 * np.pi),
                # How fast the pattern sways sideways (radians per frame)
                'drift_x': self.rng.uniform(-0.05, 0.05),
                # How fast the pattern rises with the flame (cells per frame)
                'rise': self.rng.uniform(0.4, 1.0),
            })

    def update(self, strength=1, wind=1):
        self.flow_x = self.flow_y = None  # no swirl field in classic mode

        if strength <= 0:
            self.intensity.fill(0)
            return

        if self.frame % 12 == 0:
            self.target_fuel = self.rng.random(self.anchor_x.size)

        # Transition rate * difference
        self.fuel += 0.16 * (self.target_fuel - self.fuel)
        self.frame += 1

        fuel = np.interp(np.arange(self.width), self.anchor_x, self.fuel)

        # Source Temperature
        # Make the minimum source heat become between 0.25 and 1.00
        min_strength_heat = 0.25
        min_fuel_heat = 0.72

        source_heat = self.max_heat * (
                min_strength_heat + (1 - min_strength_heat) * strength
        )

        base_heat = source_heat * (
                min_fuel_heat + (1 - min_fuel_heat) * fuel
        )

        # Flame Height
        peak_height = (self.height - 1) * (0.04 + 0.96 * strength)

        local_height = np.maximum(
            1.0, peak_height * (0.28 + 1.12 * fuel)
        )

        # Cooling
        cooling = base_heat / local_height

        self.intensity[-1] = base_heat

        heat = self.intensity[1:]

        # Turbulence
        turbulence = self.rng.choice(
            [-1, 0, 1],
            size=heat.shape,
            p=[0.25, 0.50, 0.25]
        )

        columns = np.arange(self.width)

        # Wind
        displacement = np.floor(
            2.0 * wind + self.rng.random(heat.shape)
        ).astype(int)

        source_x = columns - turbulence - displacement

        # Identify valid source coordinates
        if wind > 0:
            valid = source_x >= 0
        elif wind < 0:
            valid = source_x < self.width
        else:
            valid = (source_x >= 0) & (source_x < self.width)

        # Prevent indexing errors
        source_x = np.clip(source_x, 0, self.width - 1)

        heat = np.take_along_axis(heat, source_x, axis=1)

        # Remove heat coming from outside the grid
        heat = np.where(valid, heat, 0)

        decay = cooling * self.rng.uniform(
            0.75, 1.25, size=(self.height - 1, self.width)
        )

        self.intensity[:-1] = np.maximum(heat - decay, 0)

    def swirl_field(self, t):
        """
        2D swirl (velocity) field at time t using curl noise
        made from layered sine/cosine waves

        psi = sum of amp * sin(kx*x + px) * cos(ky*y + py)

        curl gives the velocity:
            vx =  d(psi)/dy
            vy = -d(psi)/dx

        """
        vx = np.zeros_like(self.swirl_x)
        vy = np.zeros_like(self.swirl_y)

        for layer in self.swirl_layers:
            kx, ky, amp = layer['kx'], layer['ky'], layer['amp']

            # Animate: sway sideways and drift upward with the flame
            # (y grows downward, so adding to y moves the pattern up)
            ax = kx * self.swirl_x + layer['phase_x'] + layer['drift_x'] * t
            ay = ky * (self.swirl_y + layer['rise'] * t) + layer['phase_y']

            vx += -amp * ky * np.sin(ax) * np.sin(ay)
            vy += -amp * kx * np.cos(ax) * np.cos(ay)

        return vx, vy

    def update_curl(self, strength=1, wind=0, swirl=1.0):
        """
        instead of every cell copying from the
        cell straight below/beside it,
        it copies from a spot chosen by a
        moving curl field, so the flames curl and eddy.

        strength : flame strength, 0..1 (same as update)
        wind     : global drift added on top of the eddies (same as update)
        swirl    : how strong the eddies are (0 = no eddies)
        """
        if strength <= 0:
            self.intensity.fill(0)
            return

        # Fuel and source heat (same as classic mode)
        if self.frame % 12 == 0:
            self.target_fuel = self.rng.random(self.anchor_x.size)

        self.fuel += 0.16 * (self.target_fuel - self.fuel)
        self.frame += 1

        fuel = np.interp(np.arange(self.width), self.anchor_x, self.fuel)

        min_strength_heat = 0.25
        min_fuel_heat = 0.72

        source_heat = self.max_heat * (
                min_strength_heat + (1 - min_strength_heat) * strength
        )
        base_heat = source_heat * (
                min_fuel_heat + (1 - min_fuel_heat) * fuel
        )

        peak_height = (self.height - 1) * (0.04 + 0.96 * strength)
        local_height = np.maximum(
            1.0, peak_height * (0.28 + 1.12 * fuel)
        )
        cooling = base_heat / local_height

        self.intensity[-1] = base_heat

        # Swirl field for this frame
        vx, vy = self.swirl_field(self.frame)
        vx *= swirl * self.swirl_height_factor
        vy *= swirl * self.swirl_height_factor

        # Where does each cell pull its heat from?
        # Horizontal: classic turbulence + wind + swirl
        turbulence = self.rng.choice(
            [-1, 0, 1],
            size=vx.shape,
            p=[0.25, 0.50, 0.25]
        )
        src_x = self.swirl_x - turbulence - (2.0 * wind + vx)

        # Vertical: normally the row directly below (y + 1), like DOOM.
        # The swirl can nudge it, but it's clamped so heat always comes
        # from at or below the current row -> fire still rises.
        # Looking backward along the flow means subtracting the velocity
        # (src = position - velocity), so heat follows the curl field.
        vy_back = np.clip(-vy, -0.6, 1.2)
        src_y = self.swirl_y + 1 + vy_back

        # Save the swirl part of the motion so it can be drawn as arrows.
        self.flow_x = vx
        self.flow_y = -vy_back

        # Random rounding 
        src_x = np.floor(src_x + self.rng.random(vx.shape)).astype(int)
        src_y = np.floor(src_y + self.rng.random(vy.shape)).astype(int)

        # Heat from outside the left/right edges is treated as cold
        valid = (src_x >= 0) & (src_x < self.width)

        src_x = np.clip(src_x, 0, self.width - 1)
        src_y = np.clip(src_y, 0, self.height - 1)

        # Read from the previous frame, then write the new frame
        heat = self.intensity[src_y, src_x]
        heat = np.where(valid, heat, 0)

        # Same random cooling as classic mode
        decay = cooling * self.rng.uniform(
            0.75, 1.25, size=(self.height - 1, self.width)
        )

        self.intensity[:-1] = np.maximum(heat - decay, 0)

    def update_sparks(self, strength=1, wind=0):
        """
        Move the sparks one step, and launch new ones inside the flame.
        Call this once per simulation step, after update / update_curl.

        Each spark:
          - is born white hot inside a hot part of the flame (a quick flash)
          - rises, wobbles sideways, and is pushed by the wind
            (and by the eddies in curl mode)
          - cools slowly while the flame around it is hot
            (it never heats back up)
          - cools quickly once it reaches cold air, dimming
            white -> yellow -> orange -> red -> gone
          - about 1 in 4 is a hardy ember that cools slowly and drifts
            on as a dim red speck for a while
        """
        rng = self.rng

        # 1. Launch new sparks from hot cells inside the flame
        wanted = rng.poisson(2.0 * strength) if strength > 0 else 0
        free = np.flatnonzero(self.spark_temp <= 0)

        if wanted > 0 and free.size > 0:
            # Look at 60 random cells (skipping the bottom 4 rows,
            # right at the fuel line)
            cand_x = rng.integers(0, self.width, 60)
            cand_y = rng.integers(0, self.height - 4, 60)
            hot = self.intensity[cand_y, cand_x] > 0.55 * self.max_heat
            cand_x, cand_y = cand_x[hot], cand_y[hot]

            n = min(wanted, cand_x.size, free.size)
            if n > 0:
                slots = free[:n]
                self.spark_x[slots] = cand_x[:n] + rng.random(n)
                self.spark_y[slots] = cand_y[:n] + rng.random(n)
                self.spark_vx[slots] = rng.uniform(-0.3, 0.3, n) + 0.5 * wind
                self.spark_vy[slots] = -rng.uniform(0.8, 1.8, n)  # up
                self.spark_dx[slots] = self.spark_vx[slots]
                self.spark_dy[slots] = self.spark_vy[slots]
                self.spark_phase[slots] = rng.uniform(0, 2 * np.pi, n)
                self.spark_temp[slots] = 1.0
                self.spark_age[slots] = 0

                # Most sparks cool fast; about 1 in 4 is a hardy ember
                hardy = rng.random(n) < 0.25
                self.spark_cool[slots] = np.where(
                    hardy,
                    rng.uniform(0.015, 0.035, n),
                    rng.uniform(0.07, 0.14, n),
                )

        # 2. Move the sparks that are alive
        alive = np.flatnonzero(self.spark_temp > 0)
        if alive.size == 0:
            return

        temp = self.spark_temp[alive]

        # Vertical: hot sparks float up (buoyancy) and air drag
        # (* 0.95) slows them. A white-hot spark settles at about
        # 1.1 cells/frame upward; as it cools it slows to a gentle drift.
        self.spark_vy[alive] -= 0.06 * temp
        self.spark_vy[alive] *= 0.95

        # Horizontal: random wobble, plus a gentle pull toward the wind
        # speed (2 * wind, the same sideways shift the fire uses)
        self.spark_vx[alive] += rng.normal(0, 0.12, alive.size)
        self.spark_vx[alive] += 0.06 * (2.0 * wind - self.spark_vx[alive])

        dx = self.spark_vx[alive]
        dy = self.spark_vy[alive]

        # In curl mode, the eddies carry the sparks too
        if self.flow_x is not None:
            cx = np.clip(self.spark_x[alive].astype(int), 0, self.width - 1)
            cy = np.clip(self.spark_y[alive].astype(int), 0, self.height - 2)
            dx = dx + self.flow_x[cy, cx]
            dy = dy + self.flow_y[cy, cx]

        self.spark_x[alive] += dx
        self.spark_y[alive] += dy
        # Remember the last step so the trail can point backwards along it
        self.spark_dx[alive] = dx
        self.spark_dy[alive] = dy
        self.spark_age[alive] += 1

        # 3. Cooling depends on the heat around the spark.
        #    local = 1 inside the hottest flame, 0 in cold air.
        #    Each step it loses (cool * (1 - local)) of its temperature:
        #    nothing in the hottest flame, part of its rate in a cooler
        #    flame, and its full rate in cold air (about 10% per step for
        #    normal sparks, about 2.5% for hardy embers).
        cx = np.clip(self.spark_x[alive].astype(int), 0, self.width - 1)
        cy = np.clip(self.spark_y[alive].astype(int), 0, self.height - 1)
        local = np.clip(self.intensity[cy, cx] / self.max_heat, 0, 1)
        temp = temp * (1 - self.spark_cool[alive] * (1 - local))

        # 4. Remove sparks that cooled down or flew off the screen
        x, y = self.spark_x[alive], self.spark_y[alive]
        off = (x < 0) | (x >= self.width) | (y < 0) | (y >= self.height)
        temp[(temp < 0.03) | off] = 0
        self.spark_temp[alive] = temp

    def clear_sparks(self):
        self.spark_temp.fill(0)

    def _plot(self, colors, xs, ys, heat):
        """Brighten pixels (xs, ys) to at least the palette colour for heat."""
        xs = np.round(xs).astype(int)
        ys = np.round(ys).astype(int)
        ok = (xs >= 0) & (xs < self.width) & (ys >= 0) & (ys < self.height)
        xs, ys, heat = xs[ok], ys[ok], heat[ok]
        c = self.palette[
            np.clip(heat, 0, self.max_heat).astype(int)
        ].astype(np.float32)
        # Only brighten: a spark never darkens the flame behind it
        colors[ys, xs] = np.maximum(colors[ys, xs], c)

    def get_colors(self, luminosity=1.0):
        indices = np.clip(
            self.intensity, 0, self.max_heat
        ).astype(np.uint8)

        colors = self.palette[indices].astype(np.float32)

        # Draw sparks on top of the fire
        self.render_tick += 1
        alive = np.flatnonzero(self.spark_temp > 0)
        if alive.size:
            x, y = self.spark_x[alive], self.spark_y[alive]
            dx, dy = self.spark_dx[alive], self.spark_dy[alive]
            temp = self.spark_temp[alive]

            # Smooth flicker: each spark pulses at its own phase
            twinkle = 0.8 + 0.2 * np.sin(
                self.spark_phase[alive] + self.render_tick * 0.6
            )

            # Birth flash: extra bright for the first few steps
            flash = 1.0 + 0.5 * np.exp(-self.spark_age[alive] / 3.0)

            # Temperature -> colour, cooling smoothly to black:
            #   temp 1.0 -> white, 0.5 -> yellow,
            #   0.2 -> orange, ~0.05 -> dark red ember
            heat = self.max_heat * 1.15 * temp ** 0.6 * twinkle * flash

            # Trail: 4 cells behind the head, each one dimmer,
            # pointing back along the direction the spark came from
            for k in (4, 3, 2, 1):
                self._plot(
                    colors, x - dx * 0.6 * k, y - dy * 0.6 * k,
                    heat * (1.0 - 0.17 * k)
                )

            # Head: the brightest point
            self._plot(colors, x, y, heat)

        return np.clip(colors * luminosity, 0, 255).astype(np.uint8)
