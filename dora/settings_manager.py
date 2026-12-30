"""Settings persistence, validation, dirty-tracking, apply/cancel/reset."""
from __future__ import annotations

import copy
from pathlib import Path
from typing import Any, Dict

from dora import settings
from dora.keybinding_manager import KeybindingManager
from dora.save_system import atomic_write_json, safe_load_json

DEFAULT_SETTINGS: Dict[str, Any] = {
    "graphics": {
        "mode": "retro8",
        "player_model": "dora",
        "mc_skin": "dora_mc",
        "mc_overlay": True,
        "mc_arm_model": "auto",
        "crt": False,
        "scanline_intensity": 45,
        "pixel_perfect": True,
        "particles": True,
        "screen_shake": True,
        "flicker": False,
    },
    "audio": {
        "master": 75,
        "music": 60,
        "sfx": 80,
        "mute": False,
        "bg_music": True,
        "env_sounds": True,
        "fox_sounds": True,
        "ui_sounds": True,
    },
    "gameplay": {
        "difficulty": "normal",
        "game_speed": "normal",
        "auto_pause": True,
        "show_fps": False,
        "show_distance": True,
        "show_fox_meter": True,
        "tutorial_hints": True,
    },
    "display": {
        "fullscreen": False,
        "resolution": [settings.DEFAULT_WINDOW_WIDTH, settings.DEFAULT_WINDOW_HEIGHT],
        "fps_limit": 60,
        "brightness": 100,
        "ui_scale": 1.0,
        "pixel_perfect": True,
    },
    "accessibility": {
        "reduced_motion": False,
        "high_contrast": False,
        "large_text": False,
        "disable_shake": False,
        "visual_sound_indicators": False,
    },
}


def _merge_defaults(raw: Dict[str, Any] | None) -> Dict[str, Any]:
    result = copy.deepcopy(DEFAULT_SETTINGS)
    if not isinstance(raw, dict):
        return result
    for section, defaults in DEFAULT_SETTINGS.items():
        incoming = raw.get(section)
        if not isinstance(incoming, dict):
            continue
        for key, def_val in defaults.items():
            if key not in incoming:
                continue
            val = incoming[key]
            if isinstance(def_val, bool):
                result[section][key] = bool(val)
            elif isinstance(def_val, int):
                try:
                    result[section][key] = int(val)
                except (TypeError, ValueError):
                    pass
            elif isinstance(def_val, float):
                try:
                    result[section][key] = float(val)
                except (TypeError, ValueError):
                    pass
            elif isinstance(def_val, list) and len(def_val) == 2:
                if isinstance(val, list) and len(val) == 2:
                    try:
                        result[section][key] = [max(320, int(val[0])), max(180, int(val[1]))]
                    except (TypeError, ValueError):
                        pass
            elif isinstance(def_val, str):
                result[section][key] = str(val)

    # Validate enums and ranges
    if result["graphics"]["mode"] not in ("retro8", "classic16", "modern"):
        result["graphics"]["mode"] = "retro8"
    if result["graphics"]["player_model"] not in ("dora", "minecraft"):
        result["graphics"]["player_model"] = "dora"
    if not str(result["graphics"]["mc_skin"]).strip():
        result["graphics"]["mc_skin"] = "dora_mc"
    if result["graphics"]["mc_arm_model"] not in ("auto", "classic", "slim"):
        result["graphics"]["mc_arm_model"] = "auto"
    if result["gameplay"]["difficulty"] not in settings.DIFFICULTIES:
        result["gameplay"]["difficulty"] = "normal"
    if result["gameplay"]["game_speed"] not in settings.GAME_SPEEDS:
        result["gameplay"]["game_speed"] = "normal"
    if result["display"]["fps_limit"] not in (30, 60, 120, 0):
        result["display"]["fps_limit"] = 60
    if result["display"]["ui_scale"] not in (1.0, 1.5, 2.0):
        result["display"]["ui_scale"] = 1.0
    for k in ("master", "music", "sfx"):
        result["audio"][k] = max(0, min(100, result["audio"][k]))
    result["graphics"]["scanline_intensity"] = max(0, min(100, result["graphics"]["scanline_intensity"]))
    result["display"]["brightness"] = max(50, min(150, result["display"]["brightness"]))
    return result


class SettingsManager:
    """Manages settings.json with working-copy dirty tracking and keybindings."""

    def __init__(self, path: Path = settings.SETTINGS_PATH) -> None:
        self.path = Path(path)
        self.saved: Dict[str, Any] = copy.deepcopy(DEFAULT_SETTINGS)
        self.working: Dict[str, Any] = copy.deepcopy(DEFAULT_SETTINGS)
        self.saved_keybindings = KeybindingManager()
        self.working_keybindings = KeybindingManager()
        self.load()

    def load(self) -> None:
        raw = safe_load_json(self.path)
        if raw is None:
            self.saved = copy.deepcopy(DEFAULT_SETTINGS)
            self.saved_keybindings = KeybindingManager()
            self.working = copy.deepcopy(self.saved)
            self.working_keybindings = self.saved_keybindings.copy()
            self.save()
            return
        self.saved = _merge_defaults(raw)
        kb_data = raw.get("keybindings") if isinstance(raw.get("keybindings"), dict) else None
        self.saved_keybindings = KeybindingManager(kb_data)
        self.working = copy.deepcopy(self.saved)
        self.working_keybindings = self.saved_keybindings.copy()

    def save(self) -> None:
        payload = copy.deepcopy(self.saved)
        payload["keybindings"] = self.saved_keybindings.to_dict()
        atomic_write_json(self.path, payload)

    def is_dirty(self) -> bool:
        return (
            self.working != self.saved
            or self.working_keybindings.to_dict() != self.saved_keybindings.to_dict()
        )

    def apply(self) -> None:
        """Persist working copy into saved settings and settings.json."""
        self.saved = copy.deepcopy(self.working)
        self.saved_keybindings = self.working_keybindings.copy()
        self.save()

    def cancel(self) -> None:
        """Discard unsaved edits."""
        self.working = copy.deepcopy(self.saved)
        self.working_keybindings = self.saved_keybindings.copy()

    def reset_defaults(self) -> None:
        """Restore settings defaults ONLY. Never touches save.json progression."""
        self.working = copy.deepcopy(DEFAULT_SETTINGS)
        self.working_keybindings = KeybindingManager()
        self.apply()

    def get(self, section: str, key: str) -> Any:
        return self.saved[section][key]

    def set_working(self, section: str, key: str, value: Any) -> None:
        self.working[section][key] = value
