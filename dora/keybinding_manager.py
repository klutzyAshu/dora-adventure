"""Input abstraction, layouts, rebinding, conflict detection, and hints."""
from __future__ import annotations

from typing import Dict, List, Optional, Tuple

import pygame

ACTIONS: Tuple[str, ...] = ("jump", "slide", "left", "right", "boost", "pause", "restart")
ACTION_LABELS: Dict[str, str] = {
    "jump": "Jump",
    "slide": "Slide",
    "left": "Lane Up (Left)",
    "right": "Lane Down (Right)",
    "boost": "Special Boost",
    "pause": "Pause",
    "restart": "Restart",
}

LAYOUTS: Dict[str, Dict[str, int]] = {
    "wasd": {
        "jump": pygame.K_w,
        "slide": pygame.K_s,
        "left": pygame.K_a,
        "right": pygame.K_d,
        "boost": pygame.K_e,
        "pause": pygame.K_ESCAPE,
        "restart": pygame.K_r,
    },
    "arrows": {
        "jump": pygame.K_UP,
        "slide": pygame.K_DOWN,
        "left": pygame.K_LEFT,
        "right": pygame.K_RIGHT,
        "boost": pygame.K_e,
        "pause": pygame.K_ESCAPE,
        "restart": pygame.K_r,
    },
}


class KeybindingManager:
    """Manages keybindings independently of gameplay classes."""

    def __init__(self, initial: Optional[Dict[str, object]] = None) -> None:
        self.layout: str = "wasd"
        self.bindings: Dict[str, int] = dict(LAYOUTS["wasd"])
        self._pressed: set[int] = set()
        self._just_pressed: set[int] = set()

        # Rebinding state
        self.listening_action: Optional[str] = None
        self.conflict_message: str = ""
        self.pending_conflict: Optional[Tuple[str, int, str]] = None  # (action, key, other_action)

        if initial:
            self.load_from_dict(initial)

    def load_from_dict(self, data: Dict[str, object]) -> None:
        layout = str(data.get("layout", "wasd")).lower()
        if layout not in LAYOUTS:
            layout = "wasd"
        self.layout = layout
        defaults = dict(LAYOUTS[layout])
        raw_bindings = data.get("bindings")
        if isinstance(raw_bindings, dict):
            loaded: Dict[str, int] = {}
            for action in ACTIONS:
                val = raw_bindings.get(action, defaults[action])
                try:
                    loaded[action] = int(val)
                except (TypeError, ValueError):
                    loaded[action] = defaults[action]
            # Validate uniqueness (fall back to layout defaults if corrupt duplicates exist)
            if len(set(loaded.values())) == len(ACTIONS):
                self.bindings = loaded
            else:
                self.bindings = defaults
        else:
            self.bindings = defaults

    def to_dict(self) -> Dict[str, object]:
        return {
            "layout": self.layout,
            "bindings": {action: int(self.bindings[action]) for action in ACTIONS},
        }

    def set_layout(self, layout: str) -> bool:
        layout = layout.lower()
        if layout not in LAYOUTS:
            return False
        self.layout = layout
        self.bindings = dict(LAYOUTS[layout])
        self.cancel_listening()
        return True

    def restore_defaults(self) -> None:
        self.layout = "wasd"
        self.bindings = dict(LAYOUTS["wasd"])
        self.cancel_listening()

    def get_key(self, action: str) -> int:
        return self.bindings[action]

    def get_key_name(self, action: str) -> str:
        key = self.bindings.get(action)
        if key is None:
            return "?"
        name = pygame.key.name(key)
        return name.upper() if len(name) == 1 else name.title()

    def get_hints(self) -> List[Tuple[str, str]]:
        return [(ACTION_LABELS[a], self.get_key_name(a)) for a in ACTIONS]

    def get_inline_hint(self) -> str:
        return (
            f"Jump:{self.get_key_name('jump')} "
            f"Slide:{self.get_key_name('slide')} "
            f"Lanes:{self.get_key_name('left')}/{self.get_key_name('right')} "
            f"Boost:{self.get_key_name('boost')} "
            f"Pause:{self.get_key_name('pause')}"
        )

    # --- Frame input tracking ---
    def begin_frame(self) -> None:
        self._just_pressed.clear()

    def handle_event(self, event: pygame.event.Event) -> Optional[str]:
        """Feed pygame key events; returns status string if listening."""
        if event.type == pygame.KEYDOWN:
            if self.listening_action is not None:
                return self._handle_rebind_key(event.key)
            if event.key not in self._pressed:
                self._just_pressed.add(event.key)
            self._pressed.add(event.key)
        elif event.type == pygame.KEYUP:
            self._pressed.discard(event.key)
        return None

    def clear_state(self) -> None:
        self._pressed.clear()
        self._just_pressed.clear()

    def is_pressed(self, action: str) -> bool:
        key = self.bindings.get(action)
        return key in self._pressed if key is not None else False

    def is_just_pressed(self, action: str) -> bool:
        key = self.bindings.get(action)
        return key in self._just_pressed if key is not None else False

    # --- Rebinding & conflict detection ---
    def start_listening(self, action: str) -> None:
        if action not in ACTIONS:
            return
        self.listening_action = action
        self.conflict_message = ""
        self.pending_conflict = None

    def cancel_listening(self) -> None:
        self.listening_action = None
        self.conflict_message = ""
        self.pending_conflict = None

    def _find_conflict(self, action: str, key: int) -> Optional[str]:
        for other, bound_key in self.bindings.items():
            if other != action and bound_key == key:
                return other
        return None

    def attempt_bind(self, action: str, key: int) -> Tuple[bool, str]:
        """Try to bind `action` to `key`. Never silently overwrites another action."""
        if action not in ACTIONS:
            return False, "Unknown action."
        other = self._find_conflict(action, key)
        if other is not None:
            key_name = pygame.key.name(key).upper()
            if action == "pause":
                msg = f"Cannot bind Pause: {key_name} is already used by {ACTION_LABELS[other]}."
                self.conflict_message = msg
                self.pending_conflict = None
                return False, msg
            msg = f"{key_name} is already bound to {ACTION_LABELS[other]}. Choose Swap or Cancel."
            self.conflict_message = msg
            self.pending_conflict = (action, key, other)
            return False, msg
        self.bindings[action] = int(key)
        self.conflict_message = ""
        self.pending_conflict = None
        self.listening_action = None
        return True, f"{ACTION_LABELS[action]} bound to {pygame.key.name(key).upper()}."

    def confirm_swap(self) -> Tuple[bool, str]:
        """Explicitly swap conflicting binding."""
        if self.pending_conflict is None:
            return False, "No conflict to swap."
        action, new_key, other = self.pending_conflict
        if action == "pause":
            self.pending_conflict = None
            return False, "Pause cannot swap onto an already-used key."
        old_key = self.bindings[action]
        self.bindings[action] = int(new_key)
        self.bindings[other] = int(old_key)
        self.conflict_message = ""
        self.pending_conflict = None
        self.listening_action = None
        return True, f"Swapped {ACTION_LABELS[action]} and {ACTION_LABELS[other]}."

    def _handle_rebind_key(self, key: int) -> str:
        if key == pygame.K_ESCAPE:
            self.cancel_listening()
            return "cancelled"
        action = self.listening_action
        assert action is not None
        ok, _msg = self.attempt_bind(action, key)
        if ok:
            return "bound"
        self.listening_action = None
        return "conflict"

    def copy(self) -> "KeybindingManager":
        clone = KeybindingManager(self.to_dict())
        return clone
