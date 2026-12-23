"""Build a Spine 4.2 review rig from a 500px BossStory profile."""

from pathlib import Path
from motion03 import refine
import json, math, subprocess, argparse, tempfile, shutil
import cv2, numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent


def read(path):
    return json.loads(path.read_text())


def rot(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s], [s, c]])


def smooth(t):
    t = min(1, max(0, t))
    return t * t * (3 - 2 * t)


def sample(frames, t, loop):
    n = len(frames) - 1
    x = t * n
    i = min(n - 1, int(x))
    u = x - i

    def at(j):
        return frames[j % n if loop else min(n, max(j, 0))]

    a, b, c, d = [at(j) for j in (i - 1, i, i + 1, i + 2)]
    result = {}
    for k in b:
        v, w, y, z = map(np.asarray, (a[k], b[k], c[k], d[k]))
        result[k] = w + 0.5 * u * (
            (y - v) + u * ((2 * v - 5 * w + 4 * y - z) + u * (3 * (w - y) + z - v))
        )
    return result


def build(p, src, out, layers=None):
    quad = p["type"] == "quadruped"
    if p["type"] not in ("quadruped", "biped") or len(p["legs"]) != (4 if quad else 2):
        raise ValueError("Wrong leg count")
    limbs = p["legs"] + p.get("arms", [])
    assert len(limbs) == len(p["cuts"]) == 4

    def load(n):
        a = np.array(Image.open(src / f"{n}.png").convert("RGBA"))
        if a.shape != (500, 500, 4) or a[:, :, 3].min() != 0:
            raise ValueError("Use transparent 500x500 sprites")
        return a

    base = load(1) if layers is None else layers["body"]
    body = base.copy()
    parts = {}
    rest = {
        "root": np.array([250, 494]),
        **{k: np.array(v) for k, v in p["body"].items()},
    }
    parent = {
        k: dict(
            chest="hip",
            head="chest",
            tail="hip",
            tip="tail",
            mane="chest",
            ruff="chest",
            earL="head",
            earR="head",
            belt="hip",
        ).get(k, "root")
        for k in p["body"]
    }
    groups = {}
    for i, (limb, polygon) in enumerate(zip(limbs, p["cuts"])):
        key = ("leg" if i < len(p["legs"]) else "arm") + str(i + 1)
        prev = "hip" if i < 2 else "chest"
        groups[key] = [prev]
        for j, xy in enumerate(limb):
            k = key + "_" + str(j)
            rest[k] = np.array(xy)
            parent[k] = prev
            prev = k
            groups[key].append(k)
        if layers is not None:
            parts[key]=layers[key]
            continue
        mask = cv2.fillPoly(
            np.zeros((500, 500), np.uint8), [np.array(polygon, np.int32)], 255
        )
        if i >= 2 and not quad:
            # The front arm owns pixels where sleeve and leg overlap.
            for leg in parts.values():
                leg[:, :, 3] &= cv2.bitwise_not(mask)
        layer = base.copy()
        layer[:, :, 3] &= mask
        body[:, :, 3] &= cv2.bitwise_not(cv2.erode(mask, np.ones((9, 9), np.uint8)))
        parts[key] = layer
    if layers is None:
        if not quad:
            # Partition the whole boot band, including pixels obscured by a glove.
            yy, xx = np.indices((500, 500))
            split = round(np.mean([leg[-1][0] for leg in p["legs"]]))
            for i in range(2):
                pad = parts["leg" + str(i + 1)]
                zone = (yy >= p.get("footBoundary", 445)) & (
                    (xx < split) if i == 0 else (xx >= split)
                )
                zone &= (parts["arm3"][:, :, 3] == 0) & (parts["arm4"][:, :, 3] == 0)
                pad[zone] = base[zone]
        # Assign stray toe pixels to their limb rather than leaving them on the torso.
        yy0, xx0 = np.indices((500, 500))
        boundary = p.get("footBoundary", 445)
        low = (yy0 >= boundary) & (base[:, :, 3] > 0)
        centers = np.array([q[2][0] for q in p["legs"]])
        nearest = np.argmin(abs(xx0[:, :, None] - centers), axis=2)
        missing = low & ~np.any([a[:, :, 3] > 0 for a in parts.values()], axis=0)
        for i in range(len(centers)):
            select = missing & (nearest == i)
            parts["leg" + str(i + 1)][select] = base[select]
        body[low, 3] = 0
        # Add a short overlap to the top of each limb to hide small seam openings.
        for key, layer in parts.items():
            original = layer.copy()
            for offset in range(2, 13, 2):
                shifted = np.roll(original, -offset, axis=0)
                hit = (
                    (layer[:, :, 3] == 0)
                    & (shifted[:, :, 3] > 90)
                    & (base[:, :, 3] > 100)
                    & (yy0 < rest[groups[key][2]][1])
                )
                layer[hit] = base[hit]
        for layer in [body, *parts.values()]:
            n, lab, stats, _ = cv2.connectedComponentsWithStats(
                (layer[:, :, 3] > 5).astype(np.uint8)
            )
            for idx0 in range(1, n):
                if stats[idx0, 4] < (150 if quad and layer is body else 85):
                    layer[lab == idx0, 3] = 0
        # Thin torso strips can stay connected between adjacent paw masks.
        if quad:
            for x0, y0, x1, y1 in p.get("seamGaps", []):
                body[y0:y1, x0:x1, 3] = 0
        # Optional independent artist replacement layers on the same rig.
        replacements = p.get("repairs", {})
        for key, spec in replacements.items():
            if key not in parts:
                raise ValueError("Unknown repair layer " + key)
            path = ROOT / "repairs" / spec["folder"] / spec["file"]
            sprite = Image.open(path).convert("RGBA")
            if "cell" in spec:
                index, cols = spec["cell"]
                sprite = sprite.crop(
                    (
                        sprite.width * index // cols,
                        0,
                        sprite.width * (index + 1) // cols,
                        sprite.height,
                    )
                )
            bounds = sprite.getchannel("A").point(lambda a: 255 if a > 32 else 0).getbbox()
            if not bounds:
                raise ValueError("Empty repair layer")
            x0, y0, sw, sh = spec["rect"]
            if not (0 <= x0 < x0 + sw <= 500 and 0 <= y0 < y0 + sh <= 500):
                raise ValueError("Invalid repair rectangle")
            layer = np.zeros_like(base)
            layer[y0 : y0 + sh, x0 : x0 + sw] = np.array(
                sprite.crop(bounds).resize((sw, sh), Image.Resampling.LANCZOS)
            )
            if "tint" in spec:
                layer[:, :, :3] = np.clip(layer[:, :, :3] * spec["tint"], 0, 255)
            parts[key] = layer
    else:
        replacements=p["repairs"]
    # Correctives live under the pelvis and chest, with independent limb follow.
    pads = {}
    for i, label in enumerate(parts):
        pad = ("thigh" if i < 2 else "shoulder") + str(i % 2 + 1)
        parent[pad] = groups[label][0]
        rest[pad] = rest[label + "_0"] + np.array([0, 9])
        pads[label] = pad
    diag = np.full((500, 500, 3), [22, 29, 43], np.uint8)
    for (label, layer), color in zip(
        [("body", body), *parts.items()],
        [
            (100, 115, 146),
            (14, 199, 179),
            (84, 139, 244),
            (253, 160, 72),
            (191, 94, 222),
        ],
    ):
        Image.fromarray(layer).save(out / (label + ".png"))
        hit = layer[:, :, 3] > 64
        diag[hit] = 0.38 * layer[hit, :3] + 0.62 * np.array(color)
    for k, b in parent.items():
        if b != "root":
            cv2.line(
                diag, tuple(rest[k]), tuple(rest[b]), (252, 246, 214), 2, cv2.LINE_AA
            )
        cv2.circle(diag, tuple(rest[k]), 5, (11, 21, 26), -1)
        cv2.circle(diag, tuple(rest[k]), 3, (255, 255, 255), -1)
    Image.fromarray(diag).save(out / "parts.png")
    parts["body"] = body
    groups["body"] = list(p["body"]) + list(pads.values())
    for i, n in enumerate(p["death"] if layers is None else []):
        parts["fall" + str(i)] = load(n)
        groups["fall" + str(i)] = ["root"]
    keys = list(rest)

    def local(pose, k):
        x, r = pose[k]
        y, s = pose[parent[k]]
        a, b = rot(-s) @ (x - y)
        return np.array([a, -b, -math.degrees(r - s)])

    setup = {k: (v, 0) for k, v in rest.items()}
    bones = [dict(name="root")]
    for k in keys[1:]:
        x, y, _ = local(setup, k)
        bones.append(dict(name=k, parent=parent[k], x=x, y=y))
    atlas = np.zeros((1024, 1024, 4), np.uint8)
    txt = "rig.png\nsize:1024,1024\nfilter:Linear,Linear\npma:false\n"
    slots = []
    att = {}
    xx = yy = 4
    row = 0
    # Shelf packing sorted by cropped height. Preserve drawing order separately.
    for key, im in sorted(
        parts.items(), key=lambda x: -cv2.boundingRect(x[1][:, :, 3])[3]
    ):
        x, y, w, h = cv2.boundingRect(im[:, :, 3])
        assert w * h > 0, key
        if xx + w >= 1023:
            xx = 4
            yy += row + 6
            row = 0
        if yy + h >= 1023:
            raise ValueError("Atlas overflow")
        atlas[yy : yy + h, xx : xx + w] = im[y : y + h, x : x + w]
        txt += f"{key}\nbounds:{xx},{yy},{w},{h}\n"
        xx += w + 6
        row = max(h, row)
        nx, ny = (
            (1, 1) if key.startswith("fall") else (math.ceil(w / 12), math.ceil(h / 12))
        )
        pts = [(i, j) for j in range(ny + 1) for i in range(nx + 1)]
        hull = (
            [(0, j) for j in range(ny)]
            + [(i, ny) for i in range(nx)]
            + [(nx, j) for j in range(ny, 0, -1)]
            + [(i, 0) for i in range(nx, 0, -1)]
        )
        pts = hull + list(dict.fromkeys(q for q in pts if q not in set(hull)))
        idx = {q: i for i, q in enumerate(pts)}
        uv = []
        vertices = []
        tri = []
        for i, j in pts:
            u, v = i / nx, j / ny
            uv.extend([u, v])
            point = np.array([x + w * u, y + h * v])
            group = groups[key]
            d = np.array([np.sum((point - rest[b]) ** 2) for b in group])
            nearest = d.argsort()[:4]
            weights = np.exp(
                -(d[nearest] - d.min()) / (2 * (43 if key == "body" else 22) ** 2)
            )
            weights /= weights.sum()
            if key.startswith(("leg", "arm")):
                # Keep the cut line attached to the torso as the wrist or paw lifts.
                anchor = smooth(
                    (
                        rest[group[1]][1]
                        + (54 if key.startswith("arm") else 63)
                        - point[1]
                    )
                    / 46
                )
                if layers is not None:
                    anchor *= .2 if key.startswith("arm") else .54
                weights *= 1 - anchor
                weights[np.where(nearest == 0)[0][0]] += anchor
            if key.startswith("leg"):
                # Blend to a rigid sole across the ankle, not through the shoe.
                sole = smooth((point[1] - rest[group[-1]][1] + 38) / 22)
                weights *= 1 - sole
                weights[np.where(nearest == 3)[0][0]] += sole
            if key in pads:
                pad = pads[key]
                zone = np.linalg.norm((point - rest[pad]) / [49, 48])
                influence = (0.42 if layers is not None else 0.66) * math.exp(-(zone**2))
                if key.startswith("leg"):
                    influence *= 1 - sole
                group = group + [pad]
                nearest = np.append(nearest, 4)
                weights = np.append(weights * (1 - influence), influence)
                keep = weights.argsort()[-4:]
                weights = weights[keep]
                nearest = nearest[keep]
                weights /= weights.sum()
            if key=="body" and p.get("stable06"):
                if p["style"]=="bronze":
                    nearest=np.array([group.index("chest")]);weights=np.array([1.])
                elif p["style"]=="wolf":
                    face=smooth((point[0]-250)/72)*smooth((345-point[1])/68)*smooth((point[1]-158)/56)
                    if face:
                        joint=group.index("head")
                        weights*=1-face
                        if joint in nearest: weights[np.where(nearest==joint)[0][0]]+=face
                        else:
                            m=weights.argmin();nearest[m]=joint;weights[m]=face;weights/=weights.sum()
            assert abs(weights.sum() - 1) < 1e-6
            vertices.append(len(nearest))
            for index, z in zip(nearest, weights):
                b = group[index]
                dx, dy = point - rest[b]
                vertices.extend([keys.index(b), dx, -dy, z])
            if i < nx and j < ny:
                a, b, c, e = [
                    idx[q] for q in [(i, j), (i + 1, j), (i, j + 1), (i + 1, j + 1)]
                ]
                tri.extend([a, c, b, b, c, e])
        att[key] = {
            key: dict(
                type="mesh",
                uvs=uv,
                triangles=tri,
                vertices=vertices,
                hull=len(hull),
                width=w,
                height=h,
            )
        }
    order = [list(parts)[i] for i in [1, 3, 0, 2, 4, 5, 6] if i<len(parts)]
    for k, spec in replacements.items():
        if spec.get("front"):
            order.remove(k)
            order.insert(4, k)
    for key in order:
        slots.append(
            dict(
                name=key,
                bone="root",
                **({} if key.startswith("fall") else {"attachment": key}),
            )
        )
    motion = read(ROOT / "reference/motion.json")
    animations = {}
    for clip, frames in motion.items():
        if layers is not None and clip not in ("Walk","Idle"):continue
        walk = clip == "Walk"
        dead = clip == "Death"
        atk = clip == "Attack_1"
        duration = (
            {"Idle": 1.7, "Walk": 1.18, "Attack_1": 1.16, "Death": 1.25}
            if quad
            else {"Idle": 2.4, "Walk": 1.6, "Attack_1": 1.4, "Death": 1.4}
        )[clip]
        tracks = {k: {"translate": [], "rotate": []} for k in parent}
        count = round(duration * 60)
        for i in range(count + 1):
            t = i / count
            f = sample(frames, t, not dead)
            phase = math.tau * t
            sin = math.sin
            pose = setup.copy()
            if quad:
                for k in parent:
                    if k in pads.values():
                        continue
                    x, y, _, r = f[k]
                    v = motion["Idle"][0][k]
                    delta = np.array([x - v[0], v[1] - y]) * p["strength"]
                    if k.startswith("leg") and walk:
                        delta[0] *= 0.74
                    if k.startswith("leg") and atk:
                        delta *= 0.77
                    if k in ("tail", "tip"):
                        delta *= 0.52
                    if walk and k.startswith("leg") and k.endswith("_2"):
                        z = (t - [0.09, 0.59, 0.46, 0.96][int(k[3]) - 1]) % 1
                        u = min(1, z / 0.415)
                        delta[1] = -19 * sin(math.pi * u) ** 2
                        r = -0.23 * sin(math.tau * u) * sin(math.pi * u)
                    pose[k] = (rest[k] + delta, -r * 0.68)
            else:
                wind = smooth(t / 0.32) - smooth((t - 0.32) / 0.17) if atk else 0
                hit = (
                    smooth((t - 0.32) / 0.17) - smooth((t - 0.53) / 0.42) if atk else 0
                )
                drop = smooth(t / 0.38) if dead else 0
                bob = -5 * sin(phase * 2 - 0.86) if walk else 3 * sin(phase)
                shift = np.array(
                    [
                        8 * sin(phase - 0.6)
                        if walk
                        else 23 * hit - 11 * wind - 14 * drop,
                        bob + 15 * hit - 9 * wind + 26 * drop,
                    ]
                )
                for k in p["body"]:
                    fac = {"head": 1.35, "chest": 1.1, "hip": 0.45, "belt": 0.58}.get(
                        k, 1
                    )
                    pose[k] = (
                        rest[k] + shift * fac,
                        0.028 * sin(phase)
                        + fac * (0.11 * hit - 0.07 * wind - 0.08 * drop),
                    )
                for l in range(4):
                    z = (t + 0.5 * (l % 2)) % 1
                    u = min(1, z / 0.42)
                    lift = sin(math.pi * u) ** 2
                    for j in range(3):
                        k = ("leg" if l < 2 else "arm") + str(l + 1) + "_" + str(j)
                        if l < 2:
                            # In-place, three-quarter march. Heel rises before the toe.
                            arc = sin(math.pi * u) ** 2
                            pitch = 0.235 * sin(math.tau * u) * sin(math.pi * u)
                            dx = -13 * sin(math.tau * u) * sin(math.pi * u)
                            dy = -22 * arc + 0.18 * dx
                            dest = np.array([dx, dy]) if walk else np.zeros(2)
                            bend = (
                                np.array([12 * arc, -5 * arc]) if walk and j == 1 else 0
                            )
                            delta = shift * 0.48 * (1 - j / 2) + dest * (j / 2) + bend
                            r = (
                                (
                                    pitch
                                    if j == 2
                                    else -0.17 * arc
                                    if j == 1
                                    else 0.09 * arc
                                )
                                if walk
                                else 0
                            )
                        else:
                            q = j / 2
                            far = l == 3
                            swing = sin(phase + 0.36 * j + math.pi * (l % 2))
                            dx = (16 * swing if walk else 3 * swing) + (
                                (44 * hit + 13 * wind) if far else -32 * wind + 30 * hit
                            )
                            dy = -55 * wind - 31 * hit if far else -22 * wind - 5 * hit
                            delta = shift + q * np.array([dx, dy])
                            r = q * (0.1 * swing - 0.33 * wind - 0.15 * hit)
                        pose[k] = (rest[k] + delta, r)
            refine(p, clip, t, rest, pose, pads, parent)
            if p.get("stable06"):
                from stabilize import steady
                steady(p,clip,t,rest,pose)
            for k in parent:
                x, y, r = local(pose, k) - local(setup, k)
                time = round(t * duration, 6)
                tracks[k]["translate"].append(
                    dict(time=time, x=round(x, 4), y=round(y, 4))
                )
                tracks[k]["rotate"].append(dict(time=time, value=round(r, 4)))
        animations[clip] = dict(bones=tracks)
        if dead:
            changes = {}
            for k in parts:
                pairs = {
                    "fall0": [(0.282, k), (0.604, None)],
                    "fall1": [(0.536, k)],
                }.get(k, [(0.358, None)])
                changes[k] = {
                    "attachment": [dict(time=a * duration, name=b) for a, b in pairs]
                }
                keys = {
                    "fall0": [(0, 0), (0.282, 0), (0.338, 1), (0.557, 1), (0.604, 0)],
                    "fall1": [(0, 0), (0.536, 0), (0.59, 1)],
                }.get(k, [(0, 1), (0.307, 1), (0.358, 0)])
                changes[k]["alpha"] = [
                    dict(time=round(duration * a, 6), value=v) for a, v in keys
                ]
            animations[clip]["slots"] = changes
            # Animate the two painted fall poses in short arcs through impact.
            animations[clip]["bones"]["root"] = {
                "translate": [
                    {"time": round(duration * t0, 5), "x": dx, "y": dy}
                    for t0, dx, dy in [
                        (0, 0, 0),
                        (0.318, 0, 0),
                        (0.32, 0, 0),
                        (0.395, -6, 9),
                        (0.48, -10, 6),
                        (0.566, -7, 0),
                        (0.57, -5, 6),
                        (0.63, 0, 0),
                        (0.685, 1, 3),
                        (0.76, 0, 0),
                        (1, 0, 0),
                    ]
                ]
            }
    Image.fromarray(atlas).save(out / "rig.png")
    (out / "rig.atlas.txt").write_text(txt)
    (out / "rig.json").write_text(
        json.dumps(
            dict(
                skeleton={"spine": "4.2.43"},
                bones=bones,
                slots=slots,
                skins=[dict(name="default", attachments=att)],
                animations=animations,
            ),
            allow_nan=False,
        )
    )


if __name__ == "__main__":
    from review import review

    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("profile", type=Path)
    cli.add_argument("output", type=Path)
    cli.add_argument(
        "--source", type=Path, help="Folder of numbered BossStory PNG files"
    )
    cli.add_argument("--type", choices=["auto", "biped", "quadruped"], default="auto")
    cli.add_argument("--name")
    cli.add_argument(
        "--repairs",
        type=Path,
        help="Folder under repairs/ containing parts.json and transparent PNGs",
    )
    args = cli.parse_args()
    if args.profile.is_dir():
        from detect import detect

        args.source = args.profile
        p = detect(args.source, args.name or args.source.name, args.type)
    else:
        p = read(args.profile)
    if args.repairs:
        folder = args.repairs.resolve().relative_to((ROOT / "repairs").resolve())
        p["repairs"] = {
            k: dict(spec, folder=str(folder))
            for k, spec in read(args.repairs / "parts.json").items()
        }
    out = args.output.resolve()
    src = (
        args.source
        or ROOT.parent.parent
        / "fights-break-sphere-client/Assets/Boss/BossStory"
        / p["source"]
    )
    if (
        args.source is None
        and not src.exists()
        and args.profile.stem.split("-")[0] in ("27", "28", "32")
    ):
        demo = ROOT / "samples" / args.profile.stem.split("-")[0]
        if p["source"] == read(ROOT / "profiles" / args.profile.name)["source"]:
            src = demo
    print("Source", src)
    if out.exists():
        cli.error("Use a new output directory")
    out.mkdir(parents=True)
    shutil.copyfile(src / "1.png", out / "source.png")
    (out / "profile.json").write_text(json.dumps(p, ensure_ascii=False, indent=2))
    with tempfile.TemporaryDirectory() as folder:
        build(p, src, out)
        review(out, Path(folder), p)
    print(out / "review.gif")
