from pathlib import Path
import sys, json, base64, zipfile


def gallery(root):
    data = {}
    version = max((json.loads(f.read_text()).get("version","0.4").replace(".","") for f in root.glob("*/actions.json")),default="04")
    with (
        zipfile.ZipFile(root / f"Spine-{version}.zip", "w", zipfile.ZIP_DEFLATED) as spine,
        zipfile.ZipFile(root / f"GIF-{version}.zip", "w", zipfile.ZIP_STORED) as gifs,
    ):
        for folder in sorted(
            x for x in root.iterdir() if x.is_dir() and (x / "qa.json").exists()
        ):
            spec = json.loads((folder / "actions.json").read_text())
            for k, v in spec["actions"].items():
                v["images"] = [
                    base64.b64encode(f.read_bytes()).decode()
                    for f in sorted((folder / k).glob("*.webp"))
                ]
                if not v["images"]:
                    raise ValueError(k)
                gifs.write(folder / (k + ".gif"), folder.name + "/" + k + ".gif")
            for f in [
                "rig.png",
                *([] if spec.get("version") in ("0.5","0.6","0.7","0.8","0.9","1.0") else ["casts.png"]),
                "rig.json",
                "rig.atlas.txt",
                "qa.json",
                "actions.json",
                "profile.json",
                "parts.png",
            ]:
                spine.write(folder / f, folder.name + "/" + f)
            data[folder.name] = spec
    if not data:
        raise ValueError("No completed bosses")
    html = (
        Path(__file__)
        .with_name("gallery.html")
        .read_text()
        .replace("0.4</small>", version[0]+"."+version[-1]+"</small>")
        .replace("/*DATA*/", json.dumps(data, ensure_ascii=False).replace("</", "<\\/"))
    )
    (root / "Review.html").write_text(html)


if __name__ == "__main__":
    gallery(Path(sys.argv[1]))
