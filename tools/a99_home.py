"""Home pages of the Arena 99 site: index.html (Arabic) and index.en.html (English).
Called by tools/a99_site.py. Every app claim here matches the 3.3 app and its App Store description:
no prices, no exam dates, no "always free".

App pictures: python3 tools/a99_shots.py <folder with iphone-ar-mission.png ...> writes assets/landing/app33-*.webp."""
import html as H
import os
import urllib.parse

HOME_OG = '2026-12-33'  # version of og-home-<lang>-*.jpg (tools/a99_og.mjs)
ORDER = ['phys', 'chem', 'bio', 'math']
NAMES = {'phys': ('الفيزياء', 'Physics'), 'chem': ('الكيمياء', 'Chemistry'),
         'bio': ('الأحياء', 'Biology'), 'math': ('الرياضيات', 'Mathematics')}

CSS = """
:root{--bg:#F5F3EE;--surface:#FBFAF7;--line:#DDD8CE;--ink:#1C1917;--ink2:#44403C;--muted:#6B645D;--teal:#0F766E;--soft:#E2EEE9}
@media (prefers-color-scheme:dark){:root{--bg:#121413;--surface:#1A1D1C;--line:#2E3432;--ink:#ECE8E1;--ink2:#D4D0C8;--muted:#A3ACA9;--teal:#5BBDAD;--soft:#1C2E2B}}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%;scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--ink);font:500 17px/1.75 Cairo,"Geeza Pro","SF Arabic",system-ui,sans-serif}
[lang=en] body{line-height:1.6}
a{color:var(--teal)}
.w{max-width:980px;margin:0 auto;padding:0 16px}
.hero{padding:22px 0 6px;display:grid;gap:22px;justify-items:center}
.htx{width:100%}
.kick{display:inline-block;background:var(--soft);color:var(--teal);font-weight:800;font-size:13.5px;border-radius:999px;padding:2px 12px}
h1{font-size:33px;line-height:1.35;margin:12px 0 8px;font-weight:900;text-wrap:balance}
.lead{font-size:17.5px;color:var(--ink2);margin:0 0 18px;max-width:560px}
.b{display:inline-flex;align-items:center;justify-content:center;gap:9px;border-radius:16px;padding:12px 24px;font-weight:900;text-decoration:none;font-size:17.5px;min-height:54px}
.b.p{background:var(--teal);color:#fff}.b.s{background:var(--surface);color:var(--ink);border:1px solid var(--line);font-size:16px;min-height:48px;padding:9px 18px}
.b svg{width:21px;height:21px;fill:currentColor;flex:none;margin-top:-3px}
@media (prefers-color-scheme:dark){.b.p{color:#0B1F1C}}
.gets{display:flex;flex-wrap:wrap;gap:10px}.gets .b.s{min-height:54px}.end .gets{justify-content:center}
.under{margin:9px 0 0;color:var(--muted);font-size:14.5px;font-weight:700}
.site{margin:16px 0 0;font-size:15.5px;font-weight:700}
.ph{display:block;width:100%;height:auto;aspect-ratio:540/1174;border-radius:30px;border:7px solid #1C1917;background:#F5F3EE}
@media (prefers-color-scheme:dark){.ph{border-color:#3A403E}}
.hero .ph{width:232px}
.stats{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;margin:20px 0 6px}
.stat{background:var(--surface);border:1px solid var(--line);border-radius:14px;padding:10px 6px;text-align:center}
.stat b{display:block;font-size:22px;font-weight:900;color:var(--teal);line-height:1.3}.stat span{font-size:13px;color:var(--muted);font-weight:700;display:block;line-height:1.5}
h2{font-size:24px;line-height:1.4;margin:42px 0 6px;font-weight:900;text-wrap:balance}
.h2sub{color:var(--muted);margin:0 0 16px;font-size:15.5px;max-width:640px}
.shots{display:grid;grid-auto-flow:column;grid-auto-columns:minmax(218px,74%);gap:16px;overflow-x:auto;scroll-snap-type:x mandatory;margin:14px -16px 0;padding:2px 16px 12px}
.shot{margin:0;scroll-snap-align:center;display:flex;flex-direction:column;align-items:center;text-align:center}
.shot .ph{max-width:226px}
.shot figcaption{order:-1;margin-bottom:12px;min-height:82px}.shot b{display:block;font-size:17.5px;font-weight:900;line-height:1.5}.shot span{display:block;color:var(--ink2);font-size:15px;line-height:1.6}
.two{display:grid;gap:12px;margin-top:14px}
.card{background:var(--surface);border:1px solid var(--line);border-radius:18px;padding:16px 18px}
.card h3{margin:0 0 6px;font-size:18px;font-weight:900}
.card ul{list-style:none;margin:0;padding:0}.card li{position:relative;padding:6px 0;padding-inline-start:27px;font-size:15.5px;line-height:1.65;border-top:1px solid var(--line)}.card li:first-child{border-top:0}
.card li::before{content:"";position:absolute;inset-inline-start:4px;top:12px;width:7px;height:12px;border:solid var(--teal);border-width:0 2.6px 2.6px 0;transform:rotate(42deg)}
.card p{margin:0;color:var(--ink2);font-size:15.5px}
.free{border:2px solid var(--teal)}
.fx{text-align:center}.fx small{display:block;font-size:14.5px;font-weight:800;color:var(--muted)}
.fx .e{font-size:23px;font-weight:800;line-height:1.7;margin:4px 0 0}.fx .e+.e{font-size:18px;color:var(--ink2);margin:0}
.fx .la{font-family:"Times New Roman",Times,serif;font-weight:500}
.fx .e sub{font-size:.62em;line-height:0}
.subjects{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:12px}
.sj{background:var(--surface);border:1px solid var(--line);border-radius:18px;padding:14px 16px}
.sj h3{margin:0;font-size:19px;font-weight:900}.sj h3 a{color:var(--ink);text-decoration:none}
.sj .n{color:var(--muted);font-size:13.5px;font-weight:700;margin:0 0 6px}
.sj ul{list-style:none;margin:0 0 6px;padding:0}
.sj li a{display:block;padding:7px 0;border-top:1px solid var(--line);color:var(--ink2);text-decoration:none;font-weight:700;font-size:15px}
.sj .all{font-weight:800;text-decoration:none;font-size:14.5px;display:inline-block;padding:4px 0}
.row{display:flex;flex-wrap:wrap;align-items:center;gap:12px 18px;justify-content:space-between;margin-top:12px}.row div{flex:1 1 260px}
.faq details{background:var(--surface);border:1px solid var(--line);border-radius:14px;margin:8px 0}
.faq summary{cursor:pointer;font-weight:800;list-style:none;padding:12px 16px}.faq summary::-webkit-details-marker{display:none}
.faq p{margin:0;padding:0 16px 14px;color:var(--ink2);font-size:15.5px}
.end{text-align:center;background:var(--soft);border-radius:22px;padding:26px 18px 24px;margin-top:40px}.end h2{margin:0 0 14px}
footer{color:var(--muted);font-size:13.5px;text-align:center;margin:36px 0 30px;line-height:2.2}footer a{color:var(--muted)}
@media (max-width:420px){.b.p,.gets .b{width:100%}.stats{grid-template-columns:repeat(2,minmax(0,1fr))}h1{font-size:29px}}
@media (min-width:760px){.hero{grid-template-columns:minmax(0,1fr) 262px;gap:44px;align-items:center;padding:38px 0 14px}.hero .ph{width:262px}h1{font-size:43px}.lead{font-size:19px}h2{font-size:28px;margin-top:56px}
.two{grid-template-columns:1fr 1fr;gap:16px}.shots{grid-auto-flow:row;grid-template-columns:repeat(3,minmax(0,1fr));overflow:visible;margin:14px 0 0;padding:0}.shot .ph{max-width:236px}}
"""

APPLE = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M17.05 12.54c-.03-2.6 2.12-3.85 2.22-3.91-1.21-1.77-3.1-2.01-3.77-2.04-1.6-.16-3.13.94-3.94.94-.82 0-2.07-.92-3.4-.9'
         '-1.75.03-3.36 1.02-4.26 2.58-1.82 3.16-.47 7.83 1.3 10.39.87 1.25 1.9 2.66 3.26 2.61 1.31-.05 1.8-.85 3.38-.85 1.57 0 2.02.85 3.4.82 1.41-.03 2.3-1.28 3.16-2.54'
         ' 1-1.45 1.41-2.86 1.43-2.93-.03-.01-2.75-1.05-2.78-4.17zM14.46 4.9c.72-.87 1.2-2.08 1.07-3.29-1.03.04-2.29.69-3.03 1.56-.66.77-1.25 2-1.09 3.18 1.15.09 2.33-.58 3.05-1.45z"/></svg>')

# the same law in both notations, then with numbers (2 + 3 × 4 = 14)
FX_AR = '<div class="e" dir="rtl">ع = ع<sub>0</sub> + ت × ز</div><div class="e" dir="rtl">ع = 2 + 3 × 4 = 14 م/ث</div>'
FX_LA = '<div class="e la" dir="ltr"><i>v</i> = <i>v</i><sub>0</sub> + <i>a</i><i>t</i></div><div class="e la" dir="ltr"><i>v</i> = 2 + 3 × 4 = 14 m/s</div>'

TX = {
 'ar': dict(
  title='ساحة 99: تدريب التحصيلي العلمي مع دروس وقوانين مجانية',
  desc='تطبيق ساحة 99 للتحصيلي العلمي: 2,536 سؤالًا في الفيزياء والكيمياء والأحياء والرياضيات مع سبب كل خيار خاطئ، و301 درس و666 قانونًا مجانًا في الموقع.',
  kick='للتحصيلي العلمي · آيفون وآيباد',
  h1='تدرّب للتحصيلي العلمي وافهم سبب كل خطأ',
  lead='فيزياء وكيمياء وأحياء ورياضيات في تطبيق واحد لطلاب الثانوية: اعرف مستواك من 4 أسئلة، ثم خذ كل يوم مهمة قصيرة تناسبك.',
  get='حمّل التطبيق من App Store', under='التحميل والتدريب بلا حد مجانًا · بلا إعلانات ولا تشتت',
  site='تذاكر الآن؟ <a href="#study">الدروس وأوراق القوانين</a> هنا في الموقع، مجانًا وبلا تسجيل.',
  st=[('2,536', 'سؤالًا أصليًا'), ('301', 'درس'), ('666', 'قانونًا'), ('10', 'تجارب تفاعلية')],
  shots_h='كيف تتدرّب في التطبيق',
  hero_alt='الشاشة الرئيسية في تطبيق ساحة 99 وفيها مهمة اليوم',
  shots=[('explain', 'ليش اخترت الخيار الخاطئ', 'بعد كل سؤال: الإجابة، وسبب خطئك، والفخ الشائع.', 'شرح سبب الخيار الخاطئ بعد سؤال فيزياء'),
         ('lab', 'مختبر تفاعلي', 'حرّك القيم وشاهد المنحنى والقانون يتغيران معك.', 'المختبر التفاعلي: منحنيات الحركة'),
         ('lesson', 'درس قصير قبل التدريب', 'الفكرة، ثم القانون، ثم أمثلة محلولة وأخطاء شائعة.', 'درس الرسوم البيانية للحركة في التطبيق')],
  fx_h='الرموز والقوانين كما في كتابك', fx_sub='كثير من الكتب اليوم تكتب القوانين بالرموز الإنجليزية. اختر ما تذاكر به، ويبقى الشرح بالعربي. الاختيار في إعدادات التطبيق وفي أعلى كل درس هنا.',
  fx_a='رموز عربية', fx_l='رموز إنجليزية',
  plan_h='ماذا تأخذ مجانًا، وماذا تضيف الباقة',
  free_h='مجانًا',
  free=['تدريب بلا حد في المواد الأربع', 'مع كل سؤال: الإجابة، وسبب كل خيار خاطئ، والفخ الشائع', 'مهمة اليوم وتقدير درجتك',
        'الدروس، والمختبر، وبطاقات القوانين، والاختبار المخصص، والحساب الذهني', 'حل كامل خطوة بخطوة كل يوم، وحلّان إضافيان بعد مهمة اليوم', 'قسم واحد من المحاكاة كل يوم'],
  pack_h='مع الباقة (اختيارية)',
  pack=['الحل الكامل خطوة بخطوة لكل سؤال بلا حد', 'سجلّك وتقدّمك وأداؤك في كل مادة ووحدة', 'هدفك وخطتك إليه، وجاهزيتك', 'دفتر أخطائك ومراجعتها حتى تتقنها', 'المحاكاة الكاملة: 110 أسئلة في 5 أقسام'],
  study_h='ذاكر هنا في الموقع مجانًا', study_sub='كل درس: الفكرة، ثم القانون ومعنى كل رمز، ثم أمثلة محلولة وأخطاء شائعة. مرتبة على وحدات كتبك.',
  units='وحدة', lessons='درسًا', all='كل وحدات {s}',
  laws_h='أوراق القوانين: 666 قانونًا', laws_p='بطاقات مرتبة حسب المادة والوحدة. اطبعها أو احفظها PDF بالرموز التي تختارها.', laws_b='افتح أوراق القوانين',
  dare_h='تحدَّ صديقك بنفس الأسئلة', dare_p='العب جولة في التطبيق، ثم أرسل الأسئلة نفسها لصديقك برابط واحد، وقارنوا النتيجة. مجانًا.', dare_b='حمّل التطبيق',
  share_h='أرسل الموقع لزملائك', share_p='الدروس والقوانين مجانية للجميع.', share_b='أرسل عبر واتساب',
  share_text='دروس وقوانين التحصيلي العلمي مجانًا، مرتبة على وحدات الكتب: ',
  faq_h='أسئلة شائعة', faq=[
   ('هل التطبيق مجاني؟', 'التحميل والتدريب بلا حد مجانيان، ومعهما الإجابة وسبب كل خيار خاطئ. الباقة اختيارية لمن يريد سجلّه وتقدّمه، ودفتر أخطائه، وهدفه وخطته، والحل الكامل لكل سؤال، والمحاكاة الكاملة.'),
   ('هل الأسئلة من الاختبار الرسمي؟', 'لا. الأسئلة أصلية من إعداد ساحة 99، وساحة 99 مستقل غير تابع لأي جهة رسمية.'),
   ('هل الدروس على كتبي؟', 'مرتبة على وحدات كتب الفيزياء والكيمياء والأحياء والرياضيات للمرحلة الثانوية، وتحت كل وحدة اسم الكتاب.'),
   ('كتابي بالرموز الإنجليزية، هل يناسبني؟', 'نعم. اختر «إنجليزية» في الرموز والقوانين، فتظهر القوانين والوحدات بالإنجليزية ويبقى الشرح بالعربي.'),
   ('على أي أجهزة يعمل؟', '@devices'),
   ('وجدت خطأ، كيف أبلغ عنه؟', 'راسلنا من <a href="support.html">صفحة الدعم</a>، ونصلحه.')],
  end_h='ابدأ بأول 4 أسئلة واعرف مستواك',
  foot_links=[('الدروس', 'lessons/index.ar.html'), ('أوراق القوانين', 'lessons/ar/laws.html'), ('الدعم', 'support.html'), ('الخصوصية', 'privacy.html'), ('الشروط', 'terms.html'), ('حذف الحساب', 'delete-account.html')],
  foot='ساحة 99 · تدريب مستقل غير تابع لأي جهة رسمية'),
 'en': dict(
  title='Arena 99: Tahsili science practice, with free lessons and formula sheets',
  desc='Arena 99 for the Tahsili science test: 2,536 physics, chemistry, biology and maths questions with the reason behind every wrong option, plus 301 lessons and 666 laws free on this site.',
  kick='Tahsili science · iPhone and iPad',
  h1='Practise for Tahsili science and know why each mistake happened',
  lead='Physics, chemistry, biology and maths in one app for secondary students: find your level in 4 questions, then take a short daily mission that fits you.',
  get='Get the app on the App Store', under='Free download, free unlimited practice · no ads, no distractions',
  site='Studying now? The <a href="#study">lessons and formula sheets</a> are here on the site, free, with no sign-up.',
  st=[('2,536', 'original questions'), ('301', 'lessons'), ('666', 'laws'), ('10', 'interactive labs')],
  shots_h='How you practise in the app',
  hero_alt='The Arena 99 home screen with today\u2019s mission',
  shots=[('explain', 'Why you picked the wrong option', 'After each question: the answer, why yours was wrong, and the common trap.', 'The reason behind a wrong option after a physics question'),
         ('lab', 'Interactive lab', 'Move the values and watch the curve and the law change.', 'The interactive lab: motion graphs'),
         ('lesson', 'A short lesson before you practise', 'The idea, then the law, then worked examples and common mistakes.', 'A lesson on motion graphs in the app')],
  fx_h='Symbols and formulas the way your book writes them', fx_sub='Studying in Arabic? Choose Arabic or English symbols for formulas and units, while the text stays Arabic. The choice is in the app settings and at the top of every Arabic lesson here.',
  fx_a='Arabic symbols', fx_l='English symbols',
  plan_h='What is free, and what the pack adds',
  free_h='Free',
  free=['Unlimited practice in all four subjects', 'With every question: the answer, the reason behind every wrong option, and the common trap', 'Today\u2019s mission and your score estimate',
        'Lessons, labs, formula cards, custom tests and mental maths', 'One full step-by-step solution a day, plus two more after the mission', 'One simulation section a day'],
  pack_h='With the pack (optional)',
  pack=['Full step-by-step solutions to every question, unlimited', 'Your record, progress and performance by subject and unit', 'Your goal and the plan to reach it, and your readiness', 'Your mistakes notebook, with review until you master them', 'The full simulation: 110 questions in 5 sections'],
  study_h='Study here on the site for free', study_sub='Each lesson: the idea, then the law with every symbol, then worked examples and common mistakes. Sorted by the units of your books.',
  units='units', lessons='lessons', all='All {s} units',
  laws_h='Formula sheets: 666 laws', laws_p='Cards sorted by subject and unit. Print them or save them as a PDF.', laws_b='Open the formula sheets',
  dare_h='Challenge a friend with the same questions', dare_p='Play a round in the app, then send your friend the very same questions with one link and compare results. Free.', dare_b='Get the app',
  share_h='Send the site to your classmates', share_p='The lessons and laws are free for everyone.', share_b='Send on WhatsApp',
  share_text='Free Tahsili science lessons and formula sheets, sorted by the units of the books: ',
  faq_h='Questions', faq=[
   ('Is the app free?', 'The download and unlimited practice are free, with the answer and the reason behind every wrong option. The pack is optional, for your record and progress, mistakes notebook, goal and plan, full solutions to every question and the full simulation.'),
   ('Are the questions from the official test?', 'No. The questions are original, written by Arena 99. Arena 99 is independent and not affiliated with any official body.'),
   ('Does it follow my books?', 'Lessons are sorted by the units of the secondary physics, chemistry, biology and maths books, and each unit shows its book.'),
   ('My book uses English symbols. Does it fit me?', 'Yes. Choose English symbols: formulas and units turn to English notation while the explanation stays Arabic. There is also a full English version.'),
   ('Which devices does it work on?', '@devices'),
   ('Found a mistake?', 'Tell us from the <a href="support.html">support page</a> and we will fix it.')],
  end_h='Start with 4 questions and find your level',
  foot_links=[('Lessons', 'lessons/index.en.html'), ('Formula sheets', 'lessons/en/laws.html'), ('Support', 'support.html'), ('Privacy', 'privacy.html'), ('Terms', 'terms.html'), ('Delete account', 'delete-account.html')],
  foot='Arena 99 · independent practice, not affiliated with any official body'),
}


def shot(name, lang, alt, eager=False):
    """An app picture; the English page falls back to the Arabic one."""
    f = next((p for p in (f'assets/landing/app33-{n}-{g}.webp' for g in (lang, 'ar') for n in (name,)) if os.path.exists(p)))
    load = 'fetchpriority="high"' if eager else 'loading="lazy" decoding="async"'
    return f'<img class="ph" src="{f}" width="540" height="1174" alt="{H.escape(alt)}" {load}>'


# ---------------------------------------------------------------- Android (android.html, android.en.html)
# 'join' = closed test being prepared: visitors join the testers group. 'test' = Google approved the test: the page adds
# the opt-in link. 'live' = public on Google Play: the home buttons go straight to the store (also set PLAY_LIVE in play.html).
ANDROID_STAGE = 'join'
PKG = 'com.alhassanmu.arena99'
PLAY = f'https://play.google.com/store/apps/details?id={PKG}'
GROUP = 'https://groups.google.com/g/arena99-testers'
OPTIN = f'https://play.google.com/apps/testing/{PKG}'
DROID = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 1.5h10A2.5 2.5 0 0 1 19.5 4v16a2.5 2.5 0 0 1-2.5 2.5H7A2.5 2.5 0 0 1 4.5 20V4A2.5 2.5 0 0 1 7 1.5zm0 2.2V18h10V3.700H7zm3.5 15.6v1.400h3v-1.400h-3z"/></svg>')
AX = {
 'ar': dict(btn='أندرويد: انضم للتجربة المبكرة', live='حمّل التطبيق من Google Play', kick='أندرويد · تجربة مبكرة',
  h1='كن من أوائل من يجرّب ساحة 99 على أندرويد', desc='انضم إلى التجربة المبكرة لتطبيق ساحة 99 للتحصيلي العلمي على جوالات أندرويد.',
  lead='نجهّز التطبيق لمتجر Google Play، ونحتاج طلابًا يجرّبونه قبل الجميع. الانضمام مجاني.',
  s1=('انضم إلى مجموعة المختبرين', 'سجّل بنفس حساب Google الموجود في متجر Play على جوالك، ثم اضغط «<span dir="ltr" style="white-space:nowrap">Join group</span>». لا يرى الأعضاء أسماء بعضهم ولا عناوينهم.', 'انضم إلى المجموعة'),
  s2j=('ارجع لهذه الصفحة بعد موافقة Google', 'نضع هنا رابط التنزيل حين توافق Google على نسخة التجربة.'),
  s2t=('فعّل التجربة ونزّل التطبيق', 'افتح الرابط بنفس الحساب، واضغط «<span dir="ltr" style="white-space:nowrap">Become a tester</span>»، ثم نزّل التطبيق من Google Play.', 'فعّل التجربة'),
  s3=('ابقَ في التجربة 14 يومًا على الأقل', 'تدرّب كعادتك، وإن وجدت خطأ فراسلنا من <a href="support.html">صفحة الدعم</a>. تطلب Google هذه المدة قبل فتح التطبيق للجميع.'),
  note='الباقة اختيارية، ولا نطلب منك أي شراء للمشاركة في التجربة.',
  ios='عندك آيفون أو آيباد؟ <a href="{app}">حمّل التطبيق من App Store</a>', dev='على الآيفون والآيباد، وتجربة أندرويد مفتوحة <a href="android.html">من هنا</a>. والدروس وأوراق القوانين تفتح من أي متصفح.',
  devl='على الآيفون والآيباد وجوالات أندرويد. والدروس وأوراق القوانين تفتح من أي متصفح.', kl='للتحصيلي العلمي · آيفون وآيباد وأندرويد'),
 'en': dict(btn='Android: join the early test', live='Get it on Google Play', kick='Android · early test',
  h1='Be one of the first to try Arena 99 on Android', desc='Join the early test of Arena 99, the Tahsili science app, on Android phones.',
  lead='We are preparing the app for Google Play and need students to try it before everyone else. Joining is free.',
  s1=('Join the testers group', 'Sign in with the Google account you use in the Play Store on your phone, then tap “Join group”. Members cannot see each other’s names or addresses.', 'Join the group'),
  s2j=('Come back here once Google approves', 'We will put the download link on this page when Google approves the test version.'),
  s2t=('Turn on the test and install', 'Open the link with the same account, tap “Become a tester”, then install the app from Google Play.', 'Turn on the test'),
  s3=('Stay in the test for at least 14 days', 'Practise as usual, and tell us about any mistake from the <a href="support.html">support page</a>. Google asks for this period before the app opens to everyone.'),
  note='The pack is optional. You do not need to buy anything to take part.',
  ios='On iPhone or iPad? <a href="{app}">Get the app on the App Store</a>', dev='iPhone and iPad, and an Android early test is open <a href="android.en.html">here</a>. The lessons and formula sheets open in any browser.',
  devl='iPhone, iPad and Android phones. The lessons and formula sheets open in any browser.', kl='Tahsili science · iPhone, iPad and Android'),
}
ACSS = ('.steps{list-style:none;margin:22px 0 0;padding:0;display:grid;gap:12px;counter-reset:s}.steps .card{counter-increment:s;padding-inline-start:62px;position:relative}'
        '.steps .card::before{content:counter(s);position:absolute;inset-inline-start:16px;top:16px;width:32px;height:32px;border-radius:50%;background:var(--soft);color:var(--teal);font-weight:900;display:grid;place-items:center;line-height:1}'
        '.steps .b{margin-top:12px}.nar{max-width:640px;margin:0 auto;padding-top:26px}.nar .under{text-align:start;margin-top:16px}')


def android_page(lang, header, fonts, BASE, APP, T, CSSV):
    a = AX[lang]
    name, alt = ('android.html', 'android.en.html') if lang == 'ar' else ('android.en.html', 'android.html')
    step = lambda x, href=None: f'<li class="card"><h3>{x[0]}</h3><p>{x[1]}</p>' + (f'<a class="b p" href="{href}">{x[2]}</a>' if href else '') + '</li>'
    if ANDROID_STAGE == 'live':
        body = f'<a class="b p" href="{PLAY}">{DROID}{a["live"]}</a>'
    else:
        body = '<ol class="steps">' + step(a['s1'], GROUP) + (step(a['s2t'], OPTIN) if ANDROID_STAGE == 'test' else step(a['s2j'])) + step(a['s3']) + f'</ol><p class="under">{a["note"]}</p>'
    page = f'''<!doctype html>
<html lang="{lang}" dir="{T[lang]['dir']}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{a['h1']}</title><meta name="description" content="{H.escape(a['desc'])}">
<link rel="canonical" href="{BASE}/{name}"><link rel="alternate" hreflang="ar" href="{BASE}/android.html"><link rel="alternate" hreflang="en" href="{BASE}/android.en.html">
<meta property="og:type" content="website"><meta property="og:site_name" content="{T[lang]['brand']}"><meta property="og:title" content="{a['h1']}"><meta property="og:description" content="{H.escape(a['desc'])}"><meta property="og:url" content="{BASE}/{name}">
<meta property="og:image" content="{BASE}/og-home-{lang}-{HOME_OG}.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="assets/landing/icon-180.png">
{fonts('')}<link rel="stylesheet" href="assets/site/a99.css?v={CSSV}">
<style>{CSS}{ACSS}</style></head>
<body>{header(lang, '', alt, '')}<main class="w"><div class="nar"><span class="kick">{a['kick']}</span><h1>{a['h1']}</h1><p class="lead">{a['lead']}</p>
{body}
<p class="under">{a['ios'].format(app=APP)}</p></div>
<footer>{TX[lang]['foot']}</footer></main></body></html>
'''
    with open(name, 'w', encoding='utf-8', newline='\n') as f:
        f.write(page)


def build(units, header, fonts, zr, BASE, APP, OGV, T, CSSV):
    for lang in ('ar', 'en'):
        x = TX[lang]
        li = 0 if lang == 'ar' else 1
        fname = 'index.html' if lang == 'ar' else 'index.en.html'
        alt = 'index.en.html' if lang == 'ar' else 'index.html'
        url = f'{BASE}/' if lang == 'ar' else f'{BASE}/index.en.html'
        img = f'{BASE}/og-home-{lang}-{HOME_OG}.jpg'
        cards = []
        for s in ORDER:
            us = units[s][lang]
            nl = sum(c for _, _, c, _ in us)
            keys = [(u, n) for u, n, c, k in us if k][:3]
            kl = ''.join(f'<li><a href="lessons/{lang}/{u}.html">{H.escape(n)}</a></li>' for u, n in keys)
            sname = NAMES[s][li]
            cards.append(f'<div class="sj"><h3><a href="lessons/index.{lang}.html#{s}">{sname}</a></h3>'
                         f'<div class="n">{len(us)} {x["units"]} · {nl} {x["lessons"]}</div><ul>{kl}</ul>'
                         f'<a class="all" href="lessons/index.{lang}.html#{s}">{x["all"].format(s=sname)} ›</a></div>')
        stats = ''.join(f'<div class="stat"><b>{a}</b><span>{b}</span></div>' for a, b in x['st'])
        shots = ''.join(f'<figure class="shot">{shot(n, lang, al)}<figcaption><b>{a}</b><span>{b}</span></figcaption></figure>' for n, a, b, al in x['shots'])
        free, pack = (''.join(f'<li>{y}</li>' for y in x[k]) for k in ('free', 'pack'))
        dev = AX[lang]['devl' if ANDROID_STAGE == 'live' else 'dev']
        faq = ''.join(f'<details><summary>{q}</summary><p>{dev if r == "@devices" else r}</p></details>' for q, r in x['faq'])
        foot = ' · '.join(f'<a href="{h}">{a}</a>' for a, h in x['foot_links'])
        share = 'https://wa.me/?text=' + urllib.parse.quote(x['share_text'] + url)
        a, live = AX[lang], ANDROID_STAGE == 'live'
        droid = f'<a class="b {"p" if live else "s"}" href="{PLAY if live else ("android.html" if lang == "ar" else "android.en.html")}">{DROID}{a["live"] if live else a["btn"]}</a>'
        get = f'<div class="gets"><a class="b p a99-get" href="{APP}">{APPLE}{x["get"]}</a>{droid}</div>'
        android_page(lang, header, fonts, BASE, APP, T, CSSV)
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
{fonts('')}<link rel="stylesheet" href="assets/site/a99.css?v={CSSV}">
<style>{CSS}</style></head>
<body>{header(lang, '', alt, 'home')}<main class="w">
<section class="hero"><div class="htx"><span class="kick">{a['kl'] if live else x['kick']}</span><h1>{x['h1']}</h1><p class="lead">{x['lead']}</p>
{get}<p class="under">{x['under']}</p><p class="site">{x['site']}</p></div>
{shot('mission', lang, x['hero_alt'], True)}</section>
<div class="stats">{stats}</div>
<h2>{x['shots_h']}</h2><div class="shots">{shots}</div>
<h2>{x['fx_h']}</h2><p class="h2sub">{x['fx_sub']}</p>
<div class="two"><div class="card fx"><small>{x['fx_a']}</small>{FX_AR}</div><div class="card fx"><small>{x['fx_l']}</small>{FX_LA}</div></div>
<h2>{x['plan_h']}</h2><div class="two"><div class="card free"><h3>{x['free_h']}</h3><ul>{free}</ul></div><div class="card"><h3>{x['pack_h']}</h3><ul>{pack}</ul></div></div>
<h2 id="study">{x['study_h']}</h2><p class="h2sub">{x['study_sub']}</p><div class="subjects">{''.join(cards)}</div>
<div class="card row"><div><h3>{x['laws_h']}</h3><p>{x['laws_p']}</p></div><a class="b s" href="lessons/{lang}/laws.html">{x['laws_b']}</a></div>
<div class="card row"><div><h3>{x['dare_h']}</h3><p>{x['dare_p']}</p></div><a class="b s" href="#get">{x['dare_b']}</a></div>
<div class="card row"><div><h3>{x['share_h']}</h3><p>{x['share_p']}</p></div><a class="b s" href="{share}">{x['share_b']}</a></div>
<section class="faq"><h2>{x['faq_h']}</h2>{faq}</section>
<section class="end" id="get"><h2>{x['end_h']}</h2>{get}<p class="under">{x['under']}</p></section>
<footer>{foot}<br>{x['foot']}</footer>
</main></body></html>
'''
        with open(fname, 'w', encoding='utf-8', newline='\n') as f:
            f.write(zr(page))
