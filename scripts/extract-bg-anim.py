#!/usr/bin/env python3
"""
Extract authentic Unity background ambient animations from PGR client AssetBundles
(AutoRotation_V2, XAutoRotation, XSceneAutoFloating, XTransformAnimation, and
auto-playing legacy Animation clips) into a compact JSON manifest for
`scripts/apply-bg-anim.mjs` -> `public/data/levels.json`.

Usage:
  python scripts/extract-bg-anim.py \
    --client-update "D:\\0-Project-Code\\PGR\\pgr-story\\main\\private\\client-update" \
    --levels public/data/levels.json \
    --out bg-anim-tracks.json
"""
import argparse
import json
import math
import pathlib
import re
import sys
import types


def _install_shims():
    """Allow loading UnityPy from cp312 deps even under Python 3.13+."""
    try:
        import lz4.block  # noqa: F401
    except Exception:
        def lz4_decompress(src, uncompressed_size=0):
            src = memoryview(src)
            n = len(src)
            out = bytearray()
            i = 0
            while i < n:
                tok = src[i]; i += 1
                lit = tok >> 4
                if lit == 15:
                    while i < n:
                        b = src[i]; i += 1; lit += b
                        if b != 255:
                            break
                if lit:
                    out.extend(src[i:i + lit]); i += lit
                if i >= n:
                    break
                off = src[i] | (src[i + 1] << 8); i += 2
                mlen = (tok & 15) + 4
                if (tok & 15) == 15:
                    while i < n:
                        b = src[i]; i += 1; mlen += b
                        if b != 255:
                            break
                start = len(out) - off
                if off >= mlen:
                    out.extend(out[start:start + mlen])
                else:
                    for k in range(mlen):
                        out.append(out[start + k])
            return bytes(out)

        lz4_mod = types.ModuleType("lz4")
        lz4_block = types.ModuleType("lz4.block")
        lz4_block.decompress = lz4_decompress
        lz4_mod.block = lz4_block
        sys.modules["lz4"] = lz4_mod
        sys.modules["lz4.block"] = lz4_block

    try:
        import brotli  # noqa: F401
    except Exception:
        sys.modules["brotli"] = types.SimpleNamespace(decompress=lambda b: b)

    try:
        from PIL import Image  # noqa: F401
    except Exception:
        pil = types.ModuleType("PIL")
        pil_img = types.ModuleType("PIL.Image")
        pil_img.Image = object
        pil_ops = types.ModuleType("PIL.ImageOps")
        pil.Image = pil_img
        pil.ImageOps = pil_ops
        sys.modules["PIL"] = pil
        sys.modules["PIL.Image"] = pil_img
        sys.modules["PIL.ImageOps"] = pil_ops


def r3(v):
    return round(float(v), 3)


def qmul(a, b):
    return (
        a[3] * b[0] + a[0] * b[3] + a[1] * b[2] - a[2] * b[1],
        a[3] * b[1] - a[0] * b[2] + a[1] * b[3] + a[2] * b[0],
        a[3] * b[2] + a[0] * b[1] - a[1] * b[0] + a[2] * b[3],
        a[3] * b[3] - a[0] * b[0] - a[1] * b[1] - a[2] * b[2],
    )


def qrot(q, v):
    ux, uy, uz, w = q
    vx, vy, vz = v
    tx = 2.0 * (uy * vz - uz * vy)
    ty = 2.0 * (uz * vx - ux * vz)
    tz = 2.0 * (ux * vy - uy * vx)
    return (
        vx + w * tx + uy * tz - uz * ty,
        vy + w * ty + uz * tx - ux * tz,
        vz + w * tz + ux * ty - uy * tx,
    )


def lh_omega_to_rh_rot(wx, wy, wz):
    """Convert Unity LH angular velocity (rad/s) to .lvl RH [ax, ay, az, speed]."""
    # Reflection x' = -x flips pseudovector sign on Y and Z: (+wx, -wy, -wz)
    rx, ry, rz = wx, -wy, -wz
    spd = math.sqrt(rx * rx + ry * ry + rz * rz)
    if spd < 1e-5:
        return None
    return [r3(rx / spd), r3(ry / spd), r3(rz / spd), r3(spd)]


def quat_to_rh_axis_angle(qx, qy, qz, qw):
    n = math.sqrt(qx * qx + qy * qy + qz * qz + qw * qw) or 1.0
    qx, qy, qz, qw = qx / n, qy / n, qz / n, qw / n
    if qw < 0:
        qx, qy, qz, qw = -qx, -qy, -qz, -qw
    angle = 2.0 * math.acos(max(-1.0, min(1.0, qw)))
    s = math.sqrt(max(0.0, 1.0 - qw * qw))
    if s < 1e-5:
        return [0.0, 1.0, 0.0], 0.0
    # Unity LH -> .lvl RH: axis (+x, -y, -z) with +angle
    return [qx / s, -qy / s, -qz / s], angle


def extract_legacy_clip(clip_tree):
    out = {}
    pos_curves = clip_tree.get("m_PositionCurves") or []
    for c in pos_curves:
        if c.get("path", ""):
            continue
        keys = (c.get("curve") or {}).get("m_Curve") or []
        if len(keys) < 2:
            continue
        v0 = keys[0]["value"]
        pts = [
            [r3(k["time"]), r3(-(k["value"]["x"] - v0["x"])), r3(k["value"]["y"] - v0["y"]), r3(k["value"]["z"] - v0["z"])]
            for k in keys
        ]
        if any(abs(p[1]) + abs(p[2]) + abs(p[3]) > 0.02 for p in pts):
            out["pos"] = pts
            break

    rot_curves = clip_tree.get("m_RotationCurves") or []
    for c in rot_curves:
        if c.get("path", ""):
            continue
        keys = (c.get("curve") or {}).get("m_Curve") or []
        if len(keys) < 2:
            continue
        q0 = keys[0]["value"]
        best_axis = [0.0, 1.0, 0.0]
        max_a = 0.0
        angles = []
        for k in keys:
            q = k["value"]
            rx = q["w"] * (-q0["x"]) + q["x"] * q0["w"] + q["y"] * (-q0["z"]) - q["z"] * (-q0["y"])
            ry = q["w"] * (-q0["y"]) - q["x"] * (-q0["z"]) + q["y"] * q0["w"] + q["z"] * (-q0["x"])
            rz = q["w"] * (-q0["z"]) + q["x"] * (-q0["y"]) - q["y"] * (-q0["x"]) + q["z"] * q0["w"]
            rw = q["w"] * q0["w"] - q["x"] * (-q0["x"]) - q["y"] * (-q0["y"]) - q["z"] * (-q0["z"])
            ax, ang = quat_to_rh_axis_angle(rx, ry, rz, rw)
            if abs(ang) > max_a:
                max_a = abs(ang)
                best_axis = [r3(ax[0]), r3(ax[1]), r3(ax[2])]
            angles.append([r3(k["time"]), r3(ang)])
        if max_a > 0.02:
            out["rot"] = {"axis": best_axis, "keys": angles}
            break
    return out


def extract_scene(env):
    gos = {}
    go_active = {}
    scripts = {}
    transforms = {}
    tr_by_go = {}
    children = {}
    mesh_gos = set()

    for o in env.objects:
        tname = o.type.name
        if tname == "GameObject":
            t = o.read_typetree()
            gos[o.path_id] = t.get("m_Name", "")
            go_active[o.path_id] = bool(t.get("m_IsActive", 1))
        elif tname == "MonoScript":
            t = o.read_typetree()
            scripts[o.path_id] = t.get("m_ClassName", t.get("m_Name", ""))
        elif tname == "Transform":
            t = o.read_typetree()
            transforms[o.path_id] = t
            tr_by_go[t["m_GameObject"]["m_PathID"]] = o.path_id
            for ch in t.get("m_Children") or []:
                children.setdefault(o.path_id, []).append(ch["m_PathID"])
        elif tname == "MeshRenderer":
            t = o.read_typetree()
            if t.get("m_Enabled", 1):
                mesh_gos.add(t["m_GameObject"]["m_PathID"])

    world_cache = {}

    def world_pose(tr_pid):
        if tr_pid in world_cache:
            return world_cache[tr_pid]
        chain = []
        cur = tr_pid
        while cur and cur in transforms:
            chain.append(cur)
            cur = transforms[cur].get("m_Father", {}).get("m_PathID", 0)
        chain.reverse()
        pos = (0.0, 0.0, 0.0)
        rot = (0.0, 0.0, 0.0, 1.0)
        scl = (1.0, 1.0, 1.0)
        active = True
        for pid in chain:
            tr = transforms[pid]
            if not go_active.get(tr["m_GameObject"]["m_PathID"], True):
                active = False
            lp = tr["m_LocalPosition"]
            lr = tr["m_LocalRotation"]
            ls = tr["m_LocalScale"]
            rp = qrot(rot, (lp["x"] * scl[0], lp["y"] * scl[1], lp["z"] * scl[2]))
            pos = (pos[0] + rp[0], pos[1] + rp[1], pos[2] + rp[2])
            rot = qmul(rot, (lr["x"], lr["y"], lr["z"], lr["w"]))
            scl = (scl[0] * ls["x"], scl[1] * ls["y"], scl[2] * ls["z"])
            world_cache[pid] = (pos, rot, scl, active)
        return world_cache.get(tr_pid, ((0.0, 0.0, 0.0), (0.0, 0.0, 0.0, 1.0), (1.0, 1.0, 1.0), False))

    def collect_mesh_targets(root_tr):
        targets = []
        stack = [root_tr]
        while stack:
            pid = stack.pop()
            tr = transforms.get(pid)
            if not tr:
                continue
            gpid = tr["m_GameObject"]["m_PathID"]
            pos, _, _, active = world_pose(pid)
            if not active:
                continue
            if gpid in mesh_gos:
                targets.append([r3(-pos[0]), r3(pos[1]), r3(pos[2])])
            for ch in children.get(pid, []):
                stack.append(ch)
        return targets

    tracks = []
    for o in env.objects:
        if o.type.name != "MonoBehaviour":
            continue
        try:
            t = o.read_typetree()
        except Exception:
            continue
        if not t.get("m_Enabled", 1):
            continue
        sname = scripts.get(t.get("m_Script", {}).get("m_PathID", 0), "")
        if sname not in ("AutoRotation_V2", "XAutoRotation", "XSceneAutoFloating", "XTransformAnimation"):
            continue
        go_pid = t["m_GameObject"]["m_PathID"]
        tr_pid = tr_by_go.get(go_pid, 0)
        if not tr_pid:
            continue

        if sname == "XAutoRotation":
            if not t.get("IsAutoRotation", 1):
                continue
            if not t.get("RotateSelf", 1):
                tgt = t.get("Target", {}).get("m_PathID", 0)
                if tgt in transforms:
                    tr_pid = tgt
                elif tgt in tr_by_go:
                    tr_pid = tr_by_go[tgt]
            pos, rot, _, active = world_pose(tr_pid)
            if not active:
                continue
            targets = collect_mesh_targets(tr_pid)
            if not targets:
                continue
            ax = t.get("Axis") or {"x": 0.0, "y": 1.0, "z": 0.0}
            spd = float(t.get("Speed", 0.0)) * math.pi / 180.0
            w_lh = qrot(rot, (ax["x"] * spd, ax["y"] * spd, ax["z"] * spd))
            rh_rot = lh_omega_to_rh_rot(*w_lh)
            if rh_rot:
                tracks.append({
                    "source": sname,
                    "go": gos.get(go_pid, ""),
                    "pivot": [r3(-pos[0]), r3(pos[1]), r3(pos[2])],
                    "rot": rh_rot,
                    "targets": targets,
                })

        elif sname == "AutoRotation_V2":
            pos, rot, _, active = world_pose(tr_pid)
            if not active:
                continue
            targets = collect_mesh_targets(tr_pid)
            if not targets:
                continue
            wx = float(t.get("right_RotationSpeed", 0.0)) * math.pi / 180.0
            wy = float(t.get("up_RotationSpeed", 0.0)) * math.pi / 180.0
            wz = float(t.get("forward_RotationSpeed", 0.0)) * math.pi / 180.0
            w_lh = (wx, wy, wz) if t.get("WorldSpaceLocation", 0) else qrot(rot, (wx, wy, wz))
            rh_rot = lh_omega_to_rh_rot(*w_lh)
            if rh_rot:
                tracks.append({
                    "source": sname,
                    "go": gos.get(go_pid, ""),
                    "pivot": [r3(-pos[0]), r3(pos[1]), r3(pos[2])],
                    "rot": rh_rot,
                    "targets": targets,
                })

        elif sname == "XSceneAutoFloating":
            pos, _, _, active = world_pose(tr_pid)
            if not active:
                continue
            targets = collect_mesh_targets(tr_pid)
            if not targets:
                continue
            amp = float(t.get("amplitude", 0.0))
            freq = float(t.get("frequency", 0.0))
            if abs(amp) > 1e-4 and abs(freq) > 1e-4:
                tracks.append({
                    "source": sname,
                    "go": gos.get(go_pid, ""),
                    "pivot": [r3(-pos[0]), r3(pos[1]), r3(pos[2])],
                    "bob": [0.0, r3(amp), 0.0, r3(freq * 2.0 * math.pi)],
                    "phase": r3(t.get("phaseOffset", 0.0)),
                    "targets": targets,
                })

        elif sname == "XTransformAnimation":
            if t.get("Mode", 0) != 1:
                continue
            pos, rot, _, active = world_pose(tr_pid)
            if not active:
                continue
            targets = collect_mesh_targets(tr_pid)
            if not targets:
                continue
            vx = float(t["X"]["ValueCached"]) if t.get("X", {}).get("Enabled") and not t["X"].get("UseCurve") else 0.0
            vy = float(t["Y"]["ValueCached"]) if t.get("Y", {}).get("Enabled") and not t["Y"].get("UseCurve") else 0.0
            vz = float(t["Z"]["ValueCached"]) if t.get("Z", {}).get("Enabled") and not t["Z"].get("UseCurve") else 0.0
            w_lh = (vx * math.pi / 180.0, vy * math.pi / 180.0, vz * math.pi / 180.0)
            if t.get("Space", 0) == 0:
                w_lh = qrot(rot, w_lh)
            rh_rot = lh_omega_to_rh_rot(*w_lh)
            if rh_rot:
                tracks.append({
                    "source": sname,
                    "go": gos.get(go_pid, ""),
                    "pivot": [r3(-pos[0]), r3(pos[1]), r3(pos[2])],
                    "rot": rh_rot,
                    "targets": targets,
                })

    return tracks


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--client-update", default=r"D:\0-Project-Code\PGR\pgr-story\main\private\client-update")
    ap.add_argument("--levels", default="public/data/levels.json")
    ap.add_argument("--scene", default="", help="Optional scene substring filter")
    ap.add_argument("--out", default="bg-anim-tracks.json")
    args = ap.parse_args()

    _install_shims()
    cu = pathlib.Path(args.client_update)
    sys.path.insert(0, str(cu))
    import client_assets
    cat = client_assets.configure()

    levels = json.loads(pathlib.Path(args.levels).read_text(encoding="utf-8"))
    scenes = sorted({l["scene"] for l in levels.values() if l.get("scene")})
    if args.scene:
        scenes = [s for s in scenes if args.scene.lower() in s.lower()]

    tsv_path = cu / "asset-map" / "asset-map.tsv"
    scene_bundle = {}
    for line in tsv_path.read_text(encoding="utf-8", errors="ignore").splitlines()[1:]:
        parts = line.split("\t")
        if len(parts) < 2:
            continue
        m = re.search(r"/([^/]+)\.prefab$", parts[0], re.I)
        if m:
            scene_bundle[m.group(1).lower()] = parts[1].split(",")[0]

    results = {}
    total_tracks = 0
    for sc in scenes:
        bh = scene_bundle.get(sc.lower())
        if not bh:
            continue
        lp = cat.local(bh) or cat.local(bh.removesuffix(".uab"))
        if not lp:
            continue
        try:
            env = cat.bundle(lp)
            tr = extract_scene(env)
        except Exception as e:
            print(f"[warn] {sc}: {e}", file=sys.stderr)
            continue
        if tr:
            results[sc] = tr
            total_tracks += len(tr)

    pathlib.Path(args.out).write_text(json.dumps(results, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Extracted {total_tracks} authentic motion tracks across {len(results)}/{len(scenes)} scenes -> {args.out}")


if __name__ == "__main__":
    main()
