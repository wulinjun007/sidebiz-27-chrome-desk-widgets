// t4_scriptable.mjs — 用最小替身（ListWidget/Font/Color/Keychain…）在 node 里跑 Scriptable 模板。只能证明脚本逻辑和调用顺序，不能证明 iOS 上的外观。
import fs from 'node:fs'; import vm from 'node:vm';
const calls = []; const store = new Map();
class Node_ { constructor(kind, v) { this.kind = kind; this.v = v; this.children = []; } addText(t) { const n = new Node_('text', t); this.children.push(n); calls.push('addText:' + t); return n; }
  addStack() { const n = new Node_('stack'); this.children.push(n); return n; } addDate(d) { const n = new Node_('date', d); n.applyTimerStyle = () => { n.timer = true; calls.push('timer'); }; this.children.push(n); return n; }
  addSpacer() {} setPadding() {} async presentSmall() { calls.push('presentSmall'); } }
const ctx = { ListWidget: class extends Node_ { constructor() { super('widget'); } }, Color: class { constructor(h) { this.hex = h; } }, LinearGradient: class {},
  Font: new Proxy({}, { get: () => (s) => ({ size: s }) }), Keychain: { set: (k, v) => store.set(k, v), get: k => store.get(k), contains: k => store.has(k) },
  Script: { setWidget: w => { ctx.__widget = w; calls.push('setWidget'); }, complete: () => calls.push('complete') }, config: { runsInWidget: false }, args: { widgetParameter: null },
  module: { exports: {} }, console, Date, Number, String, Math, __DESK27_TEST__: undefined };
const src = fs.readFileSync(new URL('../templates/scriptable/desk27-countdown.js', import.meta.url), 'utf8');
const run = async () => { const code = '(async () => {' + src.replace('module.exports', 'globalThis.__m') + '\n})()'; await vm.runInNewContext(code, Object.assign(ctx, { globalThis: ctx })); };
const R = []; const ok = (n, c, i) => R.push({ name: n, pass: !!c, info: i ?? null });
await run(); ok('App 内运行：存番茄钟结束时间并预览', store.has('desk27.pomoEnd') && calls.includes('presentSmall'), calls);
ctx.config.runsInWidget = true; ctx.args.widgetParameter = '面试|2026-02-30|a;b;c;d'; calls.length = 0; await run();
const texts = calls.filter(c => c.startsWith('addText:'));
ok('组件内运行：setWidget + complete', calls.includes('setWidget') && calls.at(-1) === 'complete', calls);
ok('非法日期提示', texts.some(t => t.includes('日期格式不对')), texts);
ok('待办最多 3 条', texts.filter(t => t.includes('▪')).length === 3, texts);
ok('番茄钟用系统计时样式', calls.includes('timer'));
ok('设置了刷新时间', ctx.__widget && ctx.__widget.refreshAfterDate instanceof Date);
const m = ctx.__m; ok('daysUntil 当天为 0', m.daysUntil('2026-12-17', new Date(2026, 11, 17, 23)) === 0);
const pass = R.filter(x => x.pass).length;
fs.writeFileSync(new URL('./t4_result.json', import.meta.url), JSON.stringify({ at: new Date().toISOString(), tag: '实测受限', note: '替身 API，未在 iOS Scriptable 内运行', pass, total: R.length, results: R }, null, 1));
console.log('t4:', pass + '/' + R.length); R.filter(x => !x.pass).forEach(x => console.log('FAIL', x.name, JSON.stringify(x.info).slice(0, 300)));
