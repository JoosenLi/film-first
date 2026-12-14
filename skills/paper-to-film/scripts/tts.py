"""Narration: one audio clip per beat, and durations.json, which times every scene.
usage: FILM_DIR=project python tts.py [--voice am_michael] [--speed 0.96] [--phonemes] [beat ids to redo, e.g. S3_2]
Needs: pip install kokoro-onnx soundfile; the two Kokoro model files in $KOKORO_DIR (default ~/.cache/kokoro):
  https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx  and  voices-v1.0.bin
Any other text-to-speech works too, as long as it writes clips/<scene>_<beat>.wav and durations.json."""
import sys, os, json, argparse, importlib.util
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

ap = argparse.ArgumentParser(); ap.add_argument('--voice', default='am_michael'); ap.add_argument('--speed', type=float, default=0.96)
ap.add_argument('--phonemes', action='store_true'); ap.add_argument('redo', nargs='*')
a = ap.parse_args()
W = os.environ.get('FILM_DIR', os.getcwd()); K = os.environ.get('KOKORO_DIR', os.path.expanduser('~/.cache/kokoro'))
spec = importlib.util.spec_from_file_location('script', W + '/script.py'); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
k = Kokoro(K + '/kokoro-v1.0.onnx', K + '/voices-v1.0.bin')

def trim(x, sr, thr=0.004, pad=0.06):
    idx = np.where(np.abs(x) > thr)[0]
    return x if len(idx) == 0 else x[max(idx[0] - int(pad * sr), 0):min(idx[-1] + int(pad * sr), len(x))]

os.makedirs(W + '/clips', exist_ok=True); durs = {}
for sid, beats in m.SCRIPT.items():
    for i, b in enumerate(beats):
        key = f'{sid}_{i}'; f = f'{W}/clips/{key}.wav'
        text = b.get('say', b['cap']).replace('\n', ' ')      # `say` overrides pronunciation: acronyms, names, symbols
        if not os.path.exists(f) or key in a.redo:
            if a.phonemes:
                print(key, k.tokenizer.phonemize(text, 'en-us'))   # read these when you cannot listen
            s, sr = k.create(text, voice=a.voice, speed=a.speed, lang='en-us')
            sf.write(f, trim(np.asarray(s, np.float32), sr), sr)
        info = sf.info(f); durs[key] = round(info.frames / info.samplerate, 3)
json.dump(durs, open(W + '/durations.json', 'w'), indent=1)
print('speech', round(sum(durs.values()), 1), 's in', len(durs), 'beats; expect a film about', round(sum(durs.values()) * 1.22), 's long')
