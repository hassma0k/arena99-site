// 3.3 «الرموز والقوانين: عربية | إنجليزية»: adds the Latin notation to the Arabic lesson and formula pages.
//
// Runs after scripts/build-lessons.mjs (app repo) and before the page chrome; tools/a99_site.py calls it by itself.
//   node --no-warnings tools/a99_notation.mjs [appRepo]      (default: $A99_APP, ../arena99, C:/Users/alhas/arena99)
//
// The conversion is the app's own (src/tahsili/latin.ts with data/latinOverrides.json), so the site and the app always
// show the same formula. Only what differs is written twice: <span class="nA">Arabic</span><span class="nL">Latin</span>;
// words, numbers and chemical formulas that are the same in both are written once. assets/site/a99.css shows one of
// them, by <html data-m="en">. Safe to run again. After a change in the lessons themselves, run build-lessons.mjs first.
import fs from 'node:fs';
import path from 'node:path';
import { registerHooks } from 'node:module';
import { fileURLToPath, pathToFileURL } from 'node:url';

const SITE = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const APP = [process.argv[2], process.env.A99_APP, path.join(SITE, '../arena99'), 'C:/Users/alhas/arena99'].filter(Boolean).find((p) => fs.existsSync(path.join(p, 'src/tahsili/latin.ts')));
if (!APP) { console.error('a99_notation: the app repo was not found (pass its folder or set A99_APP)'); process.exit(2); }
// Node wants an import attribute for JSON; the app (Vite) does not write one
registerHooks({
  load(url, ctx, next) {
    if (url.endsWith('.json')) return { format: 'module', shortCircuit: true, source: `export default ${fs.readFileSync(fileURLToPath(url), 'utf8')}` };
    return next(url, ctx);
  },
});
const warn = console.warn;
console.warn = (...a) => { if (!/No character metrics/.test(String(a[0]))) warn(...a); }; // KaTeX, Arabic words inside \text
const { latinSide } = await import(pathToFileURL(path.join(APP, 'src/tahsili/latin.ts')));
const { renderRich, cleanSvg, esc } = await import(pathToFileURL(path.join(APP, 'scripts/richtext.mjs')));

// ===== formulas inside Arabic text: the same rules as MathText.tsx =====
//  • a lone number stays part of the sentence;
//  • a short formula is one unbreakable left-to-right island, with a faint ground when it holds a relation (chip);
//  • a long formula sits centred on its own line (block / am-own);
//  • the mark after a formula stays on its line, or is dropped when the formula has its own line.
const AR_LETTER = /[\u0621-\u064A]/;
const latinIsland = (p) => /\\ce\{/.test(p) || (!/[\u0600-\u06FF]/.test(p) && /[A-Za-z]/.test(p.replace(/\\[A-Za-z]+/g, '')));
const visible = (p) => p.replace(/\\(?:d|t)?frac\{([^{}]*)\}\{([^{}]*)\}/g, '$1$2').replace(/\\(?:mathrm|text|ce|operatorname)\{/g, '').replace(/\\(?:left|right|,|;|!|quad)/g, '').replace(/\\[A-Za-z]+/g, 'x').replace(/[{}^_\s\\]/g, '');
const RELATION = /[=<>+]|\\(?:le|ge|leq|geq|ne|neq|approx|to|rightarrow|times|propto|Rightarrow|iff)\b/;
const LONG = 24;
const width = (p) => visible(p).length + 1.1 * (p.match(/[=+×÷≈<>−]|\s-\s|\\(?:times|div|approx|to|le|ge|ne|pm|cdot|rightarrow|Rightarrow)\b/g)?.length ?? 0) + 3 * (p.match(/->|<=>|→/g)?.length ?? 0) + 2 * (p.match(/\\[lc]?dots/g)?.length ?? 0);
const kindOf = (p) => {
  if (/^\s*[-−+]?\d[\d,.]*\s*(?:%|\\%)?\s*$/.test(p)) return 'num';
  return width(p) > LONG ? 'block' : RELATION.test(p) && visible(p).length > 3 ? 'chip' : 'inline';
};
const words = (s) => (s.match(/\s+|[^\s]+/g) ?? []).map((w) => ({ k: `w:${w}`, h: esc(w) }));

/** One left-to-right island. A long reaction may break after its arrow, so it never runs off a phone screen. */
function island(p, cls, big) {
  const m = big && /^\s*\\ce\{([\s\S]*)\}\s*$/.exec(p);
  const parts = m ? m[1].split(/(?<=\s(?:<=>|<->|<-->|->)(?:\[[^\]]*\]){0,2})\s+/) : [p];
  const src = parts.length > 1 ? parts.map((x) => `\\ce{${x}}`) : [big && !/\\ce\{/.test(p) ? `\\displaystyle ${p}` : p];
  const h = src.map((x) => renderRich(`$${x}$`, { arMath: false }).replace(/^<bdi[^>]*>|<\/bdi>$/g, ''));
  return `<bdi dir="ltr" class="a99-m${cls}">${h.length > 1 ? h.map((x) => `<span class="lm-part">${x}</span>`).join(' ') : h[0]}</bdi>`;
}

/** A text as tokens (words and formulas), in Arabic notation or, with `latin`, in Latin notation. */
function tokens(text, latin) {
  const parts = text.split('$');
  if (parts.length % 2 === 0) return words(text);
  const solo = parts.length === 3 && !parts[0].trim() && /^[\s.،,؛]*$/.test(parts[2]);
  if (latin) {
    for (let i = 1; i < parts.length; i += 2) {
      if (AR_LETTER.test(parts[i])) continue;
      parts[i] = parts[i].replace(/،/g, ',').replace(/؛/g, ';') // «(1، 5)» → «(1, 5)»
        .replace(/(\\[,;: ])\s*\^/g, '$1{}^') // KaTeX cannot put a superscript on a space: «20 °C»
        .replace(/(?:\\,\s*){2,}/g, '\\,');
    }
    // two neighbours with nothing between them are one left-to-right phrase: «2 mol HCl»
    for (let i = 1; i + 2 < parts.length;) {
      if (/^\s*$/.test(parts[i + 1]) && !AR_LETTER.test(parts[i] + parts[i + 2])) parts.splice(i, 3, `${parts[i]}${/^\s*[\^_]/.test(parts[i + 2]) ? '' : '\\;'}${parts[i + 2]}`);
      else i += 2;
    }
    // an island must not open with a sign that belongs to the word on its right: «الوزن = 60» → «الوزن: 60»
    for (let i = 1; i < parts.length; i += 2) {
      if (/^\s*=/.test(parts[i]) && !AR_LETTER.test(parts[i]) && /[\u0621-\u064A)]\s*$/.test(parts[i - 1])) {
        parts[i] = parts[i].replace(/^\s*=\s*/, '');
        parts[i - 1] = `${parts[i - 1].trimEnd()}: `;
      }
    }
  }
  const out = [];
  // an opening bracket right before a formula is glued to it, like the mark after it
  const prose = (x, last) => { const m = last ? null : /[(«]$/.exec(x); out.push(...words(m ? x.slice(0, -1) : x)); return m ? m[0] : ''; };
  let open = prose(parts[0], false);
  for (let i = 1; i < parts.length; i += 2) {
    const p = parts[i];
    let next = parts[i + 1];
    const ar = /^\s*\d[\d.]*\s*$/.test(p) || (latin ? AR_LETTER.test(p) : !latinIsland(p));
    const kind = kindOf(p);
    const own = !solo && (ar ? width(p) > LONG : kind === 'block');
    const mark = /^\s*([.،,؛:؟!»)]+)/.exec(next);
    if (mark) next = next.slice(mark[0].length);
    const tail = mark && !((own || solo) && /^[.،,؛:]+$/.test(mark[1])) ? mark[1] : '';
    let h;
    if (ar) h = renderRich(`$${p}$`, { arMath: true }).replace('class="a99-am"', own ? 'class="a99-am am-own"' : 'class="a99-am"');
    else if (kind === 'num') h = `<bdi dir="ltr" class="lm-num">${esc(p.replace(/\\%/g, '%').replace(/^\s*-/, '−').trim())}</bdi>`;
    else h = island(p, own ? ' lm-block' : solo ? ' lm-solo' : kind === 'chip' ? ' lm-chip' : '', own || solo);
    out.push({ k: `${ar ? 'A' : 'L'}:${p.trim()}:${open}${tail}`, h: open || tail ? `<span class="${own ? 'a99-own' : 'a99-glue'}">${open}${h}${tail}</span>` : h });
    open = prose(next, i + 2 >= parts.length);
  }
  return out;
}

/** Both versions of one text in one string: common words once, the differing runs as nA + nL. */
function both(ar, la) {
  const a = tokens(ar, false), b = tokens(la, true);
  const n = a.length, m = b.length;
  const dp = Array.from({ length: n + 1 }, () => new Uint16Array(m + 1));
  for (let i = n - 1; i >= 0; i--) for (let j = m - 1; j >= 0; j--) dp[i][j] = a[i].k === b[j].k ? dp[i + 1][j + 1] + 1 : Math.max(dp[i + 1][j], dp[i][j + 1]);
  const segs = []; // runs that are the same, or the two differing sides
  const push = (side, t) => {
    let s = segs[segs.length - 1];
    if (!s || s.same !== (side === 's')) segs.push(s = { same: side === 's', a: [], b: [] });
    (side === 's' ? s.a : s[side]).push(t);
  };
  let i = 0, j = 0;
  while (i < n || j < m) {
    if (i < n && j < m && a[i].k === b[j].k) { push('s', b[j]); i++; j++; }
    else if (j >= m || (i < n && dp[i + 1][j] >= dp[i][j + 1])) push('a', a[i++]);
    else push('b', b[j++]);
  }
  const H = (ts) => ts.map((t) => t.h).join('');
  return segs.map((s) => (s.same ? H(s.a) : `${s.a.length ? `<span class="nA">${H(s.a)}</span>` : ''}${s.b.length ? `<span class="nL">${H(s.b)}</span>` : ''}`)).join('');
}

const TEXT = /<text\b[^>]*>[\s\S]*?<\/text>/g;
const withClass = (el, c) => (/^<text\b[^>]*\sclass="/.test(el) ? el.replace(/\sclass="/, ` class="${c} `) : el.replace('<text', `<text class="${c}"`));
// On a drawing only symbols, numbers and units change. A short Arabic word («ضوء», «معلّق») keeps its Arabic label.
const plain = (el) => el.replace(/<[^>]+>/g, '').replace(/[\u064B-\u0652]/g, '');
const EN_OK = new Set('sin cos tan cot sec csc log ln lim mol mmol atm kPa Pa kJ MJ kN kg mg cm mm km nm mL mV kV mA kW MW kWh Hz kHz MHz Wb eV rad rev min pH mmHg'.split(' '));
const AR_OK = new Set('جتا ظتا قتا لوهـ نها كجم ملجم ملم لتر مول جول واط ملي كيلو نيوتن فولت أمبير أوم كولوم كلفن تسلا هيرتز باسكال كيلوباسكال كيلوجول ملليلتر ثانية ضغط جوي'.split(' '));
function symbolLabel(ar, la) {
  let a = plain(ar), e = plain(la);
  const inside = /\u2066([^\u2069]*)\u2069/.exec(e); // «السرعة (م/ث)» → only what is between the brackets changed
  if (inside && /\(([^()]*)\)/.test(a)) { a = /\(([^()]*)\)/.exec(a)[1]; e = inside[1]; }
  return (a.match(/[\u0621-\u064A]{3,}/g) ?? []).every((w) => AR_OK.has(w)) && (e.match(/[A-Za-z]{2,}/g) ?? []).every((w) => EN_OK.has(w) || !/[a-z]{2}/.test(w));
}
function bothSvg(ar, la) {
  const L = la.match(TEXT) ?? [];
  let i = -1;
  return ar.replace(TEXT, (el) => { i++; return !L[i] || L[i] === el || !symbolLabel(el, L[i]) ? el : withClass(el, 'nA') + withClass(L[i], 'nL'); });
}

// ===== the pages =====
const SRC = path.join(APP, 'content-build/lessons');
const DIR = path.join(SITE, 'lessons/ar');
const lost = [];
let done = 0;
const OPEN = '<!--m-->', CLOSE = '<!--/m-->'; // around every text and figure this tool wrote, so a second run replaces them in order
class Page {
  constructor(name) {
    this.name = name;
    this.t = fs.readFileSync(path.join(DIR, name), 'utf8').replace(/\r\n/g, '\n');
    this.again = this.t.includes(OPEN);
    this.out = [];
    this.at = 0;
  }
  /** The fields come in the order the page was written, so each one is searched after the last. */
  swap(from, to, what, before = '>') {
    let p = this.t.indexOf(this.again ? OPEN : before + from, this.at);
    if (p < 0) { lost.push(`${this.name} ${what}`); return; }
    if (!this.again) p += before.length;
    this.out.push(this.t.slice(this.at, p), OPEN, to, CLOSE);
    this.at = this.again ? this.t.indexOf(CLOSE, p) + CLOSE.length : p + from.length;
    done++;
  }
  /** Every text is marked, also one that is the same today: a later latin.ts may write it differently. */
  text(ar, la, what, before) { if (ar) this.swap(renderRich(ar, { arMath: true }), both(ar, la), what, before); }
  /** Skip to a lesson: its title is also in the table of contents above. */
  seek(id) { const p = this.t.indexOf(`<section class="lesson" id="${id}">`, this.at); if (p < 0) { lost.push(`${this.name} ${id}`); return; } this.out.push(this.t.slice(this.at, p)); this.at = p; }
  svg(ar, la, what) { if (ar) { const a = cleanSvg(ar); this.swap(a, bothSvg(a, cleanSvg(la)), what); } }
  save() {
    this.out.push(this.t.slice(this.at));
    if (this.again && this.t.indexOf(OPEN, this.at) >= 0) lost.push(`${this.name} has more marked texts than the lessons`);
    if (!lost.some((x) => x.startsWith(this.name))) fs.writeFileSync(path.join(DIR, this.name), this.out.join(''));
  }
}
const latinCache = new Map();
const lessonsOf = (unit) => {
  if (!latinCache.has(unit)) latinCache.set(unit, (JSON.parse(fs.readFileSync(path.join(SRC, `${unit}.json`), 'utf8')).lessons ?? []).map((L) => ({ id: L.id, a: L.ar, l: latinSide(L.ar, L.en) })));
  return latinCache.get(unit);
};
const lawTexts = (pg, id, a, l) => (a.laws ?? []).forEach((x, i) => { for (const [k, b] of [['name', '<b>'], ['f', '<span class="f">'], ['where', '<span class="sub">']]) pg.text(x[k], l.laws[i][k], `${id} law.${k}`, b); });

for (const f of fs.readdirSync(DIR).filter((x) => /^\w+-u\d+\.html$/.test(x))) {
  const pg = new Page(f);
  for (const { id, a, l } of lessonsOf(f.replace('.html', ''))) {
    const list = (x, y, k) => (x ?? []).forEach((v, i) => pg.text(v, y[i], `${id} ${k}`));
    pg.seek(id);
    pg.text(a.title, l.title, `${id} title`, '<h2>');
    list(a.goals, l.goals, 'goals');
    (a.body ?? []).forEach((b, i) => { pg.text(b.h, l.body[i].h, `${id} body.h`); list(b.p, l.body[i].p, 'body.p'); list(b.list, l.body[i].list, 'body.list'); });
    if (a.fig?.svg) { pg.svg(a.fig.svg, l.fig.svg, `${id} fig`); pg.text(a.fig.cap, l.fig.cap, `${id} cap`); }
    lawTexts(pg, id, a, l);
    (a.examples ?? []).forEach((e, i) => { const y = l.examples[i]; pg.text(e.q, y.q, `${id} ex.q`); pg.svg(e.fig, y.fig, `${id} ex.fig`); list(e.steps, y.steps, 'ex.steps'); pg.text(e.a, y.a, `${id} ex.a`, ': '); });
    list(a.mistakes, l.mistakes, 'mistakes');
    list(a.summary, l.summary, 'summary');
  }
  pg.save();
}
{
  const units = JSON.parse(fs.readFileSync(path.join(APP, 'src/data/tahsili/units.json'), 'utf8'));
  const pg = new Page('laws.html');
  for (const s of ['phys', 'chem', 'bio', 'math']) for (const u of units[s] ?? []) {
    if (!fs.existsSync(path.join(SRC, `${s}-${u.unit}.json`))) continue;
    for (const { id, a, l } of lessonsOf(`${s}-${u.unit}`)) lawTexts(pg, id, a, l);
  }
  pg.save();
}
console.log(`notation: ${done} texts and figures in both notations${lost.length ? ` · NOT FOUND ${lost.length}: ${lost.slice(0, 12).join(' | ')} (rebuild the lessons first: node scripts/build-lessons.mjs)` : ''}`);
if (lost.length) process.exitCode = 3;
