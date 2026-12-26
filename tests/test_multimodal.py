"""multimodal.py — image stats, video probe/frames (deps optional -> skip)."""
import importlib.util
import os
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import multimodal as mm  # noqa: E402

HAVE_PIL = importlib.util.find_spec("PIL") is not None
HAVE_FF = importlib.util.find_spec("imageio_ffmpeg") is not None


class TestMultimodal(unittest.TestCase):
    @unittest.skipUnless(HAVE_PIL, "PIL nahi hai")
    def test_image_stats(self):
        from PIL import Image
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "red.png")
            Image.new("RGB", (40, 20), (255, 0, 0)).save(p)
            st = mm.image_stats(p)
            self.assertEqual(st["width"], 40)
            self.assertEqual(st["height"], 20)
            self.assertEqual(st["mean_rgb"], [255, 0, 0])

    @unittest.skipUnless(HAVE_FF, "ffmpeg nahi hai")
    def test_video_probe_and_frames(self):
        import subprocess
        ff = mm._ffmpeg()
        with tempfile.TemporaryDirectory() as d:
            mp4 = os.path.join(d, "t.mp4")
            subprocess.run([ff, "-y", "-loglevel", "error", "-f", "lavfi",
                            "-i", "testsrc=duration=1:size=64x48:rate=10", mp4],
                           check=True)
            info = mm.video_probe(mp4)
            self.assertEqual((info["width"], info["height"]), (64, 48))
            self.assertAlmostEqual(info["duration_s"], 1.0, delta=0.3)
            frames = mm.video_frames(mp4, n=2, out_dir=d)
            self.assertEqual(len(frames), 2)
            for f in frames:
                self.assertTrue(os.path.exists(f) and os.path.getsize(f) > 0)


if __name__ == "__main__":
    unittest.main()
