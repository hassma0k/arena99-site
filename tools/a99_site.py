#!/usr/bin/env python3
"""Arena 99 site chrome (run from the site root after build-lessons.mjs writes lessons/).

What it does, idempotently:
  - a sticky top menu on every lesson, laws, lessons-index and math-topic page
    (home, lessons, laws, math questions, language switch, get the app)
  - breadcrumbs (home > lessons > subject) on unit pages
  - link previews: og:image / og:url / twitter card per page type
  - a short app card at the end of each unit page, the laws page and the lessons index
  - subject anchors and chips on the lessons index
  - writes the home pages index.html (Arabic) and index.en.html (English)

Usage:  python3 tools/a99_site.py      (safe to run again; it removes what it added before re-adding)
"""
import os, re, glob, html, json

BASE = 'https://hassma0k.github.io/arena99-site'
APP = 'https://apps.apple.com/sa/app/id6809119944'
OGV = '2026-12'  # bump to refresh WhatsApp's cached previews

SUBJ = {
    'phys': ('الفيزياء', 'Physics'), 'chem': ('الكيمياء', 'Chemistry'),
    'bio': ('الأحياء', 'Biology'), 'math': ('الرياضيات', 'Mathematics'),
}
ORDER = ['phys', 'chem', 'bio', 'math']

ICON = ('<svg viewBox="0 0 64 64" aria-hidden="true"><rect width="64" height="64" rx="14" fill="#0F766E"/>'
        '<g fill="none" stroke="#fff" stroke-width="4.6" stroke-linecap="round"><circle cx="23" cy="27" r="8"/>'
        '<path d="M31 27l-3 18"/><circle cx="42" cy="27" r="8"/><path d="M50 27l-3 18"/></g></svg>')

T = {
    'ar': dict(brand='ساحة 99', home='الرئيسية', lessons='الدروس', laws='القوانين', topics='مسائل رياضيات',
               other='EN', get='حمّل التطبيق', get_android='افتح التطبيق', dir='rtl'),
    'en': dict(brand='Arena 99', home='Home', lessons='Lessons', laws='Formula sheets', topics='Math questions',
               other='عربي', get='Get the app', get_android='Open the app', dir='ltr'),
}

MS, ME = '<!--a99:', '-->'


def mark(name, body):
    return f'{MS}{name}{ME}{body}{MS}/{name}{ME}'


def unmark(t, name):
    return re.sub(re.escape(f'{MS}{name}{ME}') + '.*?' + re.escape(f'{MS}/{name}{ME}'), '', t, flags=re.S)


def header(lang, R, alt, active):
    t = T[lang]
    items = [('home', f'{R}index.html' if lang == 'ar' else f'{R}index.en.html', t['home']),
             ('lessons', f'{R}lessons/index.{lang}.html', t['lessons']),
             ('laws', f'{R}lessons/{lang}/laws.html', t['laws'])]
    nav = ''.join(f'<a href="{h}"{" aria-current=page" if k == active else ""}>{x}</a>' for k, h, x in items)
    home = items[0][1]
    alt_label = 'English' if lang == 'ar' else 'العربية'
    return (f'<header class="a99h" dir="{t["dir"]}"><div class="a99h-in">'
            f'<a class="a99h-brand" href="{home}">{ICON}<span>{t["brand"]}</span></a>'
            f'<nav class="a99h-nav" aria-label="{t["home"]}">{nav}</nav>'
            f'<a class="a99h-lang" href="{alt}" hreflang="{"en" if lang == "ar" else "ar"}" aria-label="{alt_label}">{t["other"]}</a>'
            f'<a class="a99h-get a99-get" href="{APP}">{t["get"]}</a>'
            f'</div></header>')


def head_extra(R, img, url):
    return (f'<link rel="stylesheet" href="{R}assets/site/a99.css?v=20261221d">'
            f'<meta property="og:url" content="{url}"><meta property="og:type" content="website">'
            f'<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">'
            f'<meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="{img}">')


def set_og_image(t, img):
    if 'property="og:image"' in t:
        return re.sub(r'<meta property="og:image" content="[^"]*">', f'<meta property="og:image" content="{img}">', t, count=1)
    return t.replace('</head>', f'<meta property="og:image" content="{img}"></head>', 1)


APPCARD = {
    'unit': {
        'ar': ('بعد ما تقرأ الوحدة', 'تدرّب على أسئلتها في تطبيق ساحة 99',
               ['أسئلة مرتبة على وحدات كتبك، ولكل خيار خاطئ سببه',
                'مهمة يومية من مستواك، مجانًا',
                'ومع الباقة: سجلّك وتقدّمك في كل مادة، وأخطاؤك ترجع لك حتى تتقنها'],
               'التحميل والتدريب بلا حد مجانيان، والباقة اختيارية لمن يريد سجلّه وتقدّمه ودفتر أخطائه والحل الكامل.'),
        'en': ('Read the unit?', 'Practise its questions in the Arena 99 app',
               ['Questions sorted by the units of your books, with the reason behind every wrong option',
                'A daily mission from your level, free',
                'With the pack: your record and progress in each subject, and your mistakes come back until you master them'],
               'The download and unlimited practice are free. The pack is optional, for your record, progress, mistakes notebook and full solutions.'),
    },
    'laws': {
        'ar': ('احفظها، لا تقرأها فقط', 'بطاقات القوانين في تطبيق ساحة 99',
               ['666 بطاقة: تتذكر القانون ثم تقلب البطاقة',
                'البطاقة ترجع لك في وقتها حتى تثبت',
                'وأسئلة تدريب على كل وحدة، ولكل خيار خاطئ سببه'],
               'بطاقات القوانين والتدريب مجانية في التطبيق.'),
        'en': ('Memorise them, don\u2019t just read them', 'Formula cards in the Arena 99 app',
               ['666 cards: recall the law, then flip the card',
                'Each card comes back at the right time until it sticks',
                'Plus practice questions on every unit, with the reason behind every wrong option'],
               'Formula cards and practice are free in the app.'),
    },
}


def appcard(kind, lang):
    k, h, items, small = APPCARD[kind][lang]
    t = T[lang]
    lis = ''.join(f'<li>{x}</li>' for x in items)
    return (f'<aside class="a99app"><span class="k">{k}</span><h3>{h}</h3><ul>{lis}</ul>'
            f'<a class="a99app-btn a99-get" href="{APP}">{t["get"]}</a>'
            f'<small>{small}</small></aside>')


# Cairo draws a lone ز like a Latin "j" (and ر close to it). A lone ز/ر (a symbol such as ز for time) is drawn in
# Amiri instead, from a 1 KB subset font (assets/site/amiri-zr.woff2, SIL OFL). Letters inside words are untouched.
_AR = '\u0610-\u061A\u0620-\u065F\u0670-\u06D3'  # letters, tatweel and harakat (a shadda before ز keeps it inside a word)
_ZR = re.compile('(?<![' + _AR + '])([\u0631\u0632])(?![' + _AR + '])')


def zr(t):
    t = re.sub(r'<(t?span) class="am-zr">([\u0631\u0632])</\1>', r'\2', t)  # undo, then redo: idempotent
    out = []
    in_body = False; skip = 0; in_svgtext = False; last_tag = ''
    for part in re.split(r'(<[^>]+>)', t):
        if part.startswith('<'):
            tag = part.lower()
            if tag.startswith('<body'): in_body = True
            elif re.match(r'<(script|style|title)\b', tag): skip += 1
            elif re.match(r'</(script|style|title)\b', tag): skip = max(0, skip - 1)
            elif re.match(r'<text\b', tag): in_svgtext = True
            elif tag.startswith('</text'): in_svgtext = False
            out.append(part); last_tag = part
            continue
        if in_body and not skip and part and 'am-zr' not in last_tag:
            w = '<tspan class="am-zr">' if in_svgtext else '<span class="am-zr">'
            e = '</tspan>' if in_svgtext else '</span>'
            part = _ZR.sub(lambda m: w + m.group(1) + e, part)
        out.append(part)
    return ''.join(out)


def write(path, t):
    with open(path, 'w', encoding='utf-8') as f:
        f.write(zr(t))


def common(t, lang, R, alt, active, img, url):
    t = unmark(t, 'head'); t = unmark(t, 'header'); t = unmark(t, 'card')
    t = re.sub(r'<div class="top">.*?</div>', '', t, count=1, flags=re.S)
    t = set_og_image(t, img)
    t = t.replace('</head>', mark('head', head_extra(R, img, url)) + '</head>', 1)
    t = re.sub(r'<body([^>]*)>', lambda m: f'<body{m.group(1)}>' + mark('header', header(lang, R, alt, active)), t, count=1)
    # the site is for studying; tests live in the app (his rule, 21 Dec): drop any old Android web-app hook
    t = re.sub(r' data-android="[^"]*"', '', t)
    t = re.sub(r'<a class="(cta2?)" href="' + re.escape(APP) + '"', lambda m: f'<a class="{m.group(1)} a99-get" href="{APP}"', t)
    t = t.replace('a99-get a99-get', 'a99-get')
    t = t.replace('اختبر نفسك في هذا الدرس · مجانًا', 'اختبر نفسك في هذا الدرس في التطبيق')
    t = t.replace('Test yourself on this lesson · free', 'Test yourself on this lesson in the app')
    # the lesson's test button always goes straight to the App Store (his words, 21 Dec: "Always the App Store")
    t = re.sub(r'<a class="cta" href="[^"]*/t\.html[^"]*">(اختبر نفسك في هذا الدرس في التطبيق|Test yourself on this lesson in the app)</a>',
               lambda m: f'<a class="cta a99-get" href="{APP}">{m.group(1)}</a>', t)
    # one call to action per lesson (his words, 21 Dec): keep the test button, drop the second "practise" line
    t = re.sub(r'<a class="cta2[^"]*" href="' + re.escape(APP) + r'">(?:تدرّب على هذا الدرس في التطبيق|Practise this lesson in the app)</a>', '', t)
    return t


def do_unit(path, lang):
    name = os.path.basename(path)
    s = name.split('-')[0]
    other = 'en' if lang == 'ar' else 'ar'
    t = open(path, encoding='utf-8').read()
    img = f'{BASE}/og-lessons-{lang}-{OGV}.jpg'
    t = common(t, lang, '../../', f'../{other}/{name}', 'lessons', img, f'{BASE}/lessons/{lang}/{name}')
    home = '../../index.html' if lang == 'ar' else '../../index.en.html'
    lbl = T[lang]
    sub = SUBJ[s][0 if lang == 'ar' else 1]
    crumb = (f'<div class="crumb a99crumb"><a href="{home}">{lbl["home"]}</a> › <a href="../index.{lang}.html">{lbl["lessons"]}</a>'
             f' › <a href="../index.{lang}.html#{s}">{sub}</a></div>')
    t = re.sub(r'<div class="crumb">.*?</div>', crumb, t, count=1, flags=re.S)
    t = t.replace('<div class="crumb a99crumb">', '<div class="crumb a99crumb">', 1)
    t = t.replace('<footer>', mark('card', appcard('unit', lang)) + '<footer>', 1)
    write(path, t)


def do_laws(path, lang):
    other = 'en' if lang == 'ar' else 'ar'
    t = open(path, encoding='utf-8').read()
    img = f'{BASE}/og-laws-{lang}-{OGV}.jpg'
    t = common(t, lang, '../../', f'../{other}/laws.html', 'laws', img, f'{BASE}/lessons/{lang}/laws.html')
    # the generic "practise this lesson" button at the end of the laws page becomes the laws card
    t = re.sub(r'<a class="cta a99-get" href="' + re.escape(APP) + r'"[^>]*>[^<]*</a>(?=<footer>)', '', t, count=1)
    t = t.replace('<footer>', mark('card', appcard('laws', lang)) + '<footer>', 1)
    write(path, t)


def do_lessons_index(path, lang):
    other = 'en' if lang == 'ar' else 'ar'
    t = open(path, encoding='utf-8').read()
    img = f'{BASE}/og-lessons-{lang}-{OGV}.jpg'
    t = common(t, lang, '../', f'index.{other}.html', 'lessons', img, f'{BASE}/lessons/index.{lang}.html')
    t = unmark(t, 'chips')
    names = [SUBJ[s][0 if lang == 'ar' else 1] for s in ORDER]
    for s, n in zip(ORDER, names):
        t = re.sub(r'<h2 class="subj"(?: id="\w+")?>' + re.escape(n) + '</h2>', f'<h2 class="subj" id="{s}">{n}</h2>', t, count=1)
    chips = '<nav class="a99chips">' + ''.join(f'<a href="#{s}">{n}</a>' for s, n in zip(ORDER, names)) + '</nav>'
    t = re.sub(r'(<p class="sub">.*?</p>)', lambda m: m.group(1) + mark('chips', chips), t, count=1, flags=re.S)
    t = t.replace('<footer>', mark('card', appcard('unit', lang)) + '<footer>', 1)
    write(path, t)


def do_topic(path):
    t = open(path, encoding='utf-8').read()
    name = os.path.basename(path)
    img = f'{BASE}/topics/og.jpg'
    t = common(t, 'ar', '../', '../lessons/index.en.html', '', img, f'{BASE}/topics/{name}')
    # multiple-choice practice is app-only: the page stays reachable for old links but leaves search and the menu
    t = re.sub(r'<meta name="robots" content="[^"]*">', '<meta name="robots" content="noindex,follow">', t, count=1)
    t = t.replace('، ثم العب جولة مجانًا من المتصفح أو من الآيفون.', '، والمزيد من التدريب في تطبيق ساحة 99.')
    t = t.replace('لتجربة جولة كاملة، العب من المتصفح بدون تسجيل.', 'وللتدريب على أسئلة أكثر واختبار نفسك، حمّل تطبيق ساحة 99.')
    t = re.sub(r'<section class="cta"><h2>العب جولة من المتصفح</h2>.*?</section>',
               '<section class="cta"><h2>تدرّب واختبر نفسك في التطبيق</h2>'
               '<p>أسئلة أكثر على كل وحدة، ولكل خيار خاطئ سببه، والتدريب بلا حد مجاني. ومع الباقة ترجع لك أخطاؤك حتى تتقنها. على الآيفون والآيباد.</p>'
               f'<div class="btns"><a class="btn p a99-get" href="{APP}">حمّل تطبيق ساحة 99</a>'
               '<a class="btn s" href="../lessons/index.ar.html">ادرس الدروس مجانًا</a></div></section>', t, count=1, flags=re.S)
    # topic pages keep their own og image (made for them); restore it if it differed
    t = re.sub(r'<p class="crumbs"><a href="\.\./index\.html">ساحة 99</a>', '<p class="crumbs"><a href="../index.html">الرئيسية</a>', t, count=1)
    write(path, t)


def unit_data():
    out = {}
    for lang in ('ar', 'en'):
        t = open(f'lessons/index.{lang}.html', encoding='utf-8').read()
        secs = re.split(r'<h2 class="subj"[^>]*>', t)[1:]
        for s, sec in zip(ORDER, secs):
            units = re.findall(r'href="\w\w/(\w+-u\d+)\.html"><span>(.*?)<br><small><bdi>.*?</bdi></small></span><small>(\d+)[^<]*</small>(<span class="badge">)?', sec)
            out.setdefault(s, {})[lang] = [(u, html.unescape(n), int(c), bool(b)) for u, n, c, b in units]
    return out


def main():
    os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    for lang in ('ar', 'en'):
        for p in sorted(glob.glob(f'lessons/{lang}/*-u*.html')):
            do_unit(p, lang)
        do_laws(f'lessons/{lang}/laws.html', lang)
        do_lessons_index(f'lessons/index.{lang}.html', lang)
    for p in sorted(glob.glob('topics/*.html')):
        do_topic(p)
    import a99_home
    a99_home.build(unit_data(), header, BASE, APP, OGV, T, ICON)
    print('ok')


if __name__ == '__main__':
    import sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    main()
