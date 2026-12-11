"""Every treasure chest of the game, placed on this app's maps, with whether it is open when the save can tell.

The chests (map, position, content) come from the marker index that zelda-notes-pc builds from the user's own copy of the
game (see exact_collected.py). The save has no flag per chest that is known yet; a chest is known to be open only when
its content leaves a trace in the save (a dungeon map or compass, a boss key, a weapon or tool that is given once). The
other chests are shown with an unknown state ("known": false). Without the index, there are no chests."""
import math

import exact_collected


def _place_of(location_mapping, map_id):
    s = map_id.lower().replace("_", "")
    best = None
    for k, v in location_mapping.items():
        if k in s and (best is None or len(k) > len(best[0])):
            best = (k, v[0])
    return best[1] if best else None


def _floor_map_id(entry, mk, place_map_ids, tr_floors):
    """This app's map id for a marker: a dungeon floor (B1 -> S1, 1F -> 1F), or the child / adult / single map of a field."""
    if entry.get("kind") == "dungeon":
        floors = entry.get("floors") or []
        name = floors[mk.get("floor", 0)]["name"] if mk.get("floor", 0) < len(floors) else ""
        cand = ("S" + name[1:]) if name.startswith("B") else name
        if cand in place_map_ids:
            return cand
        for fid, f in tr_floors.items():
            yr = f.get("y_range")
            if fid in place_map_ids and yr and yr[0] <= mk["y"] <= yr[1]:
                return fid
        return None
    mid = entry["id"]
    if mid.endswith("_Child") and "nino" in place_map_ids:
        return "nino"
    if mid.endswith("_Adult") and "adulto" in place_map_ids:
        return "adulto"
    if "principal" in place_map_ids:
        return "principal"
    return None


def build(location_mapping, places, transforms, progress_path=None):
    """({place id: [chest items]}, set of the chest ids known to be open)."""
    ix = exact_collected._index()
    if ix is None:
        return {}, set()
    save = None
    if progress_path:
        try:
            save = exact_collected.GameData.load(progress_path)
        except Exception:
            save = None
    out, opened, seen = {}, set(), {}
    for entry in ix["maps"]:
        if entry.get("kind") not in ("dungeon", "field"):
            continue
        pid = _place_of(location_mapping, entry["id"])
        place = places.get(pid) if pid else None
        tr = ((transforms or {}).get(pid) or {}).get("floors") or {}
        if not place or not tr:
            continue
        map_ids = {m["id"] for m in place.get("maps", [])}
        age = "child" if entry["id"].endswith("_Child") else ("adult" if entry["id"].endswith("_Adult") else "both")
        for mk in entry["markers"]:
            if mk["type"] != "chest":
                continue
            map_id = _floor_map_id(entry, mk, map_ids, tr)
            f = tr.get(map_id) or (tr.get("principal") if map_id == "principal" else None)
            if not map_id or not f:
                continue
            x = f["scale_x"] * mk["x"] + f["offset_x"]
            y = f["scale_z"] * mk["z"] + f["offset_z"]
            if not (-3 <= x <= 103 and -3 <= y <= 103):
                continue
            cid = "chest-%s" % mk["id"]
            key = (pid, cid)
            if key in seen:               # the same chest on the child and the adult map
                it = seen[key]
                if it["age"] != age:
                    it["age"] = "both"
                continue
            content = mk.get("content")
            if content == "Quart de cœur":    # the guide already lists these as heart pieces; a chest would double them
                continue
            flag = mk.get("flag")
            it = {"id": cid, "name": "Coffre : " + content if content and content != "?" else "Coffre",
                  "cat": "chest", "place": pid, "map_id": map_id, "x": round(x, 2), "y": round(y, 2),
                  "age": age if map_id in ("nino", "adulto") or age != "both" else "both", "night": False,
                  "hint": "", "desc": "", "known": bool(flag)}
            if map_id == "nino":
                it["age"] = "child"
            elif map_id == "adulto":
                it["age"] = "adult"
            seen[key] = it
            out.setdefault(pid, []).append(it)
            if flag and save is not None and save.get(flag, False):
                opened.add(cid)
    return out, opened
