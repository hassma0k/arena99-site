// The live question in the hero of index.html and index.en.html, and the motion graph under «كيف تتدرّب في التطبيق».
//
//     node tools/a99_demo.mjs        (needs the app repo: next to this one, or at $A99_APP)
//
// Safe to run again. Run it after a99_site.py, which writes the home pages without these parts.
// The question, the options, every reason and the tip are copied from the app's own bank (nothing is typed here), and the
// script stops if the bank's answer does not agree with v = v0 + a t. The graph uses the lab's own functions (lab/model.ts).
import { existsSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');
const APP = [process.env.A99_APP, join(ROOT, '..', 'Arena99'), join(ROOT, '..', 'arena99')].find((p) => p && existsSync(join(p, 'src/tahsili/lab/model.ts')));
if (!APP) throw new Error('set A99_APP to the app repo');
const { motionV, motionX, fmt } = await import(pathToFileURL(join(APP, 'src/tahsili/lab/model.ts')).href);
const ID = 't-phys-u01-022';
const V = '20270101a';
const q = JSON.parse(readFileSync(join(APP, 'src/data/tahsili/phys/u01.json'), 'utf8')).find((x) => x.id === ID);
const nums = (s) => [...s.matchAll(/\$(\d[\d.]*)/g)].map((m) => +m[1]);
const [V0, A, T] = nums(q.ar.q);
for (const l of ['ar', 'en']) {
  if (nums(q[l].q).join() !== [V0, A, T].join()) throw new Error('the two languages ask different things');
  if (nums(q[l].o[q.answer])[0] !== motionV(V0, A, T)) throw new Error('the marked answer is not v0 + a t');
  if (q[l].traps.length !== 4 || q[l].traps.some((t, i) => !t !== (i === q.answer))) throw new Error('every wrong option needs its reason');
}

/* ---------- the bank's formulas as plain HTML ---------- */
const esc = (s) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
// Arabic words, English symbols and units, as in the school books: «ع = 5 + 2 × 3 = 11 م/ث» → «v = 5 + 2 × 3 = 11 m/s»
const LATIN = { ع: 'v', ت: 'a', ز: 't', ث: '\\mathrm{s}' };
const mathAr = (m) => {
  const e = m.replace(/م\/ث/g, '\\mathrm{m/s}').replace(/[عتزث]/g, (x) => LATIN[x]);
  if (/[\u0621-\u064a]/.test(e)) throw new Error('no English symbol for: ' + m);
  return mathEn(e);
};
const mathEn = (m) => `<span class="m la" dir="ltr">${esc(m).replace(/\\mathrm\{((?:[^{}]|\{[^}]*\})*)\}/g, (_, u) => `\u0001${u}\u0002`).replace(/\\,/g, '\u00a0').replace(/\\times/g, '×').replace(/\^\{?(\d)\}?/g, '<sup>$1</sup>').replace(/_(\d)/g, '<sub>$1</sub>').replace(/\u0001([^\u0002]*)\u0002|(?<![<\/a-z&])\b([avt])\b/g, (_, u, v) => u ?? `<i>${v}</i>`)}</span>`;
const text = (s, l) => {
  const out = s.split('$').map((p, i) => (i % 2 ? (l === 'ar' ? mathAr : mathEn)(p) : esc(p))).join('');
  if (/\\|\u0001|\u0002/.test(out)) throw new Error('a formula was not understood: ' + s);
  return out;
};

const X = {
  ar: { file: 'index.html', title: 'جرّب سؤالاً من التطبيق', eg: 'مثال', letters: ['أ', 'ب', 'ج', 'د'], subj: 'فيزياء', pick: 'اختر إجابة',
    why: 'ليش هذا الخيار خطأ؟', you: (x) => `اخترت ${x}:`, right: 'الإجابة الصحيحة', ok: '✓ صحيح', trap: 'الفخ الشائع', watch: (x) => `انتبه من الخيار ${x}:`, end: 'هذا ما تراه بعد كل سؤال.',
    pause: 'إيقاف مؤقت', play: 'تشغيل', replay: 'إعادة', reset: 'من جديد',
    lab: 'منحنيات الحركة', labp: 'السؤال نفسه في المختبر: اسحب الزمن وشاهد السرعة تتغير.', time: 'الزمن', tsym: '<bdi dir="ltr"><i>t</i></bdi>', vlab: 'v (m/s)', tlab: 't (s)', ms: 'm/s', s: 's', v: '<i>v</i>' },
  en: { file: 'index.en.html', title: 'Try a question from the app', eg: 'Example', letters: ['A', 'B', 'C', 'D'], subj: 'Physics', pick: 'Pick an answer',
    why: 'Why this choice is wrong', you: (x) => `You picked ${x}:`, right: 'Correct answer', ok: '✓ Correct', trap: 'The common trap', watch: (x) => `Watch out for option ${x}:`, end: 'This is what you see after every question.',
    pause: 'Pause', play: 'Play', replay: 'Replay', reset: 'Again',
    lab: 'Motion graphs', labp: 'The same question in the lab: drag the time and watch the speed change.', time: 'Time', tsym: '<i>t</i>', vlab: 'v (m/s)', tlab: 't (s)', ms: 'm/s', s: 's', v: '<i>v</i>' },
};
const LURE = q.ar.traps.findIndex(Boolean); // the app warns about the first wrong option that has a reason

/* ---------- the graph: the lab's v-t plot for the question's own numbers ---------- */
const TMAX = 6, VMAX = 20, L = 34, R = 350, TOP = 24, BOT = 150;
if (motionV(V0, A, TMAX) > VMAX) throw new Error('the graph is too low');
const gx = (t) => +(L + (t / TMAX) * (R - L)).toFixed(1), gy = (v) => +(BOT - (v / VMAX) * (BOT - TOP)).toFixed(1);
const law = (l, t) => (l === 'ar' ? mathAr(`ع = ${V0} + ${A} \\times #1 = #2\\,م/ث`) : mathEn(`v = ${V0} + ${A} \\times #1 = #2\\,\\mathrm{m/s}`)).replace('#1', `<b id="a99lt">${fmt(t, 1)}</b>`).replace('#2', `<b id="a99lv">${fmt(motionV(V0, A, t))}</b>`);
const area = (t) => `M${gx(0)} ${gy(0)}V${gy(V0)}L${gx(t)} ${gy(motionV(V0, A, t))}V${gy(0)}Z`;
function graph(l) {
  const x = X[l];
  let s = '';
  for (let v = 0; v <= VMAX; v += 5) s += `<path class="g" d="M${L} ${gy(v)}H${R}"/><text x="${L - 6}" y="${gy(v) + 4}" text-anchor="end">${v}</text>`;
  for (let t = 0; t <= TMAX; t++) s += `<path class="g" d="M${gx(t)} ${TOP}V${BOT}"/><text x="${gx(t)}" y="${BOT + 16}" text-anchor="middle">${t}</text>`;
  return `<!--a99:lab--><div class="card a99lab" id="a99lab" data-k="${[V0, A, TMAX, VMAX, L, R, TOP, BOT].join()}"><div class="lt"><h3>${x.lab}</h3><p>${x.labp}</p><p class="law" id="a99law">${law(l, T)}</p>
<label for="a99t"><span>${x.time} ${x.tsym}</span><output id="a99to"><bdi dir="ltr"><b>${T}</b> ${x.s}</bdi></output></label><input id="a99t" type="range" min="0" max="${TMAX}" step="0.1" value="${T}" dir="ltr" style="--p:${T / TMAX}"></div>
<svg viewBox="0 0 360 186" direction="ltr" role="img" aria-label="${l === 'ar' ? 'منحنى السرعة مع الزمن' : 'Velocity against time'}">${s}<path class="ax" d="M${L} ${TOP}V${BOT}H${R}"/><path class="ar" d="${area(T)}"/><path class="ln" d="M${gx(0)} ${gy(V0)}L${gx(TMAX)} ${gy(motionV(V0, A, TMAX))}"/><path class="cu" d="M${gx(T)} ${TOP}V${BOT}"/><circle class="dt" cx="${gx(T)}" cy="${gy(motionV(V0, A, T))}" r="6"/><text class="k" x="${L + 5}" y="15">${x.vlab}</text><text class="k" x="${R}" y="182" text-anchor="end">${x.tlab}</text></svg></div><!--a99:/lab-->`;
}

/* ---------- the question ---------- */
function demo(l) {
  const x = X[l], s = q[l], ans = q.answer;
  const opt = (i) => `<button type="button" class="qo${i === LURE ? ' no' : i === ans ? ' yes' : ' dim'}" data-i="${i}"><span class="ql" data-l="${x.letters[i]}"></span><span>${text(s.o[i], l)}</span></button>`;
  const panel = (i) => {
    const ok = i === ans;
    return `<div class="qp${i === LURE ? ' on' : ''}" data-p="${i}">${ok ? `<b class="qh good">${x.ok}</b>` : `<b class="qh">${x.why}</b><p><b>${x.you(x.letters[i])}</b> ${text(s.traps[i], l)}</p>`}<div class="qr">${ok ? '' : `<p class="qa"><b>${x.right} ${x.letters[ans]}:</b> ${text(s.o[ans], l)}</p>`}<p>${text(s.why, l)}</p>${ok ? `<p class="qt"><b class="chip">${x.watch(x.letters[LURE])}</b> ${text(s.traps[LURE], l)}</p>` : `<p class="qt"><b class="chip">${x.trap}</b> ${text(s.tip, l)}</p>`}</div></div>`;
  };
  return `<!--a99:demo--><div class="q" id="a99q" role="group" aria-label="${x.title}" data-a="${ans}" data-lure="${LURE}"><div class="qtop"><b>${x.title}</b><span>${x.eg}</span></div><div class="qs">${x.subj} · ${esc(q['topic_' + l])}</div>
<p class="qq">${text(s.q, l)}</p><div class="qos">${[0, 1, 2, 3].map(opt).join('')}</div>
<div class="qps" aria-live="polite">${[0, 1, 2, 3].map(panel).join('')}<div class="qp idle" data-p="-1"><b>${x.pick}</b></div></div>
<div class="qbar"><span id="a99cap">${x.end}</span><button type="button" id="a99ctl" class="reset" aria-label="${x.reset}"><svg viewBox="0 0 24 24" aria-hidden="true"><path class="i-pause" d="M8 6v12M16 6v12"/><path class="i-play" d="M8 5.5v13l10.5-6.5z"/><path class="i-back" d="M5 12a7 7 0 1 0 2.3-5.2M7 2.8v4.4h4.4"/></svg></button></div><i class="qf" id="a99f" aria-hidden="true"></i>
<script type="application/json" id="a99t-text">${JSON.stringify({ end: x.end, pause: x.pause, play: x.play, replay: x.replay, reset: x.reset, s: x.s })}</script></div><!--a99:/demo-->`;
}

for (const l of ['ar', 'en']) {
  const file = join(ROOT, X[l].file);
  const raw = readFileSync(file, 'utf8');
  let s = raw.replace(/\r\n/g, '\n');
  s = s.replace(/<!--a99:lab-->[\s\S]*?<!--a99:\/lab-->\n?/, '').replace(/\n?<!--a99:js-->[\s\S]*?<!--a99:\/js-->/, '').replace(/<!--a99:css-->[\s\S]*?<!--a99:\/css-->/, '');
  if (s.includes('<!--a99:demo-->')) s = s.replace(/<!--a99:demo-->[\s\S]*?<!--a99:\/demo-->/, () => demo(l));
  else {
    const pic = s.match(/<img class="ph" src="assets\/landing\/app33-mission-[^>]*>/)?.[0];
    if (!pic) throw new Error(file + ': the hero picture is not where it was');
    s = s.replace(pic, () => demo(l));
    // the picture moves down, first in the row of app pictures; its words come from the first lines of the page
    s = s.replace('<div class="shots">', () => `<div class="shots four"><figure class="shot">${pic.replace('fetchpriority="high"', 'loading="lazy" decoding="async"')}<figcaption>{{CAP}}</figcaption></figure>`);
  }
  s = s.replace('{{CAP}}', l === 'ar' ? '<b>مهمة قصيرة كل يوم</b><span>اعرف مستواك من 4 أسئلة، ثم خذ مهمة تناسبك.</span>' : '<b>A short mission every day</b><span>Find your level in 4 questions, then take a mission that fits you.</span>');
  s = s.replace(/(<div class="shots four">[\s\S]*?<\/figure><\/div>)/, (m) => `${m}\n${graph(l)}`);
  s = s.replace('</head>', `<!--a99:css--><link rel="stylesheet" href="assets/site/demo.css?v=${V}"><!--a99:/css--></head>`);
  s = s.replace('</body>', `<!--a99:js--><script src="assets/site/demo.js?v=${V}" defer></script><!--a99:/js-->\n</body>`);
  if ((s.match(/id="a99q"/g) || []).length !== 1 || (s.match(/id="a99lab"/g) || []).length !== 1) throw new Error(file + ': not placed once');
  if (s !== raw.replace(/\r\n/g, '\n')) writeFileSync(file, raw.includes('\r\n') ? s.replace(/\n/g, '\r\n') : s);
}
console.log(`${ID}: ${V0} + ${A} x ${T} = ${motionV(V0, A, T)}; both home pages written`);
