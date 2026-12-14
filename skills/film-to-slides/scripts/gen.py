"""Cut the deck's pictures out of the slide-variant renders.   usage: FILM_DIR=project python gen.py [asset names to redo]
Reads  project/deck/spec.py (META, plan()),  writes  project/deck/build/*.gif|png  and  project/deck/spec.json.
Every asset is composited on a flat background of exactly the slide colour, so no rectangle shows around it."""
import sys, os, json, subprocess, importlib.util
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import deckkit as dk
W = dk.W; B = W + '/deck/build'; os.makedirs(B, exist_ok=True)
spec = importlib.util.spec_from_file_location('spec', W + '/deck/spec.py'); sp = importlib.util.module_from_spec(spec); spec.loader.exec_module(sp)
META = dict(title='Talk', author='', bg='0B0E14', font='Cambria', gif_width=1600, gif_fps=20)
META.update(getattr(sp, 'META', {}))
BG = META['bg'].upper(); GW = int(META['gif_width']); FPS = int(META['gif_fps'])
only = set(sys.argv[1:])
PPU = 1920 / dk.FRAME_W

def crop(reg):
    x0, x1, y0, y1 = reg
    px = lambda x: 960 + PPU * x
    py = lambda y: 540 - PPU * y
    X, Y = int(round(px(x0))) // 2 * 2, int(round(py(y1))) // 2 * 2
    Wp, Hp = int(round(px(x1) - px(x0))) // 2 * 2, int(round(py(y0) - py(y1))) // 2 * 2
    X = max(0, X); Wp = min(Wp, 1920 - X)
    return X, Y, Wp, Hp

def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        print(' '.join(cmd)); print(r.stderr[-800:]); raise SystemExit(1)

def make_gif(f, video, ss, t, vf, ow, oh, loop, photo):
    """loop=False writes a GIF without a loop block: it plays once and rests on its last frame"""
    pal = ('palettegen=max_colors=255:stats_mode=full[p];[b][p]paletteuse=dither=sierra2_4a:diff_mode=rectangle' if photo
           else 'palettegen=max_colors=128:stats_mode=full[p];[b][p]paletteuse=dither=none:diff_mode=rectangle')
    run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{ss:.3f}', '-t', f'{t:.3f}', '-i', video,
         '-f', 'lavfi', '-i', f'color=c=0x{BG}:s={ow}x{oh}:r={FPS}:d={t:.3f}', '-filter_complex',
         f"[0:v]{vf},fps={FPS},scale={ow}:{oh}:flags=lanczos,colorkey=0x{BG}:0.013:0.0[k];[1:v]format=gbrp[b0];[b0][k]overlay=format=gbrp:shortest=1,split[a][b];[a]{pal}",
         '-loop', '0' if loop else '-1', f])
    run(['gifsicle', '-b', '-O3'] + (['--lossy=30'] if photo else []) + ([] if loop else ['--no-loopcount']) + [f])

def last_frame(gif_path, out):
    from PIL import Image
    im = Image.open(gif_path); im.seek(im.n_frames - 1); im.convert('RGB').save(out)

out = []
for si, sl in enumerate(sp.plan()):
    states = []
    for ki, st in enumerate(sl['states']):
        p = st.get('pic'); rec = dict(st); rec['file'] = None
        if isinstance(p, dict):
            name = f's{si + 1}_{ki}'; redo = name in only
            if p['kind'] == 'file':
                rec['file'] = p['path']; rec['box'] = p['box']; rec['pic'] = 'still'
            elif p['kind'] == 'clip':
                f = f'{B}/{name}.gif'; rec['file'] = f; rec['box'] = p['box']; rec['pic'] = 'gif'
                h = p['h'] or int(round(p['w'] * p['box']['h'] / p['box']['w'])) // 2 * 2
                if redo or not os.path.exists(f):
                    make_gif(f, p['video'], p['ss'], p['t'], p['vf'], p['w'], h, p['seamless'], True)
                if not p['seamless']:
                    rec['dur'] = round(p['t'], 2); rec['settle_file'] = f'{B}/{name}_set.png'
                    if redo or not os.path.exists(rec['settle_file']):
                        last_frame(f, rec['settle_file'])
            else:
                X, Y, Wp, Hp = crop(p['reg']); scale = GW / 1920.0
                ow, oh = int(Wp * scale) // 2 * 2, int(Hp * scale) // 2 * 2
                v = f"{W}/out_d_{p['scene']}.mp4"; rec['box'] = dk.region_in(p['reg']); vf = f'crop={Wp}:{Hp}:{X}:{Y}'
                if p['kind'] == 'gif':
                    f = f'{B}/{name}.gif'; rec['file'] = f; rec['pic'] = 'gif'
                    if redo or not os.path.exists(f):
                        make_gif(f, v, p['a'], p['b'] - p['a'], vf, ow, oh, p['seamless'], p.get('photo'))
                    st_ = p.get('settle')
                    if st_:
                        rec['dur'] = round(p['b'] - p['a'], 2)
                        if st_[0] == 'still':
                            sf_ = f'{B}/{name}_set.png'
                            if redo or not os.path.exists(sf_):
                                last_frame(f, sf_)
                        else:
                            sf_ = f'{B}/{name}_set.gif'
                            if redo or not os.path.exists(sf_):
                                make_gif(sf_, v, st_[1], st_[2] - st_[1], vf, ow, oh, True, p.get('photo'))
                        rec['settle_file'] = sf_
                else:
                    f = f'{B}/{name}.png'; rec['file'] = f; rec['pic'] = 'still'
                    if redo or not os.path.exists(f):
                        run(['ffmpeg', '-v', 'error', '-y', '-ss', f"{max(0, p['t'] - 0.1):.3f}", '-i', v, '-f', 'lavfi', '-i', f'color=c=0x{BG}:s={ow}x{oh}', '-filter_complex',
                             f"[0:v]{vf},scale={ow}:{oh}:flags=lanczos,colorkey=0x{BG}:0.013:0.0[k];[1:v]format=gbrp[b0];[b0][k]overlay=format=gbrp:shortest=1,format=rgb24", '-frames:v', '1', f])
        elif p == 'keep':
            rec['pic'] = 'keep'
        else:
            rec['pic'] = None
        states.append(rec)
    d = dict(sl); d['states'] = states; out.append(d)
json.dump(dict(meta=META, slides=out), open(W + '/deck/spec.json', 'w'), indent=1)
tot = 0
for f in sorted(os.listdir(B)):
    sz = os.path.getsize(f'{B}/{f}'); tot += sz; print(f'{sz / 1e6:6.2f} MB  {f}')
print(f'total {tot / 1e6:.1f} MB (keep the deck under about 100 MB: lower gif_width or gif_fps in META if needed)')
