#!/usr/bin/env python3
"""Search step for the Arena 99 site. Run it after the generator (and after a99_two.py); safe to run again.

    python3 tools/a99_seo.py

What it does (everything it adds sits between <!--seo:...--> markers, so it can be replaced):
  - unit pages: their own title and description, Smart App Banner, hreflang (ar, en, x-default), JSON-LD
  - lessons indexes and formula hubs: the same head tags, and links to the study plan and the four law pages
  - builds lessons/<lang>/laws-<subject>.html from laws.html (Arabic ones fetch the Latin formulas only when asked)
  - builds guides/jadwal-tahsili/index.html (the Arabic study plan) from the unit list
  - home pages: the same links, and Android worded as a test to join
  - topic pages: Smart App Banner; sitemap.xml: the new pages and true dates
"""
import glob, html, json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import a99_site as site  # noqa: E402  (header, fonts, page_css, zr and unit_data are shared)

BASE, APP, ORDER, CSSV = site.BASE, site.APP, site.ORDER, site.CSSV
DATE = '2027-01-01'  # the day of the last real change made by this step; change it only with the content
PLAN = 'guides/jadwal-tahsili/'
PLAN_EN = 'guides/tahsili-study-plan/'
# the law to learn by heart each week: number of the law in that week's unit, from 0 (None = no single law fits)
WEEK_LAW = {'phys': [10, 3, 19, 12, 2, 2, 3, 15, 3, 0, 26], 'math': [20, 5, 8, 3, 23, 12, 20, 10, 13, 5, 2], 'chem': [4, 0, 8, 9, 4, 2, 1, 5, 3, 0, 3]}
SLUG = {'phys': 'physics', 'math': 'math', 'chem': 'chemistry', 'bio': 'biology'}
LAW_ORDER = ['phys', 'math', 'chem', 'bio']
AR = {'phys': 'الفيزياء', 'math': 'الرياضيات', 'chem': 'الكيمياء', 'bio': 'الأحياء'}
AR_BARE = {'phys': 'فيزياء', 'math': 'رياضيات', 'chem': 'كيمياء', 'bio': 'أحياء'}
EN = {'phys': 'physics', 'math': 'maths', 'chem': 'chemistry', 'bio': 'biology'}
BRAND = {'ar': 'ساحة 99', 'en': 'Arena 99'}
BANNER = '<meta name="apple-itunes-app" content="app-id=6809119944">'
ETEC = 'https://etec.gov.sa'


def read(p):
    with open(p, encoding='utf-8') as f:
        return f.read()


def save(p, t):
    os.makedirs(os.path.dirname(p) or '.', exist_ok=True)
    if os.path.exists(p) and read(p) == t:
        return
    with open(p, 'w', encoding='utf-8', newline='\n') as f:
        f.write(t)


def mark(name, body):
    return f'<!--seo:{name}-->{body}<!--seo:/{name}-->'


def unmark(t, name=r'[\w-]+'):
    return re.sub(rf'<!--seo:({name})-->.*?<!--seo:/\1-->', '', t, flags=re.S)


def plain(x):
    return ' '.join(html.unescape(re.sub(r'<[^>]+>', '', x)).split())


def first_fit(limit, *options):
    return next((o for o in options if len(o) <= limit), options[-1])


def store(ct):
    return f'{APP}?pt=129365781&amp;ct={ct[:30]}&amp;mt=8'


def ld(*things):
    body = json.dumps({'@context': 'https://schema.org', '@graph': list(things)}, ensure_ascii=False)
    return '<script type="application/ld+json">' + body.replace('</', '<\\/') + '</script>'


def article(lang, title, desc, url):
    org = {'@type': 'Organization', 'name': BRAND[lang], 'url': BASE + '/'}
    return {'@type': 'Article', 'headline': title, 'description': desc, 'inLanguage': lang, 'mainEntityOfPage': url,
            'isAccessibleForFree': True, 'author': org, 'publisher': org}


def crumbs(*items):
    return {'@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': i, 'name': n, 'item': u} for i, (n, u) in enumerate(items, 1)]}


def meta(t, attr, name, value):
    """Replace a <meta> by name or property, or add it after the title."""
    new = f'<meta {attr}="{name}" content="{html.escape(value)}">'
    pat = rf'<meta {attr}="{re.escape(name)}" content="[^"]*">'
    if re.search(pat, t):
        return re.sub(pat, lambda m: new, t, count=1)
    return t.replace('</title>', '</title>' + new, 1)


def head(t, title, desc, pair=None, jsonld='', banner=True):
    """Title, description, previews; pair = (Arabic address, English address) writes the hreflang set."""
    t = unmark(t, 'head')
    t = re.sub(r'<title>.*?</title>', lambda m: f'<title>{html.escape(title, quote=False)}</title>', t, count=1, flags=re.S)
    t = meta(t, 'name', 'description', desc)
    t = meta(t, 'property', 'og:title', title)
    t = meta(t, 'property', 'og:description', desc)
    add = ''
    if banner and 'name="apple-itunes-app"' not in t:
        add += BANNER
    if pair:
        t = re.sub(r'<link rel="alternate" hreflang="[^"]*" href="[^"]*">', '', t)
        add += ''.join(f'<link rel="alternate" hreflang="{h}" href="{u}">'
                       for h, u in (('ar', pair[0]), ('en', pair[1]), ('x-default', pair[0])))
    add += jsonld
    return t.replace('</head>', mark('head', add) + '</head>', 1) if add else t


# ---------------------------------------------------------------- links to the plan and the four law pages
BOX_CSS = ('<style>.seobox{border:2px solid var(--h-teal);background:var(--h-card);border-radius:18px;padding:12px 16px 14px;margin:18px 0}'
           '.seobox b{display:block;font-weight:900;font-size:17px;margin-bottom:8px;color:var(--h-ink)}'
           '.seobox div{display:flex;flex-wrap:wrap;gap:8px}'
           '.seobox a{display:inline-flex;align-items:center;min-height:44px;padding:4px 14px;border-radius:12px;border:1px solid var(--h-line);font-weight:800;font-size:14.5px;text-decoration:none;color:var(--h-teal)}'
           '.seobox a.main{background:var(--h-teal);color:var(--h-tealink);border-color:var(--h-teal)}'
           '@media print{.seobox{display:none}}</style>')


def box(lang, up, plan=True, skip=''):
    """up = path from the page to the site root."""
    if lang == 'ar':
        h, p, name = 'خطة المذاكرة وقوانين كل مادة', 'جدول مذاكرة تحصيلي: 12 أسبوعًا', lambda s: f'قوانين {AR[s]}'
    else:
        h, p, name = 'Study plan and formula sheets', '12-week Tahsili study plan', lambda s: f'{EN[s].capitalize()} formulas'
    links = f'<a class="main" href="{up}{PLAN if lang == 'ar' else PLAN_EN}">{p}</a>' if plan else ''
    links += ''.join(f'<a href="{up}lessons/{lang}/laws-{SLUG[s]}.html">{name(s)}</a>' for s in LAW_ORDER if s != skip)
    return mark('links', BOX_CSS + f'<nav class="seobox" aria-label="{h}"><b>{h}</b><div>{links}</div></nav>')


# ---------------------------------------------------------------- unit pages, indexes
def unit(path, lang):
    name = os.path.basename(path)
    s = name.split('-')[0]
    t = unmark(read(path))
    u = plain(re.search(r'<h1>(.*?)</h1>', t, re.S).group(1))
    if lang == 'ar':
        core = f'{u} تحصيلي: شرح وقوانين وأخطاء شائعة'
        title = first_fit(65, f'{core} | {AR_BARE[s]}', core, f'{u} تحصيلي: شرح وقوانين | {AR_BARE[s]}', f'{u} تحصيلي: شرح وقوانين', f'{u} تحصيلي')
        desc = first_fit(154, f'{u} في {AR[s]} للتحصيلي العلمي: الشرح، القوانين، مثال محلول، وأشهر الأخطاء. مجانًا من ساحة 99.',
                         f'{u} للتحصيلي: الشرح، القوانين، مثال محلول، وأشهر الأخطاء. مجانًا من ساحة 99.')
        trail = ('دروس التحصيلي', AR[s])
    else:
        title = first_fit(65, f'{u}: Tahsili {EN[s]} lesson, laws and common mistakes', f'{u}: Tahsili {EN[s]} lesson and laws', f'{u}: Tahsili {EN[s]} lesson', f'{u} | Tahsili')
        desc = first_fit(154, f'{u} for the Tahsili science test: explanation, formulas, a worked example and the usual traps. Free from Arena 99.',
                         f'{u} for Tahsili: explanation, formulas, a worked example and the usual traps. Free from Arena 99.')
        trail = ('Tahsili lessons', EN[s].capitalize())
    pair = (f'{BASE}/lessons/ar/{name}', f'{BASE}/lessons/en/{name}')
    url = pair[0 if lang == 'ar' else 1]
    index = f'{BASE}/lessons/index.{lang}.html'
    save(path, head(t, title, desc, pair, ld(crumbs((trail[0], index), (trail[1], f'{index}#{s}'), (u, url)), article(lang, title, desc, url))))


def lessons_index(lang, n):
    path = f'lessons/index.{lang}.html'
    t = unmark(read(path))
    title = 'دروس التحصيلي العلمي · ساحة 99' if lang == 'ar' else 'Tahsili science lessons · Arena 99'
    desc = (f'{n} درسًا مجانيًا للتحصيلي العلمي في الفيزياء والكيمياء والأحياء والرياضيات، مرتبة على وحدات كتبك، مع القوانين والأخطاء الشائعة.' if lang == 'ar'
            else f'{n} free Tahsili science lessons in physics, chemistry, biology and maths, sorted by the units of the books, with laws and common mistakes.')
    t = head(t, title, desc, (f'{BASE}/lessons/index.ar.html', f'{BASE}/lessons/index.en.html'))
    t = t.replace('<!--a99:/chips-->', '<!--a99:/chips-->' + box(lang, '../'), 1)
    save(path, t)


# ---------------------------------------------------------------- formula sheets
def sections(t):
    """subject -> its <section> in the hub (sections are not nested)."""
    out = {}
    for s in ORDER:
        i = t.index(f'<section class="lesson" id="{s}">')
        out[s] = t[i:t.index('</section>', i) + len('</section>')]
    return out


def span_end(t, start):
    depth = 0
    for m in re.finditer(r'<span\b|</span>', t[start:]):
        depth += -1 if m.group() == '</span>' else 1
        if not depth:
            return start + m.end()
    raise ValueError('unclosed span')


def split_arabic(t):
    """Take the formulas in Arabic symbols out of an Arabic sheet: hidden until the reader asks for them."""
    parts, out, last = [], [], 0
    open_tag = '<span class="nA">'
    i = t.find(open_tag)
    while i >= 0:
        end = span_end(t, i)
        out.append(t[last:i] + f'<span class="nA" data-i="{len(parts)}"></span>')
        parts.append(t[i + len(open_tag):end - len('</span>')])
        last = end
        i = t.find(open_tag, end)
    return ''.join(out) + t[last:], parts


LAZY = ("<style>html[data-m=ar] main.lz .nL{display:inline}</style><script>(function(d){var m=document.querySelector('main.lz'),p;"
        "function load(){p=p||fetch('FILE').then(function(r){if(!r.ok)throw 0;return r.json()}).then(function(a){"
        "m.querySelectorAll('.nA[data-i]').forEach(function(e){e.innerHTML=a[e.getAttribute('data-i')]});m.classList.remove('lz')})"
        ".catch(function(){p=null})}"
        "if(d.getAttribute('data-m')==='ar')load();"
        "document.addEventListener('click',function(e){if(e.target.closest&&e.target.closest('[data-set-m=ar]'))load()})"
        "})(document.documentElement)</script>")

LAW_FIX = '.law .sub{color:var(--ink2)}'  # grey on the grey card was 4.36:1
LAW_CSS = ('<style>' + LAW_FIX + '.seointro{color:var(--ink2);margin:6px 0 10px}.seounits{columns:2;column-gap:22px;margin:12px 0 18px;padding-inline-start:22px}'
           '.seounits li{break-inside:avoid;margin:3px 0;font-weight:700;font-size:15px}@media(max-width:480px){.seounits{columns:1}}'
           '.seolesson{display:inline-block;font-size:14px;font-weight:800;margin:0 0 8px;padding:4px 0}'
           '@media print{.seounits,.seolesson{display:none}main #phys,main #chem,main #bio,main #math{break-before:auto!important}'
           '.a99laws>.seointro{display:none}}</style>')


def law_pages(lang, names):
    hub = unmark(read(f'lessons/{lang}/laws.html'))
    secs = sections(hub)
    total = 0
    for s in LAW_ORDER:
        slug, ar = SLUG[s], lang == 'ar'
        file = f'laws-{slug}.html'
        sec = secs[s]
        n = sec.count('<div class="law">')
        total += n
        sec = re.sub(rf'<!--a99:p-{s}-->.*?<!--a99:/p-{s}-->', '', sec, flags=re.S)
        units = []

        def with_lesson(m):
            u = re.search(r'href="(\w+-u\d+)\.html#', sec[m.end():]).group(1)
            units.append((u, plain(m.group(1))))
            link = f'درس وحدة {plain(m.group(1))} ›' if ar else f'Lesson: {plain(m.group(1))} ›'
            return f'<h3 id="{u}">{m.group(1)}</h3><a class="seolesson" href="{u}.html">{link}</a>'

        sec = re.sub(r'<h3>(.*?)</h3>', with_lesson, sec, flags=re.S)
        assert len(units) == len(names[s]), (s, len(units), len(names[s]))
        k = len(units)
        if ar:
            h1 = f'قوانين {AR[s]} للتحصيلي'
            title = f'قوانين {AR[s]} للتحصيلي: كل القوانين في صفحة واحدة (مجانًا)'
            desc = f'قوانين تحصيلي {AR_BARE[s]}: {n} قانونًا من {k} وحدة في صفحة واحدة، مع شرح قصير ورابط للدرس. اطبعها أو احفظها PDF مجانًا.'
            intro = (f'قوانين تحصيلي {AR_BARE[s]} كلها هنا: {n} قانونًا وقاعدة من {k} وحدة، لكل قانون سطر يوضّحه. '
                     'اختر الوحدة من الفهرس، وغطِّ الصيغة بيدك وحاول تذكّرها قبل أن تنظر. وإن نسيت من أين جاءت، افتح درس الوحدة.')
        else:
            h1 = f'Tahsili {EN[s]} formulas'
            title = f'Tahsili {EN[s]} formulas: every law on one page (free)'
            desc = f'{n} {EN[s]} laws for the Tahsili science test, from {k} units on one page, each explained and linked to its lesson. Free to print.'
            intro = (f'All the Tahsili {EN[s]} laws in one place: {n} laws and rules from {k} units, each with a line that explains it. '
                     'Pick a unit below, cover the formula and try to recall it first. If it does not come back, open the lesson.')
        toc = '<ol class="seounits">' + ''.join(f'<li><a href="#{u}">{html.escape(x, quote=False)}</a></li>' for u, x in units) + '</ol>'

        t = hub
        a = t.index('<h1>')
        b = t.index('<!--a99:card-->')
        two = re.search(r'<!--a99:two-->.*?<!--a99:/two-->', t, re.S)
        tools = re.search(r'<!--a99:tools-->.*?<!--a99:/tools-->', t, re.S).group(0)
        body = (f'<h1>{h1}</h1><p class="seointro">{intro}</p>' + (two.group(0) if two else '') + tools +
                mark('lawcss', LAW_CSS) + toc + sec + box(lang, '../../', plan=True, skip=s))
        t = t[:a] + body + t[b:]
        t = re.sub(r'<!--a99:print-->.*?<!--a99:/print-->',
                   lambda m: '<!--a99:print--><style>' + site.page_css(lang, h1) + '</style><!--a99:/print-->', t, flags=re.S)
        t = re.sub(r'(<!--a99:ph-->.*?<span>)[^<]*(</span></div><!--a99:/ph-->)', lambda m: m.group(1) + h1 + m.group(2), t, count=1, flags=re.S)
        t = re.sub(r'href="' + re.escape(APP) + r'[^"]*"', f'href="{store("guide-laws-" + slug)}"', t)
        pair = (f'{BASE}/lessons/ar/{file}', f'{BASE}/lessons/en/{file}')
        url = pair[0 if ar else 1]
        t = t.replace(f'href="../{"en" if ar else "ar"}/laws.html"', f'href="../{"en" if ar else "ar"}/{file}"')
        t = re.sub(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{url}">', t, count=1)
        t = meta(t, 'property', 'og:url', url)
        hub_url = f'{BASE}/lessons/{lang}/laws.html'
        t = head(t, title, desc, pair, ld(crumbs(('دروس التحصيلي' if ar else 'Tahsili lessons', f'{BASE}/lessons/index.{lang}.html'),
                                                 ('القوانين' if ar else 'Formula sheets', hub_url), (h1, url)),
                                          article(lang, title, desc, url)))
        arabic = f'lessons/{lang}/laws-{slug}.arabic.json'
        if ar:
            t, parts = split_arabic(t)
            save(arabic, json.dumps(parts, ensure_ascii=False, separators=(',', ':')))
            t = t.replace('<main class="a99laws">', '<main class="a99laws lz">', 1)
            t = t.replace('</main>', mark('lazy', LAZY.replace('FILE', os.path.basename(arabic))) + '</main>', 1)
        save(f'lessons/{lang}/{file}', site.zr(t))
    return total


def hub_page(lang, total):
    path = f'lessons/{lang}/laws.html'
    t = unmark(read(path))
    if lang == 'ar':
        title = f'قوانين التحصيلي العلمي: {total} قانونًا في الفيزياء والكيمياء والأحياء والرياضيات'
        desc = f'{total} قانونًا وقاعدة للتحصيلي العلمي في الفيزياء والكيمياء والأحياء والرياضيات، كل قانون بشرح قصير ورابط لدرسه. مجانًا.'
    else:
        title = f'Tahsili formula sheets: {total} laws in physics, chemistry, biology and maths'
        desc = f'{total} laws and rules for the Tahsili science test in physics, chemistry, biology and maths, each linked to its lesson. Free.'
    t = head(t, title, desc, (f'{BASE}/lessons/ar/laws.html', f'{BASE}/lessons/en/laws.html'))
    t = t.replace('<!--a99:/tools-->', '<!--a99:/tools-->' + box(lang, '../../') + mark('lawcss', f'<style>{LAW_FIX}</style>'), 1)
    save(path, t)


# ---------------------------------------------------------------- the study plan
PLAN_CSS = """
:root{--bg:#F5F3EE;--surface:#FBFAF7;--line:#DDD8CE;--ink:#1C1917;--ink2:#44403C;--muted:#635C55;--teal:#0F766E;--soft:#E2EEE9}
@media (prefers-color-scheme:dark){:root{--bg:#121413;--surface:#1A1D1C;--line:#2E3432;--ink:#ECE8E1;--ink2:#D4D0C8;--muted:#A3ACA9;--teal:#5BBDAD;--soft:#1C2E2B}}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%;scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--ink);font:500 17px/1.85 Cairo,"Geeza Pro","SF Arabic",system-ui,sans-serif}
a{color:var(--teal)}main{max-width:860px;margin:0 auto;padding:12px 16px 50px;overflow-wrap:break-word}
h1{font-size:29px;line-height:1.4;margin:8px 0;font-weight:900;text-wrap:balance}h2{font-size:22px;line-height:1.45;margin:34px 0 8px;font-weight:900}
.note{background:var(--soft);border-radius:14px;padding:10px 14px;font-size:15.5px;font-weight:700}
.acts{display:flex;flex-wrap:wrap;gap:10px;margin:14px 0}
.btn{display:inline-flex;align-items:center;justify-content:center;min-height:52px;padding:8px 20px;border-radius:14px;font:800 16px/1.5 Cairo,"Geeza Pro",system-ui,sans-serif;text-decoration:none;cursor:pointer;border:2px solid var(--teal);background:var(--teal);color:#fff}
.btn.alt{background:transparent;color:var(--teal)}
@media (prefers-color-scheme:dark){.btn{color:#0B1F1C}.btn.alt{color:var(--teal)}}
table{width:100%;border-collapse:collapse;table-layout:fixed;background:var(--surface);font-size:14px;line-height:1.6}
th,td{border:1px solid var(--line);padding:6px 8px;text-align:start;vertical-align:top}thead th{background:var(--soft);font-weight:900}
th.w{width:11%}th.c{width:9%}td a{font-weight:700;text-decoration:none;display:inline-block;padding:2px 0}
.days{padding-inline-start:22px}.days li{margin:6px 0}
details{background:var(--surface);border:1px solid var(--line);border-radius:14px;margin:8px 0}summary{cursor:pointer;font-weight:800;padding:12px 16px}details p{margin:0;padding:0 16px 14px;color:var(--ink2)}
.end{background:var(--soft);border-radius:20px;padding:18px;margin-top:34px;text-align:center}.end h2{margin-top:0}.end .acts{justify-content:center}
.ln{display:block;font-weight:700}.lf{display:block;text-align:center;padding:6px 0 4px;overflow-x:auto;overflow-y:hidden;font-size:1.1em;unicode-bidi:isolate}.wl{margin:10px 0}
footer{color:var(--muted);font-size:13.5px;text-align:center;margin-top:30px}footer a{color:var(--muted)}
.sheet-foot{display:none}
@media screen and (max-width:640px){
table,tbody,tr,td,tbody th{display:block;width:100%}thead{display:none}table{background:none}
tr{background:var(--surface);border:1px solid var(--line);border-radius:14px;margin:10px 0;overflow:hidden}
th,td{border:0;border-top:1px solid var(--line)}tbody th{border-top:0;background:var(--soft)}
td::before{content:attr(data-l) ": ";font-weight:900;color:var(--muted)}.wl td::before{display:block;content:attr(data-l);font-size:13px}.wl .lf{font-size:1.2em}}
@page{size:A4;margin:9mm}
@page :first{@bottom-right{content:none}@bottom-left{content:none}}
@media print{
:root{--bg:#fff;--surface:#fff;--soft:#EEF5F2;--line:#bbb;--ink:#111;--ink2:#222;--muted:#444;--teal:#0F766E;color-scheme:light}
body{background:#fff;font-size:10pt;line-height:1.5;-webkit-print-color-adjust:exact;print-color-adjust:exact}
main{max-width:none;padding:0}main>:not(.sheet){display:none!important}.a99h{display:none!important}
.sheet h1{font-size:15pt;margin:0 0 2mm}.sheet h2{font-size:11pt;margin:3mm 0 1mm}
table{font-size:9pt;line-height:1.4}th,td{padding:1mm 1.6mm}td a{color:inherit;padding:0}tr{break-inside:avoid}
.days{margin:0}.days li{margin:0}.sheet-foot{display:block;font-size:8pt;margin-top:3mm;border-top:1px solid #bbb;padding-top:1.5mm}
}
"""


def week_laws(units, lang):
    """A table «law of the week»: name on one line, the formula in English symbols alone on the next, always left to right."""
    ar = lang == 'ar'
    cols = ['phys', 'math', 'chem']
    rows = []
    for w in range(11):
        cells = []
        for s in cols:
            u = units[s][w][0]
            law = read(f'lessons/{lang}/{u}.html').split('<div class="law">')[1 + WEEK_LAW[s][w]]
            name = plain(re.search(r'<b>(.*?)</b>', law, re.S).group(1))
            sym = re.search(r'<!--sym-->(.*?)<!--/sym-->', law, re.S)
            start = law.index('<span class="f">')
            body = sym.group(1) if sym else law[start + len('<span class="f">'):span_end(law, start) - len('</span>')]
            islands = re.findall(r'<bdi dir="ltr" class="a99-m[^"]*">.*?</bdi>', body, re.S) if sym or ar else [body]
            assert islands and '<' in islands[0], (u, name)
            first = re.sub(r'class="a99-m[^"]*"', 'class="a99-m"', islands[0])
            cells.append(f'<td data-l="{(AR if ar else EN)[s] if ar else EN[s].capitalize()}"><span class="ln">{html.escape(name, quote=False)}</span><span class="lf" dir="ltr">{first}</span></td>')
        rows.append(f'<tr><th scope="row">{"الأسبوع" if ar else "Week"} {w + 1}</th>{"".join(cells)}</tr>')
    heads = ''.join(f'<th scope="col">{AR[s] if ar else EN[s].capitalize()}</th>' for s in cols)
    return f'<table class="wl"><thead><tr><th class="w" scope="col">{"الأسبوع" if ar else "Week"}</th>{heads}</tr></thead><tbody>{"".join(rows)}</tbody></table>'


def plan_page(units, lessons, laws):
    url = f'{BASE}/{PLAN}'
    title = 'جدول مذاكرة تحصيلي: 12 أسبوعًا للتحصيلي العلمي (للطباعة)'
    desc = f'جدول مذاكرة تحصيلي من 12 أسبوعًا يوزّع {sum(len(v) for v in units.values())} وحدة على المواد الأربع، مع روتين 30 دقيقة يوميًا وخطة للمتأخر. اطبعه مجانًا.'
    cols = ['phys', 'math', 'chem', 'bio']
    n_units = sum(len(units[s]) for s in cols)
    longest = max(len(units[s]) for s in cols)
    assert longest == 12

    def link(s, u, name):
        return f'<a href="../../lessons/ar/{u}.html">{html.escape(name, quote=False)}</a>'

    rows, per_week = [], []
    for w in range(12):
        cells, count = [], 0
        for s in cols:
            if w < len(units[s]):
                u, name, c, _ = units[s][w]
                count += c
                cell = link(s, u, name)
            else:
                cell = f'مراجعة <a href="../../lessons/ar/laws-{SLUG[s]}.html">قوانين {AR[s]}</a> وأخطائك'
            cells.append(f'<td data-l="{AR[s]}">{cell}</td>')
        per_week.append(count)
        rows.append(f'<tr><th scope="row">الأسبوع {w + 1}</th>{"".join(cells)}<td data-l="عدد الدروس">{count}</td></tr>')
    table = ('<table><thead><tr><th class="w" scope="col">الأسبوع</th>' + ''.join(f'<th scope="col">{AR[s]}</th>' for s in cols) +
             '<th class="c" scope="col">الدروس</th></tr></thead><tbody>' + ''.join(rows) + '</tbody></table>')
    key = {s: [link(s, u, n) for u, n, _, top in units[s] if top] for s in cols}
    late = ''.join(f'<li><b>اليوم {i}، {AR[s]}:</b> {"، ".join(key[s])}.</li>' for i, s in enumerate(cols, 1))
    laws_links = '، '.join(f'<a href="../../lessons/ar/laws-{SLUG[s]}.html">{AR[s]}</a>' for s in cols)
    app = store('guide-jadwal')
    faq = [
        ('متى أبدأ جدول مذاكرة التحصيلي؟', 'ابدأ قبل موعد اختبارك بثلاثة عشر أسبوعًا إن استطعت: 12 أسبوعًا للجدول، وأسبوع للمراجعة. وإن كان الوقت أقل، فادمج أسبوعين في أسبوع وابدأ بالوحدات المعلّمة «الأهم».'),
        ('هل تكفي 30 دقيقة في اليوم؟', 'هي الحد الأدنى الذي لا تتركه، لا كل ما تحتاجه. بها تبقى مستمرًا، ثم تكمل دروس الأسبوع في جلستين أطول في الإجازة. وإذا كانت مادة ضعيفة عندك فأعطها وقتًا أكثر.'),
        ('فاتني أسبوع، ماذا أفعل؟', 'لا تعد من البداية. أكمل أسبوعك الحالي، وخذ من الأسبوع الفائت خلاصة كل درس وقوانينه في يوم الإجازة.'),
        ('هل أحتاج التطبيق لأتبع الجدول؟', f'لا. الدروس ({lessons}) وأوراق القوانين ({laws} قانونًا) مجانية هنا في الموقع. التطبيق للتدريب: فيه 2,536 سؤالًا، ومع كل خيار خاطئ سببه، والتدريب بلا حد مجاني.'),
        ('متى موعد التحصيلي 2027؟', f'تابع الموعد الرسمي في <a href="{ETEC}">موقع هيئة تقويم التعليم والتدريب</a>.'),
    ]
    faq_html = ''.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q, a in faq)
    body = f"""<main>
<div class="sheet">
<h1>جدول مذاكرة تحصيلي: 12 أسبوعًا تعرف فيها ماذا تذاكر اليوم</h1>
<p>هذا جدول مذاكرة تحصيلي جاهز: {n_units} وحدة من الفيزياء والرياضيات والكيمياء والأحياء، موزعة على 12 أسبوعًا، وكل خانة تفتح درسها. إن كنت تشعر أن زملاءك سبقوك، فلا تقارن نفسك بهم. قارن هذا الأسبوع بالذي قبله.</p>
</div>
<p class="note">لا نكتب هنا تواريخ تسجيل أو اختبار. تابع الموعد الرسمي في <a href="{ETEC}">موقع هيئة تقويم التعليم والتدريب</a>، ثم عُدّ منه 13 أسبوعًا إلى الخلف: هذا يوم بدايتك.</p>
<div class="acts"><button type="button" class="btn" onclick="print()">اطبع الجدول (صفحة A4)</button><a class="btn alt a99-get" href="{app}">حمّل ساحة 99 للآيفون</a></div>
<div class="sheet">
<h2>جدول الأسابيع الاثني عشر</h2>
{table}
<h2>روتين كل يوم: 30 دقيقة</h2>
<ol class="days"><li><b>10 دقائق:</b> درس واحد من وحدات الأسبوع: الفكرة، ثم القانون، ثم الأخطاء الشائعة.</li>
<li><b>15 دقيقة:</b> 10 أسئلة على الوحدة نفسها في تطبيق ساحة 99.</li>
<li><b>5 دقائق:</b> اقرأ سبب كل خطأ، واكتبه بكلماتك في سطر واحد.</li></ol>
<p class="sheet-foot">ساحة 99 · <bdi dir="ltr">{BASE.split('//')[1]}/{PLAN}</bdi> · تابع الموعد الرسمي في موقع هيئة تقويم التعليم والتدريب: etec.gov.sa</p>
</div>
<h2>قانون الأسبوع: احفظ واحدًا من كل مادة</h2>
<p>الرموز هنا بالإنجليزية كما في كتابك، والشرح بالعربية. غطِّ القانون، واكتبه من ذاكرتك، ثم اكشفه. وبقية القوانين مع معنى كل رمز في أوراق القوانين: {laws_links}.</p>
{week_laws(units, 'ar')}
<h2>كيف توزّع أيام الأسبوع؟</h2>
<p>دوّر بين المواد: يوم للفيزياء، ويوم للرياضيات، ويوم للكيمياء، ويوم للأحياء، ثم يومان للمادة الأضعف عندك. واليوم السابع راحة أو مراجعة لما كتبته من أخطاء.</p>
<p>ولنكن صادقين: في كل أسبوع من {min(per_week[:11])} إلى {max(per_week[:11])} درسًا (في الأسابيع الأحد عشر الأولى)، والنصف ساعة لا تكملها كلها. خصص جلستين أطول في إجازة نهاية الأسبوع، واقرأ فيهما «الخلاصة» في آخر كل درس باقٍ. ما تتقنه منها تجاوزه، وما تتعثر فيه اقرأ درسه كاملًا.</p>
<h2>كيف أذاكر تحصيلي دون أن أنسى؟</h2>
<p>القراءة وحدها تعطيك إحساسًا بأنك فاهم. السؤال هو الذي يكشف الحقيقة. لذلك لا تنهِ يومك بلا أسئلة، ولا تكتفِ بمعرفة الإجابة الصحيحة: اعرف لماذا اخترت الخطأ. هل نسيت قانونًا؟ خلطت بين مفهومين؟ استعجلت في قراءة السؤال؟ لكل سبب علاج مختلف.</p>
<p>وفي آخر كل أسبوع أعد حل ما أخطأت فيه دون أن تنظر إلى الحل. ثم افتح أوراق قوانين المادة ({laws_links})، وغطِّ الصيغة، وحاول كتابتها من ذاكرتك. خمس دقائق من التذكّر أنفع من نصف ساعة تظليل.</p>
<h2>متأخر؟ خطة أسبوع واحد</h2>
<p>لم يبقَ إلا أسبوع؟ لن تغطي كل شيء، وهذا مقبول. ابدأ بالوحدات التي علّمناها «الأهم» في فهرس دروسنا:</p>
<ol class="days">{late}<li><b>اليوم 5:</b> أوراق القوانين للمواد الأربع، وعلّم ما لا تتذكره.</li>
<li><b>اليوم 6:</b> أسئلة مختلطة بوقت محدد، ثم سبب كل خطأ.</li>
<li><b>اليوم 7:</b> القوانين التي علّمتها وأخطاؤك فقط، ثم نم مبكرًا.</li></ol>
<p>في كل يوم من الأيام الأربعة الأولى اقرأ خلاصة دروس الوحدة وقوانينها، ثم حل أسئلتها.</p>
<h2>الأسبوع الذي قبل الاختبار</h2>
<ol class="days"><li>لا تفتح وحدة جديدة طويلة. راجع ما درسته.</li>
<li>أعد أسئلة أخطائك، خاصة التي أخطأت فيها مرتين.</li>
<li>مرّ على قوانين مادة واحدة كل يوم.</li>
<li>تدرّب مرة أو أكثر بوقت محدد، كأنك في القاعة.</li>
<li>راجع من الجهة الرسمية وقت اختبارك ومكانه وما يلزم إحضاره.</li>
<li>ليلة الاختبار: مراجعة خفيفة ونوم كافٍ. السهر يأخذ منك أكثر مما يعطيك.</li></ol>
<p>لا يضمن أي جدول درجة. لكنه يعطيك شيئًا مهمًا: حين تجلس للمذاكرة لا تضيّع وقتك في سؤال «من أين أبدأ؟».</p>
<h2>أسئلة شائعة</h2>
{faq_html}
<section class="end"><h2>ابدأ أسبوعك الأول الآن</h2><p>افتح تطبيق ساحة 99 على الآيفون وابدأ بأول 4 أسئلة. التدريب مجاني، ومع كل خيار خاطئ سببه.</p>
<div class="acts"><a class="btn a99-get" href="{app}">حمّل التطبيق من App Store</a><a class="btn alt" href="../../android.html">أندرويد: انضم للتجربة</a></div></section>
<footer><a href="../../lessons/index.ar.html">كل الدروس</a> · <a href="../../lessons/ar/laws.html">أوراق القوانين</a> · ساحة 99 · تدريب مستقل غير تابع لأي جهة رسمية</footer>
</main>"""
    header = site.header('ar', '../../', '../tahsili-study-plan/', '').replace(f'href="{APP}"', f'href="{app}"')
    data = ld(crumbs(('ساحة 99', BASE + '/'), ('جدول مذاكرة تحصيلي', url)), article('ar', title, desc, url))
    page = f"""<!doctype html>
<html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title><meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{url}">{BANNER}
<meta property="og:type" content="article"><meta property="og:site_name" content="ساحة 99"><meta property="og:locale" content="ar_SA">
<meta property="og:title" content="{title}"><meta property="og:description" content="{html.escape(desc)}"><meta property="og:url" content="{url}">
<meta property="og:image" content="{BASE}/og-lessons-ar-{site.OGV}.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="../../assets/landing/icon-180.png">
<link rel="alternate" hreflang="ar" href="{BASE}/{PLAN}"><link rel="alternate" hreflang="en" href="{BASE}/{PLAN_EN}"><link rel="alternate" hreflang="x-default" href="{BASE}/{PLAN}">
<link rel="stylesheet" href="../../lessons/katex/katex.min.css">
{site.fonts('../../')}<link rel="stylesheet" href="../../assets/site/a99.css?v={CSSV}">
<style>{PLAN_CSS}</style>{data}</head>
<body>{header}{body}<script src="/from.js" defer></script>
</body></html>
"""
    save(f'{PLAN}index.html', site.zr(page))


def plan_page_en(units, lessons, laws):
    """The same plan for students who take the test in English."""
    url = f'{BASE}/{PLAN_EN}'
    title = 'Tahsili study plan: 12 weeks for the science test, in English'
    cols = ['phys', 'math', 'chem', 'bio']
    n_units = sum(len(units[s]) for s in cols)
    desc = f'A free 12-week Tahsili study plan in English: {n_units} units of physics, maths, chemistry and biology, with one law to learn each week. Print it.'
    link = lambda u, name: f'<a href="../../lessons/en/{u}.html">{html.escape(name, quote=False)}</a>'
    N = {s: EN[s].capitalize() for s in cols}
    rows = []
    for w in range(12):
        cells, count = [], 0
        for s in cols:
            if w < len(units[s]):
                u, name, c, _ = units[s][w]
                count += c
                cell = link(u, name)
            else:
                cell = f'Review the <a href="../../lessons/en/laws-{SLUG[s]}.html">{EN[s]} laws</a> and your mistakes'
            cells.append(f'<td data-l="{N[s]}">{cell}</td>')
        rows.append(f'<tr><th scope="row">Week {w + 1}</th>{"".join(cells)}<td data-l="Lessons">{count}</td></tr>')
    table = ('<table><thead><tr><th class="w" scope="col">Week</th>' + ''.join(f'<th scope="col">{N[s]}</th>' for s in cols) +
             '<th class="c" scope="col">Lessons</th></tr></thead><tbody>' + ''.join(rows) + '</tbody></table>')
    late = ''.join(f'<li><b>Day {i}, {EN[s]}:</b> {", ".join(link(u, n) for u, n, _, top in units[s] if top)}.</li>' for i, s in enumerate(cols, 1))
    sheets = ', '.join(f'<a href="../../lessons/en/laws-{SLUG[s]}.html">{EN[s]}</a>' for s in cols)
    app = store('guide-plan-en')
    faq = [
        ('When should I start?', 'Thirteen weeks before your test if you can: 12 weeks for the plan and one to review. With less time, join two weeks into one and start with the units marked as most important.'),
        ('Is 30 minutes a day enough?', 'It is the minimum that keeps you going, not everything you need. Finish the rest of the week’s lessons in two longer sessions at the weekend.'),
        ('I missed a week. What now?', 'Do not start again. Carry on with this week, and read only the summary and the laws of the week you missed.'),
        ('I study in English but my friends study in Arabic. Can we use the same plan?', 'Yes. The Arabic plan has the same weeks and the same units, and its formulas use the same English symbols. Tap العربية at the top.'),
        ('Do I need the app?', f'No. The {lessons} lessons and {laws} laws are free on this site. The app is for practice: 2,536 questions, with the reason behind every wrong choice. Practice without a limit is free.'),
        ('When is the test?', f'Check the official date, and the language you can take the test in, on the <a href="{ETEC}">Education and Training Evaluation Commission site</a>.'),
    ]
    faq_html = ''.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q, a in faq)
    body = f"""<main>
<div class="sheet">
<h1>Tahsili study plan: 12 weeks, and you always know what to study today</h1>
<p>{n_units} units of physics, maths, chemistry and biology over 12 weeks. Every box opens its lesson, in English. If your classmates seem far ahead, do not measure yourself against them. Compare this week with your last one.</p>
</div>
<p class="note">We print no registration or test dates here. Take the official date from the <a href="{ETEC}">Education and Training Evaluation Commission</a>, count back 13 weeks, and that is your first day.</p>
<div class="acts"><button type="button" class="btn" onclick="print()">Print the plan (one A4 page)</button><a class="btn alt a99-get" href="{app}">Get Arena 99 for iPhone</a></div>
<div class="sheet">
<h2>The 12 weeks</h2>
{table}
<h2>Every day: 30 minutes</h2>
<ol class="days"><li><b>10 minutes:</b> one lesson from this week’s units. The idea, then the law, then the common mistakes.</li>
<li><b>15 minutes:</b> 10 questions on the same unit in the Arena 99 app.</li>
<li><b>5 minutes:</b> read why each wrong answer was wrong, and write it in one line in your own words.</li></ol>
<p class="sheet-foot">Arena 99 · {BASE.split('//')[1]}/{PLAN_EN} · Official date: etec.gov.sa</p>
</div>
<h2>Law of the week: learn one from each subject</h2>
<p>Cover the law, write it from memory, then check. All the others, with the meaning of every symbol, are on the formula sheets: {sheets}.</p>
{week_laws(units, 'en')}
<h2>How to spread the week</h2>
<p>Give each subject a day, then two days to your weakest one. On the seventh day rest, or go over the mistakes you wrote down. Do not end a day without questions: reading makes you feel you understand, and a question shows whether you do.</p>
<h2>Only one week left?</h2>
<p>You will not cover everything, and that is fine. Start with the units we mark as most important:</p>
<ol class="days">{late}<li><b>Day 5:</b> the four formula sheets. Mark what you cannot remember.</li>
<li><b>Day 6:</b> mixed questions against the clock, then the reason behind each mistake.</li>
<li><b>Day 7:</b> only the laws you marked and your own mistakes. Then sleep early.</li></ol>
<p>No plan can promise a score. What it gives you is this: when you sit down to study, you no longer lose time asking where to begin.</p>
<h2>Questions</h2>
{faq_html}
<section class="end"><h2>Start your first week now</h2><p>Open Arena 99 on your iPhone and begin with 4 questions. Practice is free, and every wrong choice comes with its reason. The app works in English and Arabic.</p>
<div class="acts"><a class="btn a99-get" href="{app}">Get the app on the App Store</a><a class="btn alt" href="../../android.en.html">Android: join the test</a></div></section>
<footer><a href="../../lessons/index.en.html">All lessons</a> · <a href="../../lessons/en/laws.html">Formula sheets</a> · Arena 99 · Independent practice, not connected to any official body</footer>
</main>"""
    header = site.header('en', '../../', '../jadwal-tahsili/', '').replace(f'href="{APP}"', f'href="{app}"')
    data = ld(crumbs(('Arena 99', BASE + '/index.en.html'), ('Tahsili study plan', url)), article('en', title, desc, url))
    page = f"""<!doctype html>
<html lang="en" dir="ltr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title><meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{url}">{BANNER}
<meta property="og:type" content="article"><meta property="og:site_name" content="Arena 99"><meta property="og:locale" content="en_US">
<meta property="og:title" content="{title}"><meta property="og:description" content="{html.escape(desc)}"><meta property="og:url" content="{url}">
<meta property="og:image" content="{BASE}/og-lessons-en-{site.OGV}.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="../../assets/landing/icon-180.png">
<link rel="alternate" hreflang="ar" href="{BASE}/{PLAN}"><link rel="alternate" hreflang="en" href="{BASE}/{PLAN_EN}"><link rel="alternate" hreflang="x-default" href="{BASE}/{PLAN}">
<link rel="stylesheet" href="../../lessons/katex/katex.min.css">
{site.fonts('../../')}<link rel="stylesheet" href="../../assets/site/a99.css?v={CSSV}">
<style>{PLAN_CSS}</style>{data}</head>
<body>{header}{body}<script src="/from.js" defer></script>
</body></html>
"""
    save(f'{PLAN_EN}index.html', page)


# ---------------------------------------------------------------- home, topics, sitemap
ANDROID_WORDS = [
    ('<small>نسخة تجريبية مجانية</small><b>جرّبه على أندرويد</b>', '<small>نسخة تجريبية مجانية</small><b>أندرويد: انضم للتجربة</b>'),
    ('<small>Free test version</small><b>Try it on Android</b>', '<small>Free test version</small><b>Android: join the test</b>'),
    ('للتحصيلي العلمي · آيفون وأندرويد</span>', 'للتحصيلي العلمي · آيفون وآيباد</span>'),
    ('Tahsili science · iPhone and Android</span>', 'Tahsili science · iPhone and iPad</span>'),
    ('وتجربة أندرويد مفتوحة <a href="android.html">من هنا</a>', 'وعلى أندرويد: <a href="android.html">انضم للتجربة</a>'),
    ('<span>على أندرويد: ثلاث خطوات</span>', '<span>أندرويد: انضم للتجربة</span>'),
    ('an Android early test is open <a href="android.en.html">here</a>', 'on Android you can <a href="android.en.html">join the test</a>'),
    ('<span>On Android: three steps</span>', '<span>Android: join the test</span>'),
    ('<span>Android: three steps</span>', '<span>Android: join the test</span>'),
]


def home(lang):
    path = 'index.html' if lang == 'ar' else 'index.en.html'
    t = unmark(read(path))
    for old, new in ANDROID_WORDS:
        t = t.replace(old, new)
    t = re.sub(r'<link rel="alternate" hreflang="x-default" href="[^"]*">', '', t)
    t = t.replace('<link rel="canonical"', f'<link rel="alternate" hreflang="x-default" href="{BASE}/"><link rel="canonical"', 1)
    assert '<h2 id="study">' in t, path
    t = t.replace('<h2 id="study">', box(lang, '').replace('.seobox{', '.seobox{--h-teal:var(--teal);margin-top:40px!important;') + '<h2 id="study">', 1)
    save(path, t)


def topics():
    for p in glob.glob('topics/*.html'):
        t = unmark(read(p))
        assert re.search(r'<meta name="description" content="[^"]+">', t), p
        if 'name="apple-itunes-app"' not in t:
            t = t.replace('</head>', mark('head', BANNER) + '</head>', 1)
        save(p, t)


def sitemap():
    new = [PLAN, PLAN_EN] + [f'lessons/{lang}/laws-{SLUG[s]}.html' for lang in ('ar', 'en') for s in LAW_ORDER]
    t = read('sitemap.xml')
    t = re.sub(r'\s*<!-- guides -->.*?<!-- /guides -->', '', t, flags=re.S)
    # pages this step changes get its date; the others keep theirs
    changed = rf'(<loc>{re.escape(BASE)}/(?:|index\.en\.html|lessons/[^<]*)</loc><lastmod>)([\d-]+)'
    t = re.sub(changed, lambda m: m.group(1) + max(m.group(2), DATE), t)
    rows = '\n'.join(f'  <url><loc>{BASE}/{p}</loc><lastmod>{DATE}</lastmod><priority>0.8</priority></url>' for p in new)
    t = t.replace('</urlset>', f'  <!-- guides -->\n{rows}\n  <!-- /guides -->\n</urlset>')
    save('sitemap.xml', t)


def main():
    os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    data = site.unit_data()
    units = {s: data[s]['ar'] for s in ORDER}
    lessons = sum(u[2] for s in ORDER for u in units[s])
    for lang in ('ar', 'en'):
        for p in sorted(glob.glob(f'lessons/{lang}/*-u*.html')):
            unit(p, lang)
        lessons_index(lang, lessons)
        total = law_pages(lang, {s: data[s][lang] for s in ORDER})
        hub_page(lang, total)
        home(lang)
    plan_page(units, lessons, total)
    plan_page_en({s: data[s]['en'] for s in ORDER}, lessons, total)
    topics()
    sitemap()
    print(f'ok: {lessons} lessons, {total} laws')


if __name__ == '__main__':
    main()
