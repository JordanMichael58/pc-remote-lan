import unittest

from pcremote.network import Lan
from tests.fakewin import FakeWin


class NetworkTest(unittest.TestCase):
    def test_lan_is_the_pcs_own_subnet_only(self):
        win = FakeWin()
        net = Lan(win)
        self.assertFalse(net.allows("192.168.1.77"))  # nothing before the PC knows its own address
        self.assertEqual((net.mode, net.port, net.address()), ("lan", 4971, ("192.168.1.21", "Connected")))
        for ip, want in [("192.168.1.77", True), ("192.168.1.1", True), ("::ffff:192.168.1.9", True),
                         ("192.168.3.7", False), ("192.168.2.20", False), ("10.8.0.5", False),  # other networks, router VPN
                         ("100.101.102.103", False),  # a Tailscale address is not the home network
                         ("8.8.8.8", False), ("fe80::1", False), ("garbage", False), ("", False)]:
            self.assertEqual(net.allows(ip), want, ip)

    def test_lan_follows_the_pc_and_closes_when_it_leaves(self):
        win = FakeWin()
        net = Lan(win)
        net.address()
        win.lan = "10.0.0.14"  # another Wi-Fi
        self.assertEqual(net.address()[0], "10.0.0.14")
        self.assertTrue(net.allows("10.0.0.200"))
        self.assertFalse(net.allows("192.168.1.77"))
        win.lan = None  # no network
        self.assertEqual(net.address(), (None, None))
        self.assertFalse(net.allows("10.0.0.200"))


if __name__ == "__main__":
    unittest.main()
