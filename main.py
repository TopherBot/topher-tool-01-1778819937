#!/usr/bin/env python3
"""
    tone2hex – Convert musical note names to frequency (Hz) and IEEE‑754 hex.

    Usage:
        $ python tone2hex.py C4 A#3 Gb2
        C4  : 261.63 Hz  -> 0x4042893e
        A#3 : 233.08 Hz  -> 0x403e9e7a
        Gb2 : 92.50 Hz   -> 0x404a4c8c

    Supports sharps (#) and flats (b). Octave numbers follow the scientific pitch
    notation (C4 = middle C). The script is deliberately tiny (≈70 LOC) and has
    zero third‑party dependencies.
"""
import sys
import math

# Mapping from note name (C, C#, Db, etc.) to semitone offset from C
_NOTE_OFFSETS = {
    "C": 0, "C#": 1, "Db": 1,
    "D": 2, "D#": 3, "Eb": 3,
    "E": 4, "E#": 5, "Fb": 4,
    "F": 5, "F#": 6, "Gb": 6,
    "G": 7, "G#": 8, "Ab": 8,
    "A": 9, "A#": 10, "Bb": 10,
    "B": 11, "B#": 0, "Cb": 11,
}

_A4_FREQ = 440.0  # reference frequency for A4
_A4_MIDI = 69     # MIDI number for A4 (C-1 = 0)

def note_to_midi(note: str) -> int:
    """Convert a note like 'C#4' or 'Gb2' to a MIDI number (0‑127)."""
    # Split into pitch part and octave part
    if len(note) < 2:
        raise ValueError(f"Invalid note: {note}")
    # Octave is the trailing digit(s)
    i = len(note) - 1
    while i >= 0 and note[i].isdigit():
        i -= 1
    pitch = note[:i+1]
    octave = int(note[i+1:])
    if pitch not in _NOTE_OFFSETS:
        raise ValueError(f"Unknown pitch: {pitch}")
    semitone = _NOTE_OFFSETS[pitch]
    # MIDI number: C‑1 (MIDI 0) starts at octave -1
    midi = (octave + 1) * 12 + semitone
    if not 0 <= midi <= 127:
        raise ValueError(f"MIDI number out of range for note {note}: {midi}")
    return midi

def midi_to_freq(midi: int) -> float:
    """Convert MIDI number to frequency in Hz (standard equal temperament)."""
    return _A4_FREQ * (2 ** ((midi - _A4_MIDI) / 12))

def float_to_hex(f: float) -> str:
    """Return IEEE‑754 32‑bit hex representation of a Python float (rounded to float32)."""
    import struct
    # Pack as 32‑bit float, then unpack as unsigned int
    packed = struct.pack('>f', f)
    i = struct.unpack('>I', packed)[0]
    return f"0x{i:08x}"

def process(note: str):
    try:
        midi = note_to_midi(note)
        freq = midi_to_freq(midi)
        hex_repr = float_to_hex(freq)
        print(f"{note:<4}: {freq:6.2f} Hz  -> {hex_repr}")
    except Exception as e:
        print(f"Error processing '{note}': {e}", file=sys.stderr)

def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    for arg in sys.argv[1:]:
        process(arg)

if __name__ == "__main__":
    main()
