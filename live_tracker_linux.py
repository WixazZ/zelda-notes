"""Live tracker for Linux, on top of Hookshot's control bridge.

The Windows tracker (live_tracker.py) reads ocarina.exe with ReadProcessMemory. On Linux there is no such process
to open, so this one asks the game itself: Hookshot serves read-only reads of its guest memory over its control
bridge (a local Unix socket, no network) when it is started with:

    HOS_CONTROL=<socket path>  HOS_CONTROL_MEM=ro

`./play-connected` does exactly that. Nothing is ever written to the game (ro: reads only). The pointer chains and
GameData layout are the ones of live_tracker.py, so everything else (map pin, floors, time of day...) is shared.
"""
import json
import os
import re
import socket
import struct
import threading
import time

from live_tracker import LiveTracker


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
        self.handle = None            # (unused: there is no process handle here)
        self.sock_path = default_socket()
        self.sock = None
        self.pending = b""
        self.next_id = 0
        self.lock = threading.RLock()
        self.last_try = 0.0
        self.mem_ok = None            # None: not tried, True: reads work, False: bridge up but memory is off
        self.reason = "le jeu n'est pas lance avec le bridge (voir ./play-connected)"
        self.status = {}
        self.status_at = 0.0
        self.cache = {}               # name -> (time, value)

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
        """One request/reply. Raises BridgeError (and drops the connection) when the game does not answer."""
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
                            raise socket.timeout()
                        self.sock.settimeout(left)
                        chunk = self.sock.recv(1 << 20)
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

    # ---- LiveTracker's primitives -----------------------------------------------------------------------------
    def read_mem_bytes(self, addr, length):
        return self.mem(addr, length)

    def read_ptr(self, addr):
        raw = self.mem(addr, 8)
        return struct.unpack("<Q", raw)[0] if len(raw) == 8 else 0

    def read_u32(self, addr):
        raw = self.mem(addr, 4)
        return struct.unpack("<I", raw)[0] if len(raw) == 4 else 0

    def read_u16(self, addr):
        raw = self.mem(addr, 2)
        return struct.unpack("<H", raw)[0] if len(raw) == 2 else 0

    def ensure_process(self):
        """True when the game is up with its bridge and memory reads are allowed."""
        with self.lock:
            now = time.monotonic()
            if self.sock and now - self.status_at < 1.0 and self.status:
                return self.mem_ok is not False
            try:
                st = self._call("status", 1.5)
            except BridgeError:
                self.status = {}
                return False
            self.status, self.status_at = st, now
            if self.mem_ok is None:
                self.mem(0x7004E371D0, 8)    # (probe: tells whether HOS_CONTROL_MEM is on)
            if self.mem_ok is False:
                return False
            self.reason = "ok"
            return True

    def close(self):
        self._close()

    def validate_actor(self, addr):
        raw = self.mem(addr, 12)
        if len(raw) != 12:
            return None
        x, y, z = struct.unpack("<fff", raw)
        if any(v != v or abs(v) > 10000.0 for v in (x, y, z)) or (x == 0.0 and y == 0.0 and z == 0.0):
            return None
        return (x, y, z)

    def scan_for_actor(self):
        return None   # (the Windows version walks the process' regions: there is no such walk over the bridge)

    def _cached(self, name, ttl, fn):
        now = time.monotonic()
        hit = self.cache.get(name)
        if hit and now - hit[0] < ttl:
            return hit[1]
        val = fn()
        self.cache[name] = (now, val)
        return val

    def read_time_from_memory(self):
        p_root = self.read_ptr(0x7004C7E890)
        if p_root:
            p_stage2 = self.read_ptr(p_root)
            if p_stage2:
                val = self.read_u16(p_stage2 + 0x2)
                if val:
                    return val
        if self.time_hash_addr:
            raw = self.mem(self.time_hash_addr, 8)
            if len(raw) == 8 and raw[:4] == self.time_hash_key:
                return struct.unpack("<I", raw[4:8])[0] & 0xFFFF
            self.time_hash_addr = None
        return None

    def read_scene_name(self):
        name = super().read_scene_name()
        if name:
            return name
        return (self.status.get("map") or "") if self.status else ""

    def _gamedata(self):
        def load():
            raw = self.mem(0x191a1f000, 0x20000)
            return raw
        return self._cached("gamedata", 1.0, load)

    def read_live_inventory(self):
        def load():
            raw = self.mem(0x13B3F0000, 0x2000)
            toks = set(m.group(0).decode("latin1") for m in re.finditer(rb"(?:Weapon_|Item_|Get_)[A-Za-z0-9_]+", raw))
            alias = {"Item_DekuNut": "Item_Nut"}
            return [{"raw": t, "id": alias.get(t, t)} for t in toks]
        return self._cached("inventory", 1.0, load)

    def read_hero_vitals(self):
        vitals = {"skulls": 0}
        raw = self._gamedata()
        for key in (0x3874fcc4, 0x7d59d22a):
            idx = raw.find(struct.pack("<I", key))
            if idx != -1 and idx + 8 <= len(raw):
                vitals["skulls"] = struct.unpack("<I", raw[idx + 4:idx + 8])[0]
                break
        return vitals

    def read_live_progress(self):
        if not self.ensure_process():
            return None

        def load():
            raw = self._gamedata()
            entries = {}
            for i in range(0, min(len(raw) - 8, 0x20000), 8):
                k, v = struct.unpack("<II", raw[i:i + 8])
                if v != 0 and k != 0:
                    entries[k] = v
            txt = self.mem(0x1b6640000, 0x10000)
            found = set(s.decode("latin1", "ignore") for s in re.findall(rb"[A-Za-z0-9_-]{4,}", txt))
            return {"entries": entries, "found_keys": found,
                    "gs_count": entries.get(0x3874fcc4, entries.get(0x7d59d22a, 0)),
                    "total_unique_flags": len(entries)}
        return self._cached("progress", 2.0, load)

    def read_live_coords(self):
        return self._cached("coords", 0.08, self._live_coords)

    def _live_coords(self):
        t0 = time.perf_counter()
        if not self.ensure_process():
            return {"online": False, "reason": self.reason}
        if self.status.get("state") not in ("play", None) and self.status.get("state") != "play":
            return {"online": False, "reason": "le jeu est en %s" % self.status.get("state", "?"),
                    "scene_name": self.status.get("map") or ""}
        coords = self.get_player_coords()
        dt_us = (time.perf_counter() - t0) * 1_000_000
        if not coords:
            if self.last_coords:
                coords = self.last_coords
            else:
                return {"online": False, "reason": "coordonnees de Link introuvables (chargement ?)",
                        "read_us": round(dt_us, 1)}
        self.last_coords = coords
        x, y, z = coords
        return {"online": True, "x": round(x, 2), "y": round(y, 2), "z": round(z, 2),
                "scene_name": self._cached("scene", 0.5, self.read_scene_name),
                "live_inventory": self.read_live_inventory(), "hero_vitals": self.read_hero_vitals(),
                "read_us": round(dt_us, 1)}


_instance = None


def get_tracker():
    global _instance
    if _instance is None:
        _instance = BridgeTracker()
    return _instance
