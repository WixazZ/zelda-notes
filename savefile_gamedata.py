"""Reads the game's progress.sav (the sead GameData layout the Switch 2 Ocarina of Time shares with Tears of the Kingdom).

Layout (little endian):
  0x00 u32 magic 0x01020304, 0x04 u32 version, 0x08 u32 offset of the data area
  0x20 ... pairs of (u32 hash, u32 value) up to the data area. A pair whose hash is 0 starts a type section: its value
  is the type index (TYPES). Scalars of 4 bytes or less are stored in the value; the others (vectors, strings, arrays)
  store an offset into the file.
A flag's hash is MurmurHash3 (x86, 32 bit, seed 0) of its name, so the app looks flags up by name.
Read only: this module never writes a save."""
import struct

MAGIC = 0x01020304
TYPES = ["Bool", "BoolArray", "Int", "IntArray", "Float", "FloatArray", "Enum", "EnumArray", "Vector2", "Vector2Array",
         "Vector3", "Vector3Array", "String16", "String16Array", "String32", "String32Array", "String64",
         "String64Array", "Binary", "BinaryArray", "UInt", "UIntArray", "Int64", "Int64Array", "UInt64", "UInt64Array",
         "WString16", "WString16Array", "WString32", "WString32Array", "WString64", "WString64Array", "Bool64bitKey"]
_STR = {"String16": 16, "String32": 32, "String64": 64}


def murmur3(data: bytes, seed: int = 0) -> int:
    c1, c2, m = 0xcc9e2d51, 0x1b873593, 0xffffffff
    h, n = seed, len(data)
    r = n & ~3
    for i in range(0, r, 4):
        k = int.from_bytes(data[i:i + 4], "little")
        k = (k * c1) & m
        k = ((k << 15) | (k >> 17)) & m
        k = (k * c2) & m
        h ^= k
        h = ((h << 13) | (h >> 19)) & m
        h = (h * 5 + 0xe6546b64) & m
    k = 0
    tail = n & 3
    if tail >= 3:
        k ^= data[r + 2] << 16
    if tail >= 2:
        k ^= data[r + 1] << 8
    if tail >= 1:
        k ^= data[r]
        k = (k * c1) & m
        k = ((k << 15) | (k >> 17)) & m
        k = (k * c2) & m
        h ^= k
    h ^= n
    h ^= h >> 16
    h = (h * 0x85ebca6b) & m
    h ^= h >> 13
    h = (h * 0xc2b2ae35) & m
    h ^= h >> 16
    return h


_hash_cache: dict[str, int] = {}


def flag_hash(name: str) -> int:
    h = _hash_cache.get(name)
    if h is None:
        h = _hash_cache[name] = murmur3(name.encode("utf-8"))
    return h


class SaveError(ValueError):
    pass


class GameData:
    """One progress.sav, parsed. get(name) returns a flag's value, or default when the save does not have it."""

    def __init__(self, data: bytes):
        if len(data) < 0x28:
            raise SaveError("file too small")
        magic, self.version, data_off = struct.unpack_from("<III", data, 0)
        if magic != MAGIC:
            raise SaveError("not a GameData save (magic %08x)" % magic)
        if not 0x20 <= data_off <= len(data):
            raise SaveError("bad data offset")
        self.data = data
        self.entries: dict[int, tuple[str, int]] = {}
        kind = "Bool"
        for pos in range(0x20, data_off - 7, 8):
            h, v = struct.unpack_from("<II", data, pos)
            if h == 0:
                kind = TYPES[v] if v < len(TYPES) else "Unknown%d" % v
                continue
            self.entries[h] = (kind, v)

    @classmethod
    def load(cls, path):
        with open(path, "rb") as f:
            return cls(f.read())

    def has(self, name: str) -> bool:
        return flag_hash(name) in self.entries

    def kind(self, name: str):
        e = self.entries.get(flag_hash(name))
        return e[0] if e else None

    def get(self, name: str, default=None):
        e = self.entries.get(flag_hash(name))
        if e is None:
            return default
        kind, v = e
        try:
            if kind == "Bool":
                return bool(v)
            if kind == "Int":
                return struct.unpack("<i", struct.pack("<I", v))[0]
            if kind in ("UInt", "Enum"):
                return v
            if kind == "Float":
                return struct.unpack("<f", struct.pack("<I", v))[0]
            if kind == "Vector3":
                return list(struct.unpack_from("<3f", self.data, v))
            if kind == "Vector2":
                return list(struct.unpack_from("<2f", self.data, v))
            if kind in _STR:
                raw = self.data[v:v + _STR[kind]]
                return raw.split(b"\0", 1)[0].decode("utf-8", "replace")
            if kind in ("Int64", "UInt64"):
                return struct.unpack_from("<q" if kind == "Int64" else "<Q", self.data, v)[0]
        except struct.error:
            return default
        return v

    def keys64(self) -> set:
        """The Bool64bitKey flags that are set: 64-bit keys from the data offset of the 'Game' entry to the end of the
        file (a 0 ends the list). A placed actor's key is its instance hash (destroyed, picked up, defeated); a gold
        Skulltula's token is its hash ^ 2."""
        e = next((v for h, v in self.entries.items() if v[0] == "Bool64bitKey"), None)
        if not e:
            return set()
        out = set()
        for o in range(e[1], len(self.data) - 7, 8):
            k = struct.unpack_from("<Q", self.data, o)[0]
            if k == 0:
                break
            out.add(k)
        return out

    @classmethod
    def of(cls, src):
        """src itself when it is already a GameData (a live one, say), else the save file at that path."""
        return src if isinstance(src, GameData) else cls.load(src)

    def enum_is(self, name: str, value_name: str) -> bool:
        """Enum flags hold the hash of the value's name."""
        return self.get(name) == flag_hash(value_name)


class LiveGameData(GameData):
    """A save as the game holds it now: the save file the game loaded, with the named flags the game changed since (the
    control bridge's "changed" feed: flag hash -> new value) and the Bool64bitKey flags read in the game's memory."""

    _SCALARS = ("Bool", "Int", "UInt", "Enum", "Float")

    def __init__(self, base: GameData, changed: dict, keys: set):
        self.data, self.version = base.data, base.version
        self.entries = dict(base.entries)
        for h, v in changed.items():
            kind = self.entries.get(h, ("Int", 0))[0]
            if kind not in self._SCALARS:
                continue
            if isinstance(v, float) or kind == "Float":
                v = struct.unpack("<I", struct.pack("<f", float(v)))[0]
            self.entries[h] = (kind, int(v) & 0xffffffff)
        self._keys = set(keys)

    def keys64(self) -> set:
        return set(self._keys)
