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

# Collectibles whose proof is a named flag of the save: the Great Fairies that give a spell, and the Heart Pieces given by
# a character, a mini-game or a scrub (no actor to follow). The names are the ones the game's own event flows set
# (romfs Event/EventFlow/*.bfevfl: Npc_SkullKid_Child, SubEvent_FindRichard, Npc_Goron_005_Child, MiniGame_*...), checked
# on a save: they add up with the actors' flags to the Heart Pieces the player's life shows. The Hyrule Field scrub's was
# first found by its hash, 0xe41e1597, going 0 -> 1 when it was bought (its actor entry is reset by the game).
ITEM_FLAGS = {
    "fuente-fairy-01": "IsGet.Item_FaroreWind",    # Farore's Wind
    "coloso-fairy-01": "IsGet.Item_NayruLove",     # Nayru's Love
    "llanura-heart-01": "HyruleField_Enemy_Scrub_Business_HeartPiece_01",
    "crater-heart-03": "DeathMountain_Enemy_Scrub_Business_HeartPiece_01",
    "perdido-heart-01": "Npc_SkullKid_Child_IsGetHeartPiece",            # Saria's Song to the Skull Kid
    "perdido-heart-02": "Minigame_SkullKidSession_IsGetHeartPiece",      # the ocarina memory game
    "ciudadela-heart-02": "SubEvent_FindRichard_GetHeartPiece",          # the lost dog
    "ciudadela-heart-03": "MiniGame_BombchuBowling_ClearThirdTime",      # the bowling: its third prize (the second is not)
    "kakariko-heart-03": "Npc_Hylia_001_IsGetHeartPiece",                # the man on the roof
    "cementerio-heart-01": "GraveYard_DiggingHoleTour_Drop_HeartPiece",  # Dampé's digging tour
    "cementerio-heart-02": "UnderTheGrave_DampeRace_HeartGeted",         # Dampé's race
    "goron-heart-01": "GoronLargePot_IsGetHeartPiece",                   # the spinning pot
    "rio-heart-03": "MiniGame_FrogTenors_SongClear",                     # the frogs' songs
    "rio-heart-04": "MiniGame_FrogTenors_InsectRepellent_ClearAfter",    # the frogs in the rain
    "lago-heart-03": "MiniGame_Fishing_GetHeartPiece",                   # fishing, as a child
    "fortaleza-heart-01": "MiniGame_HorsebackArchery_GotaHeart",         # horseback archery, 1000 points
}
# Collectibles whose proof is a named flag known only by its hash (none left: kept for a flag found that way)
HASH_FLAGS = {}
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


def known_ids(location_mapping, places, transforms):
    """ids of this app's collectibles whose state the game's flags can tell (done or not), or None without the index.
    The others (an NPC's or a minigame's reward, a place the index does not cover) can only be checked by hand."""
    import markers
    if _index() is None:
        return None
    out = {iid for iid, m in markers.build(location_mapping, places, transforms).items() if m["marker"] != "scrub"}
    return out | {i for i in ITEM_FLAGS if any(i in [it.get("id") for it in p.get("items", [])] for p in places.values())} \
        | set(HASH_FLAGS)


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
