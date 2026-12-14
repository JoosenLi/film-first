"""Join the scene files, lay the narration under them, write captions.
usage: FILM_DIR=project python assemble.py "Film title" S0 S1 S2 ...
Scenes are joined without re-encoding; each narration clip starts where its beat started in the render."""
import json, subprocess, os, sys, importlib.util
import numpy as np, soundfile as sf
W = os.environ.get('FILM_DIR', os.getcwd()); OUT = W + '/out'; os.makedirs(OUT, exist_ok=True)
name, SC = sys.argv[1], sys.argv[2:]
spec = importlib.util.spec_from_file_location('script', W + '/script.py'); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
durs = json.load(open(W + '/durations.json')); LEAD = 0.12

def frames(f):
    r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-count_packets', '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', f], capture_output=True, text=True)
    return int(r.stdout.strip()) / 30.0

off = 0.0; events = []
with open(W + '/concat.txt', 'w') as f:
    for s in SC:
        v = f'{W}/out_h_{s}.mp4'; f.write(f"file '{v}'\n")
        mk = json.load(open(f'{W}/marks_{s}_film.json'))
        for i, b in enumerate(m.SCRIPT[s]):
            events.append((off + mk[f'b{i}'], s, i, b['cap']))
        off += frames(v)
sr = 24000; mix = np.zeros(int((off + 0.5) * sr), np.float32); srt = []
def ts(t):
    return f'{int(t // 3600):02d}:{int(t % 3600 // 60):02d}:{int(t % 60):02d},{int(round((t % 1) * 1000)) % 1000:03d}'
for n, (t, s, i, cap) in enumerate(events):
    x, r = sf.read(f'{W}/clips/{s}_{i}.wav', dtype='float32')
    if r != sr:
        raise SystemExit(f'{s}_{i}.wav is {r} Hz, expected {sr}')
    a = int((t + LEAD) * sr); mix[a:a + len(x)] += x
    srt.append(f"{n + 1}\n{ts(t + LEAD)} --> {ts(t + LEAD + durs[f'{s}_{i}'] + 0.25)}\n{cap}\n")
mix *= 0.89 / max(1e-6, np.abs(mix).max())
sf.write(W + '/narration.wav', mix, sr)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', W + '/concat.txt', '-c', 'copy', W + '/video.tmp.mp4'], check=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', W + '/video.tmp.mp4', '-i', W + '/narration.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000',
                '-movflags', '+faststart', '-shortest', f'{OUT}/{name}.tmp.mp4'], check=True)
os.replace(f'{OUT}/{name}.tmp.mp4', f'{OUT}/{name}.mp4')
open(f'{OUT}/{name}.srt', 'w').write('\n'.join(srt))
with open(f'{OUT}/{name} - narration.md', 'w') as f:
    f.write(f'# {name} — narration\n\n')
    for (t, s, i, cap) in events:
        f.write(f"- `{int(t // 60)}:{t % 60:04.1f}` {cap.replace(chr(10), ' ')}\n")
print(f'{name}: {off:.1f} s, {len(events)} beats')
