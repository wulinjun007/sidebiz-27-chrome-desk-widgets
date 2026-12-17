// t3_uebersicht.mjs — 把 .jsx 模板用 esbuild 编译，再用 react-dom/server 渲染。只验证模板逻辑，没有在 macOS 的 Übersicht 里跑。
import esbuild from 'esbuild'; import fs from 'node:fs'; import { createRequire } from 'node:module';
const require = createRequire(import.meta.url);
const src = fs.readFileSync(new URL('../templates/uebersicht/desk27-pomodoro.jsx', import.meta.url), 'utf8');
const shim = 'export const css = (s, ...v) => "c" + s.join("").length;';
const out = await esbuild.build({ stdin: { contents: src, loader: 'jsx', resolveDir: '.' }, bundle: true, write: false, format: 'cjs', platform: 'node', jsx: 'transform',
  plugins: [{ name: 'u', setup(b) { b.onResolve({ filter: /^uebersicht$/ }, () => ({ path: 'u', namespace: 'u' })); b.onLoad({ filter: /.*/, namespace: 'u' }, () => ({ contents: shim, loader: 'js' })); } }],
  banner: { js: 'const React = require("react");' } });
const mod = { exports: {} }; new Function('module', 'exports', 'require', out.outputFiles[0].text)(mod, mod.exports, require);
const W = mod.exports, R = []; const ok = (n, c, i) => R.push({ name: n, pass: !!c, info: i ?? null });
ok('导出 Übersicht 认的字段', ['command', 'refreshFrequency', 'initialState', 'updateState', 'render', 'className'].every(k => k in W));
ok('refreshFrequency = 1000', W.refreshFrequency === 1000);
let ev; W.command(e => { ev = e; }); ok('command 只派发 TICK，不执行 shell', ev && ev.type === 'TICK' && typeof W.command === 'function');
let s = W.initialState; const t0 = 1_800_000_000_000;
s = W.updateState({ type: 'TICK', now: t0 }, s); s = W.updateState({ type: 'TOGGLE', now: t0 }, s);
s = W.updateState({ type: 'TICK', now: t0 + 60000 }, s); ok('开始后 1 分钟 → 24:00', W.label(s.remainingMs) === '24:00', W.label(s.remainingMs));
s = W.updateState({ type: 'TICK', now: t0 + 25 * 60000 + 1000 }, s); ok('跨入休息 04:59', s.phase === 'break' && W.label(s.remainingMs) === '04:59', s);
s = W.updateState({ type: 'TOGGLE', now: t0 + 26 * 60000 }, s); const frozen = s.remainingMs;
s = W.updateState({ type: 'TICK', now: t0 + 40 * 60000 }, s); ok('暂停后不走', s.remainingMs === frozen);
s = W.updateState({ type: 'RESET' }, s); ok('重置回 25:00', W.label(s.remainingMs) === '25:00' && s.phase === 'focus');
const { renderToStaticMarkup } = require('react-dom/server');
const html = renderToStaticMarkup(W.render({ ...s, now: t0 }, () => {}));
ok('render 输出含 25:00 和两个按钮', html.includes('25:00') && (html.match(/<button/g) || []).length === 2, html.slice(0, 160));
const pass = R.filter(x => x.pass).length;
fs.writeFileSync(new URL('./t3_result.json', import.meta.url), JSON.stringify({ at: new Date().toISOString(), tag: '实测受限', note: 'esbuild 编译 + react-dom/server 渲染；uebersicht 的 css 用替身；未在 macOS Übersicht 内运行', pass, total: R.length, results: R }, null, 1));
console.log('t3:', pass + '/' + R.length); R.filter(x => !x.pass).forEach(x => console.log('FAIL', x.name, JSON.stringify(x.info)));
