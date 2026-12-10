"""Live tracker for Linux, on top of Hookshot's control bridge.

The Windows tracker (live_tracker.py) reads ocarina.exe with ReadProcessMemory. Hookshot has no such process to open,
and its guest memory is laid out differently, so this one asks the game itself: Hookshot serves read-only reads of its
guest memory over its control bridge (a local Unix socket, no network) when it is started with

    HOS_CONTROL=<socket path>  HOS_CONTROL_MEM=ro        (./play-connected does exactly that)

Nothing is ever written to the game. How Link is found (see host/hos_main.c of Hookshot, hos_oot_is_player and
hos_oot_lift_player):
  - the player object P has vtable 0x84b6c460 at +0 and a resource record at +16 whose +88 spells "Player";
  - its actor is at [P + 0x1d68] (the movement component, P + 0x1d50, points back at it at +24) and has vtable 0x84b45e18;
  - Link's position is three float32 at actor + 796.
P lives in the guest heap and has no static pointer to it, so it is found once by scanning the heap (about a minute,
in the background, around the last known place first) and checked on every read; a new scan starts if it moves.
The map name and the age come from the bridge's status.
"""
import json
import os
import socket
import struct
import threading
import time

from live_tracker import LiveTracker

PLAYER_VTABLE = 0x84b6c460
ACTOR_VTABLE = 0x84b45e18
HEAP_BASE = 0x1000000000
HEAP_SCAN_END = 0x1200000000
HINT = 0x1051426e28                    # where P was seen on the machine this was written on
CHUNK = 0x100000
CACHE = os.path.join(os.environ.get("XDG_CACHE_HOME") or os.path.expanduser("~/.cache"), "zelda-notes", "player.json")


def default_socket():
    env = os.environ.get("ZN_SOCKET")
    if env:
        return env
    base = os.environ.get("XDG_RUNTIME_DIR") or "/tmp/zelda-notes-%d" % os.getuid()
    return os.path.join(base, "zelda-notes", "control.sock")


class BridgeError(Exception):
    pass


class BridgeTracker(LiveTracker):
    def __init__(self):
        super().__init__()
        self.handle = None
        self.sock_path = default_socket()
        self.sock = None
        self.pending = b""
        self.next_id = 0
        self.lock = threading.RLock()
        self.last_try = 0.0
        self.mem_ok = None            # None: not tried, True: reads work, False: memory is off
        self.reason = "le jeu n'est pas lance avec le bridge (voir ./play-connected)"
        self.status = {}
        self.status_at = 0.0
        self.player = self._load_cache()     # P, or 0
        self.scanning = False
        self.scan_info = ""
        self.coords_cache = (0.0, None)

    # ---- bridge client ----------------------------------------------------------------------------------------
    def _close(self):
        with self.lock:
            if self.sock:
                try:
                    self.sock.close()
                except OSError:
                    pass
            self.sock, self.pending, self.mem_ok = None, b"", None

    def _connect(self):
        now = time.monotonic()
        if now - self.last_try < 1.0:
            return False
        self.last_try = now
        if not os.path.exists(self.sock_path):
            self.reason = "le jeu n'est pas lance avec le bridge (voir ./play-connected)"
            return False
        try:
            s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
            s.settimeout(1.0)
            s.connect(self.sock_path)
        except OSError as e:
            self.reason = "bridge injoignable (%s)" % (e.strerror or e)
            return False
        self.sock, self.pending = s, b""
        return True

    def _call(self, cmd, timeout=1.5, **args):
        with self.lock:
            if not self.sock and not self._connect():
                raise BridgeError(self.reason)
            self.next_id += 1
            rid = self.next_id
            req = {"id": rid, "cmd": cmd}
            req.update(args)
            try:
                self.sock.sendall((json.dumps(req, separators=(",", ":")) + "\n").encode())
                deadline = time.monotonic() + timeout
                while True:
                    while b"\n" not in self.pending:
                        left = deadline - time.monotonic()
                        if left <= 0:
                            raise socket.timeout("timeout")
                        self.sock.settimeout(left)
                        chunk = self.sock.recv(1 << 21)
                        if not chunk:
                            raise OSError("closed")
                        self.pending += chunk
                    line, self.pending = self.pending.split(b"\n", 1)
                    msg = json.loads(line.decode("utf-8", "replace"))
                    if msg.get("id") == rid and "ok" in msg:
                        return msg
            except (OSError, ValueError) as e:
                self._close()
                self.reason = "le jeu ne repond plus (%s)" % e
                raise BridgeError(self.reason)

    def mem(self, addr, size):
        """Guest memory [addr, addr+size) as bytes, or b'' when it is not readable."""
        if not addr or size <= 0:
            return b""
        try:
            msg = self._call("mem_read", addr=addr if addr < (1 << 52) else hex(addr), size=size)
        except BridgeError:
            return b""
        if not msg.get("ok"):
            if msg.get("error") == "forbidden":
                self.mem_ok = False
                self.reason = "lance le jeu avec HOS_CONTROL_MEM=ro (./play-connected)"
            return b""
        self.mem_ok = True
        try:
            return bytes.fromhex(msg.get("data", ""))
        except ValueError:
            return b""

    def u64(self, addr):
        raw = self.mem(addr, 8)
        return struct.unpack("<Q", raw)[0] if len(raw) == 8 else 0

    # ---- finding and reading Link -----------------------------------------------------------------------------
    @staticmethod
    def _load_cache():
        try:
            with open(CACHE) as f:
                return int(json.load(f).get("player", 0))
        except (OSError, ValueError, AttributeError):
            return 0

    def _save_cache(self):
        try:
            os.makedirs(os.path.dirname(CACHE), exist_ok=True)
            with open(CACHE, "w") as f:
                json.dump({"player": self.player}, f)
        except OSError:
            pass

    def _is_player(self, p):
        head = self.mem(p, 24)
        if len(head) != 24 or struct.unpack("<Q", head[:8])[0] != PLAYER_VTABLE:
            return False
        res = struct.unpack("<Q", head[16:24])[0]
        return bool(res) and self.mem(res + 88, 6) == b"Player"

    def _actor_of(self, p):
        actor = self.u64(p + 0x1d68)
        if actor and self.u64(actor) == ACTOR_VTABLE and self.u64(p + 0x1d50 + 24) == actor:
            return actor
        return 0

    def _scan_range(self, lo, hi):
        sig = struct.pack("<Q", PLAYER_VTABLE)
        a = lo
        while a < hi:
            if self.status.get("state") != "play":
                return 0
            data = self.mem(a, CHUNK)
            if data:
                i = data.find(sig)
                while i != -1:
                    if i % 8 == 0 and self._is_player(a + i) and self._actor_of(a + i):
                        return a + i
                    i = data.find(sig, i + 1)
            a += CHUNK
        return 0

    def _scan(self):
        try:
            self.scan_info = "recherche de Link en memoire..."
            near = self.player or HINT
            found = self._scan_range(max(HEAP_BASE, near - 0x8000000) & ~(CHUNK - 1), near + 0x8000000)
            if not found:
                found = self._scan_range(HEAP_BASE, HEAP_SCAN_END)
            if found:
                self.player = found
                self._save_cache()
        finally:
            self.scanning = False
            self.scan_info = ""

    def _start_scan(self):
        with self.lock:
            if self.scanning:
                return
            self.scanning = True
        threading.Thread(target=self._scan, daemon=True).start()

    def get_player_coords(self):
        """(x, y, z) of Link, or None while he is being looked for."""
        p = self.player
        if p:
            actor = self._actor_of(p)
            if actor:
                raw = self.mem(actor + 796, 12)
                if len(raw) == 12:
                    x, y, z = struct.unpack("<fff", raw)
                    if not any(v != v or abs(v) > 100000.0 for v in (x, y, z)):
                        return (x, y, z)
            if self.mem_ok is not False and self.status.get("state") == "play" and not self._is_player(p):
                self.player = 0
        if self.mem_ok is not False:
            self._start_scan()
        return None

    # ---- LiveTracker's interface ------------------------------------------------------------------------------
    def ensure_process(self):
        with self.lock:
            now = time.monotonic()
            if self.sock and now - self.status_at < 0.5 and self.status:
                return self.mem_ok is not False
            try:
                st = self._call("status", 1.5)
            except BridgeError:
                self.status = {}
                return False
            self.status, self.status_at = st, now
            if self.mem_ok is None:
                self.mem(HEAP_BASE, 8)    # (probe: tells whether HOS_CONTROL_MEM is on)
            if self.mem_ok is False:
                return False
            self.reason = "ok"
            return True

    def close(self):
        self._close()

    def read_scene_name(self):
        return self.status.get("map") or ""

    def read_live_inventory(self):
        return []     # (the save files carry the inventory)

    def read_hero_vitals(self):
        return {"skulls": 0}

    def read_live_progress(self):
        return None   # (idem: GameData comes from the save files)

    def read_time_from_memory(self):
        return None

    def scan_for_actor(self):
        return None

    def read_live_coords(self):
        now = time.monotonic()
        if now - self.coords_cache[0] < 0.08 and self.coords_cache[1] is not None:
            return self.coords_cache[1]
        res = self._live_coords()
        self.coords_cache = (now, res)
        return res

    def _live_coords(self):
        t0 = time.perf_counter()
        if not self.ensure_process():
            return {"online": False, "reason": self.reason}
        state = self.status.get("state")
        if state != "play":
            return {"online": False, "reason": "le jeu est en %s" % state, "scene_name": self.status.get("map") or ""}
        coords = self.get_player_coords()
        dt_us = (time.perf_counter() - t0) * 1_000_000
        if not coords:
            if self.last_coords and not self.scanning:
                coords = self.last_coords
            else:
                return {"online": False, "reason": self.scan_info or "position de Link introuvable",
                        "scene_name": self.status.get("map") or "", "read_us": round(dt_us, 1)}
        self.last_coords = coords
        x, y, z = coords
        return {"online": True, "x": round(x, 2), "y": round(y, 2), "z": round(z, 2),
                "scene_name": self.read_scene_name(), "live_inventory": [], "hero_vitals": {"skulls": 0},
                "read_us": round(dt_us, 1)}


_instance = None


def get_tracker():
    global _instance
    if _instance is None:
        _instance = BridgeTracker()
    return _instance
