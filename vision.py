#!/usr/bin/env python3
"""vision.py — SEETAL Visual Perception Engine v0 (motion -> blobs -> tracks -> events).

Pure numpy + ffmpeg (koi model download nahi). Ye spec (paste-1-34) ka pehla real slice hai:
  - frames padho (video file -> grayscale numpy)
  - motion mask (frame diff)
  - blobs (connected components)
  - persistent tracks (nearest-centroid + missing-frame tolerance)
  - events: enter / leave / direction / stationary
  - scene summary + simple grounded Q&A

CLI:
  python3 vision.py analyze <video> [--fps 2]
  python3 vision.py ask <video> "kitne objects" [--fps 2]
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
from dataclasses import dataclass, field
from typing import List, Optional

import numpy as np

W, H = 160, 90          # chhota frame (CPU friendly)
THRESH = 18             # pixel diff threshold
MIN_AREA = 12           # blob min area
MAX_DIST = 45.0         # tracker match distance (pixels)


@dataclass
class Blob:
    x0: int
    y0: int
    x1: int
    y1: int
    area: int

    @property
    def cx(self) -> float:
        return (self.x0 + self.x1) / 2

    @property
    def cy(self) -> float:
        return (self.y0 + self.y1) / 2


@dataclass
class Track:
    id: int
    cx: float
    cy: float
    first_t: float
    last_t: float
    hits: int = 1
    missing: int = 0
    vx: float = 0.0
    vy: float = 0.0
    history: List[tuple] = field(default_factory=list)
    alive: bool = True
    still: int = 0
    state: str = "moving"

    def update(self, b: Blob, t: float) -> None:
        nx, ny = b.cx, b.cy
        self.vx = nx - self.cx
        self.vy = ny - self.cy
        self.cx, self.cy = nx, ny
        self.hits += 1
        self.missing = 0
        self.last_t = t
        speed = (self.vx ** 2 + self.vy ** 2) ** 0.5
        self.still = self.still + 1 if speed < 1.0 else 0
        self.state = "stationary" if self.still >= 2 else "moving"
        self.history.append((round(t, 2), round(nx, 1), round(ny, 1)))

    def direction(self) -> str:
        if abs(self.vx) < 1.0 and abs(self.vy) < 1.0:
            return "stationary"
        if abs(self.vx) >= abs(self.vy):
            return "right" if self.vx > 0 else "left"
        return "down" if self.vy > 0 else "up"


def read_frames(path: str, fps: float = 2.0, w: int = W, h: int = H):
    """Video -> list of grayscale uint8 frames (w x h) via ffmpeg pipe."""
    import imageio_ffmpeg
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    cmd = [ff, "-loglevel", "error", "-i", path, "-vf", f"fps={fps},scale={w}:{h}",
           "-f", "rawvideo", "-pix_fmt", "gray", "-"]
    p = subprocess.run(cmd, capture_output=True)
    if p.returncode != 0:
        raise RuntimeError(f"ffmpeg fail: {p.stderr[:200]!r}")
    raw = np.frombuffer(p.stdout, dtype=np.uint8)
    n = len(raw) // (w * h)
    return raw[: n * w * h].reshape(n, h, w)


def motion_mask(prev: np.ndarray, cur: np.ndarray, thresh: int = THRESH) -> np.ndarray:
    return (np.abs(cur.astype(np.int16) - prev.astype(np.int16)) > thresh).astype(bool)


def background(frames) -> np.ndarray:
    """Median background — moving object frame-diff me 2 blobs deta hai (naya+purana);
    background se ek hi blob milta hai."""
    return np.median(frames, axis=0).astype(np.uint8)


def fg_mask(cur: np.ndarray, bg: np.ndarray, thresh: int = THRESH) -> np.ndarray:
    return (np.abs(cur.astype(np.int16) - bg.astype(np.int16)) > thresh).astype(bool)


def stayed_objects(frames, thresh: int = THRESH, min_area: int = MIN_AREA) -> List[dict]:
    """Aaya-aur-ruka objects: median bg vs pehla frame.
    Do tarah ke change: 'new' (object aaya aur ruk gaya) ya 'removed' (chala gaya, jagah khali).
    (background subtraction me stationary object bg ban jaata hai -> yahan pakda jaata hai)"""
    bg = background(frames)
    first = frames[0]
    diff = (np.abs(bg.astype(np.int16) - first.astype(np.int16)) > thresh).astype(bool)
    out = []
    for b in find_blobs(diff, min_area=min_area):
        reg_bg = float(bg[b.y0:b.y1 + 1, b.x0:b.x1 + 1].mean())
        reg_first = float(first[b.y0:b.y1 + 1, b.x0:b.x1 + 1].mean())
        out.append({"x": round(b.cx, 1), "y": round(b.cy, 1), "zone": zone(b.cx, b.cy),
                    "area": b.area, "kind": "new" if reg_bg > reg_first else "removed"})
    return out


def find_blobs(mask: np.ndarray, min_area: int = MIN_AREA, max_blobs: int = 30) -> List[Blob]:
    """Connected components (4-neighbour) -> blobs."""
    h, w = mask.shape
    seen = np.zeros_like(mask, dtype=bool)
    blobs: List[Blob] = []
    ys, xs = np.nonzero(mask)
    for y0, x0 in zip(ys, xs):
        if seen[y0, x0]:
            continue
        stack = [(int(y0), int(x0))]
        seen[y0, x0] = True
        pts = []
        while stack:
            y, x = stack.pop()
            pts.append((y, x))
            for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                ny, nx = y + dy, x + dx
                if 0 <= ny < h and 0 <= nx < w and mask[ny, nx] and not seen[ny, nx]:
                    seen[ny, nx] = True
                    stack.append((ny, nx))
        if len(pts) >= min_area:
            py = [p[0] for p in pts]
            px = [p[1] for p in pts]
            blobs.append(Blob(min(px), min(py), max(px), max(py), len(pts)))
    blobs.sort(key=lambda b: b.area, reverse=True)
    return blobs[:max_blobs]


class Tracker:
    """Nearest-centroid tracker with missing-frame tolerance (occlusion/re-entry)."""

    def __init__(self, max_dist: float = MAX_DIST, max_missing: int = 5):
        self.max_dist = max_dist
        self.max_missing = max_missing
        self.tracks: dict[int, Track] = {}
        self.next_id = 1

    def update(self, blobs: List[Blob], t: float) -> None:
        free = set(range(len(blobs)))
        for tr in self.tracks.values():
            if not tr.alive:
                continue
            best, bd = None, 1e9
            for i in free:
                d = ((blobs[i].cx - tr.cx) ** 2 + (blobs[i].cy - tr.cy) ** 2) ** 0.5
                if d < bd:
                    bd, best = d, i
            if best is not None and bd <= self.max_dist:
                tr.update(blobs[best], t)
                free.discard(best)
            else:
                tr.missing += 1
                if tr.missing > self.max_missing:
                    tr.alive = False
        for i in free:
            tr = Track(id=self.next_id, cx=blobs[i].cx, cy=blobs[i].cy, first_t=t, last_t=t)
            tr.history.append((round(t, 2), round(tr.cx, 1), round(tr.cy, 1)))
            self.tracks[self.next_id] = tr
            self.next_id += 1


def analyze_video(path: str, fps: float = 2.0) -> dict:
    frames = read_frames(path, fps=fps)
    n = len(frames)
    if n < 2:
        return {"frames": n, "fps": fps, "error": "bahut kam frames"}
    tr = Tracker()
    events = []
    brightness = []
    per_frame = []
    bg = background(frames)          # median background -> ek object = ek blob
    for i in range(1, n):
        cur = frames[i]
        t = round(i / fps, 2)
        m = fg_mask(cur, bg)
        blobs = find_blobs(m)
        tr.update(blobs, t)
        brightness.append(round(float(cur.mean()), 1))
        per_frame.append({"t": t, "moving_px": int(m.sum()), "blobs": len(blobs)})
    for tid, t in tr.tracks.items():
        events.append({"t": t.first_t, "type": "enter", "track": tid, "dir": t.direction()})
        events.append({"t": t.last_t, "type": "leave", "track": tid, "dir": t.direction()})
    events.sort(key=lambda e: e["t"])
    tracks = [{"id": t.id, "first_t": t.first_t, "last_t": t.last_t, "hits": t.hits,
               "direction": t.direction(), "state": t.state, "path": t.history[:40]}
              for t in tr.tracks.values()]
    stayed = stayed_objects(frames)
    out = {
        "frames": n, "fps": fps,
        "tracks": tracks, "events": events,
        "scene_change": round(abs(brightness[-1] - brightness[0]), 1) if brightness else 0,
        "per_frame": per_frame[:60],
        "stayed": stayed,
    }
    out["scene_graph"] = build_scene_graph(out)
    return out


def zone(cx: float, cy: float, w: int = W, h: int = H) -> str:
    """Frame ko 3x3 zones me baanto — 'left-middle', 'right-top' etc."""
    col = "left" if cx < w / 3 else ("centre" if cx < 2 * w / 3 else "right")
    row = "top" if cy < h / 3 else ("middle" if cy < 2 * h / 3 else "bottom")
    return f"{col}-{row}"


def build_scene_graph(result: dict, w: int = W, h: int = H) -> dict:
    """Tracks -> scene graph: nodes (zone, direction) + edges (distance, trend, left/right)."""
    tracks = result.get("tracks", [])
    nodes = []
    for t in tracks:
        path = t.get("path") or []
        cx, cy = (path[-1][1], path[-1][2]) if path else (0.0, 0.0)
        nodes.append({"id": t["id"], "x": cx, "y": cy, "zone": zone(cx, cy, w, h),
                      "dir": t.get("direction", "?"), "hits": t.get("hits", 0)})
    edges = []
    for i in range(len(tracks)):
        for j in range(i + 1, len(tracks)):
            a, b = tracks[i], tracks[j]
            pa, pb = a.get("path") or [], b.get("path") or []
            if not pa or not pb:
                continue
            ax, ay = pa[-1][1], pa[-1][2]
            bx, by = pb[-1][1], pb[-1][2]
            d = round(((ax - bx) ** 2 + (ay - by) ** 2) ** 0.5, 1)
            d0 = round(((pa[0][1] - pb[0][1]) ** 2 + (pa[0][2] - pb[0][2]) ** 2) ** 0.5, 1)
            trend = "approaching" if d < d0 - 5 else ("separating" if d > d0 + 5 else "steady")
            edges.append({"a": a["id"], "b": b["id"], "dist": d, "d0": d0, "trend": trend,
                          "rel": "near" if d < 40 else ("far" if d > 100 else "mid"),
                          "lr": "a-left" if ax < bx else "a-right"})
    return {"nodes": nodes, "edges": edges, "n": len(nodes)}


def describe_scene(graph: dict) -> str:
    """Scene graph -> ek line ka text (grounded)."""
    if not graph["nodes"]:
        return "scene khali — koi moving object nahi."
    parts = [f"#{n['id']} {n['zone']} ({n['dir']})" for n in graph["nodes"]]
    s = "scene: " + ", ".join(parts)
    if graph["edges"]:
        e = graph["edges"][0]
        s += f"; #{e['a']} aur #{e['b']} {e['rel']} ({e['trend']}, dist {e['dist']})"
    return s


def ask(result: dict, q: str) -> str:
    """Grounded answers — sirf observation se (spec M)."""
    ql = q.lower()
    tr = result.get("tracks", [])
    if any(w in ql for w in ("kitne", "how many", "count")):
        return f"{len(tr)} moving object/track dikhe ({result['frames']} frames, {result['fps']} fps)."
    if "direction" in ql or "kis taraf" in ql or "kahan" in ql:
        dirs = [t["direction"] for t in tr]
        return "directions: " + ", ".join(f"#{t['id']} {t['direction']}" for t in tr[:10]) if tr else "koi track nahi"
    if "change" in ql or "badla" in ql:
        return f"brightness change: {result['scene_change']}"
    if any(w in ql for w in ("stationary", "ruka", "still", "khada")):
        st = [t["id"] for t in tr if t.get("state") == "stationary"]
        sd = result.get("stayed", [])
        return f"stationary tracks: {st or 'koi nahi'}; stayed objects: {len(sd)}" + (f" (zone {sd[0]['zone']})" if sd else "")
    if any(w in ql for w in ("scene", "graph", "dikha", "kya hai")):
        return describe_scene(result.get("scene_graph", {"nodes": [], "edges": []}))
    if not tr:
        return "koi moving object nahi mila."
    return (f"{len(tr)} tracks; pehla enter t={tr[0]['first_t']}s, last leave t={tr[-1]['last_t']}s; "
            f"scene_change={result['scene_change']}")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="SEETAL vision v0")
    sub = ap.add_subparsers(dest="cmd")
    a1 = sub.add_parser("analyze"); a1.add_argument("video"); a1.add_argument("--fps", type=float, default=2.0)
    a2 = sub.add_parser("ask"); a2.add_argument("video"); a2.add_argument("q"); a2.add_argument("--fps", type=float, default=2.0)
    a3 = sub.add_parser("graph"); a3.add_argument("video"); a3.add_argument("--fps", type=float, default=2.0)
    a = ap.parse_args(argv)
    if not a.cmd:
        ap.print_help(); return 0
    r = analyze_video(a.video, fps=a.fps)
    if a.cmd == "ask":
        print(ask(r, a.q)); return 0
    if a.cmd == "graph":
        print(json.dumps(r["scene_graph"], indent=1)); return 0
    print(json.dumps(r, indent=1)[:3000]); return 0


if __name__ == "__main__":
    raise SystemExit(main())

def continuity(path: str, fps: float = 2.0, cut_thresh: float = 25.0) -> dict:
    """Frame-to-frame continuity: background kitna stable, kitne scene cuts."""
    frames = read_frames(path, fps=fps)
    n = len(frames)
    if n < 2:
        return {"frames": n, "error": "bahut kam frames"}
    diffs = [float(np.mean(np.abs(frames[i].astype(np.int16) - frames[i - 1].astype(np.int16))))
             for i in range(1, n)]
    cuts = [i + 1 for i, d in enumerate(diffs) if d > cut_thresh]
    stable = sum(1 for d in diffs if d < 5.0)
    return {"frames": n, "fps": fps,
            "diff_mean": round(float(np.mean(diffs)), 2),
            "diff_max": round(float(np.max(diffs)), 2),
            "scene_cuts": cuts,
            "stable_ratio": round(stable / len(diffs), 3)}


def av_sync(video_path: str, audio_path: str, tol_s: float = 0.5) -> dict:
    """Audio-video duration sync check (ffprobe-less: cv2 + wave)."""
    import wave
    import cv2
    cap = cv2.VideoCapture(video_path)
    fps = cap.get(cv2.CAP_PROP_FPS) or 0
    vf = cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0
    cap.release()
    vdur = (vf / fps) if fps else 0.0
    with wave.open(audio_path, "rb") as w:
        adur = w.getnframes() / float(w.getframerate() or 1)
    diff = abs(vdur - adur)
    return {"video_s": round(vdur, 2), "audio_s": round(adur, 2),
            "diff_s": round(diff, 2), "ok": diff <= tol_s}

def physics_stats(path: str, fps: float = 2.0) -> dict:
    """Physics-based motion stats: speed (px/s), acceleration (px/s2), smoothness.

    Motion = frame-difference centroid shift (approx). Naap px/s; m/s ke liye scale chahiye.
    """
    frames = read_frames(path, fps=fps)
    n = len(frames)
    if n < 3:
        return {"frames": n, "error": "bahut kam frames"}
    xs, ys = [], []
    for i in range(1, n):
        m = motion_mask(frames[i - 1], frames[i])
        s = int(m.sum())
        if s == 0:
            xs.append(None); ys.append(None); continue
        yy, xx = np.nonzero(m)
        xs.append(float(xx.mean())); ys.append(float(yy.mean()))
    dt = 1.0 / fps
    speeds = []
    for i in range(1, len(xs)):
        if None in (xs[i], xs[i - 1], ys[i], ys[i - 1]):
            continue
        dx = xs[i] - xs[i - 1]; dy = ys[i] - ys[i - 1]
        speeds.append(float((dx * dx + dy * dy) ** 0.5) / dt)
    if len(speeds) < 2:
        return {"frames": n, "fps": fps, "speed_px_s": None, "error": "motion nahi mila"}
    acc = [(speeds[i] - speeds[i - 1]) / dt for i in range(1, len(speeds))]
    mean_speed = float(np.mean(speeds))
    acc_std = float(np.std(acc))
    return {"frames": n, "fps": fps,
            "speed_px_s": round(mean_speed, 2),
            "accel_px_s2_mean": round(float(np.mean(acc)), 2),
            "accel_px_s2_std": round(acc_std, 2),
            "smooth": bool(acc_std < max(1.0, 0.5 * mean_speed)),
            "m_per_s_if_1m_equals_100px": round(mean_speed / 100.0, 2)}
