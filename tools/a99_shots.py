#!/usr/bin/env python3
"""App pictures of the home page: phone screenshots (1206x2622 PNG) -> assets/landing/app33-<name>-<lang>.webp (540x1174).

Usage:  python3 tools/a99_shots.py <folder>      then  python3 tools/a99_site.py
Reads   iphone-ar-mission.png (next to the headline), iphone-ar-explain.png, iphone-ar-lab.png, iphone-ar-lessonapp.png
        and the same four as iphone-en-*.png if present. A missing file keeps the picture that is there. Needs Pillow."""
import os
import sys
from PIL import Image

src = sys.argv[1]
out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets', 'landing')
for lang in ('ar', 'en'):
    for name, shot in (('mission', 'mission'), ('explain', 'explain'), ('lab', 'lab'), ('lesson', 'lessonapp')):
        p = os.path.join(src, f'iphone-{lang}-{shot}.png')
        if not os.path.exists(p):
            continue
        im = Image.open(p).convert('RGB')
        if im.size != (1206, 2622):
            sys.exit(f'{p} is {im.size}, expected 1206x2622')
        f = os.path.join(out, f'app33-{name}-{lang}.webp')
        im.resize((540, 1174), Image.LANCZOS).save(f, 'WEBP', quality=82, method=6)
        print(f, os.path.getsize(f) // 1024, 'KB')
