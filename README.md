# PC Remote LAN

Watch and control your Windows PC from your phone's browser, **from the same Wi-Fi/home network only**: no VPN, no
account, nothing on the internet. Made for keeping an eye on an AI agent while it works (View only), and taking over
when it needs you (Take control).

- Live screen of any monitor, with the mouse pointer drawn in, and a full-screen mode.
- **View only** by default: nothing you touch reaches the PC.
- **Take control**: the screen becomes a touchpad, plus Esc, Ctrl+C, Alt+Tab, Enter, Win+D, typing, arrows, media
  and volume keys, and your own quick-action buttons.
- **🔊 Sound**: hear the PC's sound on the phone (music, videos, an agent's beep).
- CPU and RAM use at a glance.
- Pair a phone by scanning a QR code: no passwords, no accounts, no typing.
- One double-click on the Desktop starts it in a normal window; Ctrl+C or closing the window stops it.
- Python standard library only: nothing to `pip install`.

> Want to reach the PC from anywhere, encrypted? See the sister project
> [pc-remote-tailscale](https://github.com/JordanMichael58/pc-remote-tailscale). The two can run side by side
> (ports 4970 and 4971).

## Before you start: what "LAN only" means

- Only phones on the **same home network** as the PC get in: the PC's own subnet (for example
  `192.168.1.0–255`). Other networks, VPNs, mobile data and the internet get **403**.
- The traffic is **plain HTTP on your Wi-Fi**. Someone on the same network who can read Wi-Fi traffic could see the
  screen frames and the phone's cookie. Use it on a home network you trust, never on shared or public Wi-Fi. For
  encryption, use the Tailscale version.

## Setup guide

### 1. What you need

- Windows 10 (version 2004 or newer) or Windows 11.
- Python 3.10 or newer. Get it from [python.org](https://www.python.org/downloads/windows/) or run
  `winget install Python.Python.3.13`.
- The PC and the phone on the same Wi-Fi or router (not a guest network: those usually keep devices apart).

### 2. Make your home network "Private" in Windows

**Settings → Network & internet → Wi-Fi (or Ethernet) → your network → Network profile type: Private.**
Windows keeps devices on "Public" networks from reaching the PC.

### 3. Get PC Remote LAN

Either clone it:

```powershell
git clone https://github.com/JordanMichael58/pc-remote-lan.git
```

or click **Code → Download ZIP** on GitHub and unpack it, for example into `Documents\pc-remote-lan`.

### 4. Put the icon on your Desktop

In the folder, run once:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File make-shortcut.ps1
```

This puts **PC-Remote LAN** on your real Desktop (also when Windows names it in your language or OneDrive moved it).
`-ExecutionPolicy Bypass` only applies to that one run.

### 5. Let the phone in through Windows Firewall (your network only)

Run this once in **PowerShell as administrator**. It opens port 4971 to your own subnet on private networks only:

```powershell
New-NetFirewallRule -DisplayName "PC Remote (LAN)" -Direction Inbound -Action Allow -Protocol TCP -LocalPort 4971 -RemoteAddress LocalSubnet -Profile Private
```

(If you skip this, Windows may ask about Python the first time PC Remote starts. Allow it on **Private** networks
only.)

### 6. Start it and pair your phone

1. Double-click **PC-Remote LAN** on the Desktop. A "PC Remote (LAN)" window runs the server, and the dashboard
   opens in your browser at <http://127.0.0.1:4971>, with a QR code and "Same network only".
2. With the phone on the same Wi-Fi, scan the QR code with its camera. The remote opens straight away.
3. Optional: add the page to the phone's home screen (Safari: **Share → Add to Home Screen**; Chrome:
   **⋮ → Add to Home screen**).

Each QR code pairs **one** phone, **once**, within **two minutes**; the dashboard shows a new one every few seconds.
To pair another phone, just scan again.

### 7. Stop it

Press **Ctrl+C** in the "PC Remote (LAN)" window, or close it.

### Troubleshooting

| What you see | What to do |
|---|---|
| Dashboard says **Not on a home network** | The PC has no private network address (no network, or all traffic goes through a VPN). Connect it to your Wi-Fi or router. |
| The phone can't open the page | Put the phone on the same Wi-Fi (not mobile data, not a guest network), set the network to Private (step 2), and add the firewall rule (step 5). |
| "No access" on the phone | It's on another network, or your router hands out a subnet bigger than the usual `/24`. |
| "This QR code has expired" | Scan the code that's on the dashboard now. |
| A second double-click does nothing new | PC Remote LAN is already running; the dashboard tab just opens again. |

## On the phone

- **Live screen**: pick a monitor at the top when there are several. Frames pause while the phone's screen is off.
- **⛶ Full screen**: the PC's screen fills the phone (sideways and without browser bars where the phone allows it;
  iPhone keeps Safari's bars). View only / Control and ✕ float on top; the phone's back gesture leaves it too.
- **👁 View only** (the default each time): only watching. Pinch to zoom.
- **🔊 Sound** (top of the page): tap to hear what the PC plays, about 150 ms behind; tap again to stop. It works in
  View only too, since listening sends nothing to the PC. Mono, 24 kHz, about 48 KB/s while something plays and
  almost nothing when the PC is quiet. The PC's own speakers keep playing; turn them down on the PC if you like.
- **✋ Take control**: drag to move the mouse, tap to click, two fingers to scroll or right-click. The key and
  media buttons, the text field and the quick actions work only in this mode.

## Quick actions

`actions.json` lists your own buttons. It's read again on every refresh, so edits show without a restart:

```json
[
  {"id": "app-status", "label": "App status", "kind": "check", "url": "http://127.0.0.1:8080/health"},
  {"id": "app-open", "label": "Open app", "kind": "open", "url": "http://127.0.0.1:8080/"}
]
```

- `check` asks the address and shows "up (200)" or "not answering". Only the status, never the page.
- `open` opens the address in the PC's default browser.

Only `http`/`https` addresses are accepted. The phone sends the button's id only, never a URL or a command, so a
paired phone can do only what this file on the PC lists.

## How it's protected

- The server listens on **127.0.0.1** (the dashboard) and on **the PC's home-network address** (for the phone),
  only while the PC is on a private network. It never listens on `0.0.0.0`. A watcher follows the address every 5
  seconds, so changing networks moves it.
- Any request that comes from neither this PC nor the PC's own subnet gets **403**, even with a valid cookie.
- The QR code carries a **single-use ticket, valid 120 seconds**, after the `#`, so it never reaches a server log or
  the browser history. The phone trades it once for an HttpOnly, SameSite=Strict cookie, and every pairing spends all
  shown tickets.
- Only the PC itself can create tickets or press **Forget all phones** on the dashboard.
- The Host header must be an IP address (no DNS rebinding), and every POST needs a matching Origin and a JSON body.
- Not encrypted on the Wi-Fi: see [what "LAN only" means](#before-you-start-what-lan-only-means).

## For developers

| Path | What it is |
|---|---|
| `pc_remote.py` | The entry point (`--port`, `--data`, `--no-browser`). |
| `pcremote/auth.py` | Address ranges, Host/Origin checks, QR tickets and paired phones. |
| `pcremote/network.py` | The home network: the PC's address on it and who belongs to it (its `/24`). |
| `pcremote/server.py` | The HTTP server and the listener that follows the home-network address. |
| `pcremote/api.py` | Everything the dashboard and the phone can ask for, validated. |
| `pcremote/audio.py` | The PC's sound: Windows' loopback of the default speakers (WASAPI), mono 16-bit, streamed to the phone. |
| `pcremote/win.py` | Windows via ctypes: SendInput, screen capture (GDI + GDI+ JPEG), CPU/RAM, the LAN address. |
| `web/` | The dashboard and the phone page (plain HTML, CSS and JavaScript). |
| `data/paired.json` | Paired phones, as hashes of their tokens (not in git). |
| `tools/make_icon.py` | Draws `pc-remote-lan.ico` and `web/icon.png`. |

Tests (they never press a key or move the mouse; the Windows-only ones capture the screen and read stats):

```powershell
py -3 -m unittest discover -s tests -t .
```

```powershell
node --test "tests/js/*.test.mjs"
```

## License

[MIT](LICENSE). `web/qrcode.js` is qrcode-generator by Kazuhiko Arase, also MIT.
