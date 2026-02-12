"""Procedural chiptune music generator — no external files needed."""
import numpy as np
import pygame

SAMPLE_RATE = 44100
_tracks = {}
_current_track = None


def _square_wave(freq, duration, volume=0.3):
    """Generate a square wave."""
    t = np.linspace(0, duration, int(SAMPLE_RATE * duration), endpoint=False)
    wave = volume * np.sign(np.sin(2 * np.pi * freq * t))
    return wave


def _saw_wave(freq, duration, volume=0.2):
    """Generate a sawtooth wave."""
    t = np.linspace(0, duration, int(SAMPLE_RATE * duration), endpoint=False)
    wave = volume * (2 * (t * freq - np.floor(t * freq + 0.5)))
    return wave


def _sine_wave(freq, duration, volume=0.25):
    """Generate a sine wave."""
    t = np.linspace(0, duration, int(SAMPLE_RATE * duration), endpoint=False)
    wave = volume * np.sin(2 * np.pi * freq * t)
    return wave


def _noise(duration, volume=0.1):
    """Generate white noise."""
    samples = int(SAMPLE_RATE * duration)
    return volume * (np.random.random(samples) * 2 - 1)


def _make_melody(notes, wave_fn, beat_dur):
    """Build a melody from a list of (freq, beats) tuples."""
    parts = []
    for freq, beats in notes:
        dur = beat_dur * beats
        if freq == 0:
            parts.append(np.zeros(int(SAMPLE_RATE * dur)))
        else:
            parts.append(wave_fn(freq, dur))
    return np.concatenate(parts)


def _to_sound(samples):
    """Convert float64 samples to a pygame Sound object."""
    samples = np.clip(samples, -1.0, 1.0)
    raw = (samples * 32767).astype(np.int16)
    return pygame.sndarray.make_sound(np.column_stack([raw, raw]))


# Note frequencies (octave 4-5)
C4, D4, E4, F4, G4, A4, B4 = 261.6, 293.7, 329.6, 349.2, 392.0, 440.0, 493.9
C5, D5, E5, F5, G5, A5 = 523.3, 587.3, 659.3, 698.5, 784.0, 880.0
C3, D3, E3, F3, G3, A3, B3 = 130.8, 146.8, 164.8, 174.6, 196.0, 220.0, 246.9


def _build_chill():
    """Chill track ~120 BPM — pleasant looping melody + bass."""
    beat = 60.0 / 120.0  # 0.5s per beat

    melody_notes = [
        (C5, 1), (E5, 1), (G5, 1), (E5, 1),
        (F5, 1), (A5, 1), (G5, 1), (E5, 1),
        (D5, 1), (F5, 1), (E5, 1), (C5, 1),
        (G4, 2), (0, 1), (C5, 1),
        (E5, 1), (G5, 1), (A5, 1), (G5, 1),
        (F5, 1), (E5, 1), (D5, 1), (C5, 1),
        (D5, 1), (E5, 1), (F5, 1), (E5, 1),
        (C5, 2), (0, 2),
    ]
    melody = _make_melody(melody_notes, _square_wave, beat) * 0.5

    bass_notes = [
        (C3, 2), (G3, 2), (F3, 2), (G3, 2),
        (C3, 2), (G3, 2), (F3, 2), (G3, 2),
        (C3, 2), (G3, 2), (F3, 2), (G3, 2),
        (C3, 2), (G3, 2), (F3, 2), (G3, 2),
    ]
    bass = _make_melody(bass_notes, _saw_wave, beat) * 0.6

    length = min(len(melody), len(bass))
    return _to_sound(melody[:length] + bass[:length])


def _build_intense():
    """Intense track ~150 BPM — driving rhythm, minor key."""
    beat = 60.0 / 150.0

    melody_notes = [
        (A4, 1), (C5, 1), (E5, 1), (A4, 1),
        (B4, 1), (D5, 1), (E5, 1), (0, 1),
        (A4, 1), (C5, 1), (E5, 1), (G5, 1),
        (F5, 1), (E5, 1), (D5, 1), (0, 1),
        (A4, 0.5), (A4, 0.5), (C5, 1), (E5, 1), (0, 1),
        (D5, 1), (C5, 1), (B4, 1), (A4, 1),
        (E5, 1), (0, 0.5), (E5, 0.5), (D5, 1), (C5, 1),
        (A4, 2), (0, 2),
    ]
    melody = _make_melody(melody_notes, _square_wave, beat) * 0.45

    bass_notes = [
        (A3, 1), (A3, 1), (C3, 1), (C3, 1),
        (D3, 1), (D3, 1), (E3, 1), (E3, 1),
        (A3, 1), (A3, 1), (C3, 1), (C3, 1),
        (D3, 1), (D3, 1), (E3, 1), (E3, 1),
        (A3, 1), (A3, 1), (C3, 1), (C3, 1),
        (D3, 1), (D3, 1), (E3, 1), (E3, 1),
        (A3, 1), (A3, 1), (C3, 1), (C3, 1),
        (D3, 1), (D3, 1), (E3, 1), (E3, 1),
    ]
    bass = _make_melody(bass_notes, _saw_wave, beat) * 0.5

    length = min(len(melody), len(bass))
    return _to_sound(melody[:length] + bass[:length])


def _build_demonic():
    """Demonic track ~180 BPM — chaotic, dissonant, aggressive."""
    beat = 60.0 / 180.0

    melody_notes = [
        (E5, 0.5), (F5, 0.5), (E5, 0.5), (D5, 0.5),
        (E5, 0.5), (0, 0.5), (G5, 0.5), (F5, 0.5),
        (E5, 0.5), (D5, 0.5), (C5, 0.5), (D5, 0.5),
        (E5, 1), (0, 0.5), (E5, 0.5),
        (A5, 0.5), (G5, 0.5), (F5, 0.5), (E5, 0.5),
        (D5, 0.5), (E5, 0.5), (F5, 0.5), (0, 0.5),
        (E5, 0.5), (F5, 0.5), (G5, 0.5), (A5, 0.5),
        (G5, 0.5), (F5, 0.5), (E5, 1),
    ]
    melody = _make_melody(melody_notes, _square_wave, beat) * 0.4

    # Aggressive staccato bass
    bass_notes = [
        (E3, 0.5), (0, 0.5), (E3, 0.5), (0, 0.5),
        (G3, 0.5), (0, 0.5), (A3, 0.5), (0, 0.5),
        (E3, 0.5), (0, 0.5), (E3, 0.5), (0, 0.5),
        (G3, 0.5), (0, 0.5), (A3, 0.5), (0, 0.5),
        (E3, 0.5), (0, 0.5), (E3, 0.5), (0, 0.5),
        (G3, 0.5), (0, 0.5), (A3, 0.5), (0, 0.5),
        (E3, 0.5), (0, 0.5), (E3, 0.5), (0, 0.5),
        (G3, 0.5), (0, 0.5), (A3, 0.5), (0, 0.5),
    ]
    bass = _make_melody(bass_notes, _saw_wave, beat) * 0.6

    # Add noise hits on every beat
    noise_hits = np.zeros(0)
    beat_samples = int(SAMPLE_RATE * beat)
    total_beats = 16
    for _ in range(total_beats):
        hit = _noise(beat * 0.15, volume=0.15)
        silence = np.zeros(beat_samples - len(hit))
        noise_hits = np.concatenate([noise_hits, hit, silence])

    length = min(len(melody), len(bass), len(noise_hits))
    return _to_sound(melody[:length] + bass[:length] + noise_hits[:length])


def init():
    """Generate all tracks. Call after pygame.mixer.init()."""
    global _tracks
    _tracks["chill"] = _build_chill()
    _tracks["intense"] = _build_intense()
    _tracks["demonic"] = _build_demonic()


def play(track_name):
    """Play a track by name, looping. No-op if already playing that track."""
    global _current_track
    if track_name == _current_track:
        return
    stop()
    if track_name in _tracks:
        _tracks[track_name].play(loops=-1)
        _current_track = track_name


def stop():
    """Stop whatever is currently playing."""
    global _current_track
    if _current_track and _current_track in _tracks:
        _tracks[_current_track].stop()
    _current_track = None
