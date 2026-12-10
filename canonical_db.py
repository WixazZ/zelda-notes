"""
================================================================================
🗡️ ZELDA NOTES — CANONICAL GAME DATABASE & COMPREHENSIVE LOOKUP TABLE
================================================================================
Single Source of Truth for The Legend of Zelda: Ocarina of Time (NX2navi / PC Recomp)
Consolidates all static game constants, tables, entities, collectibles, maps,
time states, and memory schemas into a unified matching engine.
"""

import json
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATIC_DIR = os.path.join(BASE_DIR, "static")

# ==============================================================================
# 1. COMPREHENSIVE ITEMS & EQUIPMENT CATALOG
# ==============================================================================
ITEMS_CATALOG = {
    # Swords
    "Weapon_Sword_Kokiri": {"id": "Weapon_Sword_Kokiri", "name": "Épée Kokiri", "category": "weapon", "slot": "sword", "icon": "sword", "age": "child", "attack": 1},
    "Weapon_Sword_Master": {"id": "Weapon_Sword_Master", "name": "Épée de Légende", "category": "weapon", "slot": "sword", "icon": "sword-gold", "age": "adult", "attack": 2},
    "Weapon_Sword_Biggoron": {"id": "Weapon_Sword_Biggoron", "name": "Épée de Biggoron", "category": "weapon", "slot": "sword", "icon": "sword-heavy", "age": "adult", "attack": 4},
    "Weapon_Sword_GiantsKnife": {"id": "Weapon_Sword_GiantsKnife", "name": "Dague des Géants", "category": "weapon", "slot": "sword", "icon": "sword-heavy", "age": "adult", "attack": 4},
    
    # Shields
    "Weapon_Shield_Deku": {"id": "Weapon_Shield_Deku", "name": "Bouclier Mojo", "category": "shield", "slot": "shield", "icon": "shield-wood", "age": "child", "burnable": True},
    "Weapon_Shield_Hylian": {"id": "Weapon_Shield_Hylian", "name": "Bouclier Hylia", "category": "shield", "slot": "shield", "icon": "shield", "age": "both", "burnable": False},
    "Weapon_Shield_Mirror": {"id": "Weapon_Shield_Mirror", "name": "Bouclier Miroir", "category": "shield", "slot": "shield", "icon": "shield", "age": "adult", "burnable": False},

    # Tunics
    "Armor_Tunic_Kokiri": {"id": "Armor_Tunic_Kokiri", "name": "Tunique Kokiri (Verte)", "category": "armor", "slot": "tunic", "icon": "tunic-green", "age": "both"},
    "Armor_Tunic_Goron": {"id": "Armor_Tunic_Goron", "name": "Tunique Goron (Rouge)", "category": "armor", "slot": "tunic", "icon": "tunic-red", "age": "adult", "effect": "heat_resistance"},
    "Armor_Tunic_Zora": {"id": "Armor_Tunic_Zora", "name": "Tunique Zora (Bleue)", "category": "armor", "slot": "tunic", "icon": "tunic-blue", "age": "adult", "effect": "water_breathing"},

    # Boots
    "Armor_Boots_Kokiri": {"id": "Armor_Boots_Kokiri", "name": "Bottes Kokiri", "category": "boots", "slot": "boots", "icon": "boots", "age": "both"},
    "Armor_Boots_Iron": {"id": "Armor_Boots_Iron", "name": "Bottes de fer", "category": "boots", "slot": "boots", "icon": "boots", "age": "adult", "effect": "sink_heavy"},
    "Armor_Boots_Hover": {"id": "Armor_Boots_Hover", "name": "Bottes des airs", "category": "boots", "slot": "boots", "icon": "boots", "age": "adult", "effect": "hover"},

    # 24 Inventory C-Items
    "Item_Stick": {"id": "Item_Stick", "name": "Bâtons Mojo", "category": "item", "c_slot": 0, "icon": "stick", "age": "child"},
    "Item_Nut": {"id": "Item_Nut", "name": "Noix Mojo", "category": "item", "c_slot": 1, "icon": "nut", "age": "both"},
    "Item_Bomb": {"id": "Item_Bomb", "name": "Bombas", "category": "item", "c_slot": 2, "icon": "bomb", "age": "both"},
    "Item_Bow": {"id": "Item_Bow", "name": "Arc des fées", "category": "bow", "c_slot": 3, "icon": "bow", "age": "adult"},
    "Item_Arrow_Fire": {"id": "Item_Arrow_Fire", "name": "Flèches de feu", "category": "magic_arrow", "c_slot": 4, "icon": "arrow-fire", "age": "adult", "magic_cost": 2},
    "Item_Dins_Fire": {"id": "Item_Dins_Fire", "name": "Feu de Din", "category": "spell", "c_slot": 5, "icon": "spell-fire", "age": "both", "magic_cost": 6},
    "Item_Slingshot": {"id": "Item_Slingshot", "name": "Lance-pierre des fées", "category": "tool", "c_slot": 6, "icon": "slingshot", "age": "child"},
    "Item_Ocarina_Fairy": {"id": "Item_Ocarina_Fairy", "name": "Ocarina des fées", "category": "key", "c_slot": 7, "icon": "ocarina", "age": "child"},
    "Item_Ocarina_Time": {"id": "Item_Ocarina_Time", "name": "Ocarina du temps", "category": "key", "c_slot": 7, "icon": "ocarina-gold", "age": "both"},
    "Item_Bombchu": {"id": "Item_Bombchu", "name": "Bombchus", "category": "item", "c_slot": 8, "icon": "bombchu", "age": "both"},
    "Item_Hookshot": {"id": "Item_Hookshot", "name": "Grappin (Hookshot)", "category": "tool", "c_slot": 9, "icon": "hook", "age": "adult"},
    "Item_Longshot": {"id": "Item_Longshot", "name": "Super Grappin (Longshot)", "category": "tool", "c_slot": 9, "icon": "hook", "age": "adult"},
    "Item_Arrow_Ice": {"id": "Item_Arrow_Ice", "name": "Flèches de glace", "category": "magic_arrow", "c_slot": 10, "icon": "arrow-ice", "age": "adult", "magic_cost": 2},
    "Item_Farores_Wind": {"id": "Item_Farores_Wind", "name": "Vent de Farore", "category": "spell", "c_slot": 11, "icon": "spell-wind", "age": "both", "magic_cost": 6},
    "Item_Boomerang": {"id": "Item_Boomerang", "name": "Boomerang", "category": "tool", "c_slot": 12, "icon": "boomerang", "age": "child"},
    "Item_Lens": {"id": "Item_Lens", "name": "Lentille de vérité", "category": "tool", "c_slot": 13, "icon": "eye", "age": "both", "magic_drain": True},
    "Item_Beans": {"id": "Item_Beans", "name": "Haricots magiques", "category": "item", "c_slot": 14, "icon": "bean", "age": "child"},
    "Item_Hammer": {"id": "Item_Hammer", "name": "Marteau Mégaton", "category": "tool", "c_slot": 15, "icon": "hammer", "age": "adult"},
    "Item_Arrow_Light": {"id": "Item_Arrow_Light", "name": "Flèches de lumière", "category": "magic_arrow", "c_slot": 16, "icon": "arrow-light", "age": "adult", "magic_cost": 4},
    "Item_Nayrus_Love": {"id": "Item_Nayrus_Love", "name": "Amour de Nayru", "category": "spell", "c_slot": 17, "icon": "spell-shield", "age": "both", "magic_cost": 12},

    # Bottles (Slots 18 to 21)
    "Item_Bottle_Empty": {"id": "Item_Bottle_Empty", "name": "Bouteille vide", "category": "bottle", "icon": "bottle"},
    "Item_Bottle_Red_Potion": {"id": "Item_Bottle_Red_Potion", "name": "Potion rouge (Vie)", "category": "bottle", "icon": "potion-red"},
    "Item_Bottle_Green_Potion": {"id": "Item_Bottle_Green_Potion", "name": "Potion verte (Magie)", "category": "bottle", "icon": "potion-green"},
    "Item_Bottle_Blue_Potion": {"id": "Item_Bottle_Blue_Potion", "name": "Potion bleue (Vie + Magie)", "category": "bottle", "icon": "potion-blue"},
    "Item_Bottle_Fairy": {"id": "Item_Bottle_Fairy", "name": "Fée en bouteille", "category": "bottle", "icon": "fairy"},
    "Item_Bottle_Fish": {"id": "Item_Bottle_Fish", "name": "Pescado", "category": "bottle", "icon": "fish"},
    "Item_Bottle_Milk": {"id": "Item_Bottle_Milk", "name": "Lait Lon Lon", "category": "bottle", "icon": "milk"},
    "Item_Bottle_Rutos_Letter": {"id": "Item_Bottle_Rutos_Letter", "name": "Lettre de la princesse Ruto", "category": "bottle", "icon": "letter"},
    "Item_Bottle_Blue_Fire": {"id": "Item_Bottle_Blue_Fire", "name": "Flamme bleue", "category": "bottle", "icon": "fire-blue"},
    "Item_Bottle_Bug": {"id": "Item_Bottle_Bug", "name": "Insectes en bouteille", "category": "bottle", "icon": "bug"},
    "Item_Bottle_Big_Poe": {"id": "Item_Bottle_Big_Poe", "name": "Grand Poe", "category": "bottle", "icon": "poe-gold"},
    "Item_Bottle_Poe": {"id": "Item_Bottle_Poe", "name": "Âme de Poe", "category": "bottle", "icon": "poe"},

    # Child Trade Sequence (Slot 22)
    "Trade_Child_Weird_Egg": {"id": "Trade_Child_Weird_Egg", "name": "Œuf étrange", "category": "trade_child", "c_slot": 22},
    "Trade_Child_Chicken": {"id": "Trade_Child_Chicken", "name": "Cuco", "category": "trade_child", "c_slot": 22},
    "Trade_Child_Zeldas_Letter": {"id": "Trade_Child_Zeldas_Letter", "name": "Lettre de Zelda", "category": "trade_child", "c_slot": 22},
    "Trade_Child_Keaton_Mask": {"id": "Trade_Child_Keaton_Mask", "name": "Masque de Keaton", "category": "mask", "c_slot": 22},
    "Trade_Child_Skull_Mask": {"id": "Trade_Child_Skull_Mask", "name": "Masque de Skull Kid", "category": "mask", "c_slot": 22},
    "Trade_Child_Spooky_Mask": {"id": "Trade_Child_Spooky_Mask", "name": "Masque effrayant", "category": "mask", "c_slot": 22},
    "Trade_Child_Bunny_Hood": {"id": "Trade_Child_Bunny_Hood", "name": "Capuche de lapin", "category": "mask", "c_slot": 22},
    "Trade_Child_Mask_Of_Truth": {"id": "Trade_Child_Mask_Of_Truth", "name": "Masque de vérité", "category": "mask", "c_slot": 22},

    # Adult Trade Sequence (Slot 23)
    "Trade_Adult_Pocket_Egg": {"id": "Trade_Adult_Pocket_Egg", "name": "Œuf de poche", "category": "trade_adult", "c_slot": 23},
    "Trade_Adult_Pocket_Cucco": {"id": "Trade_Adult_Pocket_Cucco", "name": "Cocotte de poche", "category": "trade_adult", "c_slot": 23},
    "Trade_Adult_Cojiro": {"id": "Trade_Adult_Cojiro", "name": "Cojiro (Cocotte bleue)", "category": "trade_adult", "c_slot": 23},
    "Trade_Adult_Odd_Mushroom": {"id": "Trade_Adult_Odd_Mushroom", "name": "Champignon étrange", "category": "trade_adult", "c_slot": 23},
    "Trade_Adult_Odd_Potion": {"id": "Trade_Adult_Odd_Potion", "name": "Potion étrange", "category": "trade_adult", "c_slot": 23},
    "Trade_Adult_Poachers_Saw": {"id": "Trade_Adult_Poachers_Saw", "name": "Scie du voleur", "category": "trade_adult", "c_slot": 23},
    "Trade_Adult_Broken_Sword": {"id": "Trade_Adult_Broken_Sword", "name": "Épée Goron brisée", "category": "trade_adult", "c_slot": 23},
    "Trade_Adult_Prescription": {"id": "Trade_Adult_Prescription", "name": "Ordonnance", "category": "trade_adult", "c_slot": 23},
    "Trade_Adult_Eyeball_Frog": {"id": "Trade_Adult_Eyeball_Frog", "name": "Grenouille aux yeux exorbités", "category": "trade_adult", "c_slot": 23},
    "Trade_Adult_Eye_Drops": {"id": "Trade_Adult_Eye_Drops", "name": "Gouttes oculaires", "category": "trade_adult", "c_slot": 23},
    "Trade_Adult_Claim_Check": {"id": "Trade_Adult_Claim_Check", "name": "Certificat de livraison", "category": "trade_adult", "c_slot": 23}
}

# ==============================================================================
# 2. UPGRADES CATALOG (Capacities & Equipment Tiers)
# ==============================================================================
UPGRADES_CATALOG = {
    "Wallet": [
        {"tier": 0, "name": "Bourse d'enfant", "capacity": 99},
        {"tier": 1, "name": "Bourse d'adulte", "capacity": 200, "requirement": "10 Skulltulas"},
        {"tier": 2, "name": "Bourse de géant", "capacity": 500, "requirement": "30 Skulltulas"}
    ],
    "BombBag": [
        {"tier": 1, "name": "Sac de bombes", "capacity": 20},
        {"tier": 2, "name": "Grand sac de bombes", "capacity": 30, "location": "Cité Goron / Bowling Bombchu"},
        {"tier": 3, "name": "Sac de bombes géant", "capacity": 40, "location": "Cité Goron / Bowling Bombchu"}
    ],
    "Quiver": [
        {"tier": 1, "name": "Carquois des fées", "capacity": 30},
        {"tier": 2, "name": "Grand carquois", "capacity": 40, "location": "Tir à l'arc de Cocorico"},
        {"tier": 3, "name": "Carquois géant", "capacity": 50, "location": "Tir à l'arc à cheval Gerudo"}
    ],
    "BulletBag": [
        {"tier": 1, "name": "Sac de graines", "capacity": 30},
        {"tier": 2, "name": "Sac de graines moyen", "capacity": 40, "location": "Forêt Perdue (tir à la cible)"},
        {"tier": 3, "name": "Grand sac de graines", "capacity": 50, "location": "Place du marché"}
    ],
    "Strength": [
        {"tier": 1, "name": "Bracelet Goron", "effect": "Soulever les fleurs bombes", "age": "child"},
        {"tier": 2, "name": "Gantelets d'argent", "effect": "Déplacer les lourds blocs d'argent", "age": "adult"},
        {"tier": 3, "name": "Gantelets d'or", "effect": "Soulever les monolithes colossaux", "age": "adult"}
    ],
    "DivingScale": [
        {"tier": 1, "name": "Écaille d'argent", "depth": "6 mètres", "location": "Jeu de plongée au Domaine Zora"},
        {"tier": 2, "name": "Écaille d'or", "depth": "9 mètres", "location": "Étang de pêche (Lac Hylia)"}
    ],
    "MagicMeter": [
        {"tier": 1, "name": "Jauge de magie", "points": 24, "location": "Sommet du Mont du Péril"},
        {"tier": 2, "name": "Jauge de magie double", "points": 48, "location": "Cratère du Mont du Péril"}
    ],
    "Defense": [
        {"tier": 1, "name": "Défense normale", "border": "red"},
        {"tier": 2, "name": "Double défense", "border": "gold", "location": "Château de Ganondorf (Grande Fée)"}
    ]
}

# ==============================================================================
# 3. SONGS OF THE OCARINA (12 Melodies)
# ==============================================================================
SONGS_CATALOG = {
    "Zeldas_Lullaby": {"name": "Berceuse de Zelda", "notes": ["Left", "Up", "Right", "Left", "Up", "Right"], "type": "event", "effect": "Activer les interrupteurs de la famille royale et les fontaines des fées"},
    "Eponas_Song": {"name": "Chant d'Épona", "notes": ["Up", "Left", "Right", "Up", "Left", "Right"], "type": "event", "effect": "Appeler Épona et traire les vaches"},
    "Sarias_Song": {"name": "Chant de Saria", "notes": ["Down", "Right", "Left", "Down", "Right", "Left"], "type": "event", "effect": "Parler à Saria et égayer Darunia"},
    "Suns_Song": {"name": "Chant du soleil", "notes": ["Right", "Down", "Up", "Right", "Down", "Up"], "type": "time", "effect": "Avancer immédiatement à l'aube (6h45) ou à la nuit (20h22), paralyser les Remorts"},
    "Song_of_Time": {"name": "Chant du temps", "notes": ["Right", "A", "Down", "Right", "A", "Down"], "type": "event", "effect": "Ouvrir la Porte du Temps et déplacer les blocs du temps"},
    "Song_of_Storms": {"name": "Chant des tempêtes", "notes": ["A", "Down", "Up", "A", "Down", "Up"], "type": "event", "effect": "Invoquer pluie et orages, vider le puits de Cocorico"},
    "Minuet_of_Forest": {"name": "Menuet de la forêt", "notes": ["A", "Up", "Left", "Right", "Left", "Right"], "type": "warp", "warp_target": "prado", "location": "Clairière du Bois Sacré"},
    "Bolero_of_Fire": {"name": "Boléro du feu", "notes": ["Down", "A", "Down", "A", "Right", "Down", "Right", "Down"], "type": "warp", "warp_target": "crater", "location": "Cratère du Mont du Péril"},
    "Serenade_of_Water": {"name": "Sérénade de l'eau", "notes": ["A", "Down", "Right", "Right", "Left"], "type": "warp", "warp_target": "lago", "location": "Lac Hylia"},
    "Nocturne_of_Shadow": {"name": "Nocturne de l'ombre", "notes": ["Left", "Right", "Right", "A", "Left", "Right", "Down"], "type": "warp", "warp_target": "cementerio", "location": "Cimetière de Cocorico"},
    "Requiem_of_Spirit": {"name": "Requiem de l'esprit", "notes": ["A", "Down", "A", "Right", "Down", "A"], "type": "warp", "warp_target": "coloso", "location": "Colosse du désert"},
    "Prelude_of_Light": {"name": "Prélude de la lumière", "notes": ["Up", "Right", "Up", "Right", "Left", "Up"], "type": "warp", "warp_target": "ciudadela", "location": "Temple du Temps"}
}

# ==============================================================================
# 4. QUEST ITEMS: SPIRITUAL STONES & SAGE MEDALLIONS
# ==============================================================================
QUEST_ITEMS_CATALOG = {
    "Stones": {
        "Kokiri_Emerald": {"name": "Émeraude Kokiri", "element": "Forêt", "guardian": "Arbre Mojo", "pedestal": "left"},
        "Goron_Ruby": {"name": "Rubis Goron", "element": "Feu", "guardian": "Roi Darunia", "pedestal": "center"},
        "Zora_Sapphire": {"name": "Saphir Zora", "element": "Eau", "guardian": "Princesse Ruto", "pedestal": "right"}
    },
    "Medallions": {
        "Light_Medallion": {"name": "Médaillon de la Lumière", "sage": "Rauru", "temple": "Temple de la Lumière", "color": "#ffe600"},
        "Forest_Medallion": {"name": "Médaillon de la Forêt", "sage": "Saria", "temple": "Temple de la Forêt", "color": "#00ff66"},
        "Fire_Medallion": {"name": "Médaillon du Feu", "sage": "Darunia", "temple": "Temple du Feu", "color": "#ff3300"},
        "Water_Medallion": {"name": "Médaillon de l'Eau", "sage": "Ruto", "temple": "Temple de l'Eau", "color": "#0099ff"},
        "Shadow_Medallion": {"name": "Médaillon de l'Ombre", "sage": "Impa", "temple": "Temple de l'Ombre", "color": "#aa00ff"},
        "Spirit_Medallion": {"name": "Médaillon de l'Esprit", "sage": "Nabooru", "temple": "Temple de l'Esprit", "color": "#ff9900"}
    }
}

# ==============================================================================
# 5. MASTER CELESTIAL CLOCK & DAY-NIGHT STATE ENGINE
# ==============================================================================
OOT_TIME_ENGINE_CONSTANTS = {
    "engine_rates": {
        "total_units_per_day": 65536,
        "seconds_per_day": 86400,
        "raw_ticks_per_second": 9.85,
        "real_seconds_per_game_minute": 45.5,
        "real_minutes_per_game_day": 18.2
    },
    "canonical_song_events": [
        {
            "id": "suns_song_dawn",
            "name": "Chant du soleil (Aube)",
            "raw_min": 0x47A0,
            "raw_max": 0x4880,
            "canonical_hex": 0x4800,
            "hour": 6,
            "minute": 45,
            "phase": "dawn",
            "icon": "🌅",
            "label": "Aube (Chant du soleil)",
            "ambient_color": "linear-gradient(135deg, rgba(255, 130, 45, 0.30) 0%, rgba(255, 75, 110, 0.22) 50%, rgba(35, 15, 65, 0.38) 100%)",
            "filter": "sepia(0.35) saturate(1.35) hue-rotate(-15deg) brightness(1.02)"
        },
        {
            "id": "suns_song_night",
            "name": "Chant du soleil (Nuit)",
            "raw_min": 0xD900,
            "raw_max": 0xD990,
            "canonical_hex": 0xD940,
            "hour": 20,
            "minute": 22,
            "phase": "night",
            "icon": "🌙",
            "label": "Nuit (Chant du soleil)",
            "ambient_color": "radial-gradient(circle at 50% 35%, rgba(15, 30, 80, 0.45) 0%, rgba(5, 10, 25, 0.7) 65%, rgba(2, 3, 10, 0.88) 100%)",
            "filter": "hue-rotate(190deg) saturate(1.15) brightness(0.78) contrast(1.15)"
        }
    ],
    "day_phases": [
        {
            "phase": "dawn",
            "hour_min": 5,
            "hour_max": 7,
            "icon": "🌅",
            "label": "Aube (Point du jour)",
            "ambient_color": "linear-gradient(135deg, rgba(255, 130, 45, 0.30) 0%, rgba(255, 75, 110, 0.22) 50%, rgba(35, 15, 65, 0.38) 100%)",
            "filter": "sepia(0.35) saturate(1.35) hue-rotate(-15deg) brightness(1.02)"
        },
        {
            "phase": "day",
            "hour_min": 7,
            "hour_max": 11,
            "icon": "☀️",
            "label": "Jour (Matin)",
            "ambient_color": "rgba(255, 240, 180, 0.08)",
            "filter": "none"
        },
        {
            "phase": "day",
            "hour_min": 11,
            "hour_max": 17,
            "icon": "☀️",
            "label": "Plein jour",
            "ambient_color": "transparent",
            "filter": "none"
        },
        {
            "phase": "dusk",
            "hour_min": 17,
            "hour_max": 20,
            "icon": "🌆",
            "label": "Crépuscule (Coucher de soleil)",
            "ambient_color": "linear-gradient(135deg, rgba(255, 110, 30, 0.28) 0%, rgba(180, 40, 80, 0.2) 50%, rgba(15, 10, 40, 0.4) 100%)",
            "filter": "sepia(0.35) saturate(1.35) hue-rotate(-25deg)"
        },
        {
            "phase": "night",
            "hour_min": 20,
            "hour_max": 24,
            "icon": "🌙",
            "label": "Nuit (Obscurité)",
            "ambient_color": "radial-gradient(circle at 50% 35%, rgba(15, 30, 80, 0.45) 0%, rgba(5, 10, 25, 0.7) 65%, rgba(2, 3, 10, 0.88) 100%)",
            "filter": "hue-rotate(190deg) saturate(1.15) brightness(0.78) contrast(1.15)"
        },
        {
            "phase": "night",
            "hour_min": 0,
            "hour_max": 5,
            "icon": "🌙",
            "label": "Petit matin (Nuit)",
            "ambient_color": "radial-gradient(circle at 50% 35%, rgba(15, 30, 80, 0.45) 0%, rgba(5, 10, 25, 0.7) 65%, rgba(2, 3, 10, 0.88) 100%)",
            "filter": "hue-rotate(190deg) saturate(1.15) brightness(0.78) contrast(1.15)"
        }
    ]
}

def export_canonical_json():
    """Generates static/canonical_game_db.json consolidating all modules"""
    # Load Places
    places_path = os.path.join(STATIC_DIR, "places_data.json")
    places_data = []
    if os.path.exists(places_path):
        with open(places_path, "r", encoding="utf-8") as f:
            places_data = json.load(f)

    # Load Transforms
    transforms_path = os.path.join(STATIC_DIR, "map_transforms.json")
    transforms_data = {}
    if os.path.exists(transforms_path):
        with open(transforms_path, "r", encoding="utf-8") as f:
            transforms_data = json.load(f)

    # Load Collectibles
    collectibles_path = os.path.join(STATIC_DIR, "nintenduo_content.json")
    collectibles_items = []
    collectibles_categories = []
    if os.path.exists(collectibles_path):
        with open(collectibles_path, "r", encoding="utf-8") as f:
            n_raw = json.load(f)
            collectibles_items = n_raw.get("items", [])
            collectibles_categories = n_raw.get("categories", [])

    full_db = {
        "metadata": {
            "title": "Zelda Notes Canonical Database",
            "game": "The Legend of Zelda: Ocarina of Time (NX2navi / Recomp)",
            "version": "1.0.0",
            "architecture": "Single Source of Truth / Contract-Driven Lookup Engine"
        },
        "items": ITEMS_CATALOG,
        "upgrades": UPGRADES_CATALOG,
        "songs": SONGS_CATALOG,
        "quest_items": QUEST_ITEMS_CATALOG,
        "time_engine": OOT_TIME_ENGINE_CONSTANTS,
        "places": places_data,
        "map_transforms": transforms_data,
        "collectibles": {
            "total_count": len(collectibles_items),
            "categories": collectibles_categories,
            "items": collectibles_items
        }
    }

    out_file = os.path.join(STATIC_DIR, "canonical_game_db.json")
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(full_db, f, indent=2, ensure_ascii=False)
    
    print(f"✅ Canonical database exported successfully to {out_file}")
    print(f"   • Total Items in Catalog: {len(ITEMS_CATALOG)}")
    print(f"   • Total Collectibles: {len(collectibles_items)}")
    print(f"   • Total Places: {len(places_data)}")
    print(f"   • Total Songs: {len(SONGS_CATALOG)}")
    return full_db

if __name__ == "__main__":
    export_canonical_json()
