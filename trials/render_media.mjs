// render_media.mjs — 用 lib/desk-core.js 的真实 Canvas 渲染生成首页媒体图（media/*.jpg）
// 用法：cd trials && node render_media.mjs
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { chromium } from 'playwright-core';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const OUT = path.join(ROOT, 'media');
fs.mkdirSync(OUT, { recursive: true });

const candidates = [
  process.env.CHROME_PATH,
  path.join(os.homedir(), 'Library/Caches/ms-playwright/chromium-1259/chrome-mac-arm64/Google Chrome for Testing.app/Contents/MacOS/Google Chrome for Testing'),
  '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  path.join(os.homedir(), '.cache/ms-playwright/chromium-1259/chrome-linux64/chrome'),
].filter(Boolean);
const exe = candidates.find((p) => fs.existsSync(p));
const br = await chromium.launch({ ...(exe ? { executablePath: exe } : {}), headless: true, args: ['--no-sandbox'] });
const pg = await br.newPage({ viewport: { width: 1200, height: 630 }, deviceScaleFactor: 1 });
await pg.addScriptTag({ path: path.join(ROOT, 'lib/desk-core.js') });

const ACCENT = { chrome: '#00b8c8', ice: '#007f8c', magenta: '#c4008f', graphite: '#45e6f2' };
const SPECS = [
  // 首屏：桌面（银铬）与手机（冰青）
  { out: 'hero-chrome.jpg', w: 1920, h: 1080, params: { theme: 0, pixelDensity: 40 }, q: 0.86 },
  { out: 'hero-phone.jpg', w: 720, h: 1560, params: { theme: 1, pixelDensity: 34 }, q: 0.86 },
  // 四个主题
  // 主题 bento 卡按真实画布比例渲染，避免 CSS 裁切掉时钟或待办
  { out: 'theme-chrome.jpg', w: 1504, h: 1000, params: { theme: 0, pixelDensity: 40 }, q: 0.86 },
  { out: 'theme-ice.jpg', w: 1600, h: 692, params: { theme: 1, pixelDensity: 36 }, q: 0.86 },
  { out: 'theme-magenta.jpg', w: 1600, h: 692, params: { theme: 2, pixelDensity: 44 }, q: 0.86 },
  { out: 'theme-graphite.jpg', w: 1920, h: 422, params: { theme: 3, pixelDensity: 40 }, q: 0.86 },
  // 六种分辨率（真实按对应比例重排）
  { out: 'res-fhd.jpg', w: 1280, h: 720, params: { theme: 0, pixelDensity: 38 }, q: 0.82 },
  { out: 'res-qhd.jpg', w: 1280, h: 720, params: { theme: 3, pixelDensity: 42 }, q: 0.82 },
  { out: 'res-uhd.jpg', w: 1280, h: 720, params: { theme: 2, pixelDensity: 40 }, q: 0.82 },
  { out: 'res-mac16.jpg', w: 1280, h: 800, params: { theme: 1, pixelDensity: 34 }, q: 0.82 },
  { out: 'res-ultra.jpg', w: 1680, h: 720, params: { theme: 1, pixelDensity: 36 }, q: 0.82 },
  { out: 'res-phone.jpg', w: 720, h: 1560, params: { theme: 2, pixelDensity: 34 }, q: 0.82 },
];

for (const s of SPECS) {
  const b64 = await pg.evaluate((s) => {
    const C = window.DeskCore;
    const c = document.createElement('canvas');
    c.width = s.w; c.height = s.h;
    const p = C.normalize({ ...C.defaults(), ...s.params });
    const pomo = { phase: 'focus', running: false, remainingMs: 16 * 60000 + 45 * 1000, focusMin: p.focusMin, breakMin: p.breakMin, cycles: 1 };
    C.render(c.getContext('2d'), c.width, c.height, p, { now: new Date(2026, 11, 17, 9, 41, 0), pomo, seed: 27 });
    return c.toDataURL('image/jpeg', s.q || 0.86).split(',')[1];
  }, s);
  const buf = Buffer.from(b64, 'base64');
  fs.writeFileSync(path.join(OUT, s.out), buf);
  console.log(s.out.padEnd(22), s.w + 'x' + s.h, Math.round(buf.length / 1024) + ' KB');
}

// OG 分享图：暗色 keynote 版式 + 真实渲染图
const heroB64 = fs.readFileSync(path.join(OUT, 'hero-chrome.jpg')).toString('base64');
const html = `<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><style>
*{box-sizing:border-box}body{margin:0;width:1200px;height:630px;overflow:hidden;background:#000;color:#f5f5f7;font-family:-apple-system,BlinkMacSystemFont,"SF Pro Display","PingFang SC","Helvetica Neue",sans-serif}
.wrap{position:relative;width:100%;height:100%;padding:64px 68px;display:grid;grid-template-columns:1fr 1.08fr;gap:44px;align-items:center}
.glow{position:absolute;inset:0;background:radial-gradient(600px 380px at 76% 44%,rgba(77,232,244,.20),transparent 65%),radial-gradient(420px 320px at 92% 90%,rgba(255,59,212,.14),transparent 70%)}
.kicker{font-size:15px;letter-spacing:.14em;color:#a1a1a6;text-transform:uppercase;margin-bottom:18px}
h1{font-size:112px;line-height:.9;letter-spacing:-.055em;margin:0 0 18px;background:linear-gradient(110deg,#fff 0%,#aab4bb 24%,#f4f8fa 42%,#8f9aa2 60%,#eef3f6 78%,#c2ccd2 100%);-webkit-background-clip:text;background-clip:text;color:transparent}
h2{font-size:34px;line-height:1.25;margin:0 0 18px;letter-spacing:-.02em;font-weight:600}
p{font-size:18px;line-height:1.6;color:#a1a1a6;margin:0 0 26px;max-width:24em}
.facts{display:flex;gap:22px;font-size:15px;color:#d1d1d6}.facts b{color:#fff;font-weight:600}
.shot{position:relative;border-radius:18px;overflow:hidden;border:1px solid rgba(255,255,255,.16);box-shadow:0 40px 90px rgba(0,0,0,.7),0 0 0 1px rgba(0,0,0,.6)}
.shot img{display:block;width:100%;height:auto}
.bar{height:28px;background:#161619;border-bottom:1px solid rgba(255,255,255,.08);display:flex;align-items:center;gap:6px;padding:0 12px}
.bar i{width:8px;height:8px;border-radius:50%;background:#3a3a3f;display:block}
.bar span{margin-left:8px;font-size:11px;color:#8e8e93;font-family:ui-monospace,Menlo,monospace}
</style></head><body><div class="wrap"><div class="glow"></div>
<div><div class="kicker">副业方向 27 · 调研与样板</div><h1>Desk27</h1><h2>铬面桌面组件与壁纸套装</h2><p>4 个主题 × 6 种分辨率，参数可调，原始 Canvas 逐张重绘导出。</p><div class="facts"><span><b>4</b> 主题</span><span><b>6</b> 分辨率</span><span><b>3</b> 平台模板</span><span><b>0</b> 第三方 IP</span></div></div>
<div class="shot"><div class="bar"><i></i><i></i><i></i><span>Desk27 — 1920×1080</span></div><img src="data:image/jpeg;base64,${heroB64}" alt=""></div>
</div></body></html>`;
await pg.setContent(html, { waitUntil: 'load' });
await pg.screenshot({ path: path.join(OUT, 'og.jpg'), type: 'jpeg', quality: 88 });
console.log('og.jpg'.padEnd(22), '1200x630', Math.round(fs.statSync(path.join(OUT, 'og.jpg')).size / 1024) + ' KB');

await br.close();
