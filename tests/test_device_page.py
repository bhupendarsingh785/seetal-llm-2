"""web/device-connect.html — markup + JS contract (browser test: scripts/device_check.js)."""
import os
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(ROOT, "web", "device-connect.html")


class TestDevicePage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html = open(PAGE, encoding="utf-8").read()

    def test_real_getusermedia(self):
        self.assertIn("navigator.mediaDevices.getUserMedia", self.html)
        self.assertIn("video: true", self.html)
        self.assertIn("audio: true", self.html)

    def test_required_ids(self):
        for i in ("status-camera", "status-mic", "btn-camera", "btn-mic",
                  "btn-connect", "btn-disconnect", "preview", "conn-state"):
            self.assertIn(f'id="{i}"', self.html)

    def test_status_labels(self):
        self.assertIn("Permission required", self.html)
        self.assertIn("Connected", self.html)
        self.assertIn("Permission denied", self.html)

    def test_secure_context_check(self):
        self.assertIn("isSecureContext", self.html)

    def test_error_mapping(self):
        for name in ("NotAllowedError", "NotFoundError", "NotReadableError"):
            self.assertIn(name, self.html)

    def test_no_external_network(self):
        # live-frame (apna Supabase function) allowed; koi aur external URL nahi
        html = self.html.replace(
            "https://urvhrcyuqezpzbklonrz.supabase.co/functions/v1/live-frame", "")
        self.assertNotIn("http://", html.replace("http://www.w3.org", ""))
        self.assertNotIn("https://", html)
        self.assertNotIn("<script src", html)
        self.assertNotIn("<link rel=\"stylesheet\"", html)


if __name__ == "__main__":
    unittest.main()
