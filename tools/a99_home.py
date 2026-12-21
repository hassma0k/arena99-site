"""Home pages for the Arena 99 study site: index.html (Arabic) and index.en.html (English).
Called by tools/a99_site.py. Every app claim here matches the 3.2 App Store description."""
import html as H

ORDER = ['phys', 'chem', 'bio', 'math']
NAMES = {'phys': ('الفيزياء', 'Physics'), 'chem': ('الكيمياء', 'Chemistry'),
         'bio': ('الأحياء', 'Biology'), 'math': ('الرياضيات', 'Mathematics')}
COLORS = {'phys': '#0F766E', 'chem': '#1D4ED8', 'bio': '#15803D', 'math': '#A64B08'}

CSS = """
:root{--bg:#F5F3EE;--surface:#FBFAF7;--surface2:#ECE9E2;--line:#DDD8CE;--ink:#1C1917;--ink2:#44403C;--muted:#6B645D;--teal:#0F766E;--soft:#E2EEE9;--amber:#A64B08;--amberSoft:#F6EADF}
@media (prefers-color-scheme:dark){:root{--bg:#121413;--surface:#1A1D1C;--surface2:#222625;--line:#2E3432;--ink:#ECE8E1;--ink2:#D4D0C8;--muted:#A3ACA9;--teal:#5BBDAD;--soft:#1C2E2B;--amber:#E0A86A;--amberSoft:#2E241A}}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--ink);font:500 17px/1.75 Cairo,"Geeza Pro","SF Arabic",system-ui,sans-serif}
[lang=en] body{line-height:1.6}
a{color:var(--teal)}
.w{max-width:980px;margin:0 auto;padding:0 16px}
.hero{padding:26px 0 8px}
.kick{display:inline-block;background:var(--soft);color:var(--teal);font-weight:800;font-size:13.5px;border-radius:999px;padding:2px 12px}
h1{font-size:32px;line-height:1.3;margin:12px 0 8px;font-weight:900;letter-spacing:-.2px}
.lead{font-size:17px;color:var(--ink2);margin:0 0 16px;max-width:640px}
.btns{display:flex;flex-wrap:wrap;gap:10px;margin:6px 0 4px}
.b{display:inline-flex;align-items:center;justify-content:center;gap:8px;border-radius:14px;padding:12px 18px;font-weight:900;text-decoration:none;font-size:16px}
.b.p{background:var(--teal);color:#fff}.b.s{background:var(--surface);color:var(--ink);border:1px solid var(--line)}
@media (prefers-color-scheme:dark){.b.p{color:#0B1F1C}}
.stats{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;margin:20px 0 6px}
.stat{background:var(--surface);border:1px solid var(--line);border-radius:14px;padding:10px 8px;text-align:center}
.stat b{display:block;font-size:22px;font-weight:900;color:var(--teal);line-height:1.2}.stat span{font-size:13px;color:var(--muted);font-weight:700}
h2{font-size:23px;line-height:1.35;margin:34px 0 6px;font-weight:900}
.h2sub{color:var(--muted);margin:0 0 14px;font-size:15px}
.subjects{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:12px}
.sj{background:var(--surface);border:1px solid var(--line);border-radius:18px;padding:16px;border-top:5px solid var(--c)}
.sj h3{margin:0;font-size:20px}.sj h3 a{color:var(--ink);text-decoration:none}
.sj .n{color:var(--muted);font-size:13.5px;font-weight:700;margin:2px 0 8px}
.sj ul{list-style:none;margin:0 0 10px;padding:0}.sj li{margin:0}
.sj li a{display:block;padding:6px 0;border-top:1px solid var(--line);color:var(--ink2);text-decoration:none;font-weight:700;font-size:15px}
.sj li a::after{content:" ★";color:var(--amber);font-size:12px}
.sj .all{font-weight:800;text-decoration:none;font-size:14.5px}
.steps{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:12px;counter-reset:s}
.st{background:var(--surface);border:1px solid var(--line);border-radius:18px;padding:16px;counter-increment:s}
.st::before{content:counter(s);display:inline-grid;place-items:center;width:30px;height:30px;border-radius:15px;background:var(--soft);color:var(--teal);font-weight:900;margin-bottom:6px}
.st h3{margin:0 0 4px;font-size:18px}.st p{margin:0;color:var(--ink2);font-size:15px}
.laws{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:12px;align-items:stretch}
.lcard{background:var(--surface);border:1px solid var(--line);border-inline-start:5px solid var(--teal);border-radius:14px;padding:12px 14px}
.lcard small{display:block;color:var(--muted);font-weight:800;font-size:12.5px}.lcard div{font-size:18px;font-weight:800;margin-top:2px}
.band{background:var(--surface);border:1px solid var(--line);border-radius:22px;padding:20px 18px;margin-top:14px}
.app{background:var(--soft);border-color:transparent}
.app ul{margin:8px 0 14px;padding-inline-start:20px}.app li{margin:3px 0}
.app .note{color:var(--ink2);font-size:14.5px;margin:10px 0 0}
.faq details{background:var(--surface);border:1px solid var(--line);border-radius:14px;padding:12px 14px;margin:8px 0}
.faq summary{cursor:pointer;font-weight:800;list-style:none}.faq summary::-webkit-details-marker{display:none}
.faq p{margin:8px 0 0;color:var(--ink2);font-size:15.5px}
footer{color:var(--muted);font-size:13.5px;text-align:center;margin:40px 0 30px;line-height:2}footer a{color:var(--muted)}
@media (max-width:420px){h1{font-size:27px}.stats{grid-template-columns:repeat(2,minmax(0,1fr))}.b{flex:1 1 100%}}
"""

TX = {
 'ar': dict(
  title='ساحة 99: دروس وقوانين التحصيلي العلمي مجانًا',
  desc='ذاكر التحصيلي العلمي مجانًا: 301 درس في الفيزياء والكيمياء والأحياء والرياضيات مرتبة على وحدات كتبك، و666 قانونًا في أوراق تطبعها، بالعربي والإنجليزي.',
  kick='للتحصيلي العلمي · مجاني بلا تسجيل',
  h1='ذاكر التحصيلي العلمي من مكان واحد',
  lead='دروس الفيزياء والكيمياء والأحياء والرياضيات مرتبة على وحدات كتبك: الفكرة، ثم القانون، ثم أمثلة محلولة وأخطاء شائعة. وكل القوانين في صفحة واحدة تطبعها. بالعربي والإنجليزي.',
  b1='ابدأ بالدروس', b2='أوراق القوانين',
  st=[('301', 'درس'), ('45', 'وحدة'), ('666', 'قانونًا'), ('4', 'مواد')],
  subj_h='اختر مادتك', subj_sub='★ الوحدات التي عليها أكثر الأسئلة. ابدأ بها إن كان وقتك قصيرًا.',
  units='وحدة', lessons='درسًا', all='كل وحدات {s}',
  how_h='كيف تذاكر هنا', how=[
   ('اقرأ الدرس', 'كل درس يبدأ بالفكرة، ثم القانون ومعنى كل رمز ووحدته، ثم أمثلة محلولة خطوة بخطوة.'),
   ('اختبر نفسك في التطبيق', 'بعد الدرس تدرّب على أسئلته في تطبيق ساحة 99 مجانًا وبلا حد، ولكل خيار خاطئ سببه.'),
   ('راجع القوانين', 'قبل الاختبار افتح أوراق القوانين: كل قانون في سطر، ومعه رابط لشرحه.')],
  laws_h='أوراق القوانين: 666 قانونًا في صفحة', laws_sub='مرتبة حسب المادة والوحدة. اطبعها أو احفظها PDF.',
  laws_ex=[('الفيزياء · قوانين نيوتن', 'القوة المحصلة = الكتلة × التسارع'),
           ('الكيمياء · المول', 'عدد المولات = الكتلة ÷ الكتلة المولية'),
           ('الرياضيات · المتطابقات', 'جا²س + جتا²س = 1')],
  laws_b='افتح أوراق القوانين',
  topics_h='أسئلة رياضيات محلولة حسب الموضوع', topics_p='احتمالات، اشتقاق، نهايات، مثلثات وغيرها: أسئلة بإجاباتها وحل خطوة بخطوة.', topics_b='تصفّح المواضيع',
  app_k='الخطوة التالية', app_h='قرأت الدرس؟ تدرّب عليه في تطبيق ساحة 99',
  app_sub='الموقع للمذاكرة، والأسئلة والاختبارات في التطبيق:',
  app_li=['اعرف مستواك من 4 أسئلة، وخذ مهمة يومية من مستواك إلى هدفك',
          '2,536 سؤالًا أصليًا مرتبة على وحدات كتبك، ولكل خيار خاطئ سببه',
          'مع الباقة: أخطاؤك تُحفظ وترجع لك حتى تتقنها',
          'مع الباقة: أداؤك في كل مادة، وهدفك وخطتك إليه',
          'بطاقات القوانين، ومختبر تفاعلي، واختبار محاكٍ بأقسامه'],
  app_note='مجانًا: التحميل، والتدريب بلا حد مع الإجابة الصحيحة وسبب كل خطأ، ومهمة اليوم، والدروس والقوانين. والباقة اختيارية لمن يريد سجلّه وتقدّمه وأداءه في كل مادة، ودفتر أخطائه، وهدفه وخطته، والحل الكامل لكل سؤال، والمحاكاة الكاملة.',
  app_b1='حمّل التطبيق', app_b2='على الآيفون والآيباد',
  share_h='شارك الموقع مع دفعتك', share_p='كل ما في الموقع مجاني. أرسل الرابط لمجموعة الصف.',
  share_b='أرسل عبر واتساب',
  share_text='دروس وقوانين التحصيلي العلمي مجانًا، مرتبة على وحدات الكتب: ',
  faq_h='أسئلة شائعة', faq=[
   ('هل الموقع مجاني؟', 'نعم، كل الدروس والقوانين والأمثلة المحلولة مجانية وبلا تسجيل.'),
   ('أين أختبر نفسي؟', 'الأسئلة والاختبارات في تطبيق ساحة 99 على الآيفون والآيباد. التحميل والتدريب مجانيان، والباقة اختيارية.'),
   ('ماذا تضيف الباقة؟', 'سجلّك وتقدّمك وأداؤك في كل مادة ووحدة، ودفتر أخطائك ومراجعتها حتى تتقنها، وهدفك وخطتك إليه، والحل الكامل خطوة بخطوة لكل سؤال، والمحاكاة الكاملة: 110 أسئلة في 5 أقسام. وبدونها تتدرب مجانًا بلا حد، ولك حل كامل واحد وقسم واحد من المحاكاة كل يوم.'),
   ('هل الدروس على منهج كتبي؟', 'مرتبة على وحدات كتب الفيزياء والكيمياء والأحياء والرياضيات للمرحلة الثانوية، وتحت كل وحدة اسم الكتاب.'),
   ('هل أسئلة التطبيق من اختبار قياس؟', 'لا. الأسئلة أصلية من إعداد ساحة 99، وساحة 99 مستقل غير تابع لأي جهة رسمية.'),
   ('وجدت خطأ، كيف أبلغ عنه؟', 'راسلنا من صفحة الدعم، ونصلحه.')],
  foot_links=[('الدروس', 'lessons/index.ar.html'), ('أوراق القوانين', 'lessons/ar/laws.html'), ('الدعم', 'support.html'), ('الخصوصية', 'privacy.html'), ('الشروط', 'terms.html'), ('حذف الحساب', 'delete-account.html')],
  foot='ساحة 99 · تدريب مستقل غير تابع لأي جهة رسمية'),
 'en': dict(
  title='Arena 99: free Tahsili science lessons and formula sheets',
  desc='Study for the Tahsili science test for free: 301 physics, chemistry, biology and maths lessons sorted by the units of your books, and 666 laws on printable sheets, in Arabic and English.',
  kick='Tahsili science · free, no sign-up',
  h1='Study for Tahsili science in one place',
  lead='Physics, chemistry, biology and maths lessons sorted by the units of your books: the idea, then the law, then worked examples and common mistakes. And every law on one page you can print. In Arabic and English.',
  b1='Start with the lessons', b2='Formula sheets',
  st=[('301', 'lessons'), ('45', 'units'), ('666', 'laws'), ('4', 'subjects')],
  subj_h='Pick your subject', subj_sub='★ The units with the most questions. Start there if you are short on time.',
  units='units', lessons='lessons', all='All {s} units',
  how_h='How to study here', how=[
   ('Read the lesson', 'Each lesson starts with the idea, then the law with every symbol and unit, then step-by-step worked examples.'),
   ('Test yourself in the app', 'After the lesson, practise its questions in the Arena 99 app, free and unlimited: every wrong option has its reason.'),
   ('Review the laws', 'Before the test, open the formula sheets: one law per line, each linked to its lesson.')],
  laws_h='Formula sheets: 666 laws on one page', laws_sub='Sorted by subject and unit. Print them or save them as a PDF.',
  laws_ex=[('Physics · Newton\u2019s laws', 'ΣF = m a'),
           ('Chemistry · the mole', 'n = m / M'),
           ('Maths · identities', 'sin\u00b2x + cos\u00b2x = 1')],
  laws_b='Open the formula sheets',
  topics_h='Solved maths questions by topic', topics_p='Probability, derivatives, limits, trigonometry and more: questions with answers and step-by-step solutions (in Arabic).', topics_b='Browse the topics',
  app_k='Next step', app_h='Read the lesson? Practise it in the Arena 99 app',
  app_sub='The site is for studying; practice questions and tests are in the app:',
  app_li=['Find your level in 4 questions, then get a daily mission from your level to your goal',
          '2,536 original questions sorted by the units of your books, with the reason behind every wrong option',
          'With the pack: your mistakes are saved and come back until you master them',
          'With the pack: your performance in each subject, and your goal and plan',
          'Formula cards, an interactive lab and a full practice test in sections'],
  app_note='Free: the download, unlimited practice with the right answer and why each wrong choice is wrong, the daily mission, the lessons and the laws. The pack is optional, for your record, progress and performance in every subject, your mistakes notebook, your goal and plan, full solutions to every question and the full simulation.',
  app_b1='Get the app', app_b2='For iPhone and iPad',
  share_h='Share the site with your class', share_p='Everything on the site is free. Send the link to your class group.',
  share_b='Send on WhatsApp',
  share_text='Free Tahsili science lessons and formula sheets, sorted by the units of the books: ',
  faq_h='Questions', faq=[
   ('Is the site free?', 'Yes. Every lesson, law and worked example is free, with no sign-up.'),
   ('Where do I test myself?', 'Practice questions and tests are in the Arena 99 app for iPhone and iPad. The download and practice are free, and the pack is optional.'),
   ('What does the pack add?', 'Your record, progress and performance by subject and unit, your mistakes notebook and review until you master them, your goal and plan to reach it, step-by-step full solutions to every question, and the full simulation: 110 questions in 5 sections. Without it you practise for free with no limit, with one full solution and one simulation section a day.'),
   ('Does it follow my books?', 'Lessons are sorted by the units of the secondary physics, chemistry, biology and maths books, and each unit shows its book.'),
   ('Are the app\u2019s questions from the official test?', 'No. The questions are original, written by Arena 99. Arena 99 is independent and not affiliated with any official body.'),
   ('Found a mistake?', 'Tell us from the support page and we will fix it.')],
  foot_links=[('Lessons', 'lessons/index.en.html'), ('Formula sheets', 'lessons/en/laws.html'), ('Support', 'support.html'), ('Privacy', 'privacy.html'), ('Terms', 'terms.html'), ('Delete account', 'delete-account.html')],
  foot='Arena 99 · independent practice, not affiliated with any official body'),
}


def build(units, header, BASE, APP, OGV, T, ICON):
    for lang in ('ar', 'en'):
        x = TX[lang]
        li = 0 if lang == 'ar' else 1
        fname = 'index.html' if lang == 'ar' else 'index.en.html'
        alt = 'index.en.html' if lang == 'ar' else 'index.html'
        url = f'{BASE}/' if lang == 'ar' else f'{BASE}/index.en.html'
        img = f'{BASE}/og-home-{lang}-{OGV}.jpg'
        cards = []
        for s in ORDER:
            us = units[s][lang]
            nl = sum(c for _, _, c, _ in us)
            keys = [(u, n) for u, n, c, k in us if k][:3]
            kl = ''.join(f'<li><a href="lessons/{lang}/{u}.html">{H.escape(n)}</a></li>' for u, n in keys)
            sname = NAMES[s][li]
            cards.append(f'<div class="sj" style="--c:{COLORS[s]}"><h3><a href="lessons/index.{lang}.html#{s}">{sname}</a></h3>'
                         f'<div class="n">{len(us)} {x["units"]} · {nl} {x["lessons"]}</div><ul>{kl}</ul>'
                         f'<a class="all" href="lessons/index.{lang}.html#{s}">{x["all"].format(s=sname)} ›</a></div>')
        stats = ''.join(f'<div class="stat"><b>{a}</b><span>{b}</span></div>' for a, b in x['st'])
        how = ''.join(f'<div class="st"><h3>{a}</h3><p>{b}</p></div>' for a, b in x['how'])
        if lang == 'ar':
            lex = ''.join(f'<div class="lcard"><small>{a}</small><div>{b}</div></div>' for a, b in x['laws_ex'])
        else:
            lex = ''.join(f'<div class="lcard"><small>{a}</small><div dir="ltr">{b}</div></div>' for a, b in x['laws_ex'])
        lis = ''.join(f'<li>{y}</li>' for y in x['app_li'])
        faq = ''.join(f'<details><summary>{a}</summary><p>{b}</p></details>' for a, b in x['faq'])
        foot = ' · '.join(f'<a href="{h}">{a}</a>' for a, h in x['foot_links'])
        share = 'https://wa.me/?text=' + __import__('urllib.parse').parse.quote(x['share_text'] + url)
        hdr = header(lang, '', alt, 'home')
        page = f'''<!doctype html>
<html lang="{lang}" dir="{T[lang]['dir']}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{x['title']}</title><meta name="description" content="{H.escape(x['desc'])}">
<link rel="canonical" href="{url}"><link rel="alternate" hreflang="ar" href="{BASE}/"><link rel="alternate" hreflang="en" href="{BASE}/index.en.html">
<meta property="og:type" content="website"><meta property="og:site_name" content="{T[lang]['brand']}"><meta property="og:locale" content="{'ar_SA' if lang == 'ar' else 'en_US'}">
<meta property="og:title" content="{x['title']}"><meta property="og:description" content="{H.escape(x['desc'])}"><meta property="og:url" content="{url}">
<meta property="og:image" content="{img}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="{img}">
<meta name="apple-itunes-app" content="app-id=6809119944">
<link rel="icon" href="assets/landing/icon-180.png"><link rel="apple-touch-icon" href="assets/landing/icon-180.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Cairo:wght@500;700;800;900&display=swap" rel="stylesheet">
<link rel="stylesheet" href="assets/site/a99.css?v=20261221d">
<style>{CSS}</style></head>
<body>{hdr}<main class="w">
<section class="hero"><span class="kick">{x['kick']}</span><h1>{x['h1']}</h1><p class="lead">{x['lead']}</p>
<div class="btns"><a class="b p" href="lessons/index.{lang}.html">{x['b1']}</a><a class="b s" href="lessons/{lang}/laws.html">{x['b2']}</a></div>
<div class="stats">{stats}</div></section>
<h2>{x['subj_h']}</h2><p class="h2sub">{x['subj_sub']}</p><div class="subjects">{''.join(cards)}</div>
<h2>{x['how_h']}</h2><div class="steps">{how}</div>
<h2>{x['laws_h']}</h2><p class="h2sub">{x['laws_sub']}</p><div class="laws">{lex}</div>
<div class="btns" style="margin-top:12px"><a class="b p" href="lessons/{lang}/laws.html">{x['laws_b']}</a></div>
<section class="band app" id="app"><span class="kick">{x['app_k']}</span><h2 style="margin-top:8px">{x['app_h']}</h2><p class="h2sub" style="margin:0">{x['app_sub']}</p><ul>{lis}</ul>
<div class="btns"><a class="b p" href="{APP}">{x['app_b1']}</a><span class="note" style="align-self:center">{x['app_b2']}</span></div><p class="note">{x['app_note']}</p></section>
<div class="band"><h2 style="margin-top:0">{x['share_h']}</h2><p class="h2sub">{x['share_p']}</p><a class="b s" href="{share}">{x['share_b']}</a></div>
<section class="faq"><h2>{x['faq_h']}</h2>{faq}</section>
<footer>{foot}<br>{x['foot']}</footer>
</main></body></html>
'''
        with open(fname, 'w', encoding='utf-8') as f:
            f.write(page)
