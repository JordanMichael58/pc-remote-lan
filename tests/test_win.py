"""The real Windows layer, read-only: it captures the screen and reads stats, but never sends a key or moves the mouse."""
import ipaddress
import struct
import sys
import unittest
from unittest import mock


def jpeg_size(data: bytes) -> tuple[int, int]:
    i = data.find(b"\xff\xc0")  # baseline frame header: height, width
    h, w = struct.unpack(">HH", data[i + 5:i + 9])
    return w, h


@unittest.skipUnless(sys.platform == "win32", "Windows only")
class WinTest(unittest.TestCase):
    def setUp(self):
        from pcremote.win import Win
        self.win = Win()

    def test_monitors_put_the_primary_first(self):
        mons = self.win.monitors()
        self.assertTrue(mons)
        self.assertTrue(mons[0]["primary"])
        self.assertTrue(all(m["w"] > 0 and m["h"] > 0 for m in mons))

    def test_grab_is_a_scaled_jpeg(self):
        mon = self.win.monitors()[0]
        data = self.win.grab(0, max_w=640, quality=50)
        self.assertEqual((data[:2], data[-2:]), (b"\xff\xd8", b"\xff\xd9"))  # a whole JPEG, nothing after the end
        w, h = jpeg_size(data)
        self.assertEqual(w, min(640, mon["w"]))
        self.assertAlmostEqual(h / w, mon["h"] / mon["w"], delta=0.01)

    def test_stats_are_percentages(self):
        s = self.win.stats()
        self.assertTrue(0 <= s["cpu"] <= 100 and 0 <= s["ram"] <= 100 and s["ram_total_gb"] > 0)

    def test_lan_ip_is_a_private_home_address_or_none(self):
        for route, want in [("192.168.1.21", "192.168.1.21"), ("10.0.0.14", "10.0.0.14"), ("172.20.1.5", "172.20.1.5"),
                            ("100.90.1.2", None),  # everything goes out through Tailscale (exit node)
                            ("81.230.10.5", None),    # a public address: no home network in between
                            ("169.254.7.7", None), ("127.0.0.1", None), (None, None)]:
            with mock.patch("pcremote.win._route_ip", return_value=route):
                self.assertEqual(self.win.lan_ip(), want, route)
        ip = self.win.lan_ip()  # this PC, for real
        if ip is not None:
            self.assertTrue(ipaddress.ip_address(ip).is_private)


if __name__ == "__main__":
    unittest.main()
