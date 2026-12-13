"""Which collectibles the game really has, from its own flags (a save file, or the game's memory while it runs).

The game remembers a collectible actor by a 64-bit hash (Bool64bitKey): a Gold Skulltula's token, a Heart Piece or Container
taken. markers.py ties each item of this app to its actor through the marker index that zelda-notes-pc builds from the
user's own copy of the game (~/.local/share/zelda-notes-pc/maps/index.json, or ZN_MARKER_INDEX). A few items are proved by
a named flag instead (ITEM_FLAGS by name, HASH_FLAGS by hash). Without the index, nothing here applies (None).
"""
import json
import os

from savefile_gamedata import GameData

INDEX = os.environ.get("ZN_MARKER_INDEX") or os.path.expanduser("~/.local/share/zelda-notes-pc/maps/index.json")

# Collectibles whose reward is a named item flag in the save (the Great Fairies that give a spell)
ITEM_FLAGS = {
    "fuente-fairy-01": "IsGet.Item_FaroreWind",    # Farore's Wind
    "coloso-fairy-01": "IsGet.Item_NayruLove",     # Nayru's Love
}
# Collectibles whose proof is a named flag known only by its hash (no name for it is known). The Hyrule Field grotto
# scrub's Heart Piece: this flag went 0 -> 1 in the bridge's change feed the moment it was bought, it is 0 in the saves
# before and 1 in every save after. (The scrub's own actor entry is set too, but only until the game resets it.)
HASH_FLAGS = {
    "llanura-heart-01": 0xe41e1597,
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


def collected_ids(progress, location_mapping, places, transforms):
    """ids of this app's collectibles the game has (progress: a save path or a GameData, live or not), or None when the
    marker index is not there. Each item is tied to its own actor by markers.py: no guess from counts or positions."""
    import markers
    ix = _index()
    if ix is None or not progress:
        return None
    if not isinstance(progress, GameData) and not os.path.exists(progress):
        return None
    save = GameData.of(progress)
    out = markers.collected(markers.build(location_mapping, places, transforms), save)
    for item_id, flag in ITEM_FLAGS.items():
        if save.get(flag, False):
            out.add(item_id)
    for item_id, h in HASH_FLAGS.items():
        e = save.entries.get(h)
        if e and e[1]:
            out.add(item_id)
    return sorted(out)
