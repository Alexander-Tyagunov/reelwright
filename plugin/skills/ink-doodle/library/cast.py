"""The recurring cast, as Open Peeps presets with metadata. A film picks characters by role and mood from here, so
the same person always looks the same and new films reuse the cast instead of redrawing people.

Each preset: body pose (what the hands are doing), hair, face (the emotion), optional beard and accessory, and
tags an agent can search ("holding laptop", "smug", "angry customer")."""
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


def search(query):
    q = query.lower().split()
    sc = [(n, sum(w in (n + " " + m["tags"]) for w in q)) for n, m in CAST.items()]
    return [n for n, s in sorted(sc, key=lambda r: -r[1]) if s > 0]
