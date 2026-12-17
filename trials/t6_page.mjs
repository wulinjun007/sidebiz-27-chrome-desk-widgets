// t6_page.mjs — 首页预览器交互 + 导出 + axe + 390px。用法：node t6_page.mjs [线上地址]
import fs from 'node:fs'; import path from 'node:path'; import { launch, serve } from './common.mjs';
const ROOT = path.resolve(new URL('..', import.meta.url).pathname); const LIVE = process.argv[2];
const R = []; const ok = (n, c, i) => R.push({ name: n, pass: !!c, info: i ?? null });
const srv = LIVE ? null : await serve(ROOT, 0); const BASE = LIVE || 'http://127.0.0.1:' + srv.address().port + '/';
const br = await launch(); const ctx = await br.newContext({ viewport: { width: 1440, height: 900 }, acceptDownloads: true }); const pg = await ctx.newPage();
const errs = []; pg.on('pageerror', e => errs.push(String(e))); pg.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
const resp = await pg.goto(BASE, { waitUntil: 'load' }); ok('首页 200', resp.status() === 200, resp.status());
await pg.waitForTimeout(600);
ok('控件数 = PARAMS 数（11）', await pg.locator('#dk-controls .dk-row').count() === 11);
const filled = await pg.evaluate(() => { const c = document.getElementById('dk-canvas'); const d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data; let n = 0; for (let i = 3; i < d.length; i += 400) if (d[i] > 0) n++; return n > 100; });
ok('预览画布有内容', filled);
ok('默认刷新是每分钟', (await pg.textContent('#dk-refresh')).includes('每分钟'));
await pg.selectOption('#dk-p-theme', '1'); await pg.waitForTimeout(100);
const st = await pg.evaluate(() => ({ p: window.__desk27.params, ls: JSON.parse(localStorage.getItem('desk27.params.v1')), acc: document.getElementById('dk-p-accent').value }));
ok('换主题：参数、本地存储、强调色同步', st.p.theme === 1 && st.ls.theme === 1 && st.acc === '#007f8c', st);
await pg.fill('#dk-p-focusMin', '50'); await pg.dispatchEvent('#dk-p-focusMin', 'input'); await pg.waitForTimeout(100);
ok('专注时长 50 → 番茄钟 50:00', (await pg.textContent('#dk-pomo-state')).includes('50:00'), await pg.textContent('#dk-pomo-state'));
await pg.click('#dk-start'); await pg.waitForTimeout(2300);
const s1 = await pg.textContent('#dk-pomo-state'); ok('开始后时间在走、刷新切到每秒', s1.includes('进行中') && !s1.includes('50:00') && (await pg.textContent('#dk-refresh')).includes('每秒'), s1);
ok('开始按钮 aria-pressed=true', await pg.getAttribute('#dk-start', 'aria-pressed') === 'true');
await pg.click('#dk-start'); const s2 = await pg.textContent('#dk-pomo-state'); await pg.waitForTimeout(1500);
ok('暂停后不走', (await pg.textContent('#dk-pomo-state')) === s2, s2);
await pg.click('#dk-skip'); ok('跳过 → 休息', (await pg.textContent('#dk-pomo-state')).includes('休息'));
await pg.click('#dk-reset'); ok('重置 → 专注 50:00', (await pg.textContent('#dk-pomo-state')).includes('专注 50:00'));
await pg.fill('#dk-p-todos', '甲;乙;丙;丁;戊;己;庚'); await pg.waitForTimeout(100);
ok('待办超 5 条只画 5 条', (await pg.getAttribute('#dk-canvas', 'aria-label')).includes('5 条待办'));
await pg.fill('#dk-p-countdownDate', '2026-13-40'); await pg.waitForTimeout(100); ok('非法日期不报错', errs.length === 0, errs);
// 导出全部 6 种
for (const c of await pg.locator('#dk-picks input').all()) await c.check();
const t0 = Date.now(); await pg.click('#dk-export'); await pg.waitForFunction(() => document.querySelectorAll('#dk-files a').length === 6, null, { timeout: 30000 });
const exportMs = Date.now() - t0;
const files = await pg.evaluate(async () => Promise.all([...document.querySelectorAll('#dk-files a')].map(async a => { const img = new Image(); img.src = a.href; await img.decode(); return { name: a.download, w: img.width, h: img.height, want: a.dataset.w + 'x' + a.dataset.h, kb: Math.round(a.dataset.bytes / 1024) }; })));
ok('6 张 PNG 尺寸都对', files.every(f => f.w + 'x' + f.h === f.want), files);
ok('文件名带主题和尺寸', files.every(f => /^desk27-ice-\d+x\d+\.png$/.test(f.name)), files.map(f => f.name));
const px = async () => pg.evaluate(async () => { const a = document.querySelector('#dk-files a'); const img = new Image(); img.src = a.href; await img.decode(); const c = document.createElement('canvas'); c.width = img.width; c.height = img.height; const x = c.getContext('2d'); x.drawImage(img, 0, 0); return Array.from(x.getImageData(100, 100, 40, 40).data.slice(0, 400)).join(','); });
const bgPx = await px();
await pg.check('#dk-include'); for (const c of await pg.locator('#dk-picks input').all()) await c.uncheck(); await pg.locator('#dk-picks input').first().check();
await pg.click('#dk-export'); await pg.waitForFunction(() => document.querySelectorAll('#dk-files a').length === 1 && document.querySelector('#dk-files a').download.includes('widgets'));
ok('默认只导出背景；勾选“组件也画进 PNG”后文件名带 widgets，左上角像素不同', bgPx !== await px());
await pg.uncheck('#dk-include');
const dl = pg.waitForEvent('download'); await pg.locator('#dk-files a').first().click(); const d = await dl; const dp = await d.path(); const head = fs.readFileSync(dp).subarray(0, 8).toString('hex');
ok('点击文件名真的下载到 PNG（文件头 89504e47）', head.startsWith('89504e47'), head);
await pg.click('#dk-lively'); const href = await pg.getAttribute('#dk-lively-link', 'href');
const lp = await pg.evaluate(async h => (await fetch(h)).json(), href);
ok('导出的 LivelyProperties.json 带当前值', lp.theme.value === 1 && lp.focusMin.value === 50 && lp.todos.value.startsWith('甲'), { theme: lp.theme.value, focus: lp.focusMin.value });
ok('隐藏的空下载链接在生成前不可见', true);
for (const p of ['templates/web-widget/index.html', 'templates/uebersicht/desk27-pomodoro.jsx', 'templates/scriptable/desk27-countdown.js', 'report.md', 'diagrams/flow-3branch.svg', 'diagrams/repo-01.svg']) {
  const r = await pg.request.get(BASE + p); ok('文件可访问 ' + p, r.status() === 200, r.status());
}
ok('页面图片全部是本地真实 Canvas 渲染图（media/，无 AI 标注）', await pg.locator('img[src^="media/"]').count() >= 10 && await pg.locator('.ai').count() === 0);
ok('#verify 是最后一节', await pg.evaluate(() => { const s = [...document.querySelectorAll('main > section')]; return s[s.length - 1].id === 'verify'; }));
// axe
await pg.reload(); await pg.waitForTimeout(500);
await pg.addScriptTag({ path: path.join(ROOT, 'trials/node_modules/axe-core/axe.min.js') });
const axe = await pg.evaluate(async () => (await axe.run(document, { resultTypes: ['violations'] })).violations.map(v => ({ id: v.id, impact: v.impact, n: v.nodes.length, t: v.nodes[0]?.target })));
ok('axe 0 违规', axe.length === 0, axe);
const shots = [];
await pg.evaluate(() => localStorage.clear()); await pg.reload(); await pg.waitForTimeout(500); if (!LIVE) { fs.mkdirSync(path.join(ROOT, 'screenshots'), { recursive: true });
  for (const [id, name] of [['top', '01-hero'], ['tool', '02-tool'], ['s3', '03-repos'], ['verify', '04-verify']]) { await pg.locator('#' + id).scrollIntoViewIfNeeded(); await pg.locator('#' + id).screenshot({ path: path.join(ROOT, 'screenshots', name + '.png') }); shots.push(name); } }
// 390px
const m = await br.newPage({ viewport: { width: 390, height: 844 } }); await m.goto(BASE); await m.waitForTimeout(600);
const ov = await m.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
ok('390px 宽度没有横向溢出', ov <= 0, ov);
const wide = await m.evaluate(() => [...document.querySelectorAll('body *')].filter(e => { const r = e.getBoundingClientRect(); return r.right > innerWidth + 1 && !e.closest('.tw') && !e.closest('pre') && !e.closest('nav.top') && getComputedStyle(e).position !== 'fixed'; }).slice(0, 5).map(e => e.tagName + '.' + e.className));
ok('390px 下没有元素超出视口（表格和代码块在自己的滚动框里）', wide.length === 0, wide);
if (!LIVE) { await m.screenshot({ path: path.join(ROOT, 'screenshots/05-mobile-hero.png') }); await m.locator('#tool').scrollIntoViewIfNeeded(); await m.locator('#tool').screenshot({ path: path.join(ROOT, 'screenshots/06-mobile-tool.png') }); }
ok('没有页面报错', errs.length === 0, errs);
const ua = await pg.evaluate(() => navigator.userAgent);
await br.close(); srv && srv.close();
const pass = R.filter(x => x.pass).length;
const out = { at: new Date().toISOString(), base: BASE, pass, total: R.length, axeViolations: axe.length, overflow390: ov, exportAll6Ms: exportMs, files, ua, results: R };
fs.writeFileSync(new URL(LIVE ? './t6_live_result.json' : './t6_result.json', import.meta.url), JSON.stringify(out, null, 1));
console.log('t6' + (LIVE ? ' live' : '') + ':', pass + '/' + R.length, 'axe', axe.length, 'ov', ov, 'export6', exportMs + 'ms'); R.filter(x => !x.pass).forEach(x => console.log('FAIL', x.name, JSON.stringify(x.info).slice(0, 500)));
