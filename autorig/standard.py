"""AutoRig 0.4 — compile BossStory controller and profile into a verified action set."""

from pathlib import Path
import re, json, math, subprocess, tempfile, ctypes as ct, sys, shutil
from PIL import Image
import cv2, numpy as np
from engine import ROOT, build, read


def check(ok, msg):
    if not ok:
        raise ValueError(msg)


def field(s, k):
    m = re.search(r"(?m)^\s*" + k + r": (.+)$", s)
    check(m, k)
    return m[1]


def scan(src):
    assets = {
        field(p.read_text(), "guid"): p.with_suffix("")
        for p in src.glob("*.meta")
        if p.name.endswith((".anim.meta", ".png.meta"))
    }
    controllers = [
        p
        for p in src.glob("*.controller")
        if not p.stem.endswith(("_Bullet", "_Effect"))
    ]
    check(len(controllers) == 1, "Expected one character controller")
    actions = {}
    for chunk in re.split("--- !u!", controllers[0].read_text()):
        if not chunk.startswith("1102 "):
            continue
        name = field(chunk, "m_Name")
        clip = assets[re.search(r"m_Motion: .*?guid: (\w+)", chunk)[1]]
        s = clip.read_text()
        speed = float(field(chunk, "m_Speed"))
        check(
            speed > 0 and name not in actions and re.fullmatch("[a-zA-Z0-9_]+", name),
            name,
        )
        frames = []
        for time, g in re.findall(r"- time: (.*?)\n +value: .*?guid: (\w+)", s):
            png = assets[g]
            meta = Path(str(png) + ".meta").read_text()
            pivot = list(map(float, re.findall(r"[-.\d]+", field(meta, "spritePivot"))))
            frames.append(
                dict(
                    time=float(time) / speed,
                    image=png.name,
                    pivot=pivot,
                    ppu=float(field(meta, "spritePixelsToUnits")),
                )
            )
        check(
            frames and frames[0]["time"] == 0 and "m_Events: []" in s,
            "Unsupported clip or game events: " + name,
        )
        actions[name] = dict(
            clip=clip.name,
            duration=float(field(s, "m_StopTime")) / speed,
            loop=bool(int(field(s, "m_LoopTime"))),
            frames=frames,
        )
    validate(actions)
    return actions


def validate(a):
    required = {"Idle", "Move", "Attack_1", "Attack_2", "Die"}
    check(required <= a.keys(), f"Missing {required - a.keys()}")
    for k in a:
        if k in required:
            continue
        check(
            re.fullmatch("S[1-4]_(Gong|Tung)", k)
            and {k[:3] + "Gong", k[:3] + "Tung"} <= a.keys(),
            "Unpaired or unsupported " + k,
        )


def proportions(p):
    report = {}
    for i, limb in enumerate(p["legs"] + p.get("arms", [])):
        k = ("leg" if i < len(p["legs"]) else "arm") + str(i + 1)
        lens = np.linalg.norm(np.diff(limb, axis=0), axis=1)
        check(lens.min() > 4 and np.max(lens) < 250, k + " invalid joints")
        report[k] = {"lengths": lens.round(2).tolist()}
        if k in p.get("repairs", {}):
            spec = p["repairs"][k]
            x, y, w, h = spec["rect"]
            check(
                x <= limb[-1][0] <= x + w and y <= limb[-1][1] <= y + h,
                k + " misses endpoint",
            )
            if k.startswith("leg"):
                check(abs(y + h - 494) < 20, k + " ground")
            img = Image.open(ROOT / "repairs" / spec["folder"] / spec["file"])
            j, n = spec.get("cell", [0, 1])
            img = img.crop(
                (j * img.width // n, 0, (j + 1) * img.width // n, img.height)
            )
            a, b, c, d = (
                img.getchannel("A").point(lambda z: 255 if z > 32 else 0).getbbox()
            )
            stretch = (w / h) / ((c - a) / (d - b))
            report[k]["width_height_scale"] = round(stretch, 3)
            check(0.80 < stretch < 1.25, k + " redraw required")
    return report


def retime(obj, f):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k == "time":
                obj[k] = round(v * f, 7)
            else:
                retime(v, f)
    elif isinstance(obj, list):
        for v in obj:
            retime(v, f)


def pose_mesh(w, h, px, py, control):
    # Ground vertices stay fixed while the upper pose follows a cast control.
    uv = []
    vertices = []
    tri = []
    for j in range(11):
        for i in range(2):
            y = py - j * h / 10
            x = i * w - px
            uv.extend([i, j / 10])
            t = max(0, min(1, (y - 24) / 265))
            z = t * t * (3 - 2 * t)
            vertices.extend([2, 0, x, y, 1 - z, control, x, y - 228, z])
        if j < 10:
            a = 2 * j
            tri.extend([a, a + 2, a + 1, a + 1, a + 2, a + 3])
    return dict(
        type="mesh", uvs=uv, vertices=vertices, triangles=tri, width=w, height=h
    )


def compile_rig(src, out, p, a):
    stats = proportions(p)
    build(p, src, out)
    rig = read(out / "rig.json")
    an = rig["animations"]
    slots = rig["slots"]
    base = a["Idle"]["frames"][0]
    check(base["image"] == "1.png", "Expected 1.png setup")
    for v in a.values():
        for f in v["frames"]:
            check(
                f["ppu"] == base["ppu"]
                and Image.open(src / f["image"]).size == (500, 500),
                "Inconsistent size or PPU: " + f["image"],
            )
    # Compensate the old fixed origin of (250,494) for the Unity sprite pivot.
    dx = 250 - 500 * base["pivot"][0]
    dy = 6 - 500 * base["pivot"][1]
    for bone in rig["bones"]:
        if bone.get("parent") == "root":
            bone["x"] += dx
            bone["y"] += dy
    for k, old in [("Idle", "Idle"), ("Move", "Walk")]:
        v = an.pop(old)
        duration = max(t["time"] for b in v["bones"].values() for t in b["rotate"])
        retime(v, a[k]["duration"] / duration)
        an[k] = v
        a[k]["mode"] = "rig"
    del an["Death"], an["Attack_1"]
    control = len(rig["bones"])
    rig["bones"].append(dict(name="cast", parent="root", y=228))
    skin = rig["skins"][0]["attachments"]
    skin["poses"] = {}
    names = [x["name"] for x in slots if x.get("attachment")]
    slots.append(dict(name="poses", bone="root"))
    page = Image.new("RGBA", (2048, 2048))
    regions = []
    indices = {}
    for k, v in a.items():
        if k in an:
            continue
        dur = v["duration"]
        frames = v["frames"]
        v["mode"] = "hybrid"
        track = []
        motion = []
        switch = {n: [] for n in names}
        for j, f in enumerate(frames):
            img = f["image"]
            start = f["time"]
            end = frames[j + 1]["time"] if j + 1 < len(frames) else dur
            if img != "1.png" and img not in indices:
                index = len(indices)
                check(index < 16, "Atlas capacity exceeded")
                indices[img] = index
                x = 6 + 512 * (index % 4)
                y = 6 + 512 * (index // 4)
                page.paste(Image.open(src / img).convert("RGBA"), (x, y))
                regions.append(f"{img}\nbounds:{x},{y},500,500\n")
                px, py = f["pivot"]
                skin["poses"][img] = pose_mesh(
                    500, 500, 500 * px, 500 * (1 - py), control
                )
            track.append(dict(time=start, name=None if img == "1.png" else img))
            for n in names:
                switch[n].append(dict(time=start, name=n if img == "1.png" else None))
            steps = max(4, round((end - start) * 50))
            for h in range(steps):
                u = h / steps
                wave = math.sin(math.pi * u) ** 2
                if k == "Die":
                    x, y = (-7, 9) if not j else (0, -4)
                elif k.endswith("Gong"):
                    x, y = -3, 7
                elif k.endswith("Tung"):
                    x, y = (9, -4) if not j else (3, 2)
                else:
                    x, y = (-5, 4) if not j else (8, -3)
                motion.append(
                    dict(time=start + u * (end - start), x=x * wave, y=y * wave)
                )
        motion.append(dict(time=dur, x=0, y=0))
        an[k] = dict(
            bones={"cast": {"translate": motion}},
            slots={
                **{n: {"attachment": keys} for n, keys in switch.items()},
                "poses": {"attachment": track},
            },
        )
    check(set(an) == set(a), "Mismatch")
    page.save(out / "casts.png")
    with (out / "rig.atlas.txt").open("a") as file:
        file.write(
            "\ncasts.png\nsize:2048,2048\nfilter:Linear,Linear\npma:false\n"
            + "".join(regions)
        )
    (out / "rig.json").write_text(json.dumps(rig, allow_nan=False))
    (out / "actions.json").write_text(
        json.dumps(
            dict(name=p["name"], actions=a, proportions=stats),
            ensure_ascii=False,
            indent=2,
        )
    )


def render(out, tmp, a, ss=1, only=None, camera=1.):
    factor=1.4 if ss==2 else 1
    subprocess.run(
        ["node", ROOT / "check04.mjs", out / "rig", tmp / "world.json"], check=True
    )
    subprocess.run(
        ["cc", "-O3", "-shared", "-fPIC", ROOT / ("render06.c" if ss==2 else "render04.c"), "-o", tmp / "draw.so"],
        check=True,
    )
    draw = ct.CDLL(str(tmp / "draw.so")).draw
    draw.argtypes = [ct.c_void_p] * 5 + [ct.c_int, ct.c_float, ct.c_int]
    data = read(tmp / "world.json")
    pages = {}
    for name in (out / "rig.atlas.txt").read_text().splitlines():
        if not name.endswith(".png"): continue
        tex = np.array(Image.open(out / name).convert("RGBA"))
        h,w = tex.shape[:2]
        size=max(h,w)
        pages[name]=(np.pad(tex,((0,size-h),(0,size-w),(0,0))),np.array([w/size,h/size],np.float32))
    check(data.keys() == a.keys(), "Missing animation")
    qa = read(out/"qa.json") if only else {}
    for k, v in data.items():
        if only and k not in only: continue
        fs = v["frames"]
        check(abs(a[k]["duration"] - v["duration"]) < 0.0001, k + " duration")
        folder = out / k
        folder.mkdir()
        frames = []
        for j, (meshes, bones) in enumerate(fs):
            buf = np.full((round(550*factor), round(640*factor), 3), [24, 30, 45], np.uint8)
            cv2.ellipse(buf, (round(320*factor), round(503*factor)), (round(154*factor*camera), round(10*factor*camera)), 0, 0, 360, (12, 18, 28), -1)
            for vs, uv, tr, alpha, page, part in meshes:
                if alpha<=0:continue
                tex, uvscale = pages[page]
                points = np.array(vs, np.float32).reshape(-1, 2)
                points *= camera
                points[:, 0] += 320
                points[:, 1] = 503 - points[:, 1]
                points *= factor
                uv = (np.array(uv, np.float32).reshape(-1,2)*uvscale).ravel()
                tr = np.array(tr, np.int32)
                check(
                    np.isfinite(points).all()
                    and uv.min() >= 0
                    and uv.max() <= 1
                    and tr.max() < len(points),
                    k + " invalid mesh",
                )
                draw(
                    buf.ctypes.data,
                    tex.ctypes.data,
                    points.ctypes.data,
                    uv.ctypes.data,
                    tr.ctypes.data,
                    len(tr),
                    alpha,
                    len(tex),
                )
            if j < len(fs) - 1:
                image = Image.fromarray(
                    cv2.resize(buf, (448, 385), interpolation=cv2.INTER_AREA)
                )
                image.save(folder / f"{j:03}.webp", lossless=True, method=0)
                frames.append(image)
        check(len(frames) > 1, k)
        if a[k]["loop"]:
            check(
                len(fs[0][0]) == len(fs[-1][0])
                and all(
                    np.allclose(x[0], y[0], atol=0.02)
                    for x, y in zip(fs[0][0], fs[-1][0])
                ),
                k + " loop seam",
            )
        qa[k] = {
            "duration": v["duration"],
            "samples": len(frames),
            "loop": a[k]["loop"],
            "mode": a[k]["mode"],
        }
        cmd = [
            "ffmpeg",
            "-loglevel",
            "error",
            "-y",
            "-framerate",
            str(50 if ss==2 else len(frames) / v["duration"]),
            "-i",
            str(folder / "%03d.webp"),
            "-vf",
            "split[a][b];[a]palettegen[p];[b][p]paletteuse=dither=bayer:bayer_scale=4",
            "-loop",
            "0",
            str(out / (k + ".gif")),
        ]
        subprocess.run(cmd, check=True)
        with Image.open(out / (k + ".gif")) as g:
            check(g.n_frames > 1, k + " frozen")
            g.seek(g.n_frames - 1)
            g.load()
    (out / "qa.json").write_text(json.dumps(qa, indent=2))


def run(n, out, src=None):
    file = ROOT / f"profiles/{n}-v04.json"
    if file.exists():
        p = read(file)
    elif src:
        from detect import detect

        p = detect(src, src.name)
    else:
        raise ValueError("Unknown boss. Supply --source pointing to BossStory folder")
    src = (
        src
        or ROOT.parent.parent
        / "fights-break-sphere-client/Assets/Boss/BossStory"
        / p["source"]
    )
    if not src.exists() and file.exists() and (ROOT / "fixtures" / str(n)).exists():
        src = ROOT / "fixtures" / str(n)
    a = scan(src)
    check(a["Die"]["frames"][-1]["image"] == "16.png", "Check death profile")
    out.mkdir(parents=True, exist_ok=False)
    (out / "profile.json").write_text(json.dumps(p, ensure_ascii=False, indent=2))
    compile_rig(src, out, p, a)
    with tempfile.TemporaryDirectory() as d:
        render(out, Path(d), a)


if __name__ == "__main__":
    import argparse

    cli = argparse.ArgumentParser()
    cli.add_argument("id")
    cli.add_argument("out", type=Path)
    cli.add_argument("--source", type=Path)
    args = cli.parse_args()
    run(args.id, args.out, args.source)
