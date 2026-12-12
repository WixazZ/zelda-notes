"""What the player really has, from the named flags of progress.sav (GameData): every item owned with its count, the
songs, the equipment, the hearts / rupees / Skulltulas and the maps, compasses, boss keys and small keys of each dungeon.

The save keeps, per item, "PouchData.<id>.StockNum" (how many) and "IsGet.<id>" (ever obtained). An item is owned when
its stock is above 0 (or, for the things that have no stock - songs -, when IsGet is set).
"""
from savefile_gamedata import GameData

# id (without prefix) -> (French name, category, icon, counted)
ITEMS = {
    # weapons, shields, clothes
    "Sword_Kokiri": ("Épée Kokiri", "weapon", "sword", 0), "Sword_Master": ("Épée de Légende", "weapon", "sword-gold", 0),
    "Sword_Giant": ("Lame des Géants", "weapon", "sword-heavy", 0), "Sword_BrokenGiant": ("Lame des Géants brisée", "weapon", "sword-heavy", 0),
    "Sword_Biggoron": ("Épée de Biggoron", "weapon", "sword-heavy", 0),
    "Shield_Deku": ("Bouclier Mojo", "shield", "shield-wood", 0), "Shield_Hylian": ("Bouclier Hylien", "shield", "shield", 0),
    "Shield_Mirror": ("Bouclier Miroir", "shield", "shield", 0),
    "Adult_Normal": ("Tunique Kokiri", "armor", "box", 0), "Adult_Goron": ("Tunique Goron", "armor", "box", 0),
    "Adult_Zora": ("Tunique Zora", "armor", "box", 0),
    "HeavyBoot": ("Bottes de fer", "boots", "boots", 0), "HoverBoot": ("Bottes des airs", "boots", "boots", 0),
    "Mask_Keaton": ("Masque de Keaton", "mask", "box", 0), "Mask_Skull": ("Masque de tête de mort", "mask", "box", 0),
    "Mask_Spooky": ("Masque effrayant", "mask", "box", 0), "Mask_Bunny": ("Capuche de lapin", "mask", "box", 0),
    "Mask_Goron": ("Masque de Goron", "mask", "box", 0), "Mask_Zora": ("Masque de Zora", "mask", "box", 0),
    "Mask_Gerudo": ("Masque de Gerudo", "mask", "box", 0), "Mask_Truth": ("Masque de Vérité", "mask", "eye", 0),
    "GlassTruth": ("Lentille de Vérité", "tool", "eye", 0), "AgonyStone": ("Pierre de Souffrance", "key", "orb", 0),
    "Gauntlet_Goron": ("Bracelet Goron", "key", "box", 0), "Gauntlet_Silver": ("Gantelets d'argent", "key", "box", 0),
    "Gauntlet_Gold": ("Gantelets d'or", "key", "box", 0),
    # ranged, tools, magic
    "Range_Bow": ("Arc des fées", "bow", "bow", 0), "Range_SlingShot": ("Lance-pierres", "bow", "slingshot", 0),
    "Arrow_Normal": ("Flèches", "ammo", "bow", 1), "DekuSeed": ("Graines Mojo", "ammo", "slingshot", 1),
    "Arrow_Fire": ("Flèches de feu", "bow", "bow", 0), "Arrow_Ice": ("Flèches de glace", "bow", "bow", 0),
    "Arrow_Light": ("Flèches de lumière", "bow", "bow", 0),
    "Boomerang": ("Boomerang", "tool", "boomerang", 0), "Hookshot": ("Grappin", "tool", "hook", 0),
    "Longshot": ("Super Grappin", "tool", "hook", 0), "Hammer": ("Marteau Mégaton", "tool", "hammer", 0),
    "FishingRod": ("Canne à pêche", "tool", "box", 0),
    "DinFire": ("Feu de Din", "magic", "orb", 0), "FaroreWind": ("Vent de Farore", "magic", "orb", 0),
    "NayruLove": ("Amour de Nayru", "magic", "orb", 0),
    "Bomb": ("Bombes", "ammo", "bomb", 1), "Bombchu": ("Missiles Bombchus", "ammo", "bomb", 1),
    "DekuNut": ("Noix Mojo", "ammo", "nut", 1), "DekuStick": ("Bâtons Mojo", "ammo", "stick", 1),
    "MagicBean": ("Haricots magiques", "ammo", "box", 1), "ScrubBusinessSeed": ("Graine du marchand Mojo", "item", "box", 1),
    # bottles
    "Bottle": ("Bouteille vide", "bottle", "box", 0), "Bottle_BigPoe": ("Bouteille : Grand Poe", "bottle", "box", 0),
    "Bottle_BlueFire": ("Bouteille : flamme bleue", "bottle", "box", 0), "Bottle_BluePotion": ("Bouteille : potion bleue", "bottle", "box", 0),
    "Bottle_Bug": ("Bouteille : insectes", "bottle", "box", 0), "Bottle_Fairy": ("Bouteille : fée", "bottle", "box", 0),
    "Bottle_Fish": ("Bouteille : poisson", "bottle", "box", 0), "Bottle_GreenPotion": ("Bouteille : potion verte", "bottle", "box", 0),
    "Bottle_HalfMilk": ("Bouteille : demi-lait", "bottle", "box", 0), "Bottle_Letter": ("Bouteille : lettre de Ruto", "bottle", "box", 0),
    "Bottle_Milk": ("Bouteille : lait de Lon Lon", "bottle", "box", 0), "Bottle_Poe": ("Bouteille : Poe", "bottle", "box", 0),
    "Bottle_RedPotion": ("Bouteille : potion rouge", "bottle", "box", 0),
    # trading sequence
    "ZeldaLetter": ("Lettre de Zelda", "trade", "box", 0), "WeirdEgg": ("Œuf étrange", "trade", "box", 0),
    "PocketEgg": ("Œuf de poche", "trade", "box", 0), "PocketCucco": ("Cocotte de poche", "trade", "box", 0),
    "CojiroCucco": ("Cojiro", "trade", "box", 0), "AlarmCucco": ("Cocotte réveil", "trade", "box", 0),
    "OddMushroom": ("Champignon étrange", "trade", "box", 0), "OddPowder": ("Poudre étrange", "trade", "box", 0),
    "PoacherSaw": ("Scie du braconnier", "trade", "box", 0), "BrokenSword": ("Épée Goron brisée", "trade", "box", 0),
    "Prescription": ("Ordonnance", "trade", "box", 0), "EyeballFrog": ("Crapaud-yeux", "trade", "box", 0),
    "EyeDrop": ("Collyre", "trade", "box", 0), "ClaimCheck": ("Certificat", "trade", "box", 0),
    # bags, wallets, quest items
    "BombBag_Small": ("Sac de bombes (20)", "bag", "bomb", 0), "BombBag_Medium": ("Grand sac de bombes (30)", "bag", "bomb", 0),
    "BombBag_Large": ("Sac de bombes géant (40)", "bag", "bomb", 0),
    "BulletBag_Small": ("Sac de graines (30)", "bag", "slingshot", 0), "BulletBag_Medium": ("Grand sac de graines (40)", "bag", "slingshot", 0),
    "BulletBag_Large": ("Sac de graines géant (50)", "bag", "slingshot", 0),
    "Quiver_Small": ("Carquois (30)", "bag", "bow", 0), "Quiver_Medium": ("Grand carquois (40)", "bag", "bow", 0),
    "Quiver_Large": ("Carquois géant (50)", "bag", "bow", 0),
    "NutBag_Small": ("Sac de noix (20)", "bag", "nut", 0), "NutBag_Medium": ("Sac de noix (30)", "bag", "nut", 0),
    "NutBag_Large": ("Sac de noix (40)", "bag", "nut", 0),
    "StickBag_Small": ("Sac de bâtons (10)", "bag", "stick", 0), "StickBag_Medium": ("Sac de bâtons (20)", "bag", "stick", 0),
    "StickBag_Large": ("Sac de bâtons (30)", "bag", "stick", 0),
    "Wallet_Small": ("Bourse d'enfant (99)", "bag", "rupee", 0), "Wallet_Medium": ("Bourse d'adulte (200)", "bag", "rupee", 0),
    "Wallet_Large": ("Bourse de géant (500)", "bag", "rupee", 0),
    "Scale_Silver": ("Écaille d'argent", "key", "box", 0), "Scale_Gold": ("Écaille d'or", "key", "box", 0),
    "Ocarina_Fairy": ("Ocarina des fées", "key", "ocarina", 0), "Ocarina_Time": ("Ocarina du temps", "key", "ocarina-gold", 0),
    "Token_Gold": ("Skulltulas d'or", "collectible", "skulltula", 1), "Token_Gerudo": ("Carte de membre Gerudo", "key", "box", 0),
    "Stone_Forest": ("Émeraude Kokiri", "stone", "gem-green", 0), "Stone_Fire": ("Rubis Goron", "stone", "gem-red", 0),
    "Stone_Water": ("Saphir Zora", "stone", "gem-blue", 0),
    "Medal_Forest": ("Médaillon de la Forêt", "medallion", "orb", 0), "Medal_Fire": ("Médaillon du Feu", "medallion", "orb", 0),
    "Medal_Water": ("Médaillon de l'Eau", "medallion", "orb", 0), "Medal_Shadow": ("Médaillon de l'Ombre", "medallion", "orb", 0),
    "Medal_Spirit": ("Médaillon de l'Esprit", "medallion", "orb", 0), "Medal_Light": ("Médaillon de la Lumière", "medallion", "orb", 0),
    "FairyBless_MP": ("Magie (Grande Fée)", "magic", "orb", 0), "FairyBless_MPDouble": ("Double magie", "magic", "orb", 0),
    "FairyBless_DefenseDouble": ("Défense doublée", "magic", "orb", 0),
    # songs
    "Melody_ZeldaLullaby": ("Berceuse de Zelda", "song", "ocarina", 0), "Melody_EponaSong": ("Chant d'Épona", "song", "ocarina", 0),
    "Melody_SariaSong": ("Chant de Saria", "song", "ocarina", 0), "Melody_SunSong": ("Chant du soleil", "song", "ocarina", 0),
    "Melody_TimeSong": ("Chant du temps", "song", "ocarina", 0), "Melody_StormSong": ("Chant des tempêtes", "song", "ocarina", 0),
    "Melody_ForestMinuet": ("Menuet de la forêt", "song", "ocarina", 0), "Melody_FireBolero": ("Boléro du feu", "song", "ocarina", 0),
    "Melody_WaterSerenade": ("Sérénade de l'eau", "song", "ocarina", 0), "Melody_ShadowNocturne": ("Nocturne de l'ombre", "song", "ocarina", 0),
    "Melody_SpiritRequiem": ("Requiem de l'esprit", "song", "ocarina", 0), "Melody_LightPrelude": ("Prélude de la lumière", "song", "ocarina", 0),
    "Melody_ScarecrowSong": ("Chant de l'épouvantail", "song", "ocarina", 0),
}
PREFIXES = ("Item_", "Weapon_", "Pouch_", "Armor_", "Obj_", "Armor_Child_", "Armor_Adult_")
DUNGEONS = [("InsideTheDekuTree", "Arbre Mojo"), ("DodongoCavern", "Caverne Dodongo"), ("InsideJabuJabuBelly", "Ventre de Jabu-Jabu"),
            ("ForestTemple", "Temple de la Forêt"), ("FireTemple", "Temple du Feu"), ("WaterTemple", "Temple de l'Eau"),
            ("ShadowTemple", "Temple de l'Ombre"), ("SpiritTemple", "Temple de l'Esprit"), ("BottomOfTheWell", "Puits"),
            ("IceCavern", "Caverne de Glace"), ("GerudoTrainingGround", "Gymnase Gerudo"), ("GanonCastle", "Château de Ganon")]


def _stock(save, base):
    """(owned, count or None) for one item, whichever prefix the game used for it"""
    owned, count, used = False, None, None
    for p in PREFIXES:
        sid = p + base
        c = save.get("PouchData.%s.StockNum" % sid)
        g = save.get("IsGet.%s" % sid)
        if isinstance(c, int) and c > 0:
            return True, c, sid
        if c is None and g:    # no stock flag at all (songs...): the "obtained" flag is all there is
            owned, used = True, used or sid
        if g and used is None:
            used = sid
    return owned, count, used


def build(progress_path):
    """{"items": [...], "stats": {...}, "dungeons": [...]}, or None when the save cannot be read"""
    try:
        save = GameData.load(progress_path)
    except Exception:
        return None
    items = []
    for base, (name, cat, icon, counted) in ITEMS.items():
        owned, count, sid = _stock(save, base)
        if not owned:
            continue
        it = {"id": sid or base, "name": name, "category": cat, "icon": icon}
        if counted and count:
            it["count"] = count
        items.append(it)
    life = save.get("PlayerStatus.MaxLife")
    stats = {
        "hearts": (life // 4) if isinstance(life, int) else None,   # life is counted in quarter hearts
        "rupees": save.get("PlayerStatus.CurrentRupee"),
        "skulltulas": save.get("PouchData.Item_Token_Gold.StockNum"),
    }
    dungeons = []
    for sid, name in DUNGEONS:
        d = {"id": sid, "name": name,
             "map": save.get("DungeonInfo.%s.IsGetMap" % sid), "compass": save.get("DungeonInfo.%s.IsGetCompass" % sid),
             "boss_key": save.get("DungeonInfo.%s.IsGetBossKey" % sid), "small_keys": save.get("DungeonInfo.%s.SmallKeyNum" % sid)}
        if any(v is not None for k, v in d.items() if k not in ("id", "name")):
            dungeons.append(d)
    return {"items": items, "stats": stats, "dungeons": dungeons}
