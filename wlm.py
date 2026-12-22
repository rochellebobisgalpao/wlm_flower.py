import math
import os
import random
import shutil
import sys
import time

MESSAGE = ""
PALETTE = "stargazer"
ROTATION_SPEED = 0.35
USE_DARK_BG = True
FPS = 30

PALETTES = {
    "stargazer": {
        "throat": (180, 250, 120),
        "throat_dark": (110, 190, 70),
        "inner": (255, 55, 150),
        "inner_dark": (200, 30, 110),
        "mid": (255, 130, 195),
        "edge": (255, 240, 250),
        "edge_shadow": (230, 190, 220),
        "freckle": (150, 10, 70),
        "anther": (255, 170, 30),
        "anther_hi": (255, 245, 130),
        "filament": (245, 250, 210),
        "accent_inner": (210, 100, 255),
        "accent_edge": (255, 220, 250),
        "stem": (70, 160, 100),
        "stem_hi": (130, 220, 150),
        "leaf": (60, 170, 105),
        "leaf_hi": (150, 240, 165),
        "msg": (255, 110, 170),
    },
    "white": {
        "throat": (190, 250, 130),
        "throat_dark": (130, 200, 85),
        "inner": (225, 235, 250),
        "inner_dark": (180, 195, 220),
        "mid": (240, 245, 255),
        "edge": (255, 255, 255),
        "edge_shadow": (220, 225, 240),
        "freckle": (165, 200, 145),
        "anther": (255, 165, 30),
        "anther_hi": (255, 235, 100),
        "filament": (245, 250, 225),
        "accent_inner": (195, 220, 255),
        "accent_edge": (255, 255, 255),
        "stem": (75, 165, 105),
        "stem_hi": (140, 225, 155),
        "leaf": (65, 175, 110),
        "leaf_hi": (155, 245, 170),
        "msg": (255, 125, 180),
    },
    "tiger": {
        "throat": (255, 235, 90),
        "throat_dark": (220, 170, 40),
        "inner": (255, 85, 30),
        "inner_dark": (190, 40, 15),
        "mid": (255, 145, 45),
        "edge": (255, 225, 130),
        "edge_shadow": (230, 180, 80),
        "freckle": (110, 18, 12),
        "anther": (220, 50, 30),
        "anther_hi": (255, 200, 80),
        "filament": (255, 240, 180),
        "accent_inner": (255, 115, 70),
        "accent_edge": (255, 240, 160),
        "stem": (80, 165, 100),
        "stem_hi": (145, 225, 150),
        "leaf": (70, 175, 105),
        "leaf_hi": (160, 245, 165),
        "msg": (255, 140, 110),
    },
    "violet": {
        "throat": (155, 250, 190),
        "throat_dark": (95, 200, 140),
        "inner": (160, 80, 255),
        "inner_dark": (110, 40, 200),
        "mid": (200, 140, 255),
        "edge": (242, 228, 255),
        "edge_shadow": (205, 185, 235),
        "freckle": (75, 25, 170),
        "anther": (255, 200, 60),
        "anther_hi": (255, 245, 150),
        "filament": (240, 235, 255),
        "accent_inner": (255, 110, 200),
        "accent_edge": (248, 225, 255),
        "stem": (70, 160, 105),
        "stem_hi": (135, 220, 160),
        "leaf": (65, 170, 110),
        "leaf_hi": (150, 240, 175),
        "msg": (235, 130, 255),
    },
}

BG_RGB = (18, 22, 32)
ASPECT = 2.0


def clamp(v, lo, hi):
    return lo if v < lo else (hi if v > hi else v)


def lerp(a, b, t):
    return a + (b - a) * t


def smoothstep(t):
    t = clamp(t, 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def lerp_rgb(c1, c2, t):
    t = clamp(t, 0.0, 1.0)
    return (
        int(c1[0] + (c2[0] - c1[0]) * t),
        int(c1[1] + (c2[1] - c1[1]) * t),
        int(c1[2] + (c2[2] - c1[2]) * t),
    )


def scale_rgb(c, factor):
    return (
        int(clamp(c[0] * factor, 0, 255)),
        int(clamp(c[1] * factor, 0, 255)),
        int(clamp(c[2] * factor, 0, 255)),
    )


def add_rgb(c1, c2, factor=1.0):
    return (
        int(clamp(c1[0] + c2[0] * factor, 0, 255)),
        int(clamp(c1[1] + c2[1] * factor, 0, 255)),
        int(clamp(c1[2] + c2[2] * factor, 0, 255)),
    )


def vec_norm(v):
    length = math.sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2])
    if length < 1e-9:
        return (0.0, -1.0, 0.0)
    return (v[0] / length, v[1] / length, v[2] / length)


def vec_cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def vec_dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


CAM_DIST = 4.2
LIGHT_DIR = vec_norm((-0.45, -0.75, 0.55))


def project(x, y, z, rot_c, rot_s, cx, cy, unit):
    rx = x * rot_c + z * rot_s
    rz = -x * rot_s + z * rot_c
    persp = CAM_DIST / max(0.8, CAM_DIST - rz)
    sx = cx + rx * persp * unit * ASPECT
    sy = cy + y * persp * unit
    depth_shade = clamp(0.58 + 0.42 * ((rz + 0.85) / 1.70), 0.42, 1.10)
    return sx, sy, rz, depth_shade


def shade_point(px, py, pz, nx, ny, nz, rot_c, rot_s, depth_shade, ambient=0.45):
    """Compute a physically-plausible lighting factor for a point + normal."""
    rx = nx * rot_c + nz * rot_s
    rz = -nx * rot_s + nz * rot_c
    lambert = max(0.0, rx * LIGHT_DIR[0] + ny * LIGHT_DIR[1] + rz * LIGHT_DIR[2])
    # Half-lambert wrap for softer falloff
    wrap = (lambert + 1.0) * 0.5
    lit = ambient + (1.0 - ambient) * (wrap ** 1.4)
    return depth_shade * lit


class Canvas:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.chars = [" "] * (w * h)
        self.colors = [None] * (w * h)
        self.zbuf = [-1e9] * (w * h)
        self.aa = [0.0] * (w * h)  # coverage / subpixel weight

    def put(self, x, y, ch, rgb, z=0.0, weight=1.0):
        ix = int(round(x))
        iy = int(round(y))
        if 0 <= ix < self.w and 0 <= iy < self.h:
            idx = iy * self.w + ix
            # Soft z-test: allow nearby z to blend
            if z >= self.zbuf[idx] - 0.02:
                if z > self.zbuf[idx] + 0.005:
                    self.zbuf[idx] = z
                    self.chars[idx] = ch
                    self.colors[idx] = rgb
                    self.aa[idx] = weight
                elif self.colors[idx] is not None and z > self.zbuf[idx] - 0.02:
                    # Blend with existing
                    a = clamp(weight, 0.0, 1.0)
                    self.colors[idx] = lerp_rgb(self.colors[idx], rgb, a * 0.5)
                    if ch != " " and a > 0.6:
                        self.chars[idx] = ch

    def render(self):
        bg_esc = (
            f"\x1b[48;2;{BG_RGB[0]};{BG_RGB[1]};{BG_RGB[2]}m" if USE_DARK_BG else ""
        )
        lines = []
        w = self.w
        chars = self.chars
        colors = self.colors
        for y in range(self.h):
            row_start = y * w
            out = [bg_esc] if bg_esc else []
            last_rgb = None
            for x in range(w):
                idx = row_start + x
                ch = chars[idx]
                rgb = colors[idx]
                if ch == " " or rgb is None:
                    out.append(" ")
                else:
                    if rgb != last_rgb:
                        out.append(f"\x1b[38;2;{rgb[0]};{rgb[1]};{rgb[2]}m")
                        last_rgb = rgb
                    out.append(ch)
            lines.append("".join(out))
        return "\x1b[H" + "\n".join(lines) + "\x1b[0m"


def make_particles():
    rng = random.Random(42)
    stars = [
        (0.89, 0.09, 0.0, (95, 255, 175)),
        (0.11, 0.80, 2.1, (95, 255, 175)),
        (0.14, 0.14, 4.0, (130, 225, 255)),
        (0.92, 0.85, 1.2, (130, 225, 255)),
    ]
    hearts = [
        {"x": 0.08, "y": 0.22, "speed": 0.012, "phase": 0.2},
        {"x": 0.10, "y": 0.72, "speed": 0.010, "phase": 2.4},
        {"x": 0.90, "y": 0.60, "speed": 0.011, "phase": 4.1},
        {"x": 0.88, "y": 0.24, "speed": 0.009, "phase": 1.3},
    ]
    sparkles = []
    for _ in range(56):
        sx = rng.uniform(0.02, 0.98)
        sy = rng.uniform(0.03, 0.93)
        if 0.24 < sx < 0.76 and 0.22 < sy < 0.78:
            continue
        sparkles.append(
            (sx, sy, rng.uniform(0, 6.28), rng.choice([".", "o", "*", "+", "·"]))
        )
    drifters = []
    for _ in range(8):
        drifters.append(
            {
                "x": rng.uniform(0.05, 0.95),
                "y": rng.uniform(0.05, 0.82),
                "vx": rng.uniform(0.006, 0.014),
                "phase": rng.uniform(0, 6.28),
                "ch": rng.choice(["<", ">", "o"]),
                "color": rng.choice(
                    [(255, 115, 155), (255, 175, 215), (255, 210, 95)]
                ),
            }
        )
    return stars, hearts, sparkles, drifters


def draw_stem_3d(cv, p0, p1, p2, progress, rot_c, rot_s, cx, cy, unit, pal):
    if progress <= 0.0:
        return
    steps = max(26, int(unit * 3.0))
    max_i = int(steps * clamp(progress, 0.0, 1.0))
    prev_sx, prev_sy = None, None
    for i in range(max_i + 1):
        t = i / steps
        mt = 1.0 - t
        x = mt * mt * p0[0] + 2 * mt * t * p1[0] + t * t * p2[0]
        y = mt * mt * p0[1] + 2 * mt * t * p1[1] + t * t * p2[1]
        z = mt * mt * p0[2] + 2 * mt * t * p1[2] + t * t * p2[2]

        sx, sy, rz, shade = project(x, y, z, rot_c, rot_s, cx, cy, unit)
        if prev_sx is not None:
            dx = sx - prev_sx
            dy = sy - prev_sy
            slope = dx / (abs(dy) + 1e-4)
            if slope < -0.6:
                ch = "\\"
            elif slope > 0.6:
                ch = "/"
            else:
                ch = "|" if i % 5 else "¦"
        else:
            ch = "|"
        prev_sx, prev_sy = sx, sy

        # Stem has a subtle vertical gradient and lighter highlight on one side
        base_col = lerp_rgb(pal["stem"], pal["stem_hi"], t * 0.7)
        rgb = scale_rgb(base_col, shade * 1.02)
        cv.put(sx, sy, ch, rgb, 5.0 + rz)
        # Highlight on the right side for a rounded feel
        if t > 0.15 and t < 0.95:
            hi = scale_rgb(pal["stem_hi"], shade * 1.05)
            cv.put(sx + 1, sy, ch, hi, 4.97 + rz, weight=0.6)


def draw_v_foliage_3d(cv, base, progress, t_now, rot_c, rot_s, cx, cy, unit, pal):
    """Denser, more natural foliage cone + arching lance leaves."""
    if progress <= 0.01:
        return

    # 1. Cone of radiating stems/fillers
    num_rays = 28
    steps = max(16, int(unit * 1.6))
    for idx in range(num_rays):
        ang = (idx / num_rays) * math.tau + math.sin(t_now * 0.4 + idx) * 0.02
        ca, sa = math.cos(ang), math.sin(ang)
        top_r = lerp(0.44, 0.66, (idx % 3) / 2.0) * progress
        top_y = base[1] - lerp(0.60, 0.86, (idx % 2)) * progress
        prev_sx, prev_sy = None, None
        for s in range(1, steps + 1):
            u = s / steps
            r = top_r * (u ** 0.90)
            # gentle sway
            sway = math.sin(t_now * 1.2 + u * 3.0 + idx) * 0.008 * u
            x = base[0] + ca * r + sway
            y = lerp(base[1], top_y, u)
            z = base[2] + sa * r + sway * 0.5
            sx, sy, rz, shade = project(x, y, z, rot_c, rot_s, cx, cy, unit)
            if prev_sx is not None:
                slope = (sx - prev_sx) / (abs(sy - prev_sy) + 1e-4)
                ch = (
                    "\\"
                    if slope < -0.5
                    else ("/" if slope > 0.5 else ("|" if s % 2 else "+"))
                )
            else:
                ch = "|"
            prev_sx, prev_sy = sx, sy

            rgb = scale_rgb(
                lerp_rgb(pal["stem"], pal["leaf_hi"], u * 0.8), shade * 0.95
            )
            if (idx * 7 + s * 13 + int(t_now * 3)) % 31 == 0:
                rgb = scale_rgb((200, 255, 210), shade)
            cv.put(sx, sy, ch, rgb, 4.95 + rz)

    # 2. Arching lance-shaped lily leaves
    num_leaves = 10
    leaf_steps = max(18, int(unit * 1.8))
    max_s = int(leaf_steps * progress)
    for i in range(num_leaves):
        ang = (i / num_leaves) * math.tau + 0.22
        ca, sa = math.cos(ang), math.sin(ang)
        pa, psa = -sa, ca

        reach = 0.86 if i % 2 == 0 else 0.66
        tip_y = -0.12 if i % 2 == 0 else 0.16
        p0 = (base[0] + ca * 0.06, base[1] - 0.18, base[2] + sa * 0.06)
        p1 = (
            base[0] + ca * (reach * 0.58),
            lerp(p0[1], tip_y, 0.55) - 0.16,
            base[2] + sa * (reach * 0.58),
        )
        p2 = (base[0] + ca * reach, tip_y, base[2] + sa * reach)

        # subtle per-leaf sway
        leaf_sway = math.sin(t_now * 1.5 + i * 0.9) * 0.010

        for s in range(max_s + 1):
            u = s / leaf_steps
            mt = 1.0 - u
            cx3 = mt * mt * p0[0] + 2 * mt * u * p1[0] + u * u * p2[0] + leaf_sway
            cy3 = mt * mt * p0[1] + 2 * mt * u * p1[1] + u * u * p2[1]
            cz3 = mt * mt * p0[2] + 2 * mt * u * p1[2] + u * u * p2[2] + leaf_sway * 0.4

            half_w = math.sin(u * math.pi) ** 0.9 * 0.075
            base_col = lerp_rgb(pal["leaf"], pal["leaf_hi"], u)

            for wi in (-2, -1, 0, 1, 2):
                if abs(wi) > 0 and half_w < 0.028:
                    continue
                off = (wi / 2.0) * half_w
                sx, sy, rz, shade = project(
                    cx3 + pa * off, cy3, cz3 + psa * off, rot_c, rot_s, cx, cy, unit
                )
                # central vein highlight, edges darker
                edge_dark = 1.0 - abs(wi) * 0.06
                if wi == 0:
                    ch = "=" if half_w > 0.035 else "-"
                    rgb = scale_rgb(lerp_rgb(base_col, pal["leaf_hi"], 0.35), shade * 1.05)
                else:
                    ch = "~" if u > 0.7 else "-"
                    rgb = scale_rgb(base_col, shade * edge_dark)
                cv.put(sx, sy, ch, rgb, 5.05 + rz)


def draw_lily_3d(
    cv, center, axis, size, bloom, pal, t_now, rot_c, rot_s, cx, cy, unit, accent=False
):
    """More realistic 3D lily with curved petals, midrib, freckles, and stamens."""
    if bloom <= 0.03:
        return

    fx, fy, fz = center
    fwd = vec_norm(axis)
    ref = (0.0, 0.0, 1.0) if abs(fwd[1]) > 0.94 else (0.0, -1.0, 0.0)
    right = vec_norm(vec_cross(ref, fwd))
    up = vec_norm(vec_cross(fwd, right))

    petal_len = size * (0.36 + 0.72 * bloom)
    max_w = petal_len * (0.19 + 0.15 * bloom)

    inner_col = pal["accent_inner"] if accent else pal["inner"]
    inner_dark = pal["inner_dark"]
    mid_col = pal["mid"]
    edge_col = pal["accent_edge"] if accent else pal["edge"]
    edge_shadow = pal["edge_shadow"]
    throat_col = pal["throat"]
    throat_dark = pal["throat_dark"]
    freckle_col = pal["freckle"]

    u_steps = clamp(int(petal_len * unit * 3.0), 14, 28)
    shimmer_tick = int(t_now * 4.0)

    # Draw petals in two passes: back petals (3,5,1) then front (0,2,4)
    # so the front ones naturally occlude the back.
    petal_order = [3, 5, 1, 0, 2, 4]

    for k in petal_order:
        phi = k * (math.pi / 3.0)
        is_inner = (k % 2 == 1)
        cphi, sphi = math.cos(phi), math.sin(phi)

        rad = (
            right[0] * cphi + up[0] * sphi,
            right[1] * cphi + up[1] * sphi,
            right[2] * cphi + up[2] * sphi,
        )
        tan = (
            -right[0] * sphi + up[0] * cphi,
            -right[1] * sphi + up[1] * cphi,
            -right[2] * sphi + up[2] * cphi,
        )

        p_len = petal_len * (0.96 if is_inner else 1.05)
        p_w = max_w * (1.05 if is_inner else 0.95)
        layer_off = 0.018 if is_inner else 0.0

        # Petal sway (wind)
        sway_phase = k * 1.7 + t_now * 1.3
        sway_amp = 0.006 + 0.004 * bloom

        for ui in range(1, u_steps + 1):
            u = ui / u_steps
            flare = lerp(0.24, 1.06, bloom)
            # Rounded base -> flared tip
            r_dist = p_len * flare * (u ** 0.86)
            # Forward curl: petal dips back near base, then curves outward
            f_dist = (
                p_len
                * (
                    0.50 * math.sin(u * math.pi * 0.72) * (1.14 - 0.30 * bloom)
                    - 0.22 * bloom * (u ** 2.4)
                )
                + layer_off
            )

            # Petal width profile: narrow at base, widest ~40%, tapering to tip
            width_profile = math.sin((u ** 0.75) * math.pi) ** 0.8
            half_w = p_w * width_profile * 2.6
            if half_w < 1e-4:
                half_w = 1e-4

            n_half = clamp(int(math.ceil(half_w * unit * ASPECT * 1.3)), 1, 8)

            bx = fx + rad[0] * r_dist + fwd[0] * f_dist
            by = fy + rad[1] * r_dist + fwd[1] * f_dist
            bz = fz + rad[2] * r_dist + fwd[2] * f_dist

            # Add sway to outer part of petal
            sway = math.sin(sway_phase + u * 2.5) * sway_amp * u
            bx += right[0] * sway
            by += right[1] * sway
            bz += right[2] * sway

            for vi in range(-n_half, n_half + 1):
                v = vi / max(1, n_half)
                edge_ratio = abs(v)
                # Petal cup: edges curl slightly forward toward the throat
                cup = -0.16 * half_w * (1.0 - v * v)
                px = bx + tan[0] * (v * half_w) + fwd[0] * cup
                py = by + tan[1] * (v * half_w) + fwd[1] * cup
                pz = bz + tan[2] * (v * half_w) + fwd[2] * cup

                # Surface normal for lighting: mostly along fwd, tilted by v
                nx = fwd[0] + tan[0] * v * 0.9
                ny = fwd[1] + tan[1] * v * 0.9
                nz = fwd[2] + tan[2] * v * 0.9
                nlen = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
                nx, ny, nz = nx / nlen, ny / nlen, nz / nlen

                sx, sy, rz, depth_shade = project(
                    px, py, pz, rot_c, rot_s, cx, cy, unit
                )
                light = shade_point(
                    px, py, pz, nx, ny, nz, rot_c, rot_s, depth_shade, ambient=0.42
                )

                # Color selection
                if u < 0.20:
                    # Throat region — darker green-yellow
                    rgb = lerp_rgb(throat_dark, throat_col, u / 0.20)
                    ch = "+" if u < 0.10 else "o"
                else:
                    rim_t = clamp(
                        edge_ratio * 0.78 + max(0.0, u - 0.62) * 1.7, 0.0, 1.0
                    )
                    if rim_t < 0.45:
                        rgb = lerp_rgb(inner_col, mid_col, rim_t / 0.45)
                    elif rim_t < 0.8:
                        rgb = lerp_rgb(mid_col, edge_col, (rim_t - 0.45) / 0.35)
                    else:
                        rgb = lerp_rgb(edge_col, edge_shadow, (rim_t - 0.8) / 0.2)

                    # Midrib highlight
                    if edge_ratio < 0.12 and u > 0.3:
                        rgb = lerp_rgb(rgb, (255, 255, 255), 0.22)

                    # Freckles in the throat / lower petal
                    cell_hash = (
                        int(u * 15) * 41 + int((v + 2.0) * 12) * 23 + k * 11
                    ) % 17
                    if 0.22 <= u <= 0.62 and edge_ratio < 0.55 and cell_hash == 0:
                        rgb = freckle_col
                        ch = ":"
                    elif u > 0.90:
                        ch = "*" if (ui + vi + shimmer_tick) % 8 == 0 else "."
                    elif edge_ratio > 0.78:
                        ch = "o" if (ui + vi) % 2 == 0 else "0"
                    elif edge_ratio < 0.20:
                        rgb = lerp_rgb(rgb, (255, 255, 255), 0.18)
                        ch = "O" if u < 0.60 else "o"
                    else:
                        ch = "0" if (ui + vi) % 3 == 0 else "o"

                # Occasional sparkle
                if (ui * 23 + (vi + 9) * 31 + k * 17 + shimmer_tick) % 91 == 0:
                    rgb = lerp_rgb(rgb, (255, 255, 255), 0.55)
                    ch = "*"

                rgb = scale_rgb(rgb, light)
                cv.put(sx, sy, ch, rgb, 5.1 + rz + (0.02 if is_inner else 0.0))

    # Central pistil
    sx, sy, rz, shade = project(
        fx + fwd[0] * 0.035,
        fy + fwd[1] * 0.035,
        fz + fwd[2] * 0.035,
        rot_c,
        rot_s,
        cx,
        cy,
        unit,
    )
    cv.put(sx, sy, "@", scale_rgb(throat_col, shade * 1.05), 5.16 + rz)

    # Stamens with anthers
    stamen_prog = smoothstep((bloom - 0.30) / 0.70)
    if stamen_prog > 0.05:
        s_len = petal_len * 0.68 * stamen_prog
        s_steps = max(6, int(s_len * unit * 2.2))
        for i in range(6):
            ang = (
                i * (math.tau / 6.0)
                + 0.30
                + math.sin(t_now * 1.6 + i * 1.1) * 0.07
            )
            ca, sa = math.cos(ang), math.sin(ang)
            s_rad = (
                right[0] * ca + up[0] * sa,
                right[1] * ca + up[1] * sa,
                right[2] * ca + up[2] * sa,
            )
            for st in range(1, s_steps + 1):
                u = st / s_steps
                fd = s_len * (0.94 * u)
                rd = s_len * 0.38 * (u ** 1.5)
                # gentle sway on anther ends
                sw = math.sin(t_now * 2.2 + i * 1.9) * 0.006 * u
                px = fx + fwd[0] * fd + s_rad[0] * rd + right[0] * sw
                py = fy + fwd[1] * fd + s_rad[1] * rd + right[1] * sw
                pz = fz + fwd[2] * fd + s_rad[2] * rd + right[2] * sw
                sx, sy, rz, shade = project(px, py, pz, rot_c, rot_s, cx, cy, unit)
                if st < s_steps:
                    f_col = scale_rgb(
                        lerp_rgb(pal["filament"], throat_col, u * 0.4), shade
                    )
                    cv.put(sx, sy, "|", f_col, 5.18 + rz)
                else:
                    pulse = 0.5 + 0.5 * math.sin(t_now * 4.0 + i * 1.7)
                    a_col = scale_rgb(
                        lerp_rgb(pal["anther"], pal["anther_hi"], pulse), shade * 1.05
                    )
                    a_ch = "0" if pulse > 0.45 else "@"
                    cv.put(sx, sy, a_ch, a_col, 5.22 + rz)
                    # small halo
                    cv.put(
                        sx + 1,
                        sy,
                        ".",
                        scale_rgb(pal["anther_hi"], shade * 0.7),
                        5.20 + rz,
                        weight=0.5,
                    )


def draw_bud_3d(cv, center, axis, size, growth, pal, rot_c, rot_s, cx, cy, unit):
    """Slender, tapered 3D lily bud with sepal hints."""
    if growth <= 0.05:
        return
    fx, fy, fz = center
    fwd = vec_norm(axis)
    length = size * growth
    steps = max(10, int(length * unit * 2.6))
    for i in range(steps + 1):
        u = i / steps
        px = fx + fwd[0] * length * u
        py = fy + fwd[1] * length * u
        pz = fz + fwd[2] * length * u
        sx, sy, rz, shade = project(px, py, pz, rot_c, rot_s, cx, cy, unit)
        if u < 0.30:
            rgb = lerp_rgb(pal["stem"], pal["stem_hi"], u / 0.30)
            ch = "o"
        elif u < 0.78:
            rgb = lerp_rgb(pal["inner"], pal["edge"], (u - 0.30) / 0.48)
            ch = "0"
        else:
            rgb = lerp_rgb(pal["edge"], (255, 255, 255), (u - 0.78) / 0.22)
            ch = "^" if fwd[1] < -0.5 else "*"
        rgb = scale_rgb(rgb, shade * 1.02)
        cv.put(sx, sy, ch, rgb, 5.12 + rz)
        # side highlight
        if 0.15 < u < 0.70:
            side_col = scale_rgb(lerp_rgb(rgb, (255, 255, 255), 0.25), shade)
            cv.put(sx + 1, sy, "o", side_col, 5.10 + rz, weight=0.7)
            cv.put(sx - 1, sy, "o", scale_rgb(rgb, 0.85), 5.08 + rz, weight=0.7)


def draw_ambient(cv, stars, hearts, sparkles, drifters, t_now):
    w, h = cv.w, cv.h

    for sx_f, sy_f, phase, ch in sparkles:
        twinkle = 0.45 + 0.55 * math.sin(t_now * 2.2 + phase)
        if twinkle < 0.28:
            continue
        x = int(sx_f * w)
        y = int(sy_f * h)
        col = scale_rgb((215, 228, 248), twinkle)
        cv.put(x, y, ch, col, 1.0)
        if ch == "o" and twinkle > 0.65:
            cv.put(x + 2, y, ".", scale_rgb((180, 195, 220), twinkle * 0.7), 1.0)

    for sx_f, sy_f, phase, base_col in stars:
        pulse = 0.55 + 0.45 * math.sin(t_now * 2.6 + phase)
        x = int(sx_f * w)
        y = int(sy_f * h)
        hi = lerp_rgb(base_col, (255, 255, 255), pulse * 0.4)
        arm = scale_rgb(base_col, 0.6 + 0.4 * pulse)
        cv.put(x, y, "+", hi, 1.5)
        if pulse > 0.35:
            cv.put(x, y - 1, "|", arm, 1.5)
            cv.put(x, y + 1, "|", arm, 1.5)
            cv.put(x - 2, y, "-", arm, 1.5)
            cv.put(x + 2, y, "-", arm, 1.5)
        if pulse > 0.80:
            cv.put(x - 1, y, ".", hi, 1.4)
            cv.put(x + 1, y, ".", hi, 1.4)

    for h_obj in hearts:
        y_norm = (h_obj["y"] - t_now * h_obj["speed"]) % 0.88 + 0.04
        x_norm = h_obj["x"] + math.sin(t_now * 1.0 + h_obj["phase"]) * 0.012
        x = int(x_norm * w)
        y = int(y_norm * h)
        glow = 0.75 + 0.25 * math.sin(t_now * 3.0 + h_obj["phase"])
        col = scale_rgb((255, 110, 170), glow)
        for i, c in enumerate("(V)"):
            cv.put(x - 1 + i, y, c, col, 2.0)
        cv.put(x, y + 1, "V", scale_rgb(col, 0.9), 2.0)

    for d in drifters:
        x_norm = (d["x"] + t_now * d["vx"]) % 1.0
        y_norm = d["y"] + math.sin(t_now * 1.6 + d["phase"]) * 0.02
        cv.put(int(x_norm * w), int(y_norm * h), d["ch"], d["color"], 1.3)


def draw_message(cv, text, t_now, reveal, pal):
    if not text or reveal <= 0.0:
        return
    msg_y = cv.h - 2
    cx = cv.w // 2
    shown_len = int(len(text) * clamp(reveal, 0.0, 1.0))
    shown = text[:shown_len]
    start_x = cx - len(text) // 2

    pulse = 0.82 + 0.18 * math.sin(t_now * 2.6)
    base_col = scale_rgb(pal["msg"], pulse)
    dim_col = scale_rgb(pal["msg"], 0.42 * pulse)

    for i in range(len(text)):
        if (i + int(t_now * 5)) % 4 != 0:
            if msg_y - 1 >= 0:
                cv.put(
                    start_x + i,
                    msg_y - 1,
                    ":" if i % 3 == 0 else ".",
                    dim_col,
                    20.0,
                )
            if msg_y + 1 < cv.h:
                cv.put(
                    start_x + i,
                    msg_y + 1,
                    "." if i % 2 == 0 else ":",
                    dim_col,
                    20.0,
                )

    for i, ch in enumerate(shown):
        glow = lerp_rgb(
            base_col,
            (255, 235, 248),
            0.35 if (i - int(t_now * 8)) % 9 == 0 else 0.0,
        )
        cv.put(start_x + i, msg_y, ch, glow, 20.5)


def build_bouquet_3d():
    """Balanced 360-degree 3D bouquet of lilies and buds."""
    lilies = [
        ((0.0, -0.45, 0.0), (0.18, -0.92, 0.34), 0.30, 1.2, False),
    ]

    for i in range(3):
        ang = i * (math.tau / 3.0) + 0.35
        r = 0.47
        cx_, cz_ = math.cos(ang) * r, math.sin(ang) * r
        axis = (math.cos(ang) * 0.72, -0.68, math.sin(ang) * 0.72)
        lilies.append(((cx_, -0.25, cz_), axis, 0.26, 1.6 + i * 0.18, False))

    for i in range(3):
        ang = i * (math.tau / 3.0) + 0.35 + math.pi / 3.0
        r = 0.64
        cx_, cz_ = math.cos(ang) * r, math.sin(ang) * r
        axis = (math.cos(ang) * 0.86, -0.46, math.sin(ang) * 0.86)
        lilies.append(((cx_, 0.02, cz_), axis, 0.22, 2.1 + i * 0.18, True))

    buds = []
    for i in range(3):
        ang = i * (math.tau / 3.0) + 0.35 + math.pi / 3.0
        r = 0.27
        bx, bz = math.cos(ang) * r, math.sin(ang) * r
        axis = (math.cos(ang) * 0.42, -0.90, math.sin(ang) * 0.42)
        buds.append(((bx, -0.52, bz), axis, 0.18, 1.5 + i * 0.12))

    return lilies, buds


def main():
    os.system("")
    pal = PALETTES.get(PALETTE, PALETTES["stargazer"])
    stars, hearts, sparkles, drifters = make_particles()
    lilies, buds = build_bouquet_3d()
    base = (0.0, 0.78, 0.0)

    sys.stdout.write("\x1b[?25l\x1b[2J")
    sys.stdout.flush()
    start_time = time.monotonic()

    try:
        while True:
            frame_start = time.monotonic()
            t_now = frame_start - start_time

            cols, lines = shutil.get_terminal_size((100, 36))
            w = max(48, cols)
            h = max(20, lines - 1)

            cv = Canvas(w, h)
            cx = w * 0.5
            cy = h * 0.48
            unit = min((w - 6) / 3.6, (h - 5) / 1.85)

            rot = t_now * ROTATION_SPEED
            rot_c = math.cos(rot)
            rot_s = math.sin(rot)
            bob = math.sin(t_now * 1.4) * 0.015

            stem_prog = smoothstep(t_now / 1.7)
            leaf_prog = smoothstep((t_now - 0.35) / 1.8)
            msg_prog = smoothstep((t_now - 2.4) / 1.7)

            draw_ambient(cv, stars, hearts, sparkles, drifters, t_now)

            draw_v_foliage_3d(
                cv, base, leaf_prog, t_now, rot_c, rot_s, cx, cy, unit, pal
            )

            for (bx, by, bz), baxis, bsize, bdelay in buds:
                target = (bx, by + bob, bz)
                ctrl = (bx * 0.42, lerp(base[1], target[1], 0.52), bz * 0.42)
                draw_stem_3d(
                    cv, base, ctrl, target, stem_prog, rot_c, rot_s, cx, cy, unit, pal
                )
                bud_g = smoothstep((t_now - bdelay) / 1.1)
                draw_bud_3d(
                    cv, target, baxis, bsize, bud_g, pal, rot_c, rot_s, cx, cy, unit
                )

            for (lx, ly, lz), laxis, lsize, ldelay, is_acc in lilies:
                target = (lx, ly + bob, lz)
                ctrl = (lx * 0.38, lerp(base[1], target[1], 0.48), lz * 0.38)
                draw_stem_3d(
                    cv, base, ctrl, target, stem_prog, rot_c, rot_s, cx, cy, unit, pal
                )

                bloom = smoothstep((t_now - ldelay) / 1.4)
                draw_lily_3d(
                    cv,
                    target,
                    laxis,
                    lsize,
                    bloom,
                    pal,
                    t_now,
                    rot_c,
                    rot_s,
                    cx,
                    cy,
                    unit,
                    accent=is_acc,
                )

            draw_message(cv, MESSAGE, t_now, msg_prog, pal)

            sys.stdout.write(cv.render())
            sys.stdout.flush()

            elapsed = time.monotonic() - frame_start
            sleep_time = (1.0 / FPS) - elapsed
            if sleep_time > 0:
                time.sleep(sleep_time)

    except KeyboardInterrupt:
        pass
    finally:
        sys.stdout.write("\x1b[0m\x1b[?25h\n")
        sys.stdout.flush()


if __name__ == "__main__":
    main()