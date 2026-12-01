"""Which network the phones may come from: this PC's address on it right now (the phone listener binds there and the
QR code points there), and whether a request's source address belongs to it."""
import ipaddress

from .auth import _addr


class Lan:
    """Phones only on the same home network as this PC: its own subnet, never another network, a VPN or the internet.
    The traffic is plain HTTP on the Wi-Fi, so use it on a home network you trust."""
    mode, port = "lan", 4971

    def __init__(self, win):
        self.win = win
        self.net: ipaddress.IPv4Network | None = None  # nothing is allowed until the first address() call

    def address(self) -> tuple[str | None, str | None]:
        ip = self.win.lan_ip()
        # shortcut: a home router's usual /24; read the real prefix length if the router hands out a bigger subnet
        self.net = ipaddress.ip_network(f"{ip}/24", strict=False) if ip else None
        return ip, ("Connected" if ip else None)

    def allows(self, ip: str) -> bool:
        a, net = _addr(ip), self.net
        return net is not None and a is not None and a.version == 4 and a in net
