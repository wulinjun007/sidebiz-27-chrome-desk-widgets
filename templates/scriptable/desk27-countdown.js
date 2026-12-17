// desk27-countdown.js — Scriptable 组件模板（iOS / iPadOS）。
// 用法：在 Scriptable 新建脚本粘贴本文件；主屏幕添加 Scriptable 小组件，选这个脚本；
// 组件的 Parameter 填：倒计时名称|YYYY-MM-DD|待办1;待办2;待办3
// 在 App 里直接运行一次：开始一个 25 分钟番茄钟（结束时间存在 Keychain），组件用系统计时样式显示剩余时间，不需要频繁刷新。
const FOCUS_MIN = 25;
const KEY = "desk27.pomoEnd";
const C = { bg1: new Color("#f4f6f7"), bg2: new Color("#a9b2b8"), ink: new Color("#1d2427"), sub: new Color("#55636b"), accent: new Color("#00b8c8"), pixel: new Color("#ff2bd6") };

function parseParam(raw) {
  const parts = String(raw || "").split("|");
  return { label: (parts[0] || "倒计时").trim().slice(0, 20), date: (parts[1] || "").trim(), todos: String(parts[2] || "").split(/[;；]/).map(s => s.trim()).filter(Boolean).slice(0, 3) };
}
function daysUntil(s, now) {
  const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(s); if (!m) return null;
  const t = new Date(+m[1], +m[2] - 1, +m[3]); if (t.getMonth() !== +m[2] - 1) return null;
  const n = new Date(now.getFullYear(), now.getMonth(), now.getDate());
  return Math.round((t - n) / 86400000);
}
function build(p, now, pomoEnd) {
  const w = new ListWidget();
  const g = new LinearGradient(); g.colors = [C.bg1, C.bg2]; g.locations = [0, 1]; w.backgroundGradient = g;
  w.setPadding(14, 14, 14, 14);
  const head = w.addText(p.label); head.font = Font.mediumSystemFont(12); head.textColor = C.sub;
  const d = daysUntil(p.date, now);
  const big = w.addText(d === null ? "日期格式不对" : (d >= 0 ? "还有 " + d + " 天" : "已过 " + (-d) + " 天"));
  big.font = Font.boldMonospacedSystemFont(d === null ? 14 : 22); big.textColor = d === null ? C.pixel : C.ink;
  w.addSpacer(6);
  if (pomoEnd && pomoEnd > now.getTime()) {
    const row = w.addStack(); const t = row.addText("番茄 "); t.font = Font.mediumSystemFont(12); t.textColor = C.accent;
    const wd = row.addDate(new Date(pomoEnd)); wd.applyTimerStyle(); wd.font = Font.boldMonospacedSystemFont(12); wd.textColor = C.ink;
  }
  for (const item of p.todos) { const t = w.addText("▪ " + item); t.font = Font.systemFont(11); t.textColor = C.ink; t.lineLimit = 1; }
  w.refreshAfterDate = new Date(now.getTime() + 30 * 60000);
  return w;
}
async function main() {
  const now = new Date();
  const p = parseParam(args.widgetParameter || "作品集截止|2027-01-15|交付壁纸 4K 版;回复两条咨询");
  if (!config.runsInWidget) {
    const end = now.getTime() + FOCUS_MIN * 60000;
    Keychain.set(KEY, String(end));
  }
  const end = Keychain.contains(KEY) ? Number(Keychain.get(KEY)) : 0;
  const w = build(p, now, end);
  if (config.runsInWidget) Script.setWidget(w); else await w.presentSmall();
  Script.complete();
}
module.exports = { parseParam, daysUntil, build };
if (typeof __DESK27_TEST__ === "undefined") await main();
