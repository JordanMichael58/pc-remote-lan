import contextlib
import io
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import pc_remote
from pcremote.network import Lan
from pcremote.server import PhoneListener
from tests.fakewin import FakeWin


class MainTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()

    def tearDown(self):
        self.tmp.cleanup()

    def test_defaults(self):
        a = pc_remote.parse_args([])
        self.assertEqual((a.port, a.data, a.no_browser), (4971, pc_remote.ROOT / "data", False))

    def test_build_lan_follows_the_home_network_address(self):
        srv, listener = pc_remote.build(pc_remote.parse_args(["--port", "0", "--data", self.tmp.name]),
                                        win=FakeWin())
        try:
            self.assertEqual(srv.server_address[0], "127.0.0.1")  # the dashboard; phones get the LAN listener
            self.assertIsInstance(srv.api.network, Lan)
            self.assertEqual(listener.address(), "192.168.1.21")
            self.assertEqual(srv.api.pairing.path, Path(self.tmp.name) / "paired.json")
            self.assertIsInstance(listener, PhoneListener)
        finally:
            srv.server_close()

    def test_a_taken_port_says_so_and_opens_the_running_one(self):
        out, opened = io.StringIO(), []
        with mock.patch.object(pc_remote, "build", side_effect=OSError("in use")), \
                mock.patch.object(pc_remote.webbrowser, "open", opened.append), contextlib.redirect_stdout(out):
            self.assertEqual(pc_remote.main(["--port", "4971", "--data", self.tmp.name]), 1)
        self.assertIn("running already", out.getvalue())
        self.assertEqual(opened, ["http://127.0.0.1:4971/"])


if __name__ == "__main__":
    unittest.main()
