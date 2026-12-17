"""Every treasure chest of the game, placed on this app's maps, with whether it is open.

The chests (map, position, content) come from the marker index that zelda-notes-pc builds from the user's own copy of the
game (see exact_collected.py). A chest's actor is "AlwaysRespawn": the game keeps no actor flag for it. Its AI asks a named
Bool instead, IsTreasureBoxOpen.<the chest's instance hash, in decimal> (found by opening the Hyrule Field Heart Piece
chest: that flag went 0 -> 1; and checked on the saves: every chest whose content leaves a trace of its own - a dungeon map
or compass, a boss key, a weapon or tool given once - agrees with it). Without the index, there are no chests."""
import math

import exact_collected


# A place of this app that the game builds inside another scene: Lon Lon Ranch is part of the Hyrule Field scene. Its
# map's transform was fitted on the ranch's Heart Piece and three Skulltulas against the guide's spots (all within 1 %;
# the scales' ratio is the picture's own aspect, 1.09).
SUBPLACES = {"HyruleField": ("lonlon", {"principal": {"scale_x": 0.6137, "offset_x": 103.819,
                                                      "scale_z": 0.6764, "offset_z": -110.979}})}


def locate(entry, mk, location_mapping, places, transforms):
    """(place id, this app's map id, x %, y %) of a marker of the index, or None when no map of the app shows it."""
    import map_masks
    sub = SUBPLACES.get(entry["id"].split("_")[0])
    if sub and sub[0] in places:
        f = sub[1]["principal"]
        x = f["scale_x"] * mk["x"] + f["offset_x"]
        y = f["scale_z"] * mk["z"] + f["offset_z"]
        img = next((m.get("image") for m in places[sub[0]].get("maps", []) if m.get("id") == "principal"), None)
        if 0 <= x <= 100 and 0 <= y <= 100 and map_masks.on_drawing(img, x, y) is not False:
            return sub[0], "principal", x, y
    pid = _place_of(location_mapping, entry["id"])
    place = places.get(pid) if pid else None
    tr = ((transforms or {}).get(pid) or {}).get("floors") or {}
    if not place or not tr:
        return None
    map_id = _floor_map_id(entry, mk, {m["id"] for m in place.get("maps", [])}, tr)
    f = tr.get(map_id) if map_id else None
    if not f:
        return None
    return pid, map_id, f["scale_x"] * mk["x"] + f["offset_x"], f["scale_z"] * mk["z"] + f["offset_z"]


def is_open(save, chest_hash):
    """Whether the game has this chest open (save: a GameData, live or not)."""
    return bool(save.get("IsTreasureBoxOpen.%s" % chest_hash, False))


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
    if mid == "HyruleCastle" and "nino" in place_map_ids:     # (the castle grounds a child sees; Ganon's Castle is the adult's)
        return "nino"
    if mid == "GanonCastle" and "adulto" in place_map_ids:
        return "adulto"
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
            save = exact_collected.GameData.of(progress_path)
        except Exception:
            save = None
    out, opened, seen = {}, set(), {}
    for entry in ix["maps"]:
        if entry.get("kind") not in ("dungeon", "field"):
            continue
        age = "child" if entry["id"].endswith("_Child") else ("adult" if entry["id"].endswith("_Adult") else "both")
        for mk in entry["markers"]:
            if mk["type"] != "chest":
                continue
            loc = locate(entry, mk, location_mapping, places, transforms)
            if not loc:
                continue
            pid, map_id, x, y = loc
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
            it = {"id": cid, "name": "Coffre : " + content if content and content != "?" else "Coffre",
                  "cat": "chest", "place": pid, "map_id": map_id, "x": round(x, 2), "y": round(y, 2),
                  "age": age if map_id in ("nino", "adulto") or age != "both" else "both", "night": False,
                  "hint": "", "desc": "", "known": True}
            if map_id == "nino":
                it["age"] = "child"
            elif map_id == "adulto":
                it["age"] = "adult"
            seen[key] = it
            out.setdefault(pid, []).append(it)
            if save is not None and is_open(save, mk["id"]):
                opened.add(cid)
    return out, opened
