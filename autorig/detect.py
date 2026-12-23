"""Fit a BossStory template using alpha contact bands and image seams."""

from pathlib import Path
import cv2, numpy as np
from PIL import Image
import json


def runs(row):
    ends = np.where(np.diff(np.r_[False, row, False]))[0]
    return [(int(a), int(b)) for a, b in ends.reshape(-1, 2) if b - a >= 15]


def seam(cost, y0, y1, start, end, radius):
    # Vertical minimum-cost path near the anatomical prior.
    xs = np.arange(cost.shape[1])
    trace = []
    prev = np.zeros_like(xs, dtype=float)
    for y, cx in zip(range(y0, y1 + 1), np.linspace(start, end, y1 - y0 + 1)):
        candidates = np.stack([np.roll(prev, d) + abs(d) * 0.08 for d in range(-2, 3)])
        step = candidates.argmin(axis=0) - 2
        prev = candidates.min(axis=0) + cost[y] + ((xs - cx) / radius) ** 2
        trace.append(step)
    x = int(prev.argmin())
    path = []
    for y, d in zip(range(y1, y0 - 1, -1), reversed(trace)):
        path.append([x, y])
        x -= int(d[x])
    return path[::-1][::3] + [path[0]]


def detect(src, name, kind="auto"):
    im = np.array(Image.open(src / "1.png").convert("RGBA"))
    if im.shape != (500, 500, 4):
        raise ValueError("Expected 500 x 500 RGBA")
    mask = (im[:, :, 3] > 96).astype("uint8")
    x, y, w, h = cv2.boundingRect(mask)
    floor = y + h - 1
    bands = runs(mask[floor - 14 : floor - 6].mean(0) > 0.55)
    if kind == "auto":
        if len(bands) not in (2, 3, 4):
            raise ValueError(
                "Ambiguous foot silhouettes. Specify body type or profile."
            )
        kind = "biped" if len(bands) == 2 else "quadruped"
    quad = kind == "quadruped"
    if quad and len(bands) == 3:
        i = np.argmax([b - a for a, b in bands])
        a, b = bands[i]
        m = round(a + 0.43 * (b - a))
        bands[i : i + 1] = [(a, m), (m, b)]
    if len(bands) != (4 if quad else 2):
        raise ValueError("Foot count does not match selected anatomy")
    feet = [(a + b) // 2 for a, b in bands]
    cx = np.mean(feet)
    profile = json.loads(
        (
            Path(__file__).parent / "profiles" / ("28.json" if quad else "32.json")
        ).read_text()
    )
    ref = np.asarray(
        Image.open(
            Path(__file__).parent / "samples" / ("28" if quad else "32") / "1.png"
        ).convert("RGBA")
    )
    X, Y, W, H = cv2.boundingRect((ref[:, :, 3] > 96).astype("uint8"))
    dist = cv2.distanceTransform(mask, cv2.DIST_L2, 5)

    def point(a, b):
        px, py = round(x + (a - X) * w / W), round(y + (b - Y) * h / H)
        crop = dist[py - 10 : py + 11, px - 10 : px + 11]
        if crop.size:
            dy, dx = np.indices(crop.shape)
            v, u = np.unravel_index(
                (crop - 0.08 * ((dy - 10) ** 2 + (dx - 10) ** 2)).argmax(), crop.shape
            )
            px += int(u) - 10
            py += int(v) - 10
        return [px, py]

    body = {k: point(*v) for k, v in profile["body"].items()}
    legs = []
    cuts = []
    arms = []
    gray = cv2.cvtColor(im, cv2.COLOR_RGBA2GRAY)
    edge = cv2.magnitude(
        cv2.Sobel(gray, cv2.CV_32F, 1, 0), cv2.Sobel(gray, cv2.CV_32F, 0, 1)
    )
    cost = (1 - np.clip(edge / 250, 0, 1)) * mask
    splits = [(a[1] + b[0]) // 2 for a, b in zip(bands, bands[1:])]
    upper = floor - round(h * (0.31 if quad else 0.19))
    bounds = [max(0, bands[0][0] - 22), *splits, min(499, bands[-1][1] + 22)]
    for i, (a, b) in enumerate(bands):
        center = feet[i]
        base = point(*profile["legs"][i][0])
        knee_y = round((upper + floor) / 2)
        xs = np.arange(bounds[i], bounds[i + 1])
        knee_x = int(xs[np.argmax(dist[knee_y, xs] - 0.021 * (xs - center) ** 2)])
        legs.append([base, [knee_x, knee_y], [center, floor - round(0.047 * h)]])
        top = upper + round(0.04 * h)
        left, right = bounds[i : i + 2]
        cuts.append(
            [
                [left, 499],
                [left, knee_y],
                [max(left, base[0] - 29), top],
                [min(right, base[0] + 28), top],
                [right, knee_y],
                [right, 499],
            ]
        )
    if quad:
        # Fit the wolf's irregular upper cut lines, including the pendant and tail.
        for i, poly in enumerate(profile["cuts"]):
            cx0, cy0 = profile["legs"][i][-1]
            cuts[i] = [
                [int(round(px + (feet[i] - cx0) * 0.4)), int(round(py + floor - 493))]
                for px, py in poly
            ]
            legs[i][1][0] = int(0.6 * profile["legs"][i][1][0] + 0.4 * legs[i][1][0])
    if not quad:
        body["hip"][0] = round(cx)
        for side in range(2):
            sign = 1 if side else -1
            shoulder, elbow, palm = [point(*v) for v in profile["arms"][side]]
            wrist_y = floor - round(0.21 * h)
            # Locate the inner fur/arm boundary from a contour valley near the hand.
            target = feet[side] - sign * 8
            if side:
                target = feet[side] + round(0.075 * w)
            for yy in range(floor - 23, wrist_y, -1):
                segments = runs(mask[yy])
                if len(segments) >= 2:
                    aa, bb = segments[-1 if side else 0]
                    if (aa - cx) * sign > 0.105 * w and (
                        not side or aa > cx + 0.16 * w
                    ):
                        target = aa if side else bb
                        break
            target = int(
                np.clip(
                    target,
                    cx + sign * 0.20 * w - 0.055 * w,
                    cx + sign * 0.20 * w + 0.055 * w,
                )
            )
            y0 = round(shoulder[1] + 0.04 * h)
            bottom = min(floor - 19, wrist_y + round(h * 0.15))
            # Stop at the last occupied row outside the boot, not its bounding box.
            edge_x = bands[side][side] + sign * 9
            outer = mask[:, edge_x:] if side else mask[:, :edge_x]
            occupied = np.flatnonzero(outer.sum(1) > 4)
            if len(occupied):
                bottom = min(bottom, int(occupied[-1]) + 3)
            if bottom <= y0:
                raise ValueError("Arm contour is occluded, inspect the profile.")
            path = seam(cost, y0, bottom, shoulder[0] - sign * 0.07 * w, target, 14)
            # Follow the outermost component at the armpit and fingertip.
            for pt in path:
                xx, yy = pt
                spans = runs(mask[yy])
                if yy > palm[1] and len(spans) > 1:
                    a, b = spans[-1 if side else 0]
                    if side and a > cx + 0.17 * w:
                        pt[0] = max(a - 4, xx)
                    if not side and b < cx - 0.17 * w:
                        pt[0] = min(b + 4, xx)
                if yy > bottom - 13:
                    edge = bands[side][side]
                    if side:
                        pt[0] = max(pt[0], round(edge - 0.05 * w))
                    else:
                        pt[0] = min(pt[0], round(edge + 0.05 * w))
            for joint in (elbow, palm):
                yy = joint[1]
                inner = min(path, key=lambda v: abs(v[1] - yy))[0]
                xs = np.where(
                    (np.arange(500) - inner) * sign > 0, mask[yy], 0
                ).nonzero()[0]
                if len(xs):
                    joint[0] = int(
                        xs[np.argmax(dist[yy, xs] - 0.009 * (xs - joint[0]) ** 2)]
                    )
            # Use the continuous seam if a thin floating crystal breaks the silhouette.
            for j in range(1, len(path)):
                path[j][0] = int(
                    np.clip(path[j][0], path[j - 1][0] - 6, path[j - 1][0] + 6)
                )
            arms.append([shoulder, elbow, palm])
            border = 499 if side else 0
            cuts.append([[border, y0 + 12], *path, [border, bottom]])
    profile.update(
        name=name,
        source=src.name,
        body=body,
        legs=legs,
        cuts=cuts,
        arms=arms,
        footBoundary=floor - round(0.085 * h),
        detection={
            "method": "alpha bands + distance transform + seam DP",
            "contacts": bands,
            "bounds": [x, y, w, h],
        },
    )
    return profile
