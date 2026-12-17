# Zelda Notes — fork Linux + français

Fork de [LFR-SnowBall/zelda-notes](https://github.com/LFR-SnowBall/zelda-notes) (licence MIT) pour jouer à *Ocarina of Time*
(portage PC « Hookshot ») **sous Linux, en français, avec une position exacte sur la carte**.

## Démarrage rapide (Linux)

**Il te faut** : Linux, le jeu **Hookshot** déjà installé, et `python3` (aucun autre paquet à installer).

```sh
git clone https://github.com/WixazZ/zelda-notes.git
cd zelda-notes
./play
```

C'est tout. `./play` :
1. démarre l'application et ouvre la page **http://127.0.0.1:8080** dans ton navigateur ;
2. lance **Hookshot** avec le bridge qui permet de suivre Link en direct ;
3. arrête l'application quand tu quittes le jeu.

**Bon à savoir**
- **Lance toujours le jeu avec `./play`**, pas depuis ton raccourci habituel : sinon la carte et les objets marchent, mais le pin de Link en direct ne bouge pas.
- Le dossier du jeu est trouvé tout seul (`~/Games/Hookshot`, `~/Hookshot`…). Sinon, donne-le une fois : `./play /chemin/vers/Hookshot` (il est retenu ensuite).
- **N'utilise pas `sudo`** : l'app ne retrouverait ni tes sauvegardes ni le bridge (le script refuse de tourner en root).
- Les objets se cochent **en direct, dès que tu les prends** (pas besoin de sauvegarder) quand le jeu est lancé par `./play` ; sinon, à chaque sauvegarde.
- À chaque ouverture de l'app, un **scan complet de la sauvegarde** coche ce qui est fait et décoche ce qui ne l'est pas, puis affiche le bilan lieu par lieu (bouton **🔍 Scan** ou touche **S** pour le relancer ; il se relance seul quand une autre sauvegarde est chargée). Les objets que la sauvegarde ne sait pas vérifier gardent ta coche manuelle.
- Pas de navigateur qui s'ouvre ? Ouvre http://127.0.0.1:8080 à la main, ou lance `ZN_NO_BROWSER=1 ./play` pour désactiver l'ouverture automatique.

**Un souci ?**

| Message / symptôme | Solution |
|---|---|
| « Hookshot tourne déjà » | Sauvegarde, ferme le jeu, relance `./play` (un jeu déjà ouvert n'a pas le bridge) |
| « le port 8080 est pris » | Ferme le programme qui l'utilise (ou un ancien Zelda Notes), puis relance |
| « dossier du jeu introuvable » | `./play /chemin/vers/Hookshot` (le dossier qui contient `bin/hookshot`) |
| Pas de pin de Link | Le jeu n'a pas été lancé par `./play` ; ferme-le et relance |
| L'app ne démarre pas | Regarde `~/.cache/zelda-notes/server.log` |

## Pourquoi ce fork ?

| | Version d'origine | Ce fork |
|---|---|---|
| **Plateforme** | Windows (`.exe`) | **Linux / GNOME** : suivi en direct via le *control bridge* de Hookshot (`live_tracker_linux.py`), lecture mémoire **en lecture seule**, rien n'est jamais écrit dans le jeu ni dans les sauvegardes |
| **Langue** | Anglais / espagnol | **Interface et textes traduits en français** (étages : RDC, Étage 1…, Sous-sol 1…) |
| **Position de Link** | Calibrée à la main, souvent décalée | **Cartes calées sur les propres caméras de capture du jeu** (`Game/MapCaptureInfo`) : la texture du jeu suit `tex = 1000 + (x-cx)·1920/H`, et chaque dessin du guide est recalé automatiquement dessus. 48 étages/cartes recalculés ; sur les marqueurs de contrôle l'écart médian passe de 10–40 % à 1–2 % de la carte |
| **Validation des objets** | Manuelle | **Automatique, exacte et en direct** : lue dans la mémoire du jeu (lecture seule) dès que l'objet est pris, sans sauvegarder. Chaque Skulltula d'or, quart de cœur et réceptacle est relié à son propre acteur du jeu (pas de devinette par position ou par compteur) ; aussi les Grandes Fées et tous les coffres (ouverts ou fermés). Scan complet de la sauvegarde à chaque ouverture de l'app. Le pin de ces objets est placé à la position exacte du jeu. Le slot réellement chargé est reconnu tout seul |
| **Coffres** | Absents | **~137 coffres placés** à partir de l'index du jeu, avec leur contenu ; ouvert/fermé quand le jeu l'expose, « état inconnu » sinon |
| **Maps enfant / adulte** | Une seule carte | La carte enfant ou adulte est choisie d'après la scène en cours |

### Lancer

**Une seule commande : `./play`** — elle démarre l'app, ouvre http://127.0.0.1:8080, puis lance Hookshot avec son bridge de
contrôle (`HOS_CONTROL` + `HOS_CONTROL_MEM=ro`, lecture seule). Quand tu quittes le jeu, l'app qu'elle a lancée s'arrête.
Le dossier du jeu est cherché automatiquement (`~/Games/Hookshot`, `~/Hookshot`…) ou donné une fois : `./play /chemin/Hookshot`
(il est retenu). Pas de `sudo` : lancé en root, le script refuse. Le jeu doit être lancé **par ce script** pour avoir le suivi
en direct ; lancé autrement, l'app marche mais sans position en direct. (`./play-connected` et `./zelda-notes` font chacun la moitié.)

Les sauvegardes sont détectées dans `~/.local/share/hookshot/save`. Au premier lancement, l'app cherche Link dans la mémoire
du jeu (jusqu'à ~1 min en arrière-plan) puis retient l'endroit (`~/.cache/zelda-notes/player.json`). L'inventaire et la
progression viennent des sauvegardes, pas de la mémoire. Le serveur n'écoute qu'en local ; `ZN_HOST=0.0.0.0` ouvre l'accès au réseau.

### Limites connues (à lire honnêtement)

- En direct seulement si le jeu est lancé par `./play` (sinon : à la sauvegarde). Les récompenses de personnages et de mini-jeux (Skull Kid, chien perdu, jarre Goron, Dampé, grenouilles, pêche, tir à cheval, bowling…) sont lues dans les drapeaux nommés du jeu ; le Ranch Lon Lon, qui fait partie de la scène de la Plaine, et les salles à l'écart de la carte (tombes, salles des boss) sont aussi suivis. Restent à cocher à la main : le Lac Hylia (absent de l'index du jeu), le coffre au trésor du marché, la plongée du laboratoire, la récompense des 50 Skulltulas et quelques Skulltulas (Forêt Perdue, Lac, Désert).
- L'état ouvert/fermé de la plupart des coffres n'est pas encore lisible dans la sauvegarde (état « inconnu »).
- Quelques cartes gardent un calage manuel (Jabu-Jabu, Dodongo 1F, Puits S1, Temple de l'Ombre S1/S3, Château de Ganon adulte) ;
  le Gerudo Training Ground n'a pas de carte et le Château de Ganon n'est pas découpé par étage.
- Les données de carte viennent de **ta propre copie du jeu** (index construit par `zelda-notes-pc`) ; aucun fichier du jeu n'est fourni ici.
- Projet de fan, non affilié à Nintendo.

Merci à LFR-SnowBall pour l'application d'origine, dont la documentation en anglais suit.

---

# 🗡️ Zelda Notes — Purah Pad Companion OS

[![Release](https://img.shields.io/github/v/release/LFR-SnowBall/zelda-notes?color=00e5ff&style=for-the-badge)](https://github.com/LFR-SnowBall/zelda-notes/releases/latest)
[![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20Linux%20%7C%20Steam%20Deck-7928CA?style=for-the-badge)]()
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-Standard%20Library%20Only-success?style=for-the-badge)]()
[![License](https://img.shields.io/badge/License-MIT-blue?style=for-the-badge)]()

**Real-time interactive multi-level map, live RAM telemetry beacon, and exploration companion for the PC native port of *The Legend of Zelda: Ocarina of Time* (`NX2navi` / `ocarina.exe`).**

Inspired by the Sheikah Purah Pad and high-fidelity cartographic atlases, running **100% locally, lightweight, and zero-install** without external package managers (`pip`) or invasive background drivers.

---

## ⚡ Quick Download & Start (Zero-Install)

No development tools, Python installations, or environment variables are required. Everything is self-contained.

[<img src="https://img.shields.io/badge/DOWNLOAD-ZeldaNotes.exe%20(13%20KB)-00e5ff?style=for-the-badge&logo=windows&logoColor=000000" alt="Download Standalone EXE" height="42">](https://github.com/LFR-SnowBall/zelda-notes/releases/download/v1.0.0/ZeldaNotes.exe)
&nbsp;&nbsp;
[<img src="https://img.shields.io/badge/DOWNLOAD-Full%20Offline%20Zip%20(12%20MB)-7928CA?style=for-the-badge&logo=zip&logoColor=ffffff" alt="Download Full Offline Zip" height="42">](https://github.com/LFR-SnowBall/zelda-notes/releases/download/v1.0.0/ZeldaNotes-v1.0.0-windows.zip)

### How to Run:
- **Option A (Instant 1-Click EXE):**
  1. Download [**`ZeldaNotes.exe`**](https://github.com/LFR-SnowBall/zelda-notes/releases/download/v1.0.0/ZeldaNotes.exe) (13 KB).
  2. Double-click it. It will automatically initialize everything and launch the companion window right away.
- **Option B (Full Pre-Packaged Offline Zip):**
  1. Download [**`ZeldaNotes-v1.0.0-windows.zip`**](https://github.com/LFR-SnowBall/zelda-notes/releases/download/v1.0.0/ZeldaNotes-v1.0.0-windows.zip) (12 MB).
  2. Extract anywhere and double-click `ZeldaNotes.exe`.
- **Option C (Linux / Steam Deck):**
  ```bash
  git clone https://github.com/LFR-SnowBall/zelda-notes.git
  cd zelda-notes
  python3 server.py
  ```
3. **Enjoy:**
   - **Main Purah Pad Dashboard:** [http://localhost:8080](http://localhost:8080)
   - **Popout Radar / Second Monitor:** [http://localhost:8080/popout](http://localhost:8080/popout)
   - **Mobile / Tablet (Same Wi-Fi):** Click the **`[ 📱 Mobile ]`** button in the header or scan the instant on-screen QR code from your smartphone.

---

## 🧭 Key Features & Exploration Design

### 👑 Age-Adaptive Anti-Spoiler Engine (Child Link vs Adult Link)
- **Live Era Context Detection:** Reads whether you are currently playing as Child Link or Adult Link from save telemetry (`caption.sav` / `progress.sav`).
- **Temporal Collectible Filtering:** If playing as Child Link, the map and checklist **ONLY display pins and secrets reachable as a child**, hiding endgame items that require adult equipment (such as Hookshot or Megaton Hammer) to prevent spoilers and wasted exploration.
- **Dynamic Era Floor Switching:** Automatically swaps regional layouts when switching eras (e.g., liquid Zora's Fountain vs frozen winter ice, Kakariko Village, and Castle Town).
- **Manual Era Override:** Toggle between `[ 🧒 Child Only ]`, `[ 🗡️ Adult Only ]`, or `[ 🌐 View Both ]` at any time with active in-game indicator badges.

### ⚡ 10 Hz Live RAM Telemetry Tracking (20 µs Latency)
- **Real-Time GPS Player Beacon:** Direct memory reading from `ocarina.exe` using native Win32 `ReadProcessMemory`.
- **Instant 3D Dungeon Detection:** Instantly detects when entering a dungeon or interior room by 3D actor coordinates without waiting for a save file write.
- **Continuous Elevation-Based Floor Snapping:** Dynamically switches between floor maps (`1F`, `2F`, `B1`, etc.) based on Link's vertical $Y$ altitude in memory.
- **Smooth Visual Sliding:** Link's directional Sheikah beacon glides fluidly across vector maps with CSS transforms at 60 FPS.

### 🗺️ High-Fidelity Multi-Level Vector Maps (SVG)
- **32 Hand-Curated Dungeon & Zone Blueprints:** Extracted and decompressed directly from the official game scene files (`.bcett.byml.zs`) with affine projection matrix calibration (`map_transforms.json`).
- **Fluid Infinite Zoom & Panning:** Smooth scaling from `0.6x` to `4.0x` (400%) using mouse wheel, on-screen controls, or touchscreen pinch gestures. Being pure SVG vectors, blueprints remain tack-sharp at any zoom level.
- **Multi-Monitor Popout Mode:** Open [http://localhost:8080/popout](http://localhost:8080/popout) on a second screen or tablet with bidirectional real-time synchronization.

### 📱 Smartphone & Tablet Second-Screen (Auto LAN IP + QR Code)
- Tap the **`[ 📱 Mobile ]`** button in the header to open a connection modal:
  - Generates an on-screen **QR code** for instant scanning with your phone's camera.
  - Displays your PC's local Wi-Fi IP address with one-click **Copy URL** buttons.
  - Supports both the full Purah Pad companion and the dedicated mini-radar popout view.

### 📦 100% Self-Contained Canonical Database
- **184 Official Collectibles Mapped:**
  - **100 Gold Skulltulas** (with era, night-time conditions, and required equipment tags).
  - **36 Pieces of Heart** (for all 9 additional Heart Containers).
  - **48 Great Fairies, Songs, and Key Upgrades.**
- **Interactive Checklists with Gossip Stone Hints:** Reveal subtle Sheikah riddle hints only when requested.
- **Automatic Save Detection:** Automatically discovers default save paths for `NX2navi` at:
  `%LOCALAPPDATA%\Programs\NX2navi\game\profile\save`
  *(Custom save folders can also be configured directly from the web UI via the `[ ⚙️ Save File ]` button).*

---

## 🛠️ Tech Stack & Architecture

- **Desktop Launcher:** Native C# Win32 executable (`ZeldaNotes.exe`, 12 KB) compiled with .NET Framework 4.8 `csc.exe`. Includes system tray icon, window management (`--app` Chromium frame), and embedded runtime bootstrapping.
- **Backend Server:** Python 3.11 lightweight HTTP daemon (`server.py`) using strictly standard libraries (`http.server`, `ctypes`, `socket`, `json`, `struct`). Zero `pip` packages required.
- **Frontend OS:** Pure modern JavaScript (ES6+), CSS Grid/Flexbox, Sheikah tech aesthetics, and standalone SVG vector map stages.

---

## 💻 Building from Source

If you prefer to compile or run from source:

```bash
# Clone the repository
git clone https://github.com/LFR-SnowBall/zelda-notes.git
cd zelda-notes

# Compile native launcher (Windows)
C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe /target:winexe /r:System.Windows.Forms.dll /r:System.Drawing.dll /r:System.IO.Compression.FileSystem.dll /out:ZeldaNotes.exe ZeldaNotes.cs

# Run server directly
python server.py
```

---

## 📜 Disclaimer & License

This project is an open-source fan-made exploration tool and is not affiliated with, endorsed by, or associated with Nintendo. *The Legend of Zelda* and all associated assets are trademarks and copyright of Nintendo.

Licensed under the **MIT License**.
