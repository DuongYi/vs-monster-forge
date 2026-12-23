"""World-space shoulder and hip correctives applied before local Spine baking."""

from math import sin, cos, pi, tau, atan2, exp
import numpy as np


def refine(p, clip, t, rest, pose, pads, parent):
    phi = tau * t
    walk = clip == "Walk"
    wolf = p["type"] == "quadruped"
    steel = p.get("style") == "bronze"
    hit = clip == "Attack_1"
    idle = clip == "Idle"
    dying = clip == "Death"

    def move(k, dx, dy, dr=0):
        v, a = pose[k]
        pose[k] = (v + np.array([dx, dy]), a + dr)

    if wolf:
        sway = sin(phi - 0.45)
        move(
            "mane",
            -3 * sin(phi + 0.5),
            4 * sin(2 * phi - 0.5),
            0.052 * sin(2 * phi - 1),
        )
        move("tip", 3 * sin(phi - 1), 4 * sin(phi - 1), 0.046 * sin(phi - 1))
        if walk:
            move("hip", 1.5 * sway, 2 * sin(2 * phi), 0.018 * sway)
            move("chest", -2 * sway, -2 * sin(2 * phi), -0.024 * sway)
            move("head", 0, 2.5 * sin(2 * phi - 1), 0.02 * sin(2 * phi - 0.65))
        if idle:
            move("chest", 0, -2.5 * sin(phi), 0.02 * sin(phi))
    else:
        stride = sin(phi - 0.27)
        if walk:
            move("hip", 3 * stride, 2.4 * sin(phi * 2 - 0.7), 0.045 * stride)
            move("chest", -3 * stride, 1.3 * sin(phi * 2 - 1.1), -0.062 * stride)
            move(
                "head",
                -4 * sin(phi - 0.6),
                2.8 * sin(phi * 2 - 1.4),
                -0.039 * sin(phi - 0.4),
            )
            move("belt", 1.5 * stride, 2 * sin(phi * 2 - 0.4), 0.048 * stride)
        if idle:
            move(
                "head",
                1.8 * sin(phi - 0.55),
                2.3 * sin(phi - 0.5),
                0.022 * sin(phi - 0.7),
            )
            move("chest", 0, 2 * sin(phi), 0.012 * sin(phi))
        for i in range(2):
            z = (t + 0.5 * i) % 1
            u = min(1, z / 0.42)
            if walk:
                arc = sin(pi * u) ** 2
                lean = sin(tau * u) * sin(pi * u)
                foot = f"leg{i + 1}_2"
                # Zero velocity at both ends of swing. Heel-to-toe roll, fixed stance.
                dx = -(17 if steel else 20) * lean
                angle = (0.185 if steel else 0.245) * lean
                pose[foot] = (
                    rest[foot] + [dx, -(19 if steel else 24) * arc + 0.15 * dx],
                    angle,
                )
                move(f"leg{i + 1}_1", 4 * arc + 0.35 * dx, -3 * arc, -0.06 * arc)
            for j in range(3):
                q = j / 2
                arm = f"arm{i + 3}_{j}"
                if walk:
                    a = phi + pi * i - 0.47 * q
                    x = (10 + 16 * q) * sin(a)
                    dy = -5 * q * cos(a) - 4 * sin(2 * phi - 0.86)
                    pose[arm] = (
                        rest[arm] + [x, dy],
                        -0.075 * sin(a) + 0.075 * q * cos(a),
                    )
                if idle:
                    move(
                        arm,
                        2 * q * sin(phi - 0.6 * q),
                        3 * sin(phi - 0.58 * q),
                        0.025 * sin(phi - q),
                    )
                if hit:
                    pulse = sin(pi * t) ** 2 * exp(-(((t - 0.49) / 0.112) ** 2))
                    move(
                        arm,
                        (18 if i else -8) * pulse * q,
                        (10 if steel else -5) * pulse * q,
                        0.14 * pulse * q,
                    )
        # Rigid two-link follow through keeps fists from flattening on extension.
        if hit:
            for side in (3, 4):
                arm = f"arm{side}_"
                shoulder = pose[arm + "0"][0]
                reach = sin(pi * t) ** 2 * exp(-(((t - 0.49) / 0.125) ** 2))
                draw = sin(pi * t) ** 2 * exp(-(((t - 0.30) / 0.10) ** 2))
                upper = (
                    (-0.40 * reach + 0.14 * draw)
                    if side == 4
                    else (0.16 * reach - 0.1 * draw)
                )
                lower = (
                    (-0.68 * reach - 0.25 * draw)
                    if side == 4
                    else (0.24 * reach + 0.20 * draw)
                )

                def rotate(a, d):
                    return np.array(
                        [cos(a) * d[0] - sin(a) * d[1], sin(a) * d[0] + cos(a) * d[1]]
                    )

                elbow = shoulder + rotate(upper, rest[arm + "1"] - rest[arm + "0"])
                fist = elbow + rotate(lower, rest[arm + "2"] - rest[arm + "1"])
                pose[arm + "0"] = (shoulder, upper * 0.62)
                pose[arm + "1"] = (elbow, (upper + lower) * 0.5)
                pose[arm + "2"] = (fist, lower * 0.84)
    for limb, pad in pads.items():
        root = parent[pad]
        start = limb + "_0"
        end = limb + "_1"
        v, a = pose[root]
        u, b = pose[start]
        d = pose[end][0] - u
        d0 = rest[end] - rest[start]
        ang = atan2(d[1], d[0]) - atan2(d0[1], d0[0])
        follow = atan2(sin(ang), cos(ang))
        base = rest[pad] + 0.48 * (v - rest[root]) + 0.52 * (u - rest[start])
        reach = np.clip((pose[limb + "_2"][0][0] - rest[limb + "_2"][0]) * 0.14, -8, 8)
        pose[pad] = (base + [reach, -2.6 * abs(sin(follow))], a + 0.38 * follow)
