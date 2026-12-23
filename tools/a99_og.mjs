// Link-preview pictures of the home pages (1200x630): og-home-ar-<version>.jpg and og-home-en-<version>.jpg.
// Run after new app pictures:  node tools/a99_og.mjs        (puppeteer-core from the app repo, Chrome installed)
// A new look needs a new version here and in a99_home.py (HOME_OG), so WhatsApp fetches the new picture.
import path from 'node:path';
import fs from 'node:fs';
import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';

const V = '2026-12-33';
const SITE = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const APP = [process.env.A99_APP, path.join(SITE, '../arena99'), 'C:/Users/alhas/arena99'].filter(Boolean).find((p) => fs.existsSync(path.join(p, 'marketing/tools/node_modules/puppeteer-core')));
const puppeteer = createRequire(path.join(APP, 'marketing/tools/package.json'))('puppeteer-core');
const data = (f, type) => `data:${type};base64,${fs.readFileSync(path.join(SITE, f)).toString('base64')}`;
const X = {
  ar: { dir: 'rtl', brand: 'ساحة 99', k: 'للتحصيلي العلمي', h: 'تدرّب وافهم سبب كل خطأ', p: '2,536 سؤالًا · 301 درس · 666 قانونًا', f: 'فيزياء · كيمياء · أحياء · رياضيات' },
  en: { dir: 'ltr', brand: 'Arena 99', k: 'Tahsili science', h: 'Practise, and know why each mistake happened', p: '2,536 questions · 301 lessons · 666 laws', f: 'Physics · Chemistry · Biology · Maths' },
};
const b = await puppeteer.launch({ executablePath: process.env.CHROME || 'C:/Program Files/Google/Chrome/Application/chrome.exe', headless: true });
for (const [lang, x] of Object.entries(X)) {
  const g = await b.newPage();
  await g.setViewport({ width: 1200, height: 630 });
  await g.setContent(`<!doctype html><html lang="${lang}" dir="${x.dir}"><style>
@font-face{font-family:Cairo;src:url(${data('assets/site/cairo-arabic.woff2', 'font/woff2')});font-weight:200 1000;unicode-range:U+0600-06FF,U+200C-200E}
@font-face{font-family:Cairo;src:url(${data('assets/site/cairo-latin.woff2', 'font/woff2')});font-weight:200 1000;unicode-range:U+0000-00FF,U+2000-206F}
*{box-sizing:border-box;margin:0}body{width:1200px;height:630px;overflow:hidden;background:#F5F3EE;font-family:Cairo;color:#1C1917;display:flex;align-items:center;padding:0 72px;gap:56px}
.t{flex:1}.b{display:flex;align-items:center;gap:14px;font-weight:900;font-size:36px;color:#0F766E}.b svg{width:60px;height:60px}
.k{display:inline-block;margin-top:26px;background:#E2EEE9;color:#0F766E;font-weight:800;font-size:27px;border-radius:99px;padding:3px 24px}
h1{font-size:${lang === 'ar' ? 66 : 54}px;line-height:1.28;font-weight:900;margin:14px 0 14px;text-wrap:balance}p{font-size:29px;font-weight:700;color:#44403C}p+p{color:#6B645D;font-size:26px;margin-top:4px}
img{width:300px;border:9px solid #1C1917;border-radius:40px;align-self:flex-start;margin-top:52px}</style>
<div class="t"><div class="b"><svg viewBox="0 0 64 64"><rect width="64" height="64" rx="14" fill="#0F766E"/><g fill="none" stroke="#fff" stroke-width="4.6" stroke-linecap="round"><circle cx="23" cy="27" r="8"/><path d="M31 27l-3 18"/><circle cx="42" cy="27" r="8"/><path d="M50 27l-3 18"/></g></svg>${x.brand}</div>
<span class="k">${x.k}</span><h1>${x.h}</h1><p>${x.p}</p><p>${x.f}</p></div><img src="${data(`assets/landing/app33-explain-${lang}.webp`, 'image/webp')}"></html>`, { waitUntil: 'load' });
  await g.evaluate(() => document.fonts.ready.then(() => 1));
  await g.screenshot({ path: path.join(SITE, `og-home-${lang}-${V}.jpg`), type: 'jpeg', quality: 84 });
}
await Promise.race([b.close(), new Promise((r) => setTimeout(r, 4000))]);
process.exit(0);
