#!/usr/bin/env python3
"""
Extract authentic Unity background ambient animations from PGR client AssetBundles
into a compact JSON manifest for `scripts/apply-bg-anim.mjs` -> `public/data/levels.json`.

Supported Unity animation sources:
  1. Native PGR motion MonoBehaviours:
     - AutoRotation_V2
     - XAutoRotation
     - XSceneAutoFloating
     - XTransformAnimation
  2. Auto-playing Legacy `Animation` components (`m_PlayAutomatically == True`)
  3. Looping Mecanim `Animator` default states (`m_MuscleClip.m_LoopTime == True`),
     decoding `m_StreamedClip`, `m_DenseClip`, and `m_ConstantClip` for rigid
     Transform (`typeID == 4`) position/rotation/euler bindings.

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
import struct
import sys
import types
import zlib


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


def u32_to_f32(u):
    return struct.unpack("<f", struct.pack("<I", u & 0xFFFFFFFF))[0]


def qmul(a, b):
    return (
        a[3] * b[0] + a[0] * b[3] + a[1] * b[2] - a[2] * b[1],
        a[3] * b[1] - a[0] * b[2] + a[1] * b[3] + a[2] * b[0],
        a[3] * b[2] + a[0] * b[1] - a[1] * b[0] + a[2] * b[3],
        a[3] * b[3] - a[0] * b[0] - a[1] * b[1] - a[2] * b[2],
    )


def qconj(q):
    return (-q[0], -q[1], -q[2], q[3])


def qnorm(q):
    l = math.sqrt(q[0] * q[0] + q[1] * q[1] + q[2] * q[2] + q[3] * q[3]) or 1.0
    return (q[0] / l, q[1] / l, q[2] / l, q[3] / l)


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


def euler_deg_to_quat_unity(ex, ey, ez):
    """Unity intrinsic ZXY (qY * qX * qZ) Euler degrees -> quaternion (x,y,z,w)."""
    rx, ry, rz = ex * math.pi / 360.0, ey * math.pi / 360.0, ez * math.pi / 360.0
    qx = (math.sin(rx), 0.0, 0.0, math.cos(rx))
    qy = (0.0, math.sin(ry), 0.0, math.cos(ry))
    qz = (0.0, 0.0, math.sin(rz), math.cos(rz))
    return qmul(qmul(qy, qx), qz)


def lh_omega_to_rh_rot(wx, wy, wz):
    """Convert Unity LH angular velocity (rad/s) to .lvl RH [ax, ay, az, speed]."""
    rx, ry, rz = wx, -wy, -wz
    spd = math.sqrt(rx * rx + ry * ry + rz * rz)
    if spd < 1e-5:
        return None
    return [r3(rx / spd), r3(ry / spd), r3(rz / spd), r3(spd)]


def quat_lh_rel_to_rh_axis_angle(q_rel_lh, parent_rot_lh):
    """Convert local LH relative quat to world RH (axis, signed_angle)."""
    q = qnorm(q_rel_lh)
    if q[3] < 0.0:
        q = (-q[0], -q[1], -q[2], -q[3])
    angle = 2.0 * math.acos(max(-1.0, min(1.0, q[3])))
    s = math.sqrt(max(0.0, 1.0 - q[3] * q[3]))
    if s < 1e-5:
        return (0.0, 1.0, 0.0), 0.0
    ax_w_lh = qrot(parent_rot_lh, (q[0] / s, q[1] / s, q[2] / s))
    # Unity LH -> .lvl RH axial vector: (+x, -y, -z)
    ax_rh = (ax_w_lh[0], -ax_w_lh[1], -ax_w_lh[2])
    l = math.sqrt(ax_rh[0] ** 2 + ax_rh[1] ** 2 + ax_rh[2] ** 2) or 1.0
    return (ax_rh[0] / l, ax_rh[1] / l, ax_rh[2] / l), angle


def decode_muscle_clip_channels(clip_tree):
    """Decode StreamedClip + DenseClip + ConstantClip into a sampler(ch, t)."""
    mc = clip_tree.get("m_MuscleClip") or {}
    stop = float(mc.get("m_StopTime", 0.0))
    if stop <= 1e-4:
        return 0.0, None
    cd = (mc.get("m_Clip") or {}).get("data") or {}
    sc = cd.get("m_StreamedClip") or {}
    dc = cd.get("m_DenseClip") or {}
    cc = cd.get("m_ConstantClip") or {}

    sc_count = int(sc.get("curveCount", 0))
    dc_count = int(dc.get("m_CurveCount", 0))
    cc_data = cc.get("data") or []

    # Parse StreamedClip frames: per curve list of (time, c0, c1, c2, c3)
    streamed = {}
    sdata = sc.get("data") or []
    i = 0
    n = len(sdata)
    while i + 1 < n:
        t = u32_to_f32(sdata[i])
        cnt = int(sdata[i + 1])
        i += 2
        if i + cnt * 5 > n:
            break
        if -1e10 < t < 1e10:
            for _ in range(cnt):
                cidx = int(sdata[i])
                c0 = u32_to_f32(sdata[i + 1])
                c1 = u32_to_f32(sdata[i + 2])
                c2 = u32_to_f32(sdata[i + 3])
                c3 = u32_to_f32(sdata[i + 4])
                streamed.setdefault(cidx, []).append((t, c0, c1, c2, c3))
                i += 5
        else:
            i += cnt * 5

    dc_frames = int(dc.get("m_FrameCount", 0))
    dc_rate = float(dc.get("m_SampleRate", 30.0)) or 30.0
    dc_begin = float(dc.get("m_BeginTime", 0.0))
    dc_arr = dc.get("m_SampleArray") or []

    def sample(ch, t):
        if ch < sc_count:
            kf = streamed.get(ch)
            if not kf:
                return 0.0
            if t <= kf[0][0]:
                return kf[0][4]
            if t >= kf[-1][0]:
                return kf[-1][4]
            lo, hi = 0, len(kf) - 1
            while lo + 1 < hi:
                mid = (lo + hi) >> 1
                if kf[mid][0] <= t:
                    lo = mid
                else:
                    hi = mid
            t0, c0, c1, c2, c3 = kf[lo]
            dt = t - t0
            return ((c0 * dt + c1) * dt + c2) * dt + c3
        ch -= sc_count
        if ch < dc_count and dc_frames > 0:
            f = (t - dc_begin) * dc_rate
            f0 = max(0, min(dc_frames - 1, int(math.floor(f))))
            f1 = min(dc_frames - 1, f0 + 1)
            a = f - f0
            v0 = dc_arr[f0 * dc_count + ch]
            v1 = dc_arr[f1 * dc_count + ch]
            return v0 + (v1 - v0) * a
        ch -= dc_count
        if 0 <= ch < len(cc_data):
            return float(cc_data[ch])
        return 0.0

    return stop, sample


def build_keys_from_samples(times, pos_samples, quat_samples, parent_rot_lh, parent_scl_lh):
    """Build compact `keys` (or steady `rot`) from sampled local pos/quat lists."""
    out = {}
    if pos_samples:
        p0 = pos_samples[0]
        pts = []
        max_d = 0.0
        for t, p in zip(times, pos_samples):
            dl = ((p[0] - p0[0]) * parent_scl_lh[0], (p[1] - p0[1]) * parent_scl_lh[1], (p[2] - p0[2]) * parent_scl_lh[2])
            dw = qrot(parent_rot_lh, dl)
            dx, dy, dz = -dw[0], dw[1], dw[2]
            d = math.sqrt(dx * dx + dy * dy + dz * dz)
            if d > max_d:
                max_d = d
            pts.append([r3(t), r3(dx), r3(dy), r3(dz)])
        if max_d >= 0.03:
            out["pos"] = pts

    if quat_samples:
        q0_inv = qconj(qnorm(quat_samples[0]))
        ref_axis = None
        angles = []
        max_a = 0.0
        axis_dev = 0.0
        for t, q in zip(times, quat_samples):
            q_rel = qmul(qnorm(q), q0_inv)
            ax, ang = quat_lh_rel_to_rh_axis_angle(q_rel, parent_rot_lh)
            if ang > 1e-4:
                if ref_axis is None:
                    ref_axis = ax
                else:
                    dot = ref_axis[0] * ax[0] + ref_axis[1] * ax[1] + ref_axis[2] * ax[2]
                    if dot < 0.0:
                        ang = -ang
                        dot = -dot
                    axis_dev = max(axis_dev, 1.0 - min(1.0, dot))
            if abs(ang) > max_a:
                max_a = abs(ang)
            angles.append([r3(t), r3(ang)])

        # Unwrap angle jumps across +/-pi for continuous 360-degree spins
        if max_a >= 0.03 and ref_axis is not None and axis_dev < 0.08:
            unwrapped = [angles[0]]
            off = 0.0
            for k in range(1, len(angles)):
                prev = unwrapped[-1][1]
                cur = angles[k][1] + off
                while cur - prev > math.pi:
                    cur -= 2.0 * math.pi
                    off -= 2.0 * math.pi
                while cur - prev < -math.pi:
                    cur += 2.0 * math.pi
                    off += 2.0 * math.pi
                unwrapped.append([angles[k][0], r3(cur)])
            out["rot"] = {"axis": [r3(ref_axis[0]), r3(ref_axis[1]), r3(ref_axis[2])], "keys": unwrapped}

    return out


class BundleResolver:
    def __init__(self, cat, hashes, deps):
        self.cat = cat
        self.hashes = hashes
        self.deps = deps
        self.hash_to_idx = {h: i for i, h in enumerate(hashes)}
        self.env_cache = {}
        self.cab_by_scene = {}

    def load_bundle(self, bhash):
        if bhash in self.env_cache:
            return self.env_cache[bhash]
        lp = self.cat.local(bhash) or self.cat.local(bhash.removesuffix(".uab"))
        if not lp:
            self.env_cache[bhash] = None
            return None
        try:
            env = self.cat.bundle(lp)
        except Exception:
            env = None
        self.env_cache[bhash] = env
        return env

    def cab_map_for(self, scene_bhash):
        if scene_bhash in self.cab_by_scene:
            return self.cab_by_scene[scene_bhash]
        idx = self.hash_to_idx.get(scene_bhash)
        cmap = {}
        if idx is not None:
            for di in self.deps[idx] or []:
                dh = self.hashes[di]
                e = self.load_bundle(dh)
                if not e:
                    continue
                for bf in e.files.values():
                    if hasattr(bf, "files"):
                        for fn in bf.files.keys():
                            if fn.startswith("CAB-"):
                                cmap[fn] = e
        self.cab_by_scene[scene_bhash] = cmap
        return cmap

    def resolve_pptr(self, owner_sf, pptr, scene_bhash):
        if not pptr:
            return None
        fid = int(pptr.get("m_FileID", 0))
        pid = int(pptr.get("m_PathID", 0))
        if pid == 0:
            return None
        if fid == 0:
            return owner_sf.objects.get(pid)
        if fid - 1 >= len(owner_sf.externals):
            return None
        cab = owner_sf.externals[fid - 1].path.split("/")[-1]
        env = self.cab_map_for(scene_bhash).get(cab)
        if not env:
            return None
        for o in env.objects:
            if o.path_id == pid:
                return o
        return None


def extract_scene(env, scene_bhash, resolver):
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

    def parent_world_pose(tr_pid):
        tr = transforms.get(tr_pid)
        father = tr.get("m_Father", {}).get("m_PathID", 0) if tr else 0
        if father and father in transforms:
            return world_pose(father)
        return ((0.0, 0.0, 0.0), (0.0, 0.0, 0.0, 1.0), (1.0, 1.0, 1.0), True)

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

    def build_subtree_path_map(root_tr):
        """Map CRC32(rel_path) -> transform path_id for all nodes in subtree."""
        pmap = {0: root_tr}
        stack = [(root_tr, "")]
        while stack:
            pid, prefix = stack.pop()
            for ch in children.get(pid, []):
                tr = transforms.get(ch)
                if not tr:
                    continue
                name = gos.get(tr["m_GameObject"]["m_PathID"], "")
                rel = f"{prefix}/{name}" if prefix else name
                h = zlib.crc32(rel.encode("utf-8")) & 0xFFFFFFFF
                pmap.setdefault(h, ch)
                stack.append((ch, rel))
        return pmap

    tracks = []
    clip_decode_cache = {}
    sf = env.objects[0].assets_file if env.objects else None

    for o in env.objects:
        tname = o.type.name

        # 1. Native PGR motion MonoBehaviours
        if tname == "MonoBehaviour":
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
                    tracks.append({"source": sname, "go": gos.get(go_pid, ""), "pivot": [r3(-pos[0]), r3(pos[1]), r3(pos[2])], "rot": rh_rot, "targets": targets})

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
                    tracks.append({"source": sname, "go": gos.get(go_pid, ""), "pivot": [r3(-pos[0]), r3(pos[1]), r3(pos[2])], "rot": rh_rot, "targets": targets})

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
                    tracks.append({"source": sname, "go": gos.get(go_pid, ""), "pivot": [r3(-pos[0]), r3(pos[1]), r3(pos[2])], "bob": [0.0, r3(amp), 0.0, r3(freq * 2.0 * math.pi)], "phase": r3(t.get("phaseOffset", 0.0)), "targets": targets})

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
                    tracks.append({"source": sname, "go": gos.get(go_pid, ""), "pivot": [r3(-pos[0]), r3(pos[1]), r3(pos[2])], "rot": rh_rot, "targets": targets})

        # 2. Auto-playing Legacy Animation
        elif tname == "Animation" and sf is not None:
            t = o.read_typetree()
            if not t.get("m_Enabled", 1) or not t.get("m_PlayAutomatically", 0):
                continue
            go_pid = t["m_GameObject"]["m_PathID"]
            tr_pid = tr_by_go.get(go_pid, 0)
            if not tr_pid:
                continue
            pos, _, _, active = world_pose(tr_pid)
            if not active:
                continue
            targets = collect_mesh_targets(tr_pid)
            if not targets:
                continue
            clip_obj = resolver.resolve_pptr(sf, t.get("m_Animation"), scene_bhash)
            if not clip_obj:
                continue
            ct = clip_obj.read_typetree()
            _, p_rot, p_scl, _ = parent_world_pose(tr_pid)
            # Extract root-level pos/rot/euler curves
            pos_c = [c for c in (ct.get("m_PositionCurves") or []) if not c.get("path")]
            rot_c = [c for c in (ct.get("m_RotationCurves") or []) if not c.get("path")]
            eul_c = [c for c in (ct.get("m_EulerCurves") or []) if not c.get("path")]
            k_times = sorted({float(k["time"]) for c in (pos_c + rot_c + eul_c) for k in ((c.get("curve") or {}).get("m_Curve") or [])})
            if len(k_times) < 2:
                continue
            def sample_curve(curve_list, ts, kind):
                if not curve_list:
                    return None
                keys = (curve_list[0].get("curve") or {}).get("m_Curve") or []
                if len(keys) < 2:
                    return None
                out_s = []
                for tm in ts:
                    i = 0
                    while i < len(keys) - 2 and float(keys[i + 1]["time"]) < tm:
                        i += 1
                    a, b = keys[i], keys[i + 1]
                    dt = float(b["time"]) - float(a["time"])
                    f = max(0.0, min(1.0, (tm - float(a["time"])) / dt)) if dt > 1e-6 else 0.0
                    va, vb = a["value"], b["value"]
                    if kind == "pos":
                        out_s.append((va["x"] + (vb["x"] - va["x"]) * f, va["y"] + (vb["y"] - va["y"]) * f, va["z"] + (vb["z"] - va["z"]) * f))
                    elif kind == "rot":
                        out_s.append(qnorm((va["x"] + (vb["x"] - va["x"]) * f, va["y"] + (vb["y"] - va["y"]) * f, va["z"] + (vb["z"] - va["z"]) * f, va["w"] + (vb["w"] - va["w"]) * f)))
                    else:
                        ex = va["x"] + (vb["x"] - va["x"]) * f
                        ey = va["y"] + (vb["y"] - va["y"]) * f
                        ez = va["z"] + (vb["z"] - va["z"]) * f
                        out_s.append(euler_deg_to_quat_unity(ex, ey, ez))
                return out_s
            ps = sample_curve(pos_c, k_times, "pos")
            qs = sample_curve(rot_c, k_times, "rot") or sample_curve(eul_c, k_times, "euler")
            kd = build_keys_from_samples(k_times, ps, qs, p_rot, p_scl)
            if kd:
                tracks.append({"source": "LegacyAnimation", "go": gos.get(go_pid, ""), "clip": ct.get("m_Name", ""), "pivot": [r3(-pos[0]), r3(pos[1]), r3(pos[2])], "keys": kd, "targets": targets})

        # 3. Looping Mecanim Animator default state
        elif tname == "Animator" and sf is not None:
            t = o.read_typetree()
            if not t.get("m_Enabled", 1):
                continue
            ctrl_ref = t.get("m_Controller")
            if not ctrl_ref or not ctrl_ref.get("m_PathID"):
                continue
            go_pid = t["m_GameObject"]["m_PathID"]
            tr_pid = tr_by_go.get(go_pid, 0)
            if not tr_pid:
                continue
            _, _, _, active = world_pose(tr_pid)
            if not active:
                continue
            if not collect_mesh_targets(tr_pid):
                continue

            ctrl_obj = resolver.resolve_pptr(sf, ctrl_ref, scene_bhash)
            if not ctrl_obj:
                continue
            ct = ctrl_obj.read_typetree()
            clips = ct.get("m_AnimationClips") or []
            sm_arr = (ct.get("m_Controller") or {}).get("m_StateMachineArray") or []
            if not sm_arr or not clips:
                continue
            sm = sm_arr[0].get("data") or {}
            def_st = int(sm.get("m_DefaultState", 0))
            st_arr = sm.get("m_StateConstantArray") or []
            if not (0 <= def_st < len(st_arr)):
                continue
            bt_arr = (st_arr[def_st].get("data") or {}).get("m_BlendTreeConstantArray") or []
            if not bt_arr:
                continue
            nodes = (bt_arr[0].get("data") or {}).get("m_NodeArray") or []
            if not nodes:
                continue
            clip_idx = int((nodes[0].get("data") or {}).get("m_ClipID", -1))
            if not (0 <= clip_idx < len(clips)):
                continue

            clip_obj = resolver.resolve_pptr(ctrl_obj.assets_file, clips[clip_idx], scene_bhash)
            if not clip_obj:
                continue
            ckey = (id(clip_obj.assets_file), clip_obj.path_id)
            if ckey not in clip_decode_cache:
                clt = clip_obj.read_typetree()
                mc = clt.get("m_MuscleClip") or {}
                if not mc.get("m_LoopTime", False):
                    clip_decode_cache[ckey] = None
                else:
                    stop, sampler = decode_muscle_clip_channels(clt)
                    gb = (clt.get("m_ClipBindingConstant") or {}).get("genericBindings") or []
                    ch = 0
                    tr_bindings = {}
                    for b in gb:
                        attr = int(b.get("attribute", 0))
                        tid = int(b.get("typeID", 0))
                        width = 3 if (tid == 4 and attr in (1, 3, 4)) else 4 if (tid == 4 and attr == 2) else 1
                        if tid == 4 and attr in (1, 2, 4):
                            tr_bindings.setdefault(int(b.get("path", 0)), {})[attr] = ch
                        ch += width
                    clip_decode_cache[ckey] = (clt.get("m_Name", ""), stop, sampler, tr_bindings) if (sampler and tr_bindings) else None

            decoded = clip_decode_cache[ckey]
            if not decoded:
                continue
            clip_name, stop, sampler, tr_bindings = decoded
            path_map = build_subtree_path_map(tr_pid)
            steps = min(24, max(8, int(round(stop * 6))))
            times = [stop * k / steps for k in range(steps + 1)]

            for phash, attrs in tr_bindings.items():
                sub_tr = path_map.get(phash)
                if not sub_tr:
                    continue
                sub_targets = collect_mesh_targets(sub_tr)
                if not sub_targets:
                    continue
                spos, _, _, sactive = world_pose(sub_tr)
                if not sactive:
                    continue
                _, p_rot, p_scl, _ = parent_world_pose(sub_tr)
                ps = None
                qs = None
                if 1 in attrs:
                    c0 = attrs[1]
                    ps = [(sampler(c0, tm), sampler(c0 + 1, tm), sampler(c0 + 2, tm)) for tm in times]
                if 2 in attrs:
                    c0 = attrs[2]
                    qs = [(sampler(c0, tm), sampler(c0 + 1, tm), sampler(c0 + 2, tm), sampler(c0 + 3, tm)) for tm in times]
                elif 4 in attrs:
                    c0 = attrs[4]
                    qs = [euler_deg_to_quat_unity(sampler(c0, tm), sampler(c0 + 1, tm), sampler(c0 + 2, tm)) for tm in times]
                kd = build_keys_from_samples(times, ps, qs, p_rot, p_scl)
                if kd:
                    tracks.append({
                        "source": "AnimatorLoop",
                        "go": gos.get(transforms[sub_tr]["m_GameObject"]["m_PathID"], ""),
                        "clip": clip_name,
                        "pivot": [r3(-spos[0]), r3(spos[1]), r3(spos[2])],
                        "keys": kd,
                        "targets": sub_targets,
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
    hashes, assets, _, _, assoc, deps = cat.matrix()
    resolver = BundleResolver(cat, hashes, deps)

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
        env = resolver.load_bundle(bh)
        if not env:
            continue
        try:
            tr = extract_scene(env, bh, resolver)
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
