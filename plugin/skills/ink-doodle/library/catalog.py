"""One catalogue of every drawable thing in the doodle library, searchable by an agent.

Three tiers, chosen the way an explainer studio builds a house library:
  cast:NAME    recurring characters (Open Peeps presets, cast.py): people with poses, props and emotions
  icon:NAME    hero objects drawn and blind-tested for this house style (icons.py), for things a film dwells on
  tabler:NAME  5,525 objects and symbols from Tabler Icons, redrawn in ink (tabler_ink.py), for everything else
plus peeps parts (peeps:body/NAME, ...) for composing new characters.

  python3 catalog.py index catalog.jsonl     # regenerate the grep-able index (one JSON line per entry)
  python3 catalog.py search "angry customer"
  from catalog import search, drawing
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))

BODY_TAGS = {
    "Coffee": "holding a coffee mug drink break", "Computer": "typing on a laptop computer working",
    "Paper": "holding a paper note document reading", "Explaining": "explaining gesture open hand presenter",
    "PointingUp": "pointing up idea insight", "Gaming": "holding a game controller playing",
    "TeeArmsCrossed": "arms crossed skeptical waiting", "Whatever": "shrug unsure", "Killer": "knife (avoid)",
    "Hoodie": "hoodie casual", "Dress": "dress", "ShirtCoat": "coat smart",
}
FACE_MOODS = {"Angry": "angry", "AngryFang": "angry", "Rage": "furious", "Calm": "calm", "Smile": "happy",
              "BigSmile": "delighted", "Concerned": "worried", "ConcernedFear": "afraid", "Fear": "afraid",
              "Suspicious": "suspicious sly", "Cheeky": "cheeky smug", "Contempt": "smug contempt",
              "Explaining": "talking", "Serious": "serious", "Solemn": "sad", "Tired": "tired",
              "Awe": "amazed", "Hectic": "stressed", "Blank": "neutral", "EyesClosed": "content"}
LICENSES = {"cast": "Open Peeps by Pablo Stanley, CC0 1.0", "peeps": "Open Peeps by Pablo Stanley, CC0 1.0",
            "tabler": "Tabler Icons, MIT (LICENSE.tabler.txt)", "icon": "reelwright, original"}


def entries():
    import cast
    import icons
    import peeps
    import tabler_ink
    for n, m in cast.CAST.items():
        yield {"id": f"cast:{n}", "kind": "character", "name": n, "tags": m["tags"], "license": LICENSES["cast"]}
    for n, m in icons.ICONS.items():
        yield {"id": f"icon:{n}", "kind": "object", "name": n, "tags": " ".join(m["parts"]) + " " + m["view"],
               "min_px": m["min_px"], "license": LICENSES["icon"]}
    for cat, names in peeps.catalogue().items():
        for n in names:
            tags = BODY_TAGS.get(n, "") if cat == "body" else FACE_MOODS.get(n, "") if cat == "face" else ""
            yield {"id": f"peeps:{cat}/{n}", "kind": f"character-part/{cat}", "name": n, "tags": tags,
                   "license": LICENSES["peeps"]}
    for n, m in tabler_ink.lib().items():
        yield {"id": f"tabler:{n}", "kind": "object", "name": n, "category": m["c"], "tags": " ".join(m["t"]),
               "license": LICENSES["tabler"]}


def search(query, k=12, kind=None):
    """Rank entries for a query. Hero icons and cast beat the generic set on equal matches, because they were
    drawn and tested for this style."""
    q = [w for w in query.lower().replace("-", " ").replace("_", " ").split() if w]
    tier = {"cast": 1.0, "icon": 1.0, "peeps": 0.2, "tabler": 0.0}
    out = []
    for e in entries():
        if kind and not e["kind"].startswith(kind):
            continue
        words = e["name"].lower().replace("-", " ").replace("_", " ").split()
        tags = e["tags"].lower().split()
        s = 0.0
        for w in q:
            if w in words:
                s += 3
            elif w in tags:
                s += 1.5
            elif any(t.startswith(w) for t in words + tags):
                s += 0.5
        if s > 0:
            s += tier[e["id"].split(":")[0]] - 0.1 * len(words) - (2 if "off" in words else 0)
            out.append((e["id"], round(s, 2)))
    return sorted(out, key=lambda r: -r[1])[:k]


def drawing(entry_id, **kw):
    """The drawable for an id: an ink.Drawing (icon, tabler) or a peeps character list (cast)."""
    src, name = entry_id.split(":", 1)
    if src == "icon":
        import icons
        return icons.ICONS[name]["fn"]()
    if src == "tabler":
        import tabler_ink
        return tabler_ink.icon(name, **kw)
    if src == "cast":
        import cast
        return cast.get(name, **kw)
    raise ValueError(f"not directly drawable: {entry_id} (compose peeps parts with peeps.character)")


if __name__ == "__main__":
    if sys.argv[1] == "index":
        with open(sys.argv[2], "w") as f:
            n = 0
            for e in entries():
                f.write(json.dumps(e, ensure_ascii=False) + "\n")
                n += 1
        print(n)
    elif sys.argv[1] == "search":
        for r in search(" ".join(sys.argv[2:])):
            print(*r)
