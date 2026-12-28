"""Cut the two supplied recordings into the clips js/audio.js plays.

    python tools/cut-hits.py "<punches>.mp3" "<ouch>.mp3"

Writes assets/audio/hits/punch-1..6.wav and ouch-1..9.mp3, already matched to
each other for loudness, so the game picks one at random and nothing jumps out.

Punches are WAV: an mp3 encoder pads the front of a file and not every browser
strips it, and a punch that lands 30ms after the fist looks broken. They are
cut ON the impact for the same reason - the recording has 10-90ms of build-up
before each hit. A voice can start a hair late, so the ouches are mp3.
"""
import os, subprocess, sys
import numpy as np
import imageio_ffmpeg

FF = imageio_ffmpeg.get_ffmpeg_exe()
SR = 44100
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                   'assets', 'audio', 'hits')
# (start, end) in seconds, read off a 5ms peak table of each recording
PUNCH = [(0.727, 1.200), (2.592, 2.850), (4.337, 4.590),
         (5.850, 6.260), (7.640, 8.200), (9.536, 9.900)]
# 10.95-11.69 is left out ON REQUEST. Do not put it back.
OUCH = [(0.925, 1.270), (2.300, 2.600), (3.705, 4.800),
        (5.760, 6.825), (7.880, 9.900), (12.690, 13.495),
        (14.450, 15.000), (16.060, 17.390), (18.395, 19.515)]


def read(path):
    raw = subprocess.run([FF, '-v', 'error', '-i', path, '-ac', '1', '-ar', str(SR),
                          '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, '<f4')


def loud(s):
    """Loudest 80ms, ignoring what a phone speaker cannot reproduce (<150Hz)."""
    f = np.fft.rfftfreq(len(s), 1 / SR)
    y = np.fft.irfft(np.fft.rfft(s) / np.sqrt(1 + (150 / np.maximum(f, 1)) ** 4), len(s))
    n = int(.08 * SR)
    c = np.cumsum(np.r_[0, y * y])
    return float(np.sqrt((c[n:] - c[:-n]).max() / n))


def cut(path, cuts, name, ext, fade_in, fade_out):
    x = read(path)
    clips = []
    for a, b in cuts:
        s = x[int(a * SR):int(b * SR)].copy()
        i, o = int(fade_in * SR), int(fade_out * SR)
        s[:i] *= np.linspace(0, 1, i)
        s[-o:] *= np.linspace(1, 0, o) ** 2
        s /= abs(s).max()
        clips.append(s)
    L = [loud(s) for s in clips]
    ref = np.median(L)
    clips = [s * np.clip(ref / l, .5, 1.6) for s, l in zip(clips, L)]
    top = max(abs(s).max() for s in clips)
    for k, s in enumerate(clips, 1):
        s = s * .95 / top
        out = os.path.join(OUT, f'{name}-{k}.{ext}')
        enc = ['-c:a', 'pcm_s16le'] if ext == 'wav' else ['-c:a', 'libmp3lame', '-b:a', '96k']
        subprocess.run([FF, '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1',
                        '-i', '-', '-map_metadata', '-1', '-fflags', '+bitexact', *enc, out],
                       input=s.astype('<f4').tobytes(), check=True)
        print(f'{name}-{k}  {len(s)/SR:.2f}s  peak {abs(s).max():.2f}  loudness {loud(s):.3f}')


os.makedirs(OUT, exist_ok=True)
cut(sys.argv[1], PUNCH, 'punch', 'wav', .001, .04)
cut(sys.argv[2], OUCH, 'ouch', 'mp3', .003, .06)
