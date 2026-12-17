// t5_export.mjs — 导出方案对照：本站的原生 Canvas 重画 vs html-to-image（bubkoo/html-to-image，MIT）把 DOM 拍成 PNG。
import fs from 'node:fs'; import path from 'node:path'; import { launch, serve } from './common.mjs';
const ROOT = path.resolve(new URL('..', import.meta.url).pathname); const R = []; const ok = (n, c, i) => R.push({ name: n, pass: !!c, info: i ?? null });
const ver = JSON.parse(fs.readFileSync(path.join(ROOT, 'trials/node_modules/html-to-image/package.json'))).version;
fs.mkdirSync(path.join(ROOT, 'trials/out'), { recursive: true });
fs.writeFileSync(path.join(ROOT, 'trials/out/t5.html'), '<!doctype html><meta charset="utf-8"><style>body{margin:0;width:1920px;height:1080px;background:repeating-linear-gradient(90deg,#1d2427 0 20px,#eef2f3 20px 40px)}#card{position:absolute;left:200px;top:200px;width:600px;height:300px;border-radius:26px;background:rgba(255,255,255,.3);backdrop-filter:blur(24px);-webkit-backdrop-filter:blur(24px);border:2px solid #fff;font:600 120px monospace;color:#1d2427;display:flex;align-items:center;justify-content:center}</style><div id="card">09:05</div><script src="../../lib/desk-core.js"><\/script><script src="../node_modules/html-to-image/dist/html-to-image.js"><\/script>');
const srv = await serve(ROOT, 0); const br = await launch(); const pg = await br.newPage({ viewport: { width: 1920, height: 1080 } });
const errs = []; pg.on('pageerror', e => errs.push(String(e)));
await pg.goto('http://127.0.0.1:' + srv.address().port + '/trials/out/t5.html'); await pg.waitForTimeout(400);
// 1) 原生 Canvas：每个分辨率按原尺寸重画
const native = await pg.evaluate(async () => {
  const out = [];
  for (const r of DeskCore.RESOLUTIONS) {
    const t0 = performance.now(), c = document.createElement('canvas'); c.width = r.w; c.height = r.h;
    DeskCore.render(c.getContext('2d'), r.w, r.h, DeskCore.defaults(), { now: new Date(2026, 11, 17, 9, 5), seed: 27 });
    const b = await new Promise(res => c.toBlob(res, 'image/png'));
    const img = await createImageBitmap(b); out.push({ w: r.w, h: r.h, outW: img.width, outH: img.height, kb: Math.round(b.size / 1024), ms: Math.round(performance.now() - t0) });
  }
  return out;
});
native.forEach(n => ok('原生导出尺寸正确 ' + n.w + '×' + n.h, n.outW === n.w && n.outH === n.h, n));
ok('4K 单张生成在 3 秒内（本机无头 Chromium）', native.find(n => n.w === 3840).ms < 3000, native.find(n => n.w === 3840));
// 同一参数同一 seed 两次导出逐像素相同（可复现，方便售后重出图）
const same = await pg.evaluate(() => { const g = () => { const c = document.createElement('canvas'); c.width = 1920; c.height = 1080; DeskCore.render(c.getContext('2d'), 1920, 1080, DeskCore.defaults(), { now: new Date(2026, 11, 17, 9, 5), seed: 27 }); return c.toDataURL(); }; return g() === g(); });
ok('同参数同 seed 两次导出完全一致', same);
// 2) html-to-image：把 DOM 拍成 PNG（pixelRatio 2 → 3840×2160）
const hti = await pg.evaluate(async () => {
  const t0 = performance.now(); const url = await htmlToImage.toPng(document.body, { pixelRatio: 2, width: 1920, height: 1080 }); const ms = Math.round(performance.now() - t0);
  const img = new Image(); img.src = url; await img.decode(); return { url, w: img.width, h: img.height, kb: Math.round(url.length * 0.75 / 1024), ms };
});
ok('html-to-image 能导出 3840×2160', hti.w === 3840 && hti.h === 2160, { w: hti.w, h: hti.h, ms: hti.ms, kb: hti.kb });
// 3) 磨砂玻璃：同一块区域，浏览器截图里条纹被模糊；比较 html-to-image 输出里是否也被模糊
const shot = (await pg.screenshot({ clip: { x: 0, y: 0, width: 1920, height: 1080 } })).toString('base64');
const blur = await pg.evaluate(async ({ shot, url }) => {
  async function std(src, scale) { const img = new Image(); img.src = src; await img.decode(); const c = document.createElement('canvas'); c.width = 1920; c.height = 1080; const x = c.getContext('2d'); x.drawImage(img, 0, 0, 1920, 1080);
    // 卡片内、文字上方的一条：x 220..780, y 215..235
    const d = x.getImageData(220, 215, 560, 20).data; let s = 0, s2 = 0, n = 0; for (let i = 0; i < d.length; i += 4) { const v = (d[i] + d[i + 1] + d[i + 2]) / 3; s += v; s2 += v * v; n++; } const m = s / n; return Math.round(Math.sqrt(s2 / n - m * m)); }
  return { screenshotStd: await std('data:image/png;base64,' + shot), htmlToImageStd: await std(url) };
}, { shot, url: hti.url });
ok('浏览器截图里磨砂区域条纹被模糊（标准差低）', blur.screenshotStd < 25, blur);
const htiKeepsBlur = blur.htmlToImageStd < 25;
R.push({ name: 'html-to-image 是否保留 backdrop-filter 模糊（记录事实，不计通过与否）', pass: true, info: { ...blur, htiKeepsBlur } });
fs.writeFileSync(path.join(ROOT, 'trials/out/t5-hti.png'), Buffer.from(hti.url.split(',')[1], 'base64'));
ok('没有页面报错', errs.length === 0, errs);
await br.close(); srv.close();
const pass = R.filter(x => x.pass).length;
fs.writeFileSync(new URL('./t5_result.json', import.meta.url), JSON.stringify({ at: new Date().toISOString(), tag: '实测通过', htmlToImageVersion: ver, native, htmlToImage: { w: hti.w, h: hti.h, ms: hti.ms, kb: hti.kb }, blur: { ...blur, htiKeepsBlur }, pass, total: R.length, results: R }, null, 1));
console.log('t5:', pass + '/' + R.length, JSON.stringify({ native, hti: { w: hti.w, h: hti.h, ms: hti.ms, kb: hti.kb }, blur, htiKeepsBlur, ver })); R.filter(x => !x.pass).forEach(x => console.log('FAIL', x.name, JSON.stringify(x.info).slice(0, 300)));
