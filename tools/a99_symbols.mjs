// Under a law written in words («المسافة = السرعة × الزمن») this adds the same law in the symbols of the school books (d = v t),
// on its own left-to-right line, on the Arabic and the English lesson and formula pages. The symbols are typed here by hand, one
// line per law: [unit][number of the law in that unit, from 0]. Run after a99_site.py and before a99_seo.py:
//     node --no-warnings tools/a99_symbols.mjs        (app repo: $A99_APP, ../arena99 or C:/Users/alhas/arena99)
// Safe to run again. It stops if a law in the list no longer has the name written next to it.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
const SITE = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const APP = [process.env.A99_APP, path.join(SITE, '../arena99'), 'C:/Users/alhas/arena99'].filter(Boolean).find((p) => fs.existsSync(path.join(p, 'scripts/richtext.mjs')));
const { renderRich } = await import(pathToFileURL(path.join(APP, 'scripts/richtext.mjs')));
const S = {
  'phys-u01': { 1: ['الإزاحة', '\\Delta x = x_f - x_i'], 2: ['المسافة', 'd = d_1 + d_2 + \\dots'], 3: ['متوسط السرعة القياسية', 'v_{avg} = \\frac{d}{t}'], 4: ['متوسط السرعة المتجهة', 'v_{avg} = \\frac{\\Delta x}{\\Delta t}'], 5: ['المسافة بسرعة ثابتة', 'd = v\\,t'], 6: ['متوسط السرعة المتجهة عند تسارع ثابت', 'v_{avg} = \\frac{v_0 + v}{2}'] },
  'phys-u02': { 0: ['قانون نيوتن الأول', 'F_{net} = 0 \\Rightarrow a = 0'] },
  'phys-u04': { 4: ['حفظ الزخم', 'm_1 v_1 + m_2 v_2 = m_1 v_1\' + m_2 v_2\''] , 11: ['الشغل والطاقة الحركية', 'W = \\Delta KE'], 14: ['الطاقة الضائعة بالاحتكاك', 'E = f\\,d'], 15: ['الفائدة الميكانيكية', 'MA = \\frac{F_r}{F_e}'], 16: ['الكفاءة', 'e = \\frac{W_o}{W_i} \\times 100'] },
  'phys-u07': { 0: ['قانون الانعكاس', '\\theta_r = \\theta_i'], 5: ['معامل الانكسار', 'n = \\frac{c}{v}'] },
  'phys-u08': { 1: ['التلامس بين كرتين متماثلتين', 'Q = \\frac{Q_1 + Q_2}{2}'], 13: ['مكثفان على التوالي', 'C = \\frac{C_1 C_2}{C_1 + C_2}'], 21: ['قاعدة العقدة', '\\sum I_{in} = \\sum I_{out}'] },
  'math-u01': { 0: ['العبارة الشرطية', 'p \\to q'], 1: ['المعاكس الإيجابي', '\\sim q \\to \\sim p'], 9: ['مساحة المثلث', 'A = \\frac{1}{2}\\,b\\,h'], 10: ['القطعة المتوسطة في شبه المنحرف', 'm = \\frac{b_1 + b_2}{2}'], 11: ['مساحة شبه المنحرف', 'A = \\frac{1}{2}\\,(b_1 + b_2)\\,h'], 12: ['ضلع المعين', 's = \\sqrt{\\left(\\frac{d_1}{2}\\right)^{2} + \\left(\\frac{d_2}{2}\\right)^{2}}'], 13: ['مساحة المعين', 'A = \\frac{1}{2}\\,d_1 d_2'], 24: ['السرعة (معدل)', 'v = \\frac{d}{t}'] },
  'math-u08': { 11: ['المتوسط الحسابي', '\\bar{x} = \\frac{\\sum x}{n}'], 12: ['المتوسط من جدول تكراري', '\\bar{x} = \\frac{\\sum x f}{\\sum f}'], 15: ['التباين', '\\sigma^{2} = \\frac{\\sum (x - \\mu)^{2}}{n}'], 16: ['الانحراف المعياري', '\\sigma = \\sqrt{\\sigma^{2}}'], 19: ['القيمة المتوقعة', 'E(X) = \\sum x \\cdot P(x)'], 20: ['ذو الحدين', 'P(X = k) = {}_{n}C_{k}\\; p^{k} (1 - p)^{n - k}'], 21: ['المتوسط المتوقع في ذي الحدين', '\\mu = n\\,p'], 22: ['الدرجة المعيارية', 'z = \\frac{x - \\mu}{\\sigma}'] },
  'math-u11': { 14: ['السرعة', 'v = \\frac{d}{t}'], 15: ['المسافة', 'd = v\\,t'], 16: ['الزمن', 't = \\frac{d}{v}'], 17: ['متوسط السرعة', 'v_{avg} = \\frac{d}{t}'] },
  'chem-u01': { 0: ['عدد النيوترونات', 'N = A - Z'] },
  'chem-u02': { 0: ['فرق السالبية الكهربائية', '\\Delta EN = EN_{1} - EN_{2}'] },
  'chem-u03': { 12: ['النسبة المئوية بالكتلة', '\\%\\,mass = \\frac{m_{element}}{M} \\times 100'], 21: ['نسبة المردود المئوية', '\\%\\,yield = \\frac{actual}{theoretical} \\times 100'] },
  'chem-u05': { 5: ['المولالية', 'm = \\frac{n}{kg}'] },
  'chem-u07': { 1: ['ثابت الاتزان', 'K_{eq} = \\frac{[C]^{c}\\,[D]^{d}}{[A]^{a}\\,[B]^{b}}'] },
  'chem-u10': { 0: ['هيدروجين الألكان', '\\ce{C_{n}H_{2n+2}}'], 1: ['هيدروجين الألكين', '\\ce{C_{n}H_{2n}}'], 2: ['هيدروجين الألكاين', '\\ce{C_{n}H_{2n-2}}'] },
  'chem-u06': { 0: ['التغير في المحتوى الحراري', '\\Delta H = H_{products} - H_{reactants}'], 8: ['متوسط السرعة', 'rate = \\frac{|\\Delta [A]|}{\\Delta t}'] },
  'chem-u11': { 3: ['الكثافة', 'D = \\frac{m}{V}'], 4: ['الكتلة', 'm = D \\times V'], 5: ['الحجم', 'V = \\frac{m}{D}'] },
};
const strip = (t) => t.replace(/<!--sym-->[\s\S]*?<!--\/sym-->/g, '');
const clean = (t) => t.replace(/<[^>]+>/g, '').replace(/[\u064B-\u0652]/g, '').trim();
const html = (f) => { const h = renderRich(`$\\displaystyle ${f.replace(/\b(avg|net|in|out|products|reactants|rate|eq|mass|element|yield|actual|theoretical|kg)\b/g, '\\mathrm{$1}')}$`, { arMath: false }); if (/katex-error/.test(h)) throw new Error(f);
  return `<!--sym--><span class="nL a99sym">${h.replace(/^<bdi[^>]*>/, '<bdi dir="ltr" class="a99-m">')}</span><!--/sym-->`; };
/** Adds the line at the end of the n-th law of each unit in one page. `unitOf(i)` tells which unit law it is. */
function page(file, unitOf) {
  const src = fs.readFileSync(file, 'utf8'), crlf = src.includes('\r\n');
  const parts = strip(src.replace(/\r\n/g, '\n')).split('<div class="law">');
  let n = 0;
  for (let i = 1; i < parts.length; i++) {
    const [u, k] = unitOf(i - 1, parts[i]);
    const s = S[u]?.[k];
    if (!s) continue;
    const name = clean(/<b>([\s\S]*?)(?:<span class="src">|<\/b>)/.exec(parts[i])[1]);
    if (file.includes(`${path.sep}ar${path.sep}`) && name !== clean(s[0])) throw new Error(`${file}: law ${u} ${k} is «${name}», not «${s[0]}»`);
    const a = parts[i].indexOf('<span class="f">'), b = parts[i].search(/<\/span>(?:<span class="sub">|<\/div>)/);
    const at = parts[i].indexOf('<span class="sub">') > 0 ? parts[i].indexOf('</span><span class="sub">', a) : b;
    if (a < 0 || at < a) throw new Error(`${file}: law ${u} ${k} has another shape`);
    parts[i] = parts[i].slice(0, at) + html(s[1]) + parts[i].slice(at);
    n++;
  }
  const out = parts.join('<div class="law">');
  fs.writeFileSync(file, crlf ? out.replace(/\n/g, '\r\n') : out);
  return n;
}
let total = 0;
const want = Object.values(S).reduce((a, u) => a + Object.keys(u).length, 0);
for (const l of ['ar', 'en']) {
  let n = 0;
  for (const u of Object.keys(S)) n += page(path.join(SITE, 'lessons', l, `${u}.html`), (i) => [u, i]);
  const seen = {};
  const hub = page(path.join(SITE, 'lessons', l, 'laws.html'), (i, p) => { const u = /href="(\w+-u\d+)\.html#/.exec(p)[1]; seen[u] = (seen[u] ?? -1) + 1; return [u, seen[u]]; });
  if (n !== want || hub !== want) throw new Error(`${l}: ${n} and ${hub} of ${want} laws`);
  total += n + hub;
}
console.log(`symbols: ${want} laws in two languages`);
