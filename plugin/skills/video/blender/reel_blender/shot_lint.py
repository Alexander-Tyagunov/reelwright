"""Shot lint: what a viewer will fail to read or see, found from the scene before any render (needs Blender).

Every text object (FONT) the camera sees is a line someone is meant to read. Per pose it must be inside the frame,
not covered by anything nearer the lens, sharp enough for its size and big enough to read. And nothing soft and near
the lens may cover a large part of the picture. `lint` reports each failure with the poses it happens on;
`fit_focus` sets the focus distance and the f-stop so the shot's subjects and its prominent text are all sharp.

Why: on a table-top set depth of field shrinks with the square of the distance, so a fixed f-number that was right
at 0.5 m leaves a millimetre of sharpness at 0.15 m. A plan that names only a puppet as the focus subject then blurs
the very card the voice is talking about. See docs/KNOWN-ISSUES.md "Signs and cards a viewer cannot read".

Sizes are in pixels of the shot's output; thresholds scale with the short side of the frame (1080 = 1.0).
"""
import math

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

from . import optics as O

# thresholds, short side 1080 px
PROMINENT_PX = 22.0      # text at least this tall (cap height) is something the viewer will try to read
SMALL_PX = 8.0           # below this a text is dressing; only being half covered still matters above it
SHARP = 0.15             # blur circle / text height: sharp enough
SOFT = 0.30              # above this the text cannot be read (about 2 cycles per letter survive below it)
OCCLUDED = 0.10          # share of a text's samples hidden behind something nearer the lens
EDGE = 0.025             # safe margin, share of the frame
FG_SHARE = 0.06          # share of the frame a soft near object may cover
FG_BLUR_PX = 14.0        # a near object at least this soft is a blob, not a shape
SHARP_PX = 3.0           # a surface this sharp or sharper gives the eye somewhere to land
SHARP_SHARE = 0.015      # share of the frame that must be that sharp (a small figure in a wide shot is ~1-3 %)


def _hidden(ob, dg):
    o = ob
    while o is not None:
        if o.hide_render or o.hide_get():
            return True
        o = o.parent
    return abs(ob.evaluated_get(dg).matrix_world.to_3x3().determinant()) < 1e-15


def _frame_px(scene):
    r = scene.render
    s = r.resolution_percentage / 100.0
    return r.resolution_x * s, r.resolution_y * s


def _sensor_px(scene, cam):
    """Pixels across the sensor width the camera uses (Blender's AUTO fit maps the sensor to the long side)."""
    w, h = _frame_px(scene)
    fit = cam.data.sensor_fit
    if fit == "VERTICAL":
        return h, cam.data.sensor_height
    if fit == "HORIZONTAL":
        return w, cam.data.sensor_width
    return max(w, h), cam.data.sensor_width


def blur_px(scene, cam, depth, focus=None, fstop=None):
    """Diameter in pixels of the blur circle of a point `depth` m in front of the lens (optics.blur_px)."""
    d = cam.data.dof
    if not d.use_dof:
        return 0.0
    s = focus if focus is not None else _focus_distance(cam)
    n = fstop if fstop is not None else d.aperture_fstop
    px, sw = _sensor_px(scene, cam)
    b = O.blur_px(cam.data.lens / 1000.0, n, s, depth, sw, px)
    return 1e9 if b == float("inf") else b


def fstop_for(scene, cam, depth, focus, max_blur_px):
    """Smallest f-number that keeps a point at `depth` within `max_blur_px` with focus at `focus`."""
    px, sw = _sensor_px(scene, cam)
    return O.fstop_for(cam.data.lens / 1000.0, focus, depth, max_blur_px, sw, px)


def _focus_distance(cam):
    d = cam.data.dof
    if d.focus_object is not None:
        mw = cam.matrix_world
        fwd = mw.to_quaternion() @ Vector((0.0, 0.0, -1.0))
        return max(1e-4, (d.focus_object.matrix_world.translation - mw.translation).dot(fwd))
    return d.focus_distance


def _scale(scene):
    return min(_frame_px(scene)) / 1080.0


def _samples(ob, nx=9, ny=3):
    """World points spread over a text's face (local XY), mid-way through its extrusion."""
    bb = [Vector(c) for c in ob.bound_box]
    x0, x1 = min(v.x for v in bb), max(v.x for v in bb)
    y0, y1 = min(v.y for v in bb), max(v.y for v in bb)
    z = 0.5 * (min(v.z for v in bb) + max(v.z for v in bb))
    mw = ob.matrix_world
    return [mw @ Vector((x0 + (x1 - x0) * (i + 0.5) / nx, y0 + (y1 - y0) * (j + 0.5) / ny, z))
            for j in range(ny) for i in range(nx)]


def owner(ob):
    """The top object of a rig or prop (what a person would call it): the highest parent."""
    while ob.parent is not None:
        ob = ob.parent
    return ob


def role(ob):
    """'sign' for set dressing (a building's name board), else 'info' (a card the voice talks about). Set
    ob["rw_role"] = "sign" on dressing: a soft sign in the background is allowed, a soft card is not."""
    return ob.get("rw_role", "info")


def _hit(scene, dg, origin, target):
    """First object between origin and target (None when the ray reaches target)."""
    v = target - origin
    dist = v.length
    ok, loc, _n, _i, ob, _m = scene.ray_cast(dg, origin, v.normalized(), distance=max(0.0, dist - 2e-4))
    return (ob.original if hasattr(ob, "original") else ob) if ok else None


def _text_state(scene, dg, cam, ob):
    """One text at the current frame: None when it is off screen or hidden, else its numbers."""
    if _hidden(ob, dg):
        return None
    W, H = _frame_px(scene)
    pts = _samples(ob)
    cp = cam.matrix_world.translation
    proj = [world_to_camera_view(scene, cam, p) for p in pts]
    inside = [0.0 <= q.x <= 1.0 and 0.0 <= q.y <= 1.0 and q.z > 0 for q in proj]
    if not any(inside):
        return None
    corners = [world_to_camera_view(scene, cam, ob.matrix_world @ Vector(c)) for c in ob.bound_box]
    if min(q.z for q in corners) <= 0:
        return None
    ys = [q.y for q in corners]
    xs = [q.x for q in corners]
    hpx = (max(ys) - min(ys)) * H
    if getattr(ob.data, "body", None):
        hpx /= max(1, ob.data.body.count("\n") + 1)
    blockers = {}
    hidden = 0
    for p, ins in zip(pts, inside):
        if not ins:
            continue
        b = _hit(scene, dg, cp, p)
        if b is not None and b.name != ob.name:
            hidden += 1
            nm = owner(b).name
            blockers[nm] = blockers.get(nm, 0) + 1
    n_in = sum(inside)
    depth = sum(q.z for q in proj) / len(proj)
    bl = blur_px(scene, cam, depth)
    return {"name": ob.name, "owner": owner(ob).name, "text": (getattr(ob.data, "body", "") or ob.name).replace("\n", " / "), "h_px": hpx,
            "in_frame": n_in / len(pts), "occluded": hidden / max(1, n_in), "blockers": blockers,
            "blur_px": bl, "blur_ratio": bl / max(hpx, 1e-6), "depth": depth,
            "edge": min(min(xs), 1 - max(xs), min(ys), 1 - max(ys)), "role": role(ob)}


def _text_problems(st, k):
    """Problems of one text at one pose: list of (kind, severity, detail)."""
    out = []
    h = st["h_px"] / k
    if h < SMALL_PX:
        return out
    if 0.0 < st["in_frame"] < 1.0:
        big = h >= PROMINENT_PX and st["role"] != "sign"   # a building cropped at the edge is composition
        out.append(("cut_by_frame", "error" if big else "warn", "%.0f%% inside" % (100 * st["in_frame"])))
    if OCCLUDED <= st["occluded"] < 0.98:
        who = sorted(st["blockers"], key=lambda n: -st["blockers"][n])[:2]
        # a name board partly behind someone standing in front is depth; cut by its own building it is a fault
        own = st["role"] == "sign" and st.get("owner") in st["blockers"]
        sev = "error" if st["role"] != "sign" or own else "warn"
        out.append(("occluded", sev, "%.0f%% behind %s" % (100 * st["occluded"], ", ".join(who))))
    if st["occluded"] >= 0.98:
        return out
    if h >= PROMINENT_PX and st["role"] == "sign":
        if st["blur_ratio"] > SOFT:
            out.append(("soft_sign", "warn", "blur %.0f px on %.0f px text" % (st["blur_px"], st["h_px"])))
    elif h >= PROMINENT_PX:
        if st["blur_ratio"] > SOFT:
            out.append(("out_of_focus", "error", "blur %.0f px on %.0f px text" % (st["blur_px"], st["h_px"])))
        elif st["blur_ratio"] > SHARP:
            out.append(("soft", "warn", "blur %.0f px on %.0f px text" % (st["blur_px"], st["h_px"])))
        if 0 < st["edge"] < EDGE and st["in_frame"] >= 1.0:
            out.append(("near_edge", "warn", "%.1f%% from the edge" % (100 * st["edge"])))
    return out


def _foreground(scene, dg, cam, nx=32, ny=18):
    """Share of the frame covered by near, very soft geometry, the objects that make it, and the share of the frame
    that is sharp (blur circle within SHARP_PX): with almost none sharp the eye has nowhere to land."""
    mw = cam.matrix_world
    cp = mw.translation
    fwd = mw.to_quaternion() @ Vector((0.0, 0.0, -1.0))
    fr = [mw @ v for v in cam.data.view_frame(scene=scene)]  # tr, br, bl, tl
    tr, br, bl, tl = fr
    focus = _focus_distance(cam)
    k = _scale(scene)
    cnt, who, sharp = 0, {}, 0
    for j in range(ny):
        for i in range(nx):
            u, v = (i + 0.5) / nx, (j + 0.5) / ny
            top = tl.lerp(tr, u)
            bot = bl.lerp(br, u)
            p = top.lerp(bot, v)
            ok, loc, nrm, _i, ob, _m = scene.ray_cast(dg, cp, (p - cp).normalized(), distance=100.0)
            if not ok:
                continue
            depth = (loc - cp).dot(fwd)
            b = blur_px(scene, cam, depth) / k
            sharp += b <= SHARP_PX
            if nrm.z > 0.85:  # the table top under the lens going soft is the miniature look, not a blob
                continue
            if depth < 0.7 * focus and b > FG_BLUR_PX:
                cnt += 1
                name = owner(ob.original if hasattr(ob, "original") else ob).name
                who[name] = who.get(name, 0) + 1
    return cnt / float(nx * ny), who, sharp / float(nx * ny)


def _camera_moving(scene, cam, q):
    """True when the camera's matrix changes into or out of pose q."""
    ms = []
    for f in (q - 1, q, q + 1):
        if scene.frame_start <= f <= scene.frame_end:
            scene.frame_set(f)
            ms.append(cam.matrix_world.copy())
    return any(sum(abs(a[i][j] - b[i][j]) for i in range(4) for j in range(4)) > 1e-7 for a, b in zip(ms, ms[1:]))


def lint(scene=None, cam=None, poses=None, texts=None):
    """Check the shot at the given poses (scene frames). Returns {"ok", "errors", "warnings", "issues"}: one issue per
    (thing, kind) with its poses and the worst detail. `texts`: objects to read (default every FONT object)."""
    scene = scene or bpy.context.scene
    cam = cam or scene.camera
    poses = poses or sorted({scene.frame_start, (scene.frame_start + scene.frame_end) // 2, scene.frame_end})
    texts = texts if texts is not None else [o for o in scene.objects if o.type == "FONT"]
    k = _scale(scene)
    keep = scene.frame_current
    issues = {}

    def add(key, kind, sev, pose, detail, obj=None):
        e = issues.setdefault((key, kind), {"what": key, "kind": kind, "severity": sev, "poses": [], "detail": detail,
                                            "object": obj})
        e["poses"].append(pose)
        if sev == "error":
            e["severity"] = "error"
        e["detail"] = detail

    for q in poses:
        moving = _camera_moving(scene, cam, int(q))
        scene.frame_set(int(q))
        dg = bpy.context.evaluated_depsgraph_get()
        for ob in texts:
            st = _text_state(scene, dg, cam, ob)
            if st is None:
                continue
            for kind, sev, det in _text_problems(st, k):
                if moving and kind == "cut_by_frame":  # a card entering or leaving a moving frame is a reveal
                    sev = "warn"
                add('text "%s"' % st["text"], kind, sev, q, det, ob.name)
        share, who, crisp = _foreground(scene, dg, cam)
        if crisp < SHARP_SHARE:
            add("frame", "nothing_sharp", "error", q,
                "%.1f%% of the frame within %.0f px of focus" % (100 * crisp, SHARP_PX))
        if share > FG_SHARE:
            top = sorted(who, key=lambda n: -who[n])[:3]
            add("foreground " + ", ".join(top), "soft_foreground", "error", q, "%.0f%% of the frame" % (100 * share))
    scene.frame_set(keep)
    out = sorted(issues.values(), key=lambda e: (e["severity"] != "error", e["what"]))
    ne = sum(1 for e in out if e["severity"] == "error")
    return {"ok": ne == 0, "errors": ne, "warnings": len(out) - ne, "issues": out}


def _looked_at(scene, dg, cam):
    """Depths (m) of what the frame shows when no subject is on screen: the 20th and 80th percentile of a 16 x 9 ray
    grid's hits on upright surfaces (the table top under the lens may stay soft)."""
    mw = cam.matrix_world
    cp = mw.translation
    fwd = mw.to_quaternion() @ Vector((0.0, 0.0, -1.0))
    tr, br, bl, tl = [mw @ v for v in cam.data.view_frame(scene=scene)]
    ds = []
    for j in range(9):
        for i in range(16):
            u, v = (i + 0.5) / 16.0, (j + 0.5) / 9.0
            p = tl.lerp(tr, u).lerp(bl.lerp(br, u), v)
            ok, loc, nrm, _i, _o, _m = scene.ray_cast(dg, cp, (p - cp).normalized(), distance=100.0)
            if ok and nrm.z <= 0.85:
                ds.append((loc - cp).dot(fwd))
    if not ds:
        return [0.5]
    ds.sort()
    return [ds[int(0.2 * (len(ds) - 1))], ds[int(0.8 * (len(ds) - 1))]]


def fit_focus(sh, max_blur_px=1.6, max_fstop=48.0, poses=None):
    """Focus of a built shot that keeps its subjects sharp: per pose the focus distance is the harmonic mean of the
    nearest and farthest depth among the in-focus points and the prominent texts in view (not covered); one f-stop
    for the whole shot, the smallest that keeps all of them within `max_blur_px` (never below the plan's f-stop,
    never above `max_fstop`; Blender has no diffraction, so a high f-number costs nothing but the soft background).
    Rewrites the focus empty and the f-stop. Returns {"fstop", "focus_m": [min, max], "needed"} (needed > max_fstop:
    the shot spans too much depth; move the camera back or split the shot)."""
    scene, cam = sh.scene, sh.cam
    k = _scale(scene)
    foc = cam.data.dof.focus_object
    texts = [o for o in scene.objects if o.type == "FONT"]
    from . import plan as PL
    names = [n for n in sh.p.get("in_focus", PL.shot_in_focus(sh.spec)) if n in sh.points]
    sample = set(poses or sh.FR)
    fwdv = Vector((0.0, 0.0, -1.0))
    focus, need = [], 0.0
    keep = scene.frame_current
    for q in sh.FR:
        scene.frame_set(q)
        dg = bpy.context.evaluated_depsgraph_get()
        mw = cam.matrix_world
        fwd = mw.to_quaternion() @ fwdv
        ds = []
        for n in names:  # a subject counts only while it is on screen
            w = sh.points[n].matrix_world.translation
            sp = world_to_camera_view(scene, cam, w)
            d = (w - mw.translation).dot(fwd)
            if d > 0.01 and 0.0 <= sp.x <= 1.0 and 0.0 <= sp.y <= 1.0:
                ds.append(d)
        if q in sample:
            for ob in texts:
                st = _text_state(scene, dg, cam, ob)
                if (st and st["role"] != "sign" and st["h_px"] / k >= PROMINENT_PX and st["occluded"] < 0.5
                        and st["in_frame"] > 0.5):
                    ds.append(st["depth"])
        ds = ds or _looked_at(scene, dg, cam)
        lo, hi = min(ds), max(ds)
        s = 2.0 * lo * hi / (lo + hi)
        focus.append(s)
        need = max([need] + [fstop_for(scene, cam, d, s, max_blur_px * k) for d in (lo, hi)])
    sm = [sum(focus[max(0, i - 1):i + 2]) / len(focus[max(0, i - 1):i + 2]) for i in range(len(focus))]
    fstop = min(max_fstop, max(cam.data.dof.aperture_fstop, need * 1.1))
    from . import anim as A
    fpos = []
    for i, q in enumerate(sh.FR):
        scene.frame_set(q)
        mw = cam.matrix_world
        w = mw.translation + (mw.to_quaternion() @ fwdv) * sm[i]
        fpos.append((w[0], w[1], w[2]))
    A.bake_vec(foc, "location", sh.FR, fpos, "CONSTANT")
    cam.data.dof.aperture_fstop = fstop
    sh.dfoc = sm
    scene.frame_set(keep)
    return {"fstop": round(fstop, 1), "focus_m": [round(min(sm), 3), round(max(sm), 3)], "needed": round(need, 1)}


# ------------------------------------------------------------------ figures and continuity (analytic geometry)
def _world_box(root, dg):
    """Axis-aligned box (min, max) of every mesh/text under a rig root, as evaluated."""
    lo, hi = [1e9] * 3, [-1e9] * 3
    stack = [root]
    while stack:
        o = stack.pop()
        stack.extend(o.children)
        if o.type not in ("MESH", "FONT", "CURVE"):
            continue
        e = o.evaluated_get(dg)
        if abs(e.matrix_world.to_3x3().determinant()) < 1e-15:
            continue
        for c in o.bound_box:
            w = e.matrix_world @ Vector(c)
            for a in range(3):
                lo[a], hi[a] = min(lo[a], w[a]), max(hi[a], w[a])
    return (lo, hi) if lo[0] < 1e8 else None


def figures(scene, cam, poses, cast, ground_z=0.0, sink=0.0008, overlap=0.25, speed=0.04):
    """Checks on the figures (cast = {name: rig root}) at the given poses:
    - sunk: a figure's lowest point under the ground (it cuts into the table);
    - touching: two figures' footprints overlap more than `overlap` of the smaller one (they pass through each
      other: the mocap "interpenetration" check on boxes);
    - strobing: a figure moves more than `speed` of the frame width between two poses (at 12 poses a second a
      bigger step reads as a jump, not a move)."""
    issues = {}
    keep = scene.frame_current
    W, H = _frame_px(scene)
    last = {}

    def add(what, kind, q, det):
        e = issues.setdefault((what, kind), {"what": what, "kind": kind, "severity": "warn", "poses": [], "detail": det})
        e["poses"].append(q)
        e["detail"] = det

    for q in poses:
        scene.frame_set(int(q))
        dg = bpy.context.evaluated_depsgraph_get()
        boxes = {}
        for n, r in cast.items():
            b = _world_box(r, dg)
            if b is None:
                continue
            boxes[n] = b
            if b[0][2] < ground_z - sink:
                add(n, "sunk", q, "%.1f mm under the ground" % (1000 * (ground_z - b[0][2])))
            c = Vector(((b[0][0] + b[1][0]) / 2, (b[0][1] + b[1][1]) / 2, (b[0][2] + b[1][2]) / 2))
            sp = world_to_camera_view(scene, cam, c)
            if n in last and sp.z > 0 and last[n][1].z > 0 and q - last[n][0] == 1:
                step = math.hypot(sp.x - last[n][1].x, (sp.y - last[n][1].y) * H / W)
                if step > speed:
                    add(n, "strobing", q, "%.0f%% of the frame in one pose" % (100 * step))
            last[n] = (q, sp)
        names = sorted(boxes)
        for i, a in enumerate(names):
            for b in names[i + 1:]:
                A, B = boxes[a], boxes[b]
                ox = min(A[1][0], B[1][0]) - max(A[0][0], B[0][0])
                oy = min(A[1][1], B[1][1]) - max(A[0][1], B[0][1])
                oz = min(A[1][2], B[1][2]) - max(A[0][2], B[0][2])
                if ox > 0 and oy > 0 and oz > 0:
                    fa = (A[1][0] - A[0][0]) * (A[1][1] - A[0][1])
                    fb = (B[1][0] - B[0][0]) * (B[1][1] - B[0][1])
                    share = ox * oy / max(1e-12, min(fa, fb))
                    if share > overlap:
                        add("%s + %s" % (a, b), "touching", q, "footprints overlap %.0f%%" % (100 * share))
    scene.frame_set(keep)
    return sorted(issues.values(), key=lambda e: e["what"])


def facts(scene, cam, pose, cast, subject=None):
    """What a cut needs to know about a shot at one pose: camera position and direction, each figure's ground
    position and screen x, and the subject's screen height (share of the frame)."""
    keep = scene.frame_current
    scene.frame_set(int(pose))
    dg = bpy.context.evaluated_depsgraph_get()
    mw = cam.matrix_world
    fwd = mw.to_quaternion() @ Vector((0.0, 0.0, -1.0))
    out = {"cam": list(mw.translation), "fwd": list(fwd), "figures": {}}
    for n, r in cast.items():
        b = _world_box(r, dg)
        if b is None:
            continue
        c = Vector(((b[0][0] + b[1][0]) / 2, (b[0][1] + b[1][1]) / 2, (b[0][2] + b[1][2]) / 2))
        sp = world_to_camera_view(scene, cam, c)
        top = world_to_camera_view(scene, cam, Vector((c.x, c.y, b[1][2])))
        bot = world_to_camera_view(scene, cam, Vector((c.x, c.y, b[0][2])))
        out["figures"][n] = {"at": [c.x, c.y], "x": sp.x, "on": bool(sp.z > 0 and 0 <= sp.x <= 1 and 0 <= sp.y <= 1),
                             "h": abs(top.y - bot.y)}
    if subject and subject in out["figures"]:
        out["subject"] = subject
    scene.frame_set(keep)
    return out


def continuity(shots, left="pip", right="max", min_angle=30.0, min_size=0.2):
    """Cut-to-cut checks on a list of (shot id, facts) in screen order, all in one scene:
    - crossed_line: the camera changed side of the line from `left` to `right` (180-degree rule: the sign of the 2D
      cross product (right - left) x (camera - left) flips);
    - swapped: both on screen and `left` is not left of `right` (the film's screen grammar);
    - jump_cut: two consecutive shots look at the same subject from directions under `min_angle` apart and its
      size changed less than `min_size` (30-degree and 20 % rules)."""
    out = []
    side = None
    prev = None
    for sid, f in shots:
        fg = f["figures"]
        if left in fg and right in fg:
            a, b, c = fg[left]["at"], fg[right]["at"], f["cam"]
            cr = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
            sd = 1 if cr > 0 else -1
            if fg[left]["on"] and fg[right]["on"]:
                if side is not None and sd != side:
                    out.append({"what": sid, "kind": "crossed_line", "severity": "warn",
                                "detail": "camera on the other side of the %s-%s line" % (left, right)})
                side = sd
                if fg[left]["x"] >= fg[right]["x"]:
                    out.append({"what": sid, "kind": "swapped", "severity": "warn",
                                "detail": "%s is right of %s on screen" % (left, right)})
        if prev is not None:
            ps, pf = prev
            subj = f.get("subject")
            if subj and pf.get("subject") == subj and subj in pf["figures"] and fg[subj]["on"]:
                def dirv(ff):
                    t = ff["figures"][subj]["at"]
                    v = Vector((t[0] - ff["cam"][0], t[1] - ff["cam"][1], 0.0))
                    return v.normalized() if v.length > 1e-9 else v
                ang = math.degrees(dirv(pf).angle(dirv(f), 0.0))
                h0, h1 = pf["figures"][subj]["h"], fg[subj]["h"]
                size = abs(h1 - h0) / max(h0, 1e-6)
                if ang < min_angle and size < min_size:
                    out.append({"what": "%s -> %s" % (ps, sid), "kind": "jump_cut", "severity": "warn",
                                "detail": "%.0f deg apart, size changed %.0f%%" % (ang, 100 * size)})
        prev = (sid, f)
    return out
