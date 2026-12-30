"""Procedural chiptune music, layered SFX, and ambient audio manager."""
from __future__ import annotations

import array
import io
import math
import random
import wave
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from dora import settings

SAMPLE_RATE = 22050


def _make_wav_bytes(samples: array.array) -> io.BytesIO:
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        wf.writeframes(samples.tobytes())
    buf.seek(0)
    return buf


def _sample_wave(p: float, wave_type: str) -> float:
    if wave_type == "square":
        return 1.0 if p < 0.48 else -1.0
    if wave_type == "pulse25":
        return 1.0 if p < 0.25 else -1.0
    if wave_type == "triangle":
        return 4.0 * abs(p - 0.5) - 1.0
    if wave_type == "saw":
        return 2.0 * p - 1.0
    if wave_type == "sine":
        return math.sin(p * math.tau)
    return random.uniform(-1.0, 1.0)


def _synth_sweep(f0: float, f1: float, dur: float, wave_type: str = "square", amp: float = 0.25) -> array.array:
    n = max(1, int(SAMPLE_RATE * dur))
    out = array.array("h")
    phase = 0.0
    for i in range(n):
        t = i / n
        freq = f0 + (f1 - f0) * t
        phase += freq / SAMPLE_RATE
        p = phase % 1.0
        attack = min(1.0, t * 24.0)
        env = attack * (1.0 - t)
        val = _sample_wave(p, wave_type)
        out.append(int(max(-1.0, min(1.0, val * env * amp)) * 32767))
    return out


def _synth_notes(notes: List[Tuple[float, float]], wave_type: str = "triangle", amp: float = 0.16) -> array.array:
    out = array.array("h")
    for freq, dur in notes:
        n = max(1, int(SAMPLE_RATE * dur))
        for i in range(n):
            t = i / n
            env = min(1.0, t * 18.0) * (1.0 - 0.65 * t)
            if freq <= 0.0:
                val = 0.0
            else:
                p = (i * freq / SAMPLE_RATE) % 1.0
                val = _sample_wave(p, wave_type)
            out.append(int(max(-1.0, min(1.0, val * env * amp)) * 32767))
    return out


def _concat(*chunks: array.array) -> array.array:
    out = array.array("h")
    for c in chunks:
        out.extend(c)
    return out


def _mix(*tracks: array.array) -> array.array:
    if not tracks:
        return array.array("h")
    n = max(len(t) for t in tracks)
    out = array.array("h")
    for i in range(n):
        total = 0
        for t in tracks:
            if i < len(t):
                total += t[i]
        out.append(max(-32767, min(32767, total)))
    return out


def _pad(samples: array.array, delay_sec: float) -> array.array:
    n = max(0, int(SAMPLE_RATE * delay_sec))
    out = array.array("h", [0] * n)
    out.extend(samples)
    return out


def _synth_kick(dur: float = 0.09, amp: float = 0.14) -> array.array:
    return _synth_sweep(135, 42, dur, "sine", amp)


def _synth_hat(dur: float = 0.035, amp: float = 0.05) -> array.array:
    return _synth_sweep(4200, 1800, dur, "noise", amp)


def _synth_perc_loop(step_dur: float, count: int) -> array.array:
    out = array.array("h")
    kick = _synth_kick(min(0.08, step_dur * 0.7), 0.11)
    hat = _synth_hat(min(0.035, step_dur * 0.4), 0.045)
    for i in range(count):
        n = max(1, int(SAMPLE_RATE * step_dur))
        chunk = array.array("h", [0] * n)
        hit = kick if i % 4 == 0 else (hat if i % 2 == 1 else None)
        if hit is not None:
            lim = min(n, len(hit))
            for j in range(lim):
                chunk[j] = hit[j]
        out.extend(chunk)
    return out


def _synth_growl(f0: float, f1: float, dur: float, amp: float = 0.22) -> array.array:
    n = max(1, int(SAMPLE_RATE * dur))
    out = array.array("h")
    p1 = 0.0
    p2 = 0.0
    for i in range(n):
        t = i / n
        wobble = math.sin(t * 26.0 * math.tau) * 14.0
        freq = f0 + (f1 - f0) * t + wobble
        p1 = (p1 + max(40.0, freq) / SAMPLE_RATE) % 1.0
        p2 = (p2 + max(40.0, freq * 1.04) / SAMPLE_RATE) % 1.0
        env = min(1.0, t * 14.0) * (1.0 - t * 0.9)
        val = 0.5 * _sample_wave(p1, "saw") + 0.35 * _sample_wave(p2, "square") + 0.15 * random.uniform(-1.0, 1.0)
        out.append(int(max(-1.0, min(1.0, val * env * amp)) * 32767))
    return out


# Backward-compatible melody dictionary (used by tests/test_save_system.py)
STAGE_MELODIES: Dict[str, Tuple[List[Tuple[float, float]], str]] = {
    "jungle": (
        [
            (262, 0.17), (330, 0.17), (392, 0.17), (330, 0.17),
            (294, 0.17), (349, 0.17), (440, 0.17), (392, 0.17),
            (330, 0.17), (392, 0.17), (523, 0.17), (392, 0.17),
            (349, 0.17), (330, 0.17), (294, 0.17), (262, 0.17),
        ],
        "triangle",
    ),
    "plains": (
        [
            (294, 0.15), (370, 0.15), (440, 0.15), (587, 0.15),
            (440, 0.15), (370, 0.15), (330, 0.15), (392, 0.15),
            (294, 0.15), (440, 0.15), (494, 0.15), (587, 0.15),
            (554, 0.15), (494, 0.15), (440, 0.15), (370, 0.15),
        ],
        "pulse25",
    ),
    "cherry": (
        [
            (392, 0.20), (440, 0.20), (523, 0.20), (440, 0.20),
            (349, 0.20), (392, 0.20), (494, 0.20), (392, 0.20),
            (523, 0.20), (587, 0.20), (659, 0.20), (523, 0.20),
            (494, 0.20), (440, 0.20), (392, 0.20), (330, 0.20),
        ],
        "triangle",
    ),
    "swamp": (
        [
            (165, 0.23), (196, 0.23), (175, 0.23), (147, 0.23),
            (165, 0.23), (131, 0.23), (147, 0.23), (123, 0.23),
            (165, 0.23), (208, 0.23), (196, 0.23), (165, 0.23),
            (147, 0.23), (131, 0.23), (110, 0.23), (123, 0.23),
        ],
        "square",
    ),
    "village": (
        [
            (247, 0.18), (294, 0.18), (330, 0.18), (294, 0.18),
            (220, 0.18), (262, 0.18), (294, 0.18), (247, 0.18),
            (330, 0.18), (392, 0.18), (440, 0.18), (392, 0.18),
            (330, 0.18), (294, 0.18), (262, 0.18), (220, 0.18),
        ],
        "triangle",
    ),
    "midnight": (
        [
            (196, 0.21), (247, 0.21), (294, 0.21), (233, 0.21),
            (175, 0.21), (220, 0.21), (262, 0.21), (196, 0.21),
            (233, 0.21), (294, 0.21), (349, 0.21), (294, 0.21),
            (262, 0.21), (233, 0.21), (220, 0.21), (175, 0.21),
        ],
        "triangle",
    ),
    "desert": (
        [
            (294, 0.18), (311, 0.18), (370, 0.18), (392, 0.18),
            (370, 0.18), (311, 0.18), (294, 0.18), (233, 0.18),
            (294, 0.18), (370, 0.18), (440, 0.18), (392, 0.18),
            (370, 0.18), (311, 0.18), (294, 0.18), (220, 0.18),
        ],
        "pulse25",
    ),
    "taiga": (
        [
            (330, 0.19), (392, 0.19), (440, 0.19), (392, 0.19),
            (294, 0.19), (349, 0.19), (392, 0.19), (330, 0.19),
            (262, 0.19), (330, 0.19), (392, 0.19), (349, 0.19),
            (330, 0.19), (294, 0.19), (262, 0.19), (220, 0.19),
        ],
        "triangle",
    ),
    "badlands": (
        [
            (220, 0.16), (262, 0.16), (330, 0.16), (294, 0.16),
            (262, 0.16), (220, 0.16), (196, 0.16), (220, 0.16),
            (262, 0.16), (330, 0.16), (392, 0.16), (330, 0.16),
            (294, 0.16), (262, 0.16), (247, 0.16), (220, 0.16),
        ],
        "pulse25",
    ),
    "savanna": (
        [
            (262, 0.17), (330, 0.17), (392, 0.17), (440, 0.17),
            (392, 0.17), (330, 0.17), (294, 0.17), (330, 0.17),
            (349, 0.17), (440, 0.17), (523, 0.17), (440, 0.17),
            (392, 0.17), (349, 0.17), (330, 0.17), (294, 0.17),
        ],
        "triangle",
    ),
    "nether": (
        [
            (147, 0.18), (156, 0.18), (196, 0.18), (156, 0.18),
            (147, 0.18), (131, 0.18), (110, 0.18), (131, 0.18),
            (147, 0.18), (175, 0.18), (220, 0.18), (196, 0.18),
            (175, 0.18), (156, 0.18), (147, 0.18), (110, 0.18),
        ],
        "saw",
    ),
    "lush_caves": (
        [
            (392, 0.21), (494, 0.21), (587, 0.21), (494, 0.21),
            (349, 0.21), (440, 0.21), (523, 0.21), (440, 0.21),
            (330, 0.21), (392, 0.21), (494, 0.21), (392, 0.21),
            (294, 0.21), (349, 0.21), (392, 0.21), (330, 0.21),
        ],
        "sine",
    ),
    "ice_spikes": (
        [
            (440, 0.19), (523, 0.19), (659, 0.19), (523, 0.19),
            (392, 0.19), (494, 0.19), (587, 0.19), (494, 0.19),
            (440, 0.19), (587, 0.19), (698, 0.19), (587, 0.19),
            (523, 0.19), (494, 0.19), (440, 0.19), (392, 0.19),
        ],
        "sine",
    ),
    "the_end": (
        [
            (196, 0.24), (233, 0.24), (185, 0.24), (147, 0.24),
            (196, 0.24), (247, 0.24), (233, 0.24), (175, 0.24),
            (220, 0.24), (277, 0.24), (233, 0.24), (196, 0.24),
            (185, 0.24), (147, 0.24), (131, 0.24), (147, 0.24),
        ],
        "triangle",
    ),
}

STAGE_BASSLINES: Dict[str, List[Tuple[float, float]]] = {
    "jungle": [(131, 0.34), (131, 0.34), (147, 0.34), (147, 0.34), (165, 0.34), (131, 0.34), (147, 0.34), (131, 0.34)],
    "plains": [(147, 0.30), (147, 0.30), (165, 0.30), (196, 0.30), (147, 0.30), (185, 0.30), (196, 0.30), (147, 0.30)],
    "cherry": [(196, 0.40), (165, 0.40), (175, 0.40), (196, 0.40), (262, 0.40), (220, 0.40), (196, 0.40), (165, 0.40)],
    "swamp": [(82, 0.46), (98, 0.46), (82, 0.46), (73, 0.46), (82, 0.46), (65, 0.46), (73, 0.46), (62, 0.46)],
    "village": [(123, 0.36), (147, 0.36), (110, 0.36), (123, 0.36), (165, 0.36), (196, 0.36), (165, 0.36), (110, 0.36)],
    "midnight": [(98, 0.42), (98, 0.42), (87, 0.42), (98, 0.42), (117, 0.42), (98, 0.42), (87, 0.42), (87, 0.42)],
    "desert": [(147, 0.36), (147, 0.36), (117, 0.36), (147, 0.36), (147, 0.36), (110, 0.36), (117, 0.36), (110, 0.36)],
    "taiga": [(110, 0.38), (131, 0.38), (147, 0.38), (131, 0.38), (98, 0.38), (110, 0.38), (131, 0.38), (110, 0.38)],
    "badlands": [(110, 0.32), (110, 0.32), (131, 0.32), (110, 0.32), (98, 0.32), (110, 0.32), (131, 0.32), (98, 0.32)],
    "savanna": [(131, 0.34), (165, 0.34), (147, 0.34), (165, 0.34), (175, 0.34), (165, 0.34), (147, 0.34), (131, 0.34)],
    "nether": [(73, 0.36), (73, 0.36), (78, 0.36), (73, 0.36), (65, 0.36), (55, 0.36), (65, 0.36), (55, 0.36)],
    "lush_caves": [(196, 0.42), (175, 0.42), (165, 0.42), (147, 0.42), (165, 0.42), (175, 0.42), (196, 0.42), (165, 0.42)],
    "ice_spikes": [(220, 0.38), (196, 0.38), (220, 0.38), (247, 0.38), (220, 0.38), (196, 0.38), (175, 0.38), (196, 0.38)],
    "the_end": [(98, 0.48), (92, 0.48), (73, 0.48), (92, 0.48), (98, 0.48), (87, 0.48), (73, 0.48), (65, 0.48)],
}


def _synth_music(stage_id: str) -> array.array:
    melody, wtype = STAGE_MELODIES.get(stage_id, STAGE_MELODIES["jungle"])
    bass = STAGE_BASSLINES.get(stage_id, STAGE_BASSLINES["jungle"])
    step_dur = melody[0][1] if melody else 0.18
    lead = _synth_notes(melody, wtype, 0.11)
    bass_trk = _synth_notes(bass, "triangle", 0.10)
    perc = _synth_perc_loop(step_dur, len(melody))
    return _mix(lead, bass_trk, perc)


class AudioManager:
    """Handles mixer init safely, procedural SFX/music/ambience, volumes, and mute."""

    def __init__(self, assets_dir: Path = settings.ASSETS_DIR) -> None:
        self.assets_dir = Path(assets_dir)
        self.available: bool = False
        self.status_message: str = "Audio unavailable"
        self.master: float = 0.75
        self.music_vol: float = 0.60
        self.sfx_vol: float = 0.80
        self.muted: bool = False
        self.bg_music_enabled: bool = True
        self.env_sounds_enabled: bool = True
        self.fox_sounds_enabled: bool = True
        self.ui_sounds_enabled: bool = True

        self._mixer = None
        self._sfx: Dict[str, object] = {}
        self._music: Dict[str, object] = {}
        self._music_channel = None
        self._current_music_id: Optional[str] = None
        self.last_visual_indicator: str = ""
        self.indicator_timer: float = 0.0

        self._init_mixer()

    def _init_mixer(self) -> None:
        try:
            import pygame.mixer as pg_mixer

            if not pg_mixer.get_init():
                pg_mixer.init(frequency=SAMPLE_RATE, size=-16, channels=1, buffer=512)
            self._mixer = pg_mixer
            self._music_channel = pg_mixer.Channel(0)
            self.available = True
            self.status_message = "Ready"
            self._build_procedural_sfx()
        except Exception:
            self.available = False
            self.status_message = "Audio unavailable"

    def _load_sound_file(self, rel_path: str):
        full = self.assets_dir / rel_path
        if not full.is_file() or self._mixer is None:
            return None
        try:
            return self._mixer.Sound(str(full))
        except Exception:
            return None

    def _build_procedural_sfx(self) -> None:
        if not self.available or self._mixer is None:
            return
        recipes = {
            # Core player SFX (layered for crisp, lively feel)
            "jump": lambda: _mix(
                _synth_sweep(240, 680, 0.14, "square", 0.14),
                _synth_sweep(360, 880, 0.11, "triangle", 0.12),
            ),
            "slide": lambda: _mix(
                _synth_sweep(520, 140, 0.18, "noise", 0.13),
                _synth_sweep(240, 110, 0.14, "triangle", 0.09),
            ),
            "land": lambda: _synth_sweep(130, 52, 0.08, "triangle", 0.13),
            "footstep": lambda: _synth_sweep(260, 110, 0.03, "noise", 0.055),
            "lane_switch": lambda: _synth_sweep(340, 520, 0.055, "triangle", 0.10),
            # Collectibles & feedback
            "coin": lambda: _mix(
                _synth_notes([(988, 0.055), (1319, 0.10)], "pulse25", 0.15),
                _pad(_synth_notes([(1976, 0.09)], "sine", 0.10), 0.055),
            ),
            "hit": lambda: _mix(
                _synth_sweep(240, 56, 0.25, "saw", 0.19),
                _synth_sweep(980, 180, 0.16, "noise", 0.14),
            ),
            "shield_break": lambda: _mix(
                _synth_notes([(1320, 0.04), (988, 0.04), (784, 0.06), (523, 0.09)], "triangle", 0.16),
                _synth_sweep(1800, 420, 0.16, "noise", 0.09),
            ),
            # Fox SFX
            "fox_growl": lambda: _synth_growl(135, 68, 0.34, 0.22),
            "fox_lunge": lambda: _mix(
                _synth_growl(240, 82, 0.28, 0.20),
                _synth_sweep(420, 160, 0.20, "saw", 0.12),
            ),
            # UI & transitions
            "ui_click": lambda: _synth_sweep(720, 520, 0.045, "square", 0.11),
            "menu_move": lambda: _synth_sweep(540, 620, 0.03, "triangle", 0.08),
            "stage_transition": lambda: _mix(
                _synth_notes([(330, 0.08), (440, 0.08), (554, 0.08), (659, 0.18)], "triangle", 0.18),
                _pad(_synth_notes([(880, 0.18)], "sine", 0.10), 0.24),
            ),
            "new_record": lambda: _synth_notes(
                [(523, 0.07), (659, 0.07), (784, 0.07), (1047, 0.20)], "pulse25", 0.16
            ),
            "game_over": lambda: _synth_notes(
                [(392, 0.13), (349, 0.13), (311, 0.13), (262, 0.28)], "triangle", 0.19
            ),
            # Power-up SFX
            "powerup_whoosh": lambda: _mix(
                _synth_sweep(280, 960, 0.22, "noise", 0.13),
                _synth_sweep(240, 720, 0.20, "triangle", 0.12),
            ),
            "powerup_chime": lambda: _synth_notes([(523, 0.08), (659, 0.08), (784, 0.08), (1047, 0.14)], "triangle", 0.20),
            "powerup_hum": lambda: _mix(
                _synth_sweep(220, 480, 0.22, "triangle", 0.15),
                _synth_sweep(330, 720, 0.22, "sine", 0.11),
            ),
            "powerup_burst": lambda: _mix(
                _synth_sweep(560, 110, 0.20, "square", 0.16),
                _synth_sweep(920, 180, 0.16, "noise", 0.10),
            ),
            "powerup_ding": lambda: _synth_notes([(988, 0.06), (1319, 0.06), (1568, 0.14)], "triangle", 0.20),
            # Subtle environmental ambience cues
            "env_bird": lambda: _concat(
                _synth_sweep(1320, 1860, 0.06, "sine", 0.06),
                _pad(_synth_sweep(1640, 2120, 0.06, "sine", 0.055), 0.04),
            ),
            "env_wind": lambda: _synth_sweep(260, 190, 0.36, "noise", 0.045),
            "env_frog": lambda: _concat(
                _synth_sweep(165, 225, 0.08, "triangle", 0.08),
                _pad(_synth_sweep(155, 215, 0.09, "triangle", 0.075), 0.05),
            ),
            "env_cricket": lambda: _synth_notes(
                [(2600, 0.025), (0, 0.02), (2600, 0.025), (0, 0.02), (2600, 0.025)], "sine", 0.035
            ),
        }
        for name, fn in recipes.items():
            ov = self._load_sound_file(f"sounds/{name}.wav") or self._load_sound_file(f"sounds/{name}.ogg")
            if ov is not None:
                self._sfx[name] = ov
            else:
                try:
                    self._sfx[name] = self._mixer.Sound(file=_make_wav_bytes(fn()))
                except Exception:
                    pass

    def _get_music_sound(self, stage_id: str):
        if stage_id in self._music:
            return self._music[stage_id]
        ov = self._load_sound_file(f"music/{stage_id}.ogg") or self._load_sound_file(f"music/{stage_id}.wav")
        if ov is not None:
            self._music[stage_id] = ov
            return ov
        try:
            snd = self._mixer.Sound(file=_make_wav_bytes(_synth_music(stage_id)))
            self._music[stage_id] = snd
            return snd
        except Exception:
            return None

    def apply_settings(self, audio_cfg: Dict[str, object]) -> None:
        self.master = max(0.0, min(1.0, float(audio_cfg.get("master", 75)) / 100.0))
        self.music_vol = max(0.0, min(1.0, float(audio_cfg.get("music", 60)) / 100.0))
        self.sfx_vol = max(0.0, min(1.0, float(audio_cfg.get("sfx", 80)) / 100.0))
        self.muted = bool(audio_cfg.get("mute", False))
        self.bg_music_enabled = bool(audio_cfg.get("bg_music", True))
        self.env_sounds_enabled = bool(audio_cfg.get("env_sounds", True))
        self.fox_sounds_enabled = bool(audio_cfg.get("fox_sounds", True))
        self.ui_sounds_enabled = bool(audio_cfg.get("ui_sounds", True))
        self._update_music_volume()

    def _update_music_volume(self) -> None:
        if not self.available or self._music_channel is None:
            return
        vol = 0.0 if (self.muted or not self.bg_music_enabled) else (self.master * self.music_vol)
        try:
            self._music_channel.set_volume(vol)
        except Exception:
            pass

    def play_music(self, stage_id: str) -> None:
        if self._current_music_id == stage_id:
            self._update_music_volume()
            return
        self._current_music_id = stage_id
        if not self.available or self._music_channel is None:
            return
        snd = self._get_music_sound(stage_id)
        if snd is None:
            return
        try:
            self._music_channel.play(snd, loops=-1, fade_ms=1500)
            self._update_music_volume()
        except Exception:
            pass

    def play_ambient(self, stage_id: str) -> None:
        """Play a gentle stage-appropriate environmental cue."""
        amb_map = {
            "jungle": "env_bird",
            "plains": "env_wind",
            "cherry": "env_wind",
            "desert": "env_wind",
            "swamp": "env_frog",
            "taiga": "env_wind",
            "badlands": "env_wind",
            "savanna": "env_bird",
            "village": "env_bird",
            "nether": "env_wind",
            "lush_caves": "env_cricket",
            "midnight": "env_cricket",
            "ice_spikes": "env_wind",
            "the_end": "env_cricket",
        }
        self.play_sfx(amb_map.get(stage_id, "env_wind"), "env")

    def play_sfx(self, name: str, category: str = "sfx") -> None:
        labels = {
            "jump": "JUMP",
            "slide": "SLIDE",
            "land": "LAND",
            "lane_switch": "LANE",
            "coin": "COIN",
            "hit": "HIT!",
            "shield_break": "SHIELD!",
            "fox_growl": "FOX GROWL",
            "fox_lunge": "CAUGHT!",
            "stage_transition": "NEW STAGE",
            "new_record": "RECORD!",
            "game_over": "GAME OVER",
        }
        if name in labels:
            self.last_visual_indicator = labels[name]
            self.indicator_timer = 0.75
        if not self.available or self.muted:
            return
        if category == "ui" and not self.ui_sounds_enabled:
            return
        if category == "fox" and not self.fox_sounds_enabled:
            return
        if category == "env" and not self.env_sounds_enabled:
            return
        snd = self._sfx.get(name)
        if snd is None:
            return
        try:
            snd.set_volume(self.master * self.sfx_vol)
            snd.play()
        except Exception:
            pass

    def update(self, dt: float) -> None:
        if self.indicator_timer > 0.0:
            self.indicator_timer = max(0.0, self.indicator_timer - dt)
            if self.indicator_timer <= 0.0:
                self.last_visual_indicator = ""
