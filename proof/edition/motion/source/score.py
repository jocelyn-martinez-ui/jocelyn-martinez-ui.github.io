"""Original score for The Turning Edge. All times address picture frames at 24 fps.

The sound sources are filtered noise, short modelled resonances and oscillators.
Cues contain no recordings, sampled instruments, voice or external music.
Run `python score.py release-film mix.wav` to make the stereo PCM master.
"""

from dataclasses import dataclass
from pathlib import Path
import argparse
import math
import wave

import numpy as np


RATE = 48_000
FPS = 24
DURATIONS = {'release-film': 864, 'launch-story': 360, 'read-the-issue': 144}


@dataclass(frozen=True)
class Cue:
    frame: int
    action: str
    seconds: float
    gain: float
    pan: float = 0.0  # -1 left, +1 right


# The absence of a cue is a real rest. The held cover is deliberately quiet.
CUES = {
    'release-film': (
        Cue(22, 'drag', 1.70, .55, -.25),
        Cue(111, 'skate', .44, .30, -.16),
        Cue(150, 'seat', .16, .47, .12),
        Cue(183, 'lift', 2.90, .39, .08),
        Cue(305, 'drag', .73, .33, -.15),
        Cue(339, 'seat', .14, .23, .15),
        Cue(386, 'register', .61, .80),
        Cue(465, 'skate', .52, .25, -.12),
        Cue(526, 'seat', .18, .36, .08),
        Cue(586, 'lift', .58, .41, -.10),
        Cue(600, 'turn', 2.05, .75, .12),
        Cue(663, 'settle', .47, .46, .14),
        Cue(812, 'release', 1.84, .42),
    ),
    'launch-story': (
        Cue(37, 'drag', 1.20, .57, -.19),
        Cue(66, 'seat', .14, .24, -.08),
        Cue(88, 'settle', .23, .37, .10),
        Cue(145, 'lift', .53, .48, -.13),
        Cue(159, 'turn', 1.13, .70, .13),
        Cue(201, 'settle', .48, .67, .09),
        Cue(246, 'release', 1.15, .34),
    ),
    'read-the-issue': (
        Cue(18, 'drag', 2.05, .66, -.12),
        Cue(47, 'skate', .29, .24, .06),
        Cue(69, 'seat', .20, .42, .09),
    ),
}

SEEDS = {'release-film': 3217, 'launch-story': 6163, 'read-the-issue': 2221}


def _band(rng, n, low, high):
    """Smoothly band-limit white noise without external filter libraries."""
    hz = np.fft.rfftfreq(n, 1 / RATE)
    power = (1 - np.exp(-(hz / low)**4)) * np.exp(-(hz / high)**4)
    noise = np.fft.irfft(np.fft.rfft(rng.standard_normal(n)) * power, n=n)
    return noise / max(np.sqrt(np.mean(noise * noise)), 1e-8)


def _surface(action, t, rng):
    """Two friction registers plus flex noise advancing at a changing speed."""
    duration = len(t) / RATE
    u = t / duration
    profile = {
        'drag':  (.32,  .70, 1800, 3450, .08),
        'skate': (.15,  .69, 2600, 4500, .035),
        'lift':  (.60,  .90, 1500, 3150, .15),
        'turn':  (.53,  .78, 2100, 4450, .21),
    }
    pivot, body, cutoff, air_cutoff, flex = profile[action]
    rise = np.minimum(u / pivot, 1)
    fall = np.minimum((1 - u) / (1 - pivot), 1)
    pressure = np.sin(rise * np.pi / 2)**1.7 * np.sin(fall * np.pi / 2)**2.1

    # Touch stutters against the fibres. The speed is neither periodic nor
    # synchronized to a tempo. Larger sweeps pass through a wider spectrum.
    knot_count = max(8, round(duration * 39))
    knots = np.linspace(0, 1, knot_count)
    tooth = np.interp(u, knots, rng.uniform(.18, 1.0, knot_count))
    body_noise = _band(rng, len(t), 370, cutoff)
    air = _band(rng, len(t), 1550, air_cutoff)
    drift = np.sin(np.pi * u)**1.5
    surface = body * body_noise * tooth + .31 * air * drift
    membrane_hz = 210 + 63 * drift + 33 * u
    membrane = np.sin(2 * np.pi * np.cumsum(membrane_hz) / RATE)
    out = pressure * (.25 * surface + flex * membrane * drift)

    if action in ('turn', 'lift'):
        # Short, unequal crimps collect near the apex of a bend.
        for pos in rng.uniform(.17, .78, max(3, round(duration * 10))):
            at = round(pos * len(t))
            k = min(round(RATE * rng.uniform(.012, .036)), len(t)-at)
            grain_time = np.arange(k) / RATE
            grain = _band(rng, k, 1050, 3900)
            envelope = (1 - np.exp(-grain_time * 700)) * np.exp(-grain_time * 180)
            out[at:at+k] += grain * envelope * rng.uniform(.04, .10) * pressure[at]
    return out


def _contact(action, t, rng):
    """A broad contact, a dry leading tick, and damped paper/table modes."""
    duration = len(t) / RATE
    properties = {
        'seat':     (468, .040,  .26, .16),
        'settle':   (243, .083,  .41, .08),
        'register': (314, .120,  .52, .25),
    }
    pitch, decay, body, tick = properties[action]
    touch = 1 - np.exp(-t * (1200 if action == 'register' else 780))
    modes = np.zeros_like(t)
    for ratio, weight, sustain in ((1, .68, 1), (1.72, .33, .47), (2.84, .20, .22)):
        phase = 2 * np.pi * ratio * pitch * t
        modes += weight * np.sin(phase) * np.exp(-t / (sustain * decay))
    bruit = _band(rng, len(t), 870, 4270) * np.exp(-t * 122) * tick
    sound = touch * (body * modes + bruit)
    if action == 'register':
        # The high leading pin and a quieter second leaf seat 13 ms apart.
        offset = int(.013 * RATE)
        near = t[:-offset]
        sound[offset:] += .075 * np.sin(2*np.pi*715*near) * (1-np.exp(-near*900))*np.exp(-near*65)
    return sound * np.minimum(1, (duration-t) / .015)


def _release(t):
    """A quiet, two-part resonance rising out of the last contact."""
    duration = len(t) / RATE
    out = np.zeros_like(t)
    for hz, offset, gain, decay in ((234.1, 0, .37, .48), (351.8, .084, .25, .31)):
        a = np.maximum(t - offset, 0)
        phase = 2 * np.pi * hz * a
        out += gain * (np.sin(phase) + .11 * np.sin(phase*2.01)) * (1-np.exp(-a*32)) * np.exp(-a/decay)
    return out * np.sin(np.pi/2 * np.minimum((duration-t)/.24, 1))**2


def write_score(name, path):
    """Write one complete 48 kHz stereo 16-bit PCM score to path."""
    if name not in CUES:
        raise ValueError(f'No sound score for {name!r}')
    rng = np.random.default_rng(SEEDS[name])
    mix = np.zeros((DURATIONS[name] * (RATE // FPS), 2), dtype=np.float64)
    for cue in CUES[name]:
        start = cue.frame * (RATE // FPS)
        size = round(cue.seconds * RATE)
        if start < 0 or start + size > len(mix):
            raise ValueError(f'{cue.action} at frame {cue.frame} extends beyond {name}')
        t = np.arange(size) / RATE
        if cue.action == 'release':
            mono = _release(t)
        elif cue.action in ('seat', 'settle', 'register'):
            mono = _contact(cue.action, t, rng)
        else:
            mono = _surface(cue.action, t, rng)
        pos = math.pi / 4 * (1 + cue.pan)
        level = cue.gain * np.array([math.cos(pos), math.sin(pos)])
        mix[start:start+size] += mono[:, None] * level

    # All placements reproduce the same material at the same mix level.
    mix *= 1.35
    if np.abs(mix).max() >= .97:
        raise ValueError(f'{name} has insufficient PCM headroom')
    pcm = np.rint(mix * 32767).astype('<i2')
    with wave.open(str(path), 'wb') as output:
        output.setnchannels(2)
        output.setsampwidth(2)
        output.setframerate(RATE)
        output.writeframes(pcm.tobytes())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('name', choices=CUES)
    parser.add_argument('path', type=Path)
    args = parser.parse_args()
    write_score(args.name, args.path)
