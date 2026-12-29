"""Procedural chiptune music and SFX manager with asset overrides and mute."""
from __future__ import annotations

import array
import io
import math
import random
import wave
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import pygame

import settings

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


def _synth_sweep(f0: float, f1: float, dur: float, wave_type: str = "square", amp: float = 0.25) -> array.array:
    n = max(1, int(SAMPLE_RATE * dur))
    out = array.array("h")
    phase = 0.0
    for i in range(n):
        t = i / n
        freq = f0 + (f1 - f0) * t
        phase += freq / SAMPLE_RATE
        p = phase % 1.0
        env = 1.0 - t
        if wave_type == "square":
            val = 1.0 if p < 0.5 else -1.0
        elif wave_type == "triangle":
            val = 4.0 * abs(p - 0.5) - 1.0
        elif wave_type == "saw":
            val = 2.0 * p - 1.0
        else:
            val = random.uniform(-1.0, 1.0)
        out.append(int(max(-1.0, min(1.0, val * env * amp)) * 32767))
    return out


def _synth_notes(notes: List[Tuple[float, float]], wave_type: str = "triangle", amp: float = 0.16) -> array.array:
    out = array.array("h")
    for freq, dur in notes:
        n = max(1, int(SAMPLE_RATE * dur))
        for i in range(n):
            t = i / n
            env = min(1.0, t * 14.0) * (1.0 - 0.65 * t)
            if freq <= 0.0:
                val = 0.0
            else:
                p = (i * freq / SAMPLE_RATE) % 1.0
                if wave_type == "square":
                    val = 1.0 if p < 0.45 else -1.0
                else:
                    val = 4.0 * abs(p - 0.5) - 1.0
            out.append(int(max(-1.0, min(1.0, val * env * amp)) * 32767))
    return out


STAGE_MELODIES: Dict[str, Tuple[List[Tuple[float, float]], str]] = {
    "jungle": ([(262, 0.18), (330, 0.18), (392, 0.18), (330, 0.18), (294, 0.18), (349, 0.18), (440, 0.18), (392, 0.18)], "triangle"),
    "plains": ([(294, 0.16), (370, 0.16), (440, 0.16), (587, 0.16), (440, 0.16), (370, 0.16), (330, 0.16), (392, 0.16)], "square"),
    "cherry": ([(392, 0.22), (440, 0.22), (523, 0.22), (440, 0.22), (349, 0.22), (392, 0.22), (494, 0.22), (392, 0.22)], "triangle"),
    "swamp": ([(165, 0.25), (196, 0.25), (175, 0.25), (147, 0.25), (165, 0.25), (131, 0.25), (147, 0.25), (123, 0.25)], "square"),
    "village": ([(247, 0.19), (294, 0.19), (330, 0.19), (294, 0.19), (220, 0.19), (262, 0.19), (294, 0.19), (247, 0.19)], "triangle"),
    "midnight": ([(196, 0.24), (247, 0.24), (294, 0.24), (233, 0.24), (175, 0.24), (220, 0.24), (262, 0.24), (196, 0.24)], "triangle"),
}


class AudioManager:
    """Handles mixer init safely, procedural SFX/music, volumes, and mute."""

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
            "jump": lambda: _synth_sweep(260, 620, 0.14, "square", 0.20),
            "slide": lambda: _synth_sweep(420, 120, 0.16, "noise", 0.14),
            "coin": lambda: _synth_notes([(880, 0.06), (1320, 0.10)], "square", 0.18),
            "hit": lambda: _synth_sweep(280, 72, 0.24, "saw", 0.24),
            "fox_growl": lambda: _synth_sweep(125, 68, 0.30, "saw", 0.22),
            "ui_click": lambda: _synth_sweep(640, 480, 0.05, "square", 0.12),
            "stage_transition": lambda: _synth_notes([(330, 0.08), (440, 0.08), (554, 0.08), (659, 0.14)], "triangle", 0.22),
            "powerup_whoosh": lambda: _synth_sweep(300, 920, 0.22, "noise", 0.18),
            "powerup_chime": lambda: _synth_notes([(523, 0.09), (659, 0.09), (784, 0.14)], "triangle", 0.22),
            "powerup_hum": lambda: _synth_sweep(220, 440, 0.22, "triangle", 0.20),
            "powerup_burst": lambda: _synth_sweep(500, 110, 0.20, "square", 0.22),
            "powerup_ding": lambda: _synth_notes([(988, 0.07), (1480, 0.14)], "triangle", 0.22),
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
        melody, wtype = STAGE_MELODIES.get(stage_id, STAGE_MELODIES["jungle"])
        try:
            snd = self._mixer.Sound(file=_make_wav_bytes(_synth_notes(melody, wtype, 0.15)))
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

    def play_sfx(self, name: str, category: str = "sfx") -> None:
        labels = {
            "jump": "JUMP",
            "slide": "SLIDE",
            "coin": "COIN",
            "hit": "HIT!",
            "fox_growl": "FOX GROWL",
            "stage_transition": "NEW STAGE",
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
