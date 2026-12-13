"""Ties this app's collectibles to the game's own actors, so that they can be checked exactly and pinned where they are.

The marker index that zelda-notes-pc builds from the user's own copy of the game (see exact_collected.py) lists every Gold
Skulltula, Heart Piece, Heart Container, chest and Business Scrub with its 64-bit actor hash and its world position. The
game remembers a collectible by that hash (Bool64bitKey): set once the Skulltula's token is picked up, the Heart Piece taken,
the scrub's Heart Piece bought. This module pairs each item of this app (place, category, rough position) with the marker
group it stands for (the child and adult maps list the same actor twice, under two hashes), closest pairs first, and gives:
  - the hashes of each item: the item is collected when one of them is set (not for a scrub, whose entry the game
    resets: its Heart Piece is proved by a named flag, see exact_collected.HASH_FLAGS);
  - the item's exact position on this app's map, from the game's coordinates and the map transform.
Nothing here is guessed from a count: an item without a marker (a reward from a character, a mini-game) is left out.
"""
import math
import os

import exact_collected

# this app's category -> the marker types that can stand for it
KINDS = {"gs": ("skulltula",), "container": ("heart_container",), "heart": ("heart_piece", "chest", "scrub")}
MAX_DIST = 25.0          # (map %) farther than this, the item is not the same thing as the marker
_cache = {"key": None, "value": None}


def _marker_kind(mk):
    t = mk["type"]
    if t == "chest":
        return "heart" if mk.get("content") == "Quart de cœur" else None
    if t == "scrub":
        return "heart"     # only paired with an item whose name says it is bought from a scrub (see _fits)
    return {"skulltula": "gs", "heart_piece": "heart", "heart_container": "container"}.get(t)


def _fits(item, mk):
    if mk["type"] == "scrub":
        n = item.get("name", "").lower()
        return "mojo" in n and ("marchand" in n or "peste" in n)
    if mk["type"] == "chest":
        return "coffre" in (item.get("name", "") + item.get("desc", "")).lower()
    return True


def build(location_mapping, places, transforms):
    """{item id: {"hashes": [int], "map_id": str, "x": float, "y": float, "marker": type}} for the items matched."""
    import chests
    ix = exact_collected._index()
    if ix is None:
        return {}
    try:
        key = (os.path.getmtime(exact_collected.INDEX), id(places), id(transforms))
    except OSError:
        key = None
    if key is not None and _cache["key"] == key:
        return _cache["value"]

    groups = {}    # (place, kind, map_id, rounded x, rounded y) -> group
    for entry in ix["maps"]:
        if entry.get("kind") not in ("dungeon", "field"):
            continue
        pid = chests._place_of(location_mapping, entry["id"])
        place = places.get(pid) if pid else None
        tr = ((transforms or {}).get(pid) or {}).get("floors") or {}
        if not place or not tr:
            continue
        map_ids = {m["id"] for m in place.get("maps", [])}
        for mk in entry["markers"]:
            kind = _marker_kind(mk)
            if not kind:
                continue
            map_id = chests._floor_map_id(entry, mk, map_ids, tr)
            f = tr.get(map_id) if map_id else None
            if not f:
                continue
            x = f["scale_x"] * mk["x"] + f["offset_x"]
            y = f["scale_z"] * mk["z"] + f["offset_z"]
            # the child and adult maps of a field are two app maps; a marker on both is still one actor per map
            g = groups.setdefault((pid, kind, map_id, round(mk["x"], 0), round(mk["z"], 0)),
                                  {"place": pid, "kind": kind, "map_id": map_id, "x": x, "y": y, "hashes": set(),
                                   "mk": mk, "gx": mk["x"], "gz": mk["z"]})
            g["hashes"].add(int(mk["id"]))

    # the same actor drawn on the child map and on the adult map: let one item take both groups
    out = {}
    by_place = {}
    for g in groups.values():
        by_place.setdefault((g["place"], g["kind"]), []).append(g)
    for (pid, kind), gs in by_place.items():
        items = [i for i in places[pid].get("items", []) if i.get("cat") == kind]
        pairs = []
        for gi, g in enumerate(gs):
            for ii, it in enumerate(items):
                if not _fits(it, g["mk"]):
                    continue
                if it.get("map_id") and g["map_id"] != it["map_id"] and not (
                        {it["map_id"], g["map_id"]} <= {"nino", "adulto", "principal"}):
                    continue
                d = math.hypot(it["x"] - g["x"], it["y"] - g["y"])
                if d <= MAX_DIST:
                    pairs.append((d, gi, ii))
        used_g, item_pos = set(), {}
        for d, gi, ii in sorted(pairs):
            if gi in used_g:
                continue
            g, it = gs[gi], items[ii]
            if ii in item_pos:
                # a second group for an item already paired: only the same actor on the other age's map
                gx, gz = item_pos[ii]
                if math.hypot(g["gx"] - gx, g["gz"] - gz) > 1.5:
                    continue
                used_g.add(gi)
                out[it["id"]]["hashes"] |= g["hashes"]
                continue
            used_g.add(gi)
            item_pos[ii] = (g["gx"], g["gz"])
            out[it["id"]] = {"hashes": set(g["hashes"]), "map_id": g["map_id"], "x": round(g["x"], 2),
                             "y": round(g["y"], 2), "marker": g["mk"]["type"], "moved": round(d, 1)}
    for v in out.values():
        v["hashes"] = sorted(v["hashes"])
    _cache.update(key=key, value=out)
    return out


def collected(matches, save):
    """ids of the matched items the game has (save: a GameData, live or not): an actor flag set (Bool64bitKey), or for a
    chest its IsTreasureBoxOpen flag (see chests.py). A scrub's entry is one the game resets: it places the item, it does
    not prove it (see exact_collected.HASH_FLAGS)."""
    import chests
    keys = save.keys64()
    out = set()
    for iid, m in matches.items():
        if m["marker"] == "chest":
            if any(chests.is_open(save, h) for h in m["hashes"]):
                out.add(iid)
        elif m["marker"] != "scrub" and any(h in keys or (h ^ 2) in keys for h in m["hashes"]):
            out.add(iid)
    return out
