"""Whether a point of a map picture is on its drawing (ground, water, buildings, vegetation) or beside it.

static/map_masks.json (built by tools/build_map_masks.mjs from static/maps/*.svg) holds, per picture, a 100 x 100 grid
of the picture with the drawn cells set, widened by 2 cells; a row is 25 hex digits, the first cell the highest bit. A
game position that lands beside the drawing is a room the picture does not show (an underground grotto, say): its pin
would float in the void, so the app lists such an item without pinning it."""
import json
import os

PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static", "map_masks.json")
_cache = {"mtime": None, "data": None}


def _data():
    try:
        mt = os.path.getmtime(PATH)
    except OSError:
        return None
    if _cache["mtime"] != mt:
        with open(PATH, encoding="utf-8") as f:
            _cache.update(mtime=mt, data=json.load(f))
    return _cache["data"]


def on_drawing(image, x, y):
    """True / False for a point (x, y in % of the picture) of the picture image ("maps/<id>.svg"); None: not known."""
    d = _data()
    rows = (d or {}).get("masks", {}).get(image)
    if not rows:
        return None
    g = d.get("grid", 100)
    if not (0 <= x < 100 and 0 <= y < 100):
        return False
    r = rows[min(g - 1, int(y * g / 100))]
    c = min(g - 1, int(x * g / 100))
    return bool(int(r[c // 4], 16) >> (3 - c % 4) & 1)
