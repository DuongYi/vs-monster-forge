import ctypes as ct, numpy as np, cv2, json, subprocess
from PIL import Image, ImageFont, ImageDraw
from pathlib import Path


def review(out, tmp, p):
    root = Path(__file__).parent
    subprocess.run(
        ["node", root / "verify.mjs", out / "rig", tmp / "world.json"], check=True
    )
    subprocess.run(
        ["cc", "-O3", "-shared", "-fPIC", root / "draw.c", "-o", tmp / "draw.so"],
        check=True,
    )
    draw = ct.CDLL(str(tmp / "draw.so")).draw
    draw.argtypes = [ct.c_void_p] * 5 + [ct.c_int, ct.c_float]
    tex = np.array(Image.open(out / "rig.png"))
    data = json.loads((tmp / "world.json").read_text())
    font = next(
        (
            f
            for f in [
                "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
                "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            ]
            if Path(f).exists()
        ),
        "DejaVuSans.ttf",
    )
    title = ImageFont.truetype(font, 24)
    sub = ImageFont.truetype(font, 16)
    report = {}
    sheet = []
    seq = []
    for clip, fs in data.items():
        frames = []
        row = []
        if clip != "Death":
            gap = max(
                np.abs(np.array(a[0]) - b[0]).max() for a, b in zip(fs[0][0], fs[-1][0])
            )
            assert gap < 0.1, (clip, gap)
        report[clip] = {
            "samples": len(fs),
            "loop_gap_px": None if clip == "Death" else float(gap),
        }
        for i, (meshes, bones) in enumerate(fs):
            buf = np.full((550, 640, 3), [24, 30, 45], np.uint8)
            cv2.ellipse(buf, (320, 503), (175, 10), 0, 0, 360, (15, 19, 31), -1)
            for vs, uv, tr, opacity in meshes:
                v = np.array(vs, np.float32).reshape(-1, 2)
                v[:, 0] += 320
                v[:, 1] = 503 - v[:, 1]
                uv = np.array(uv, np.float32)
                tr = np.array(tr, np.int32)
                assert (
                    np.isfinite(v).all()
                    and uv.min() >= 0
                    and uv.max() <= 1
                    and tr.max() < len(v)
                )
                draw(
                    buf.ctypes.data,
                    tex.ctypes.data,
                    v.ctypes.data,
                    uv.ctypes.data,
                    tr.ctypes.data,
                    len(tr),
                    opacity,
                )
            right = buf.copy()
            if len(meshes) >= 5:
                right = (right * 0.7).astype("uint8")
                for j, (x, y, parent, r) in enumerate(bones):
                    if not parent:
                        continue
                    a = (round(320 + x), round(503 - y))
                    b = (round(320 + bones[parent][0]), round(503 - bones[parent][1]))
                    cv2.line(right, b, a, (9, 16, 28), 7, cv2.LINE_AA)
                    cv2.line(
                        right,
                        b,
                        a,
                        (94, 245, 210) if j < 1 + len(p["body"]) else (255, 193, 77),
                        3,
                        cv2.LINE_AA,
                    )
                for x, y, _, _ in bones[1:]:
                    cv2.circle(
                        right,
                        (round(x + 320), round(503 - y)),
                        5,
                        (255, 255, 255),
                        -1,
                        cv2.LINE_AA,
                    )
            else:
                right = np.full_like(buf, [24, 30, 45])
                src = np.array(Image.open(out / "source.png").convert("RGBA"))
                a = src[:, :, 3:] / 255
                right[9:509, 70:570] = src[:, :, :3] * a + right[9:509, 70:570] * (
                    1 - a
                )
            canvas = Image.new("RGB", (1120, 608), (13, 19, 32))
            d = ImageDraw.Draw(canvas)
            canvas.paste(Image.fromarray(buf[:, 40:600]), (0, 58))
            canvas.paste(Image.fromarray(right[:, 40:600]), (560, 58))
            d.line((560, 77, 560, 585), fill="#343f53")
            d.text((25, 14), p["name"], font=title, fill="white")
            d.text(
                (390, 20),
                {
                    "Idle": "ĐỨNG THỞ",
                    "Walk": "DI CHUYỂN",
                    "Attack_1": "TẤN CÔNG",
                    "Death": "GỤC NGÃ",
                }[clip],
                font=sub,
                fill="#77e6d1",
            )
            d.text(
                (585, 20),
                "BỘ XƯƠNG"
                if len(meshes) >= 5
                else "ẢNH ĐỨNG GỐC   /   TRÁI LÀ DÁNG FBF",
                font=sub,
                fill="#afc1de",
            )
            d.text((970, 20), "AUTORIG  0.3", font=sub, fill="#77e6d1")
            d.rectangle((0, 604, int(1119 * i / (len(fs) - 1)), 607), fill="#77e6d1")
            frames.append(canvas.resize((840, 456), Image.Resampling.LANCZOS))
            if i in [0, len(fs) // 4, len(fs) // 2, 3 * len(fs) // 4, len(fs) - 1]:
                row.append(
                    cv2.resize(buf[:, 40:600], (218, 214), interpolation=cv2.INTER_AREA)
                )
        if clip == "Walk":
            if p["type"] == "biped":
                names = [
                    b["name"]
                    for b in json.loads((out / "rig.json").read_text())["bones"]
                ]
                for leg in (1, 2):
                    idx = names.index(f"leg{leg}_2")
                    arr = np.array(
                        [
                            b[idx][:2]
                            for j, (_, b) in enumerate(fs)
                            if (j / (len(fs) - 1) + 0.5 * (leg - 1)) % 1 > 0.46
                        ]
                    )
                    drift = float(np.linalg.norm(np.ptp(arr, axis=0)))
                    report[clip][f"foot{leg}_stance_drift_px"] = drift
                    assert drift < 0.5, drift
            encode(frames[:-1], out / "walk.gif", True)
        sheet.append(np.hstack(row))
        seq += frames[:-1] * ({"Walk": 2, "Attack_1": 2}.get(clip, 1))
        if clip == "Death":
            seq += [frames[-1]] * 25
    Image.fromarray(np.vstack(sheet)).save(out / "poses.jpg", quality=94)
    (out / "qa.json").write_text(json.dumps(report, indent=2))
    encode(seq, out / "review.gif", True)
    encode(seq[::2], out / "skeleton.gif", False)


def encode(seq, path, solo):
    cmd = [
        "ffmpeg",
        "-loglevel",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pixel_format",
        "rgb24",
        "-video_size",
        "840x456",
        "-framerate",
        "50" if solo else "25",
        "-i",
        "-",
        "-vf",
        ("crop=420:420:0:36," if solo else "")
        + "split[a][b];[a]palettegen[p];[b][p]paletteuse=dither=bayer:bayer_scale=3",
        str(path),
    ]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
        for f in seq:
            proc.stdin.write(f.tobytes())
        proc.stdin.close()
        if proc.wait():
            raise RuntimeError("ffmpeg")
    with Image.open(path) as gif:
        assert gif.n_frames > 30
        gif.seek(gif.n_frames - 1)
        gif.load()
