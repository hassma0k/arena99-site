"""Both store buttons (App Store and the Android test) under the title of every lesson and topic page.

    python tools/a99_two.py

Safe to run again; run it after a99_site.py or the lesson build, which write the pages without this row.
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
APPLE = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M16.4 12.9c0-2.3 1.9-3.4 2-3.5-1.1-1.6-2.8-1.8-3.4-1.8-1.4-.2-2.8.8-3.5.8-.7 0-1.8-.8-3-.8-1.5 0-3 .9-3.8 2.3-1.6 2.8-.4 7 1.2 9.3.8 1.1 1.7 2.4 2.9 2.3 1.2 0 1.6-.7 3-.7s1.8.7 3 .7c1.3 0 2.1-1.1 2.8-2.2.9-1.3 1.3-2.5 1.3-2.6 0 0-2.5-1-2.5-3.8zM14.1 6.1c.6-.8 1.1-1.9 1-3-1 0-2.1.6-2.8 1.4-.6.7-1.2 1.8-1 2.9 1.1.1 2.2-.5 2.8-1.3z"/></svg>'
ANDROID = re.search(r'href="android\.html">(<svg.*?</svg>)', (ROOT / 'index.html').read_text(encoding='utf-8'), re.S).group(1)
T = {'ar': ('للآيفون والآيباد', 'حمّل من App Store', 'نسخة تجريبية مجانية', 'أندرويد: انضم للتجربة', 'android.html'),
     'en': ('iPhone and iPad', 'Download on the App Store', 'Free test version', 'Android: join the test', 'android.en.html')}
CSS = """
/* a99_two.py: both store buttons under the title */
.a99two{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin:12px 0 18px;max-width:520px;font-family:Cairo,"Geeza Pro","SF Arabic",system-ui,sans-serif}
.a99two a{display:flex;align-items:center;gap:9px;min-height:58px;padding:7px 12px;border-radius:14px;background:var(--h-teal,#0F766E);color:var(--h-tealink,#fff)!important;text-decoration:none;line-height:1.35}
.a99two a+a{background:transparent;color:var(--h-teal,#0F766E)!important;box-shadow:inset 0 0 0 2px var(--h-teal,#0F766E)}
.a99two svg{width:24px;height:24px;flex:none}.a99two span{min-width:0}.a99two small{display:block;font-size:12px;font-weight:700}.a99two b{display:block;font-size:14.5px;font-weight:900}
.a99two a:focus-visible{outline:3px solid var(--h-ink,#1C1917);outline-offset:2px}
@media print{.a99two{display:none}}
"""
VERSION = '20261229a'

n = 0
for p in sorted([*ROOT.glob('lessons/**/*.html'), *ROOT.glob('topics/*.html')]):
    raw = p.read_bytes().decode('utf-8')
    store = re.search(r'href="(https://apps\.apple\.com/[^"]+)"', raw)
    if not store or '</h1>' not in raw:
        continue
    lang = 'en' if re.search(r'<html lang="en"', raw) else 'ar'
    a, b, c, d, page = T[lang]
    up = '../' * (len(p.relative_to(ROOT).parts) - 1)
    row = (f'<!--a99:two--><div class="a99two"><a class="a99-get" href="{store.group(1)}">{APPLE}<span><small>{a}</small><b>{b}</b></span></a>'
           f'<a href="{up}{page}">{ANDROID}<span><small>{c}</small><b>{d}</b></span></a></div><!--a99:/two-->')
    s = re.sub(r'<!--a99:two-->.*?<!--a99:/two-->', '', raw, flags=re.S)
    s = re.sub(r'(</h1>(?:\s*<(p|div) class="(?:sub|lead)">.*?</\2>)?)', lambda m: m.group(1) + row, s, count=1, flags=re.S)
    s = re.sub(r'a99\.css\?v=[\w]+', f'a99.css?v={VERSION}', s)
    if s != raw:
        p.write_bytes(s.encode('utf-8'))
        n += 1
css = ROOT / 'assets/site/a99.css'
s = css.read_text(encoding='utf-8')
if '.a99two' not in s:
    css.write_text(s.rstrip('\n') + '\n' + CSS.lstrip('\n'), encoding='utf-8', newline='\n')
print(n, 'pages changed')
