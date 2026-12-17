// t2_lively.mjs — Lively 网页壁纸模板：官方 schema 校验 + Chromium 里模拟 Lively 的属性回调 + 刷新策略的 CPU 对比。
// 没有 Windows，所以没在 Lively 本体里加载；结论标「实测受限」。
import fs from 'node:fs'; import path from 'node:path'; import Ajv from 'ajv'; import { launch, serve } from './common.mjs';
const ROOT = path.resolve(new URL('..', import.meta.url).pathname); const R = []; const ok = (n, c, i) => R.push({ name: n, pass: !!c, info: i ?? null });
const schema = JSON.parse(fs.readFileSync(path.join(ROOT, 'samples/livelyPropertiesSchema.json'), 'utf8'));
const ajv = new Ajv({ strict: false, allErrors: true }); const validate = ajv.compile(schema);
const props = JSON.parse(fs.readFileSync(path.join(ROOT, 'templates/web-widget/LivelyProperties.json'), 'utf8'));
ok('LivelyProperties.json 通过 Lively 官方 JSON Schema', validate(props), validate.errors);
const bad = { x: { type: 'slider', text: 'x', value: 1 } }; ok('反例：slider 缺 min/max 会被 schema 拒绝（证明校验在起作用）', !validate(bad), validate.errors && validate.errors.length);
const srv = await serve(ROOT, 0); const br = await launch(); const pg = await br.newPage({ viewport: { width: 1920, height: 1080 } });
const errs = []; pg.on('pageerror', e => errs.push(String(e)));
await pg.goto('http://127.0.0.1:' + srv.address().port + '/templates/web-widget/index.html'); await pg.waitForTimeout(500);
// Lively 文档：加载时对每个属性调用一次 livelyPropertyListener
const applied = await pg.evaluate(p => { for (const k of Object.keys(p)) window.livelyPropertyListener(k, p[k].type === 'dropdown' ? 2 : p[k].value); return window.__w.params; }, props);
ok('逐个属性回调后参数生效（dropdown 传下标 2 → 品红像素）', applied.theme === 2 && applied.focusMin === 25, applied);
await pg.evaluate(() => window.livelyPropertyListener('focusMin', 50)); ok('改专注时长 → 番茄钟变 50:00', await pg.evaluate(() => window.__w.pomo.remainingMs) === 50 * 60000);
await pg.evaluate(() => window.livelyPropertyListener('focusMin', 25));
const L = await pg.evaluate(() => { const r = DeskCore.layout(innerWidth * Math.min(devicePixelRatio, 2), innerHeight * Math.min(devicePixelRatio, 2)).rects.pomo; return r; });
await pg.mouse.click(L.x + L.w / 2, L.y + L.h / 2); ok('点击番茄钟区域开始计时', await pg.evaluate(() => window.__w.pomo.running));
async function measure(ms, label) {
  const cdp = await pg.context().newCDPSession(pg); await cdp.send('Performance.enable');
  const get = async () => Object.fromEntries((await cdp.send('Performance.getMetrics')).metrics.map(m => [m.name, m.value]));
  const d0 = await pg.evaluate(() => window.__w.draws), a = await get(); await pg.waitForTimeout(ms); const b = await get(), d1 = await pg.evaluate(() => window.__w.draws);
  return { label, seconds: ms / 1000, draws: d1 - d0, taskMs: Math.round((b.TaskDuration - a.TaskDuration) * 1000), scriptMs: Math.round((b.ScriptDuration - a.ScriptDuration) * 1000) };
}
const running = await measure(10000, '番茄钟在跑：每秒重画');
await pg.mouse.click(L.x + L.w / 2, L.y + L.h / 2);
const idle = await measure(10000, '只显示时钟（不显示秒）：每分钟重画');
await pg.evaluate(() => { window.__raf = true; (function loop() { if (!window.__raf) return; DeskCore.render(document.getElementById('c').getContext('2d'), document.getElementById('c').width, document.getElementById('c').height, window.__w.params, { now: new Date(), pomo: window.__w.pomo, seed: 27 }); window.__w.draws++; requestAnimationFrame(loop); })(); });
const raf = await measure(10000, '对照：每帧重画（requestAnimationFrame）');
await pg.evaluate(() => { window.__raf = false; });
ok('空闲时 10 秒内最多重画 1 次', idle.draws <= 1, idle); ok('番茄钟在跑时约每秒 1 次', running.draws >= 9 && running.draws <= 11, running);
ok('逐帧重画的主线程耗时明显高于每秒重画（≥5 倍）', raf.taskMs >= 5 * Math.max(1, running.taskMs), { raf, running });
await pg.evaluate(() => window.livelyPropertyListener('showSeconds', true));
await pg.evaluate(() => { Object.defineProperty(document, 'hidden', { configurable: true, get: () => true }); document.dispatchEvent(new Event('visibilitychange')); });
const hid = await measure(3000, '页面隐藏（模拟被全屏应用盖住）');
ok('页面隐藏后停止重画', hid.draws === 0, hid);
ok('没有页面报错', errs.length === 0, errs);
await br.close(); srv.close();
const pass = R.filter(x => x.pass).length;
fs.writeFileSync(new URL('./t2_result.json', import.meta.url), JSON.stringify({ at: new Date().toISOString(), tag: '实测受限', note: 'schema 校验与回调在 Chromium 无头模式里做；未在 Windows 的 Lively 本体里加载。CPU 数字是本机无头 Chromium 的主线程耗时，不代表用户电脑', metrics: [running, idle, raf, hid], pass, total: R.length, results: R }, null, 1));
console.log('t2:', pass + '/' + R.length, JSON.stringify([running, idle, raf, hid])); R.filter(x => !x.pass).forEach(x => console.log('FAIL', x.name, JSON.stringify(x.info).slice(0, 400)));
