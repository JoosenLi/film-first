"""Look at every click state of every slide before anyone else does.   usage: FILM_DIR=project python qa.py
For each state it removes the shapes that are hidden at that moment, freezes GIFs on their last frame, renders the deck with
LibreOffice and tiles the pages: one row per slide, one column per click -> deck/qa/sheet*.png
It also checks the rules that can be checked by machine. LibreOffice command: env SOFFICE (default "soffice")."""
import json, re, os, shutil, subprocess, glob, shlex, zipfile
from PIL import Image
W = os.environ.get('FILM_DIR', os.getcwd()); D = W + '/deck'
SOFFICE = shlex.split(os.environ.get('SOFFICE', 'soffice'))
spec = json.load(open(D + '/spec.json')); anim = json.load(open(D + '/anim.json')); bg = tuple(int(spec['meta']['bg'][i:i + 2], 16) for i in (0, 2, 4))
Q = D + '/qa'; shutil.rmtree(Q, ignore_errors=True); os.makedirs(Q)

# ---- machine checks
bad = []
for si, a in enumerate(anim):
    for k, c in enumerate(a['clicks']):
        if not c['enter'] and not c['exit']:
            bad.append(f'slide {si + 1}, click {k + 1}: changes nothing')
for sl in spec['slides']:
    for st in sl['states']:
        for f in (st.get('file'), st.get('settle_file')):
            if f and f.startswith(D + '/build/'):
                im = Image.open(f).convert('RGB'); px = im.getpixel((1, 1))
                if max(abs(px[i] - bg[i]) for i in range(3)) > 1:
                    bad.append(f'{os.path.basename(f)}: corner pixel {px} is not the slide background {bg} (a rectangle will show)')
        f = st.get('file')
        if f and f.endswith('.gif') and st.get('settle_file'):
            if Image.open(f).info.get('loop') is not None:
                bad.append(f'{os.path.basename(f)}: a build that changes the layout must not loop')
print('checks:', 'all passed' if not bad else ''); [print('  !!', b) for b in bad]

# ---- every click state, rendered
maxk = max(len(a['clicks']) for a in anim)
for k in range(maxk + 1):
    U = f'{Q}/u{k}'; shutil.copytree(D + '/unpacked', U)
    for g in glob.glob(U + '/ppt/media/*.gif'):
        im = Image.open(g); im.seek(im.n_frames - 1); im.convert('RGB').save(g, format='GIF')
    for si, a_ in enumerate(anim):
        clicks = a_['clicks']
        p = f'{U}/ppt/slides/slide{si + 1}.xml'; s = open(p, encoding='utf-8').read()
        s = re.sub(r'<p:timing>.*?</p:timing>', '', s, flags=re.S)
        hidden = {n for c in clicks for n in c['enter'] + (c['after']['enter'] if c.get('after') else [])} | set(a_['auto']['enter'] if a_['auto'] else [])
        if a_['auto']:
            hidden -= set(a_['auto']['enter']); hidden |= set(a_['auto']['exit'])
        for c in clicks[:min(k, len(clicks))]:
            hidden -= set(c['enter']); hidden |= set(c['exit'])
            if c.get('after'):
                hidden -= set(c['after']['enter']); hidden |= set(c['after']['exit'])
        ti = s.find('type="title"'); tname = re.findall(r'<p:cNvPr id="\d+" name="([^"]*)"', s[:ti])[-1] if ti > 0 else None
        hidden = {tname if n == '@title' else n for n in hidden}
        def drop(m):
            nm = re.search(r'<p:cNvPr id="\d+" name="([^"]*)"', m.group(0)).group(1)
            return '' if nm in hidden else m.group(0)
        s = re.sub(r'<p:pic>.*?</p:pic>', drop, s, flags=re.S)
        s = re.sub(r'<p:sp>.*?</p:sp>', drop, s, flags=re.S)
        open(p, 'w', encoding='utf-8').write(s)
    f = f'{Q}/state{k}.pptx'
    with zipfile.ZipFile(f, 'w', zipfile.ZIP_DEFLATED) as z:
        z.write(U + '/[Content_Types].xml', '[Content_Types].xml')
        for root, _, files in os.walk(U):
            for fn in files:
                full = os.path.join(root, fn); rel = os.path.relpath(full, U)
                if rel != '[Content_Types].xml':
                    z.write(full, rel)
    for attempt in range(2):          # LibreOffice sometimes fails on its first start
        r = subprocess.run(SOFFICE + ['--headless', '--convert-to', 'pdf', '--outdir', Q, f], capture_output=True, text=True)
        if os.path.exists(f'{Q}/state{k}.pdf'):
            break
    if not os.path.exists(f'{Q}/state{k}.pdf'):
        raise SystemExit('LibreOffice did not produce a PDF. Set SOFFICE to the command that starts it.\n' + (r.stdout + r.stderr)[-600:])
    subprocess.run(['pdftoppm', '-png', '-r', '72', f'{Q}/state{k}.pdf', f'{Q}/st{k}'], check=True)
    shutil.rmtree(U)
tiles = {}
for k in range(maxk + 1):
    for f in sorted(glob.glob(f'{Q}/st{k}-*.png')):
        si = int(re.search(r'-(\d+)\.png', f).group(1)) - 1
        if k <= len(anim[si]['clicks']):
            tiles[(si, k)] = Image.open(f).convert('RGB')
w, h = tiles[(0, 0)].size; PER = 3
for part in range(0, len(anim), PER):
    rows = range(part, min(part + PER, len(anim)))
    cols = max(len(anim[si]['clicks']) + 1 for si in rows)
    sh = Image.new('RGB', (cols * (w + 6), len(rows) * (h + 6)), (70, 70, 70))
    for r, si in enumerate(rows):
        for k in range(len(anim[si]['clicks']) + 1):
            sh.paste(tiles[(si, k)], (k * (w + 6), r * (h + 6)))
    sh.save(f'{Q}/sheet{part // PER}.png'); print(f'{Q}/sheet{part // PER}.png', sh.size)
