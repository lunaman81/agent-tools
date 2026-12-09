"""Assemble an interactive page from a renderAt(t) production folder.
usage: python3 build_page.py <prod_dir> <out_dir> "<title>" "<subtitle>" """
import shutil, subprocess, sys, os
from pathlib import Path
prod, out, title, sub = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3], sys.argv[4]
here = Path(__file__).resolve().parent
out.mkdir(parents=True, exist_ok=True)
scripts = []
for f in ['timeline.js', 'bets.js', 'usmap.js', 'animation.js']:
    if (prod / f).exists():
        shutil.copy(prod / f, out / f); scripts.append(f'<script src="{f}"></script>')
shutil.copy(here / 'player.js', out / 'player.js')
# browsers at scaled sizes render mono labels slightly wider than the capture: give pills a little slack
anim = out / 'animation.js'
if anim.exists(): anim.write_text(anim.read_text().replace('s.length*size*.58+28', 's.length*size*.64+32'))
ff = os.environ.get('FFMPEG', 'ffmpeg')
mp3 = out / 'narration.mp3'
if not mp3.exists() or mp3.stat().st_mtime < (prod / 'narration.wav').stat().st_mtime:
    subprocess.run([ff, '-v', 'error', '-y', '-i', str(prod / 'narration.wav'), '-ac', '1', '-b:a', '96k', str(mp3)], check=True)
html = (here / 'index.template.html').read_text().replace('{{TITLE}}', title).replace('{{SUBTITLE}}', sub).replace('{{SCRIPTS}}', '\n'.join(scripts))
(out / 'index.html').write_text(html)
print('built', out, sum(f.stat().st_size for f in out.iterdir()) // 1024, 'KB')
