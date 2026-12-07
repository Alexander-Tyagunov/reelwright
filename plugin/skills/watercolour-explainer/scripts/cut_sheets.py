"""Cut AI-generated watercolour sprite sheets into named, trimmed assets plus a manifest.

Sheets are 1536x1024 grids of 4x2 cells (384x512). Each cell is cut, specks and stray marks are removed (the
largest painted blob and big effect marks survive; a sheet entry can ask for the main blob only, which also drops
symbols such as a "?"), trimmed to its alpha box, and recorded with its foot line and horizontal offset, so every
frame of one character keeps one scale and stands on the same ground.

    python3 cut_sheets.py SPEC.json SRC_DIR OUT_DIR

SPEC.json: {"sheets": {"guard": {"names": [8 names], "character": true, "main_only": ["confused"]}},
            "singles": ["bg-help-desk", "strip-town-far"]}
Only numpy and Pillow are needed.
"""
import json
import os
import sys

import numpy as np
from PIL import Image, ImageFilter

CW, CH, COLS = 384, 512, 4


def label(mask):
    """4-connected components of a boolean mask (numpy-only union-find over runs). Returns labels and sizes."""
    h, w = mask.shape
    lab = np.zeros((h, w), np.int32)
    parent = [0]

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    nxt = 1
    for y in range(h):
        row = mask[y]
        x = 0
        while x < w:
            if not row[x]:
                x += 1
                continue
            x0 = x
            while x < w and row[x]:
                x += 1
            above = set(int(v) for v in lab[y - 1, x0:x] if v) if y else set()
            if above:
                roots = sorted({find(a) for a in above})
                r = roots[0]
                for o in roots[1:]:
                    parent[o] = r
            else:
                parent.append(nxt)
                r = nxt
                nxt += 1
            lab[y, x0:x] = r
    roots = np.array([find(i) for i in range(len(parent))])
    lab = roots[lab]
    uniq, inv = np.unique(lab, return_inverse=True)
    lab = inv.reshape(lab.shape)
    sizes = np.bincount(lab.ravel())
    sizes[0] = 0 if uniq[0] == 0 else sizes[0]
    return lab, sizes


def clean(cell, main_only=False, keep_share=0.004):
    a = cell[..., 3] > 12
    grown = np.asarray(Image.fromarray(a.astype("uint8") * 255).filter(ImageFilter.MaxFilter(5))) > 0
    lab, sizes = label(grown)
    if sizes.max() == 0:
        return cell
    main = int(np.argmax(sizes))
    keep = lab == main
    if not main_only:
        for i, s in enumerate(sizes):
            if i and i != main and s > keep_share * a.size:
                keep |= lab == i
    out = cell.copy()
    out[..., 3] = np.where(keep, out[..., 3], 0)
    return out


def main(spec, src, dst):
    spec = json.load(open(spec))
    os.makedirs(dst, exist_ok=True)
    man = {}
    for sheet, cfg in spec["sheets"].items():
        im = np.asarray(Image.open(os.path.join(src, f"{sheet}-sheet.png")).convert("RGBA"))
        if im.shape[:2] != (2 * CH, COLS * CW):
            raise SystemExit(f"{sheet}-sheet.png is {im.shape[1]}x{im.shape[0]}, expected 1536x1024")
        for k, name in enumerate(cfg["names"]):
            r, c = divmod(k, COLS)
            cell = clean(im[r * CH:(r + 1) * CH, c * CW:(c + 1) * CW], name in cfg.get("main_only", []))
            ys, xs = np.nonzero(cell[..., 3] > 12)
            if not len(xs):
                raise SystemExit(f"empty cell {sheet}/{name}")
            x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
            os.makedirs(os.path.join(dst, sheet), exist_ok=True)
            Image.fromarray(cell[y0:y1, x0:x1]).save(os.path.join(dst, sheet, f"{name}.png"))
            man[f"{sheet}/{name}"] = {"file": f"{sheet}/{name}.png", "w": int(x1 - x0), "h": int(y1 - y0),
                                      "cx": float((x0 + x1) / 2 - CW / 2), "foot": int(CH - y1), "top": int(y0),
                                      "character": bool(cfg.get("character"))}
    for name in spec.get("singles", []):
        im = Image.open(os.path.join(src, f"{name}.png")).convert("RGBA")
        im.save(os.path.join(dst, f"{name}.png"))
        man[name] = {"file": f"{name}.png", "w": im.width, "h": im.height, "character": False}
    json.dump(man, open(os.path.join(dst, "manifest.json"), "w"), indent=1)
    return man


if __name__ == "__main__":
    print(len(main(*sys.argv[1:4])), "assets")
