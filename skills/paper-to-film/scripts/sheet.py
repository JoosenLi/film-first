"""Contact sheet of a video at given times, to look at before a full render.  usage: sheet.py video out.png t1 t2 ..."""
import sys, subprocess
from PIL import Image
v, out, ts = sys.argv[1], sys.argv[2], [float(x) for x in sys.argv[3:]]
ims = []
for i, t in enumerate(ts):
    f = f'/tmp/_sheet_{i}.png'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t), '-i', v, '-frames:v', '1', '-vf', 'scale=854:-1', f], check=True)
    ims.append(Image.open(f).convert('RGB'))
cols = 2 if len(ims) <= 4 else 3
w, h = ims[0].size; rows = (len(ims) + cols - 1) // cols
sh = Image.new('RGB', (cols * w + (cols - 1) * 6, rows * h + (rows - 1) * 6), (60, 60, 60))
for i, im in enumerate(ims):
    sh.paste(im, ((i % cols) * (w + 6), (i // cols) * (h + 6)))
sh.save(out)
