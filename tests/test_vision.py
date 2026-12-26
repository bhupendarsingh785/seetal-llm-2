"""vision.py — motion mask, blobs, tracker, analyze_video (synthetic video)."""
import os
import subprocess
import sys
import tempfile
import unittest

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import vision  # noqa: E402


def _make_video(path, n=12, w=160, h=90, fps=5):
    """Ek safed 20x20 box left->right chalta hai — gray raw frames -> mp4."""
    import imageio_ffmpeg
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    frames = []
    for i in range(n):
        f = np.zeros((h, w), dtype=np.uint8)
        x = 5 + i * 8
        f[30:50, x:x + 20] = 255
        frames.append(f)
    raw = np.stack(frames).tobytes()
    rawp = path + ".raw"
    open(rawp, "wb").write(raw)
    subprocess.run([ff, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "gray",
                    "-s", f"{w}x{h}", "-r", str(fps), "-i", rawp, path], check=True)
    os.remove(rawp)


class TestVision(unittest.TestCase):
    def test_motion_mask(self):
        a = np.zeros((10, 10), dtype=np.uint8)
        b = a.copy(); b[2:4, 2:4] = 200
        m = vision.motion_mask(a, b)
        self.assertEqual(int(m.sum()), 4)
        self.assertTrue(m[2, 2])

    def test_find_blobs(self):
        m = np.zeros((50, 50), dtype=bool)
        m[5:15, 5:15] = True     # 100 px
        m[30:36, 30:36] = True   # 36 px
        blobs = vision.find_blobs(m, min_area=10)
        self.assertEqual(len(blobs), 2)
        big = blobs[0]
        self.assertEqual((big.x0, big.y0, big.x1, big.y1, big.area), (5, 5, 14, 14, 100))

    def test_tracker_keeps_id(self):
        tr = vision.Tracker()
        b = lambda x: [vision.Blob(x, 10, x + 10, 20, 100)]
        tr.update(b(10), 0.5)
        tr.update(b(14), 1.0)
        tr.update(b(18), 1.5)
        self.assertEqual(len(tr.tracks), 1)
        t = tr.tracks[1]
        self.assertEqual(t.hits, 3)
        self.assertEqual(t.direction(), "right")

    def test_tracker_missing_tolerance(self):
        tr = vision.Tracker(max_missing=2)
        tr.update([vision.Blob(10, 10, 20, 20, 100)], 0.5)
        tr.update([], 1.0)   # gayab
        tr.update([], 1.5)
        self.assertTrue(tr.tracks[1].alive)
        tr.update([], 2.0)   # 3rd missing -> dead
        self.assertFalse(tr.tracks[1].alive)

    def test_analyze_video(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "box.mp4")
            _make_video(p)
            r = vision.analyze_video(p, fps=5.0)
            self.assertGreaterEqual(r["frames"], 5)
            self.assertGreaterEqual(len(r["tracks"]), 1)
            self.assertEqual(r["tracks"][0]["direction"], "right")
            self.assertIn("enter", [e["type"] for e in r["events"]])
            self.assertIn("1 moving", vision.ask(r, "kitne objects"))

    def test_zone(self):
        self.assertEqual(vision.zone(10, 10), "left-top")
        self.assertEqual(vision.zone(80, 45), "centre-middle")
        self.assertEqual(vision.zone(150, 80), "right-bottom")

    def test_scene_graph_edges(self):
        result = {"tracks": [
            {"id": 1, "direction": "right", "hits": 5, "path": [(0, 20, 45), (1, 60, 45)]},
            {"id": 2, "direction": "left", "hits": 5, "path": [(0, 100, 45), (1, 90, 45)]},
        ]}
        g = vision.build_scene_graph(result)
        self.assertEqual(g["n"], 2)
        self.assertEqual(g["nodes"][0]["zone"], "centre-middle")   # x=60/160
        e = g["edges"][0]
        self.assertEqual(e["trend"], "approaching")   # d0=80 -> d=30
        self.assertEqual(e["lr"], "a-left")
        self.assertIn("scene:", vision.describe_scene(g))

    def test_scene_graph_in_analyze(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "box.mp4")
            _make_video(p)
            r = vision.analyze_video(p, fps=5.0)
            self.assertIn("scene_graph", r)
            self.assertEqual(r["scene_graph"]["n"], len(r["tracks"]))
            self.assertIn("scene:", vision.ask(r, "scene kya hai"))

    def test_stayed_objects(self):
        # box 5 frames chalta hai, phir 7 frames ek jagah ruk jaata hai
        import imageio_ffmpeg, subprocess
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "stop.mp4")
            frames = []
            for i in range(12):
                f = np.zeros((90, 160), dtype=np.uint8)
                x = 5 + i * 8 if i < 5 else 45
                f[30:50, x:x + 20] = 255
                frames.append(f)
            rawp = p + ".raw"
            open(rawp, "wb").write(np.stack(frames).tobytes())
            subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error",
                            "-f", "rawvideo", "-pix_fmt", "gray", "-s", "160x90", "-r", "5",
                            "-i", rawp, p], check=True)
            os.remove(rawp)
            fr = vision.read_frames(p, fps=5.0)
            st = vision.stayed_objects(fr)
            news = [x for x in st if x["kind"] == "new"]
            self.assertGreaterEqual(len(news), 1)
            self.assertEqual(news[0]["x"], 54.5)   # cols 45..64
            r = vision.analyze_video(p, fps=5.0)
            self.assertIn("stayed", r)
            self.assertIn("stayed objects", vision.ask(r, "kya kuch ruka hai?"))


if __name__ == "__main__":
    unittest.main()
