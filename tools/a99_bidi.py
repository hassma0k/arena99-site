"""Numbers with a sign or a degree mark inside Arabic text read left to right: «−2» (not «2−»), «90°» (not «°90»), «5 + 3 = 8».

Run last, after a99_symbols.mjs and a99_seo.py:  python3 tools/a99_bidi.py      Safe to run again.
"""
import glob
import os
import re

VOID = {'br', 'img', 'input', 'meta', 'link', 'hr', 'path', 'circle', 'rect', 'line', 'source', 'wbr', 'use', 'polyline', 'polygon', 'ellipse'}
NUM = r'\d+(?:[.,]\d+)*'
SIGN = r'[−–+\-]'
# a plain sum or comparison of numbers, a signed number, or a number with a degree mark
OP = r'(?:\s*[=+−×÷<>≤≥≈/]\s*|\s+[-–]\s+)'
ISLAND = re.compile(rf'(?<![\w.،,\d°]){SIGN}?{NUM}\s?[°%]?(?:{OP}{SIGN}?{NUM}\s?[°%]?)+(?![\w\d])'
                    rf'|(?<![\w\d°)\]])(?<!\d ){SIGN}{NUM}\s?[°%]?(?![\w\d])|(?<![\w\d.]){NUM}\s?°[CF]?(?![\w\d])')
WORD_EQ = re.compile(r'[\u0621-\u064A)]\s*=\s*$')  # «الفرق = 6 - 4 = 2»: the sign belongs to the word, so it becomes «الفرق: 6 - 4 = 2»
ONE = re.compile(rf'{SIGN}?{NUM}\s?[°%]?[CF]?$')


def isolate(text):
    """The text with its islands marked. A sum that is part of an equation in words keeps the direction of the words."""
    out, last, n = [], 0, 0
    for m in ISLAND.finditer(text):
        before, after, x = text[last:m.start()], text[m.end():], m.group(0)
        if not ONE.match(x):
            if WORD_EQ.search(before) and not re.match(r'\s*[×÷+]', after):
                before = re.sub(r'\s*=\s*$', ': ', before)
            elif re.match(r'\s*[×÷+=]', after) or re.search(r'[×÷+=]\s*[^.،؛:()]*$', before):
                continue
        tail = x[len(x.rstrip()):]
        out += [before, f'<bdi dir="ltr">{x.rstrip()}</bdi>{tail}']
        last, n = m.end(), n + 1
    return ''.join(out) + text[last:], n


SKIP_TAGS = {'bdi', 'svg', 'script', 'style', 'title', 'option', 'textarea', 'head'}


def fix(t):
    t = re.sub(rf'<bdi dir="ltr">({NUM})</bdi>(\s?°)', r'<bdi dir="ltr">\1\2</bdi>', t)
    out, stack, n = [], [], 0
    for tok in re.split(r'(<!--.*?-->|<script\b.*?</script>|<style\b.*?</style>|<[^>]+>)', t, flags=re.S):
        if tok.startswith('<'):
            out.append(tok)
            m = re.match(r'<(/?)([a-zA-Z][\w-]*)', tok)
            if not m or tok.startswith(('<script', '<style')) or m.group(2).lower() in VOID or tok.endswith('/>'):
                continue
            tag = m.group(2).lower()
            if m.group(1):
                for i in range(len(stack) - 1, -1, -1):
                    if stack[i][0] == tag:
                        del stack[i:]
                        break
            else:
                stack.append((tag, tag in SKIP_TAGS or 'katex' in tok or 'dir="ltr"' in tok))
            continue
        if tok.strip() and not any(s for _, s in stack):
            tok, k = isolate(tok)
            n += k
        out.append(tok)
    return ''.join(out), n


def main():
    os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    total = 0
    for p in sorted(glob.glob('lessons/ar/*.html')) + ['lessons/index.ar.html', 'guides/jadwal-tahsili/index.html', 'index.html'] + sorted(glob.glob('topics/*.html')):
        raw = open(p, 'rb').read().decode('utf-8')
        if 'dir="rtl"' not in raw[:3000]:
            continue
        new, n = fix(raw)
        if new != raw:
            open(p, 'wb').write(new.encode('utf-8'))
        total += n
    print(f'bidi: {total} numbers isolated')


if __name__ == '__main__':
    main()
