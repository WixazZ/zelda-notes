"""Linux stand-in for live_tracker.py.

The Windows tracker reads ocarina.exe's memory with ReadProcessMemory, which does not exist on Linux (and Hookshot's
control bridge gives the map name and age, not Link's coordinates). So on Linux the map follows the save files only
and the live tracker always reports offline.
"""


class OfflineTracker:
    def read_live_progress(self):
        return None

    def read_live_coords(self):
        return {"online": False, "reason": "live tracker unavailable on this OS (Windows-only)"}


_instance = OfflineTracker()


def get_tracker():
    return _instance
