"""Finish the deck.   usage: FILM_DIR=project python post.py "Deck name"
stage1.pptx (from build.js) -> out/<Deck name>.pptx with:
  * the theme colours from META (so every colour in the deck is a theme colour and can be restyled in one place),
  * a fade transition on every slide (it plays by itself when the last click turns the page),
  * the click animations: per click, new elements fade in and replaced ones disappear at the same moment;
    a build GIF plays once and is then swapped, automatically, for the finished layout (a still or an in-place loop)."""
import json, re, os, sys, shutil, zipfile
W = os.environ.get('FILM_DIR', os.getcwd()); D = W + '/deck'; name = sys.argv[1]
meta = json.load(open(D + '/spec.json'))['meta']; anim = json.load(open(D + '/anim.json'))
U = D + '/unpacked'; shutil.rmtree(U, ignore_errors=True)
zipfile.ZipFile(D + '/stage1.pptx').extractall(U)

# ---- theme
col = dict(dk1='ECE9E2', lt1=meta['bg'], dk2='7E8590', lt2='10141C', accent1='58C4DD', accent2='FFD166', accent3='FF7A90', accent4='9ADE8B',
           accent5='2A303B', accent6='B9BEC7', hlink='58C4DD', folHlink='7E8590')
col.update(meta.get('colors', {}))
p = U + '/ppt/theme/theme1.xml'; t = open(p, encoding='utf-8').read()
scheme = '<a:clrScheme name="Film">' + ''.join(f'<a:{k}><a:srgbClr val="{v.upper()}"/></a:{k}>' for k, v in col.items()) + '</a:clrScheme>'
t, n = re.subn(r'<a:clrScheme.*?</a:clrScheme>', scheme, t, flags=re.S); assert n == 1
open(p, 'w', encoding='utf-8').write(t)

# ---- transitions and click animations
class Q:
    def __init__(self): self.n = 2
    def id(self): self.n += 1; return self.n

def vis(q, spid, node, show, fade, delay=0):
    cls, pid = ('entr', 10 if fade else 1) if show else ('exit', 1)
    x = (f'<p:par><p:cTn id="{q.id()}" presetID="{pid}" presetClass="{cls}" presetSubtype="0" fill="hold" nodeType="{node}"><p:stCondLst><p:cond delay="{delay}"/></p:stCondLst><p:childTnLst>'
         f'<p:set><p:cBhvr><p:cTn id="{q.id()}" dur="1" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst></p:cTn><p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl><p:attrNameLst><p:attrName>style.visibility</p:attrName></p:attrNameLst></p:cBhvr><p:to><p:strVal val="{"visible" if show else "hidden"}"/></p:to></p:set>')
    if show and fade:
        x += f'<p:animEffect transition="in" filter="fade"><p:cBhvr><p:cTn id="{q.id()}" dur="500"/><p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl></p:cBhvr></p:animEffect>'
    return x + '</p:childTnLst></p:cTn></p:par>'

def group(q, ids, enter, exit_, first_node, fade, at=0, delay=0):
    """one step of a click sequence. `at`: when the step starts within its click (ms); `delay`: each effect's own Delay, as PowerPoint's
    animation pane shows it. The swap after a build is 'After Previous' with a delay of the build's length."""
    eff = ''; node = first_node
    for nm in enter:
        eff += vis(q, ids[nm], node, True, fade, delay); node = 'withEffect'
    for nm in exit_:
        eff += vis(q, ids[nm], node, False, False, delay); node = 'withEffect'
    return f'<p:par><p:cTn id="{q.id()}" fill="hold"><p:stCondLst><p:cond delay="{at}"/></p:stCondLst><p:childTnLst>{eff}</p:childTnLst></p:cTn></p:par>'

TRANS = '<p:transition spd="med"><p:fade/></p:transition>'
for si, a in enumerate(anim):
    p = f'{U}/ppt/slides/slide{si + 1}.xml'
    s = open(p, encoding='utf-8').read()
    ids = {m.group(2): m.group(1) for m in re.finditer(r'<p:cNvPr id="(\d+)" name="([^"]*)"', s)}
    ti = s.find('type="title"')
    if ti > 0:
        ids['@title'] = re.findall(r'<p:cNvPr id="(\d+)"', s[:ti])[-1]
    q = Q(); groups = ''
    if a['auto']:      # the first picture is a build: its swap starts by itself when the slide opens
        au = a['auto']
        groups += (f'<p:par><p:cTn id="{q.id()}" fill="hold"><p:stCondLst><p:cond delay="indefinite"/><p:cond evt="onBegin" delay="0"><p:tn val="2"/></p:cond></p:stCondLst><p:childTnLst>'
                   + group(q, ids, au['enter'], au['exit'], 'afterEffect', False, 0, au['delay']) + '</p:childTnLst></p:cTn></p:par>')
    for c in a['clicks']:
        if not c['enter'] and not c['exit']:
            raise SystemExit(f'slide {si + 1}: a click changes nothing. Every click must change something.')
        inner = group(q, ids, c['enter'], c['exit'], 'clickEffect', True)
        if c.get('after'):
            af = c['after']
            inner += group(q, ids, af['enter'], af['exit'], 'afterEffect', False, 500, max(0, af['delay'] - 500))
        groups += f'<p:par><p:cTn id="{q.id()}" fill="hold"><p:stCondLst><p:cond delay="indefinite"/></p:stCondLst><p:childTnLst>{inner}</p:childTnLst></p:cTn></p:par>'
    timing = ''
    if groups:
        timing = ('<p:timing><p:tnLst><p:par><p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot"><p:childTnLst>'
                  '<p:seq concurrent="1" nextAc="seek"><p:cTn id="2" dur="indefinite" nodeType="mainSeq"><p:childTnLst>' + groups +
                  '</p:childTnLst></p:cTn><p:prevCondLst><p:cond evt="onPrev" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:prevCondLst>'
                  '<p:nextCondLst><p:cond evt="onNext" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:nextCondLst></p:seq></p:childTnLst></p:cTn></p:par></p:tnLst></p:timing>')
    assert '<p:transition' not in s and '<p:timing' not in s
    s = s.replace('</p:sld>', TRANS + timing + '</p:sld>')
    open(p, 'w', encoding='utf-8').write(s)
    print(f"slide {si + 1}: {len(a['clicks'])} clicks" + (', opens with a build' if a['auto'] else '') + f", {sum(1 for c in a['clicks'] if c.get('after'))} builds on click")

# ---- zip ([Content_Types].xml first)
os.makedirs(W + '/out', exist_ok=True); out = f'{W}/out/{name}.pptx'
if os.path.exists(out): os.remove(out)
with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
    z.write(U + '/[Content_Types].xml', '[Content_Types].xml')
    for root, _, files in os.walk(U):
        for f in sorted(files):
            full = os.path.join(root, f); rel = os.path.relpath(full, U)
            if rel != '[Content_Types].xml':
                z.write(full, rel, zipfile.ZIP_STORED if f.lower().endswith(('.gif', '.png', '.jpg', '.jpeg')) else zipfile.ZIP_DEFLATED)
mb = os.path.getsize(out) / 1e6
print(f'{out}: {mb:.1f} MB' + ('  !! over 100 MB: lower gif_width or gif_fps' if mb > 100 else ''))
