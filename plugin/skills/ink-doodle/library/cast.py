"""The recurring cast, as Open Peeps presets with metadata. A film picks characters by role and mood from here, so
the same person always looks the same and new films reuse the cast instead of redrawing people.

Each preset: body pose (what the hands are doing), hair, face (the emotion), optional beard and accessory, and
tags an agent can search ("holding laptop", "smug", "angry customer")."""
import os as _os
import sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import peeps

CAST = {
    "customer": dict(body="Computer", hair="Bun", face="Calm", accessory="Glasses",
                     tags="honest customer typing on a laptop calm woman glasses"),
    "customer_coffee": dict(body="Coffee", hair="MediumBangs", face="Smile",
                            tags="customer holding a coffee mug relaxed smile"),
    "customer_angry": dict(body="StripedTee", hair="ShortTwo", face="Angry",
                           tags="angry customer furious shouting complaint"),
    "customer_worried": dict(body="Hoodie", hair="LongCurly", face="Concerned",
                             tags="worried customer concerned anxious"),
    "con_man": dict(body="Paper", hair="Pomp", face="Suspicious", beard="MustacheThin",
                    tags="con man attacker smug holding a paper note disguise prompt injection"),
    "engineer": dict(body="Explaining", hair="ShortOne", face="Explaining", accessory="GlassesTwo",
                     tags="engineer explaining teacher presenter gesture"),
    "idea": dict(body="PointingUp", hair="Bangs", face="BigSmile", tags="idea insight eureka pointing up"),
    "skeptic": dict(body="TeeArmsCrossed", hair="ShortFour", face="Serious", tags="skeptic arms crossed doubtful"),
    "shrug": dict(body="Whatever", hair="Wavy", face="Blank", tags="shrug unsure whatever don't know"),
    "reader": dict(body="ButtonShirt", hair="MediumStraight", face="Calm", accessory="Glasses",
                   tags="reader reviewer calm thoughtful"),
}


def get(name, **over):
    p = dict(CAST[name])
    p.pop("tags")
    p.update(over)
    return peeps.character(**p)


_inked = {}
BAKED = __import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)),
                                   "cast_inked.json")


def drawing(name, **over):
    """The cast member re-inked in the house pen (reink.py): an ink.Drawing, 100 units tall. Presets come baked
    (cast_inked.json, needs only numpy); a preset with overrides is re-inked live (needs scipy, scikit-image)."""
    import json
    import os
    import numpy as np
    from ink import Drawing, Stroke
    key = (name, tuple(sorted(over.items())))
    if key in _inked:
        return _inked[key]
    if not over and os.path.exists(BAKED):
        baked = json.load(open(BAKED))
        if name in baked:
            d = Drawing(0)
            d.strokes = [Stroke(np.array(s["x"], float), np.array(s["y"], float), s["w"], s["c"], s["k"], s["a"])
                         for s in baked[name]]
            _inked[key] = d
            return d
    import reink
    _inked[key] = reink.reink(get(name, **over), seed=sum(map(ord, name)))
    return _inked[key]


def bake(out=BAKED):
    """Re-ink every preset and store the strokes, so films and the plugin draw the cast without scipy."""
    import json
    import reink
    data = {}
    for n in CAST:
        d = reink.reink(get(n), seed=sum(map(ord, n)))
        data[n] = [{"x": [None if v != v else round(float(v), 1) for v in s.x],
                    "y": [None if v != v else round(float(v), 1) for v in s.y],
                    "w": s.lw, "c": s.color, "k": s.kind, "a": s.alpha} for s in d.strokes]
    json.dump(data, open(out, "w"), separators=(",", ":"))
    return len(data)


def search(query):
    q = query.lower().split()
    sc = [(n, sum(w in (n + " " + m["tags"]) for w in q)) for n, m in CAST.items()]
    return [n for n, s in sorted(sc, key=lambda r: -r[1]) if s > 0]


if __name__ == "__main__":
    import sys
    if sys.argv[1:] == ["bake"]:
        print(bake())
