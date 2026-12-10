"""Which collectibles the save really has, from the game's own flag hashes.

progress.sav stores one flag per collectible actor, keyed by a 64-bit hash of the actor (a Gold Skulltula's flag, or that
xor 2 once it is picked up; Heart Pieces and Containers the same). The markers (hash + world position, per map) come from
the index that zelda-notes-pc builds from the user's own copy of the game (~/.local/share/zelda-notes-pc/maps/index.json,
or ZN_MARKER_INDEX); this app's collectibles are then matched to them by position, place by place. The positions of this
app's collectibles are approximate, so within a place the closest pairs are taken first; a pick in a place with several
neighbours can land on the wrong one. Without the index, nothing here applies (None).
"""
import json
import math
import os
import time

from savefile_gamedata import GameData

INDEX = os.environ.get("ZN_MARKER_INDEX") or os.path.expanduser("~/.local/share/zelda-notes-pc/maps/index.json")
KINDS = {"skulltula": "gs", "heart_piece": "heart", "heart_container": "container"}   # (this app's cat for a container: "container")

# Collectibles whose reward is a named item flag in the save (the Great Fairies that give a spell)
ITEM_FLAGS = {
    "fuente-fairy-01": "IsGet.Item_FaroreWind",    # Farore's Wind
    "coloso-fairy-01": "IsGet.Item_NayruLove",     # Nayru's Love
}
_cache = {"mtime": None, "index": None}


def _index():
    try:
        mt = os.path.getmtime(INDEX)
    except OSError:
        return None
    if _cache["mtime"] != mt:
        with open(INDEX, encoding="utf-8") as f:
            _cache.update(mtime=mt, index=json.load(f))
    return _cache["index"]


def collected_ids(progress_path, location_mapping, places, transforms):
    """ids of this app's collectibles the save has, or None when the marker index is not there."""
    ix = _index()
    if ix is None or not progress_path or not os.path.exists(progress_path):
        return None
    save = GameData.load(progress_path)
    keys = save.keys64()

    def place_of(map_id):
        s = map_id.lower().replace("_", "")
        best = None
        for k, v in location_mapping.items():
            if k in s and (best is None or len(k) > len(best[0])):
                best = (k, v[0])
        return best[1] if best else None

    # markers the save has, per place and kind (the child and adult maps share their positions: counted once)
    got = {}
    for m in ix["maps"]:
        pid = place_of(m["id"])
        if not pid:
            continue
        for mk in m["markers"]:
            kind = KINDS.get(mk["type"])
            if not kind:
                continue
            h = int(mk["id"])
            if (h ^ 2) in keys or (kind in ("heart", "container") and h in keys):
                pos = (round(mk["x"], 1), round(mk["z"], 1))
                got.setdefault((pid, kind), set()).add(pos)

    out = []
    for (pid, kind), poss in got.items():
        place = places.get(pid)
        tr = (transforms.get(pid) or {}).get("floors") or {}
        if not place:
            continue
        items = [i for i in place.get("items", []) if i.get("cat") == kind]
        pairs = []
        for pi, pos in enumerate(poss):
            for ii, it in enumerate(items):
                f = tr.get(it.get("map_id")) or tr.get("principal") or next(iter(tr.values()), None)
                if not f:
                    continue
                X = (it["x"] - f["offset_x"]) / f["scale_x"]
                Z = (it["y"] - f["offset_z"]) / f["scale_z"]
                pairs.append((math.hypot(pos[0] - X, pos[1] - Z), pi, ii))
        used_p, used_i = set(), set()
        for _d, pi, ii in sorted(pairs):
            if pi in used_p or ii in used_i:
                continue
            used_p.add(pi)
            used_i.add(ii)
            out.append(items[ii]["id"])
    for item_id, flag in ITEM_FLAGS.items():
        if save.get(flag, False):
            out.append(item_id)
    return sorted(set(out))
