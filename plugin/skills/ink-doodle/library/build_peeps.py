"""Extract Open Peeps (Pablo Stanley, CC0; npm @opeepsfun/open-peeps, MIT) into peeps.json.

The package's parts are React components that only call createElement("path"|"rect", {...}) with literal path
data and a fill that is either a literal or a colour role (skinColor, outlineColor, ...). This reads them as text;
nothing from the package is executed.

  python3 -I build_peeps.py PACKAGE_BUILD_DIR OUT.json      (build only; needs pip svgpath2mpl)
"""
import json
import os
import re
import sys

EL = re.compile(r'createElement\("(path|rect)",\s*\{(.*?)\}\)', re.S)
ATTR = re.compile(r'(\w+):\s*(\'[^\']*\'|"[^"]*"|[\w.#]+)')
VB = re.compile(r'viewBox:\s*"([^"]+)"')
NAME = re.compile(r'name:\s*"([^"]+)"')


def parse_part(path):
    src = open(path, encoding="utf-8").read()
    vb = VB.search(src)
    nm = NAME.search(src)
    shapes = []
    for kind, body in EL.findall(src):
        a = {k: v.strip("'\"") for k, v in ATTR.findall(body)}
        fill = a.get("fill", "outlineColor")
        role = fill if fill.endswith("Color") else ("paper" if fill.lower() in ("white", "#fff", "#ffffff") else
                                                     "outlineColor" if fill.lower() in ("black", "#000", "#000000")
                                                     else "literal:" + fill)
        if kind == "path":
            shapes.append({"d": a["d"], "role": role, "rule": a.get("fillRule", "nonzero")})
        else:
            x, y, w, h = (float(a.get(k, 0)) for k in ("x", "y", "width", "height"))
            shapes.append({"d": f"M{x} {y}h{w}v{h}h{-w}z", "role": role, "rule": "nonzero"})
    return {"name": nm.group(1) if nm else os.path.basename(path)[:-3],
            "viewBox": [float(v) for v in vb.group(1).split()] if vb else None, "shapes": shapes}


def clean_logos(parts):
    """The film draws no logos: the Computer pose has a logo on the laptop lid (holes in the lid fill and two small
    outline subpaths). Keep the lid's outer shape and drop outline subpaths that sit inside the lid."""
    import numpy as np
    from svgpath2mpl import parse_path
    shapes = parts["body"]["Computer"]["shapes"]
    lid = next(s for s in shapes if s["role"] == "computerColor")
    polys = parse_path(lid["d"]).to_polygons()
    big = max(polys, key=lambda p: np.ptp(p[:, 0]) * np.ptp(p[:, 1]))
    lid["d"] = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in big) + " Z"
    out = next(s for s in shapes if s["role"] == "outlineColor")
    keep = []
    for sub in [x for x in re.split(r"(?=[Mm])", out["d"].strip()) if x.strip()]:
        v = parse_path(sub).vertices
        lo, hi = v.min(0), v.max(0)
        if not (lo[0] > 600 and hi[0] < 900 and lo[1] > 300 and hi[1] < 520 and (hi - lo).max() < 150):
            keep.append(sub)
    out["d"] = " ".join(keep)


def to_geometry(parts):
    """Store each shape as matplotlib path vertices and codes, so drawing needs only matplotlib."""
    import numpy as np
    from svgpath2mpl import parse_path
    for cat in parts.values():
        for p in cat.values():
            for s in p["shapes"]:
                P = parse_path(s.pop("d"))
                s["v"] = np.round(P.vertices, 1).flatten().tolist()
                s["c"] = P.codes.tolist() if P.codes is not None else None


def main(build, out):
    parts = {}
    for cat, sub in (("body", "body/effigy"), ("hair", "head"), ("face", "face"), ("beard", "beard"),
                     ("accessory", "accessory")):
        d = os.path.join(build, sub)
        parts[cat] = {}
        for f in sorted(os.listdir(d)):
            if f.endswith(".js") and f != "index.js":
                p = parse_part(os.path.join(d, f))
                if p["shapes"]:
                    parts[cat][f[:-3]] = p
    eff = open(os.path.join(build, "Effigy.js"), encoding="utf-8").read()

    def offsets(fn):
        block = eff.split(f"var {fn} = function")[1].split("\n};")[0]
        return {k: [float(x), float(y)] for k, x, y in
                re.findall(r'type === "(\w+)"\)\s*\{\s*return React.createElement\("g", \{ transform: \'translate\(([-\d.]+) ([-\d.]+)\)', block)}

    clean_logos(parts)
    layout = {"body": [147, 639], "hair": [342, 190], "face": [531, 366], "beard": [495, 518],
              "accessory": [419, 421], "hair_shift": offsets("createHair"), "head_shift": offsets("createHead"),
              "viewBox": [184.2, 210.8, 940.3, 1130.6]}
    to_geometry(parts)
    json.dump({"source": "Open Peeps by Pablo Stanley (CC0 1.0), via npm @opeepsfun/open-peeps 1.0.6 (MIT)",
               "layout": layout, "parts": parts}, open(out, "w"), separators=(",", ":"))
    print({k: len(v) for k, v in parts.items()}, len(layout["hair_shift"]), len(layout["head_shift"]))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
