/* desk-core.js — 方向 27 桌面小组件核心（无依赖，浏览器 window.DeskCore / Node require 通用）
 * 参数描述沿用 Lively Wallpaper 的 LivelyProperties.json 字段（type/value/text/min/max/step/items），
 * 同一份 PARAMS 既驱动网页预览器的控件，也直接导出给 Lively 用。 */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else root.DeskCore = factory();
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  var THEMES = {
    chrome:  { name: '银铬', bg: ['#f4f6f7', '#c9d0d4', '#eef2f3', '#a9b2b8'], panel: 'rgba(255,255,255,0.46)', edge: 'rgba(255,255,255,0.92)', shade: 'rgba(60,72,80,0.20)', ink: '#1d2427', sub: '#55636b', accent: '#00b8c8', pixel: '#ff2bd6' },
    ice:     { name: '冰青', bg: ['#e9fbfd', '#9fe3ea', '#d4f3f6', '#7cc9d2'], panel: 'rgba(240,253,255,0.50)', edge: 'rgba(255,255,255,0.95)', shade: 'rgba(0,80,96,0.20)', ink: '#06363d', sub: '#2f6870', accent: '#007f8c', pixel: '#ff2bd6' },
    magenta: { name: '品红像素', bg: ['#fbeef7', '#d9c3d2', '#f6e3f0', '#b9a3b3'], panel: 'rgba(255,250,253,0.50)', edge: 'rgba(255,255,255,0.95)', shade: 'rgba(90,20,70,0.18)', ink: '#2a1023', sub: '#6d4561', accent: '#c4008f', pixel: '#00c2d1' },
    graphite:{ name: '石墨夜', bg: ['#30363a', '#15191b', '#3d4448', '#0c0f10'], panel: 'rgba(30,36,40,0.55)', edge: 'rgba(200,220,226,0.40)', shade: 'rgba(0,0,0,0.35)', ink: '#eef6f7', sub: '#9fb2b8', accent: '#45e6f2', pixel: '#ff4fdc' }
  };
  var THEME_KEYS = ['chrome', 'ice', 'magenta', 'graphite'];
  var RESOLUTIONS = [
    { id: 'fhd', label: '1920×1080 常见笔记本 / 显示器', w: 1920, h: 1080 },
    { id: 'qhd', label: '2560×1440 2K 显示器', w: 2560, h: 1440 },
    { id: 'uhd', label: '3840×2160 4K 显示器', w: 3840, h: 2160 },
    { id: 'mac16', label: '2560×1600 16:10 笔记本', w: 2560, h: 1600 },
    { id: 'ultra', label: '3440×1440 21:9 带鱼屏', w: 3440, h: 1440 },
    { id: 'phone', label: '1179×2556 竖屏手机', w: 1179, h: 2556 }
  ];
  // 与 Lively 的 LivelyProperties.json 同构；key 需小写字母开头（Lively wiki 要求）
  var PARAMS = {
    theme:      { type: 'dropdown', text: '主题', value: 0, items: ['银铬', '冰青', '品红像素', '石墨夜'] },
    clock24:    { type: 'checkbox', text: '24 小时制', value: true },
    showSeconds:{ type: 'checkbox', text: '显示秒', value: false },
    focusMin:   { type: 'slider', text: '专注时长（分钟）', min: 5, max: 90, step: 1, value: 25 },
    breakMin:   { type: 'slider', text: '休息时长（分钟）', min: 1, max: 30, step: 1, value: 5 },
    pixelDensity:{ type: 'slider', text: '像素点密度', min: 0, max: 100, step: 1, value: 40 },
    city:       { type: 'textbox', text: '天气卡城市（占位，不联网）', value: '上海' },
    todos:      { type: 'textbox', text: '待办（用 ; 分隔，最多 5 条）', value: '交付壁纸 4K 版;回复两条咨询;整理 Figma 组件' },
    countdownLabel: { type: 'textbox', text: '倒计时名称', value: '作品集截止' },
    countdownDate:  { type: 'textbox', text: '倒计时日期 YYYY-MM-DD', value: '2027-01-15' },
    accent:     { type: 'color', text: '强调色', value: '#00b8c8' }
  };
  function clamp(v, a, b) { return Math.min(b, Math.max(a, v)); }
  function pad(n) { return (n < 10 ? '0' : '') + n; }
  function defaults() { var o = {}; for (var k in PARAMS) o[k] = PARAMS[k].value; return o; }
  function normalize(p) {
    var d = defaults(), o = {};
    for (var k in PARAMS) {
      var s = PARAMS[k], v = (p && p[k] !== undefined) ? p[k] : d[k];
      if (s.type === 'slider') { v = Number(v); if (!isFinite(v)) v = d[k]; v = clamp(Math.round(v / s.step) * s.step, s.min, s.max); }
      else if (s.type === 'checkbox') v = v === true || v === 'true' || v === 1;
      else if (s.type === 'dropdown') { v = parseInt(v, 10); if (!(v >= 0 && v < s.items.length)) v = d[k]; }
      else if (s.type === 'color') v = /^#[0-9a-fA-F]{6}$/.test(String(v)) ? String(v).toLowerCase() : d[k];
      else v = String(v == null ? '' : v).slice(0, 120);
      o[k] = v;
    }
    return o;
  }
  function themeOf(p) { return THEMES[THEME_KEYS[p.theme] || 'chrome']; }
  function formatClock(date, h24, seconds) {
    var h = date.getHours(), m = date.getMinutes(), s = date.getSeconds(), suf = '';
    if (!h24) { suf = h < 12 ? ' AM' : ' PM'; h = h % 12; if (h === 0) h = 12; }
    return (h24 ? pad(h) : String(h)) + ':' + pad(m) + (seconds ? ':' + pad(s) : '') + suf;
  }
  var WEEK = ['周日', '周一', '周二', '周三', '周四', '周五', '周六'];
  function formatDate(date) { return (date.getMonth() + 1) + '月' + date.getDate() + '日 ' + WEEK[date.getDay()]; }
  // 番茄钟：纯函数状态机，tick 只做减法，便于测试和"省电刷新"
  function pomoCreate(focusMin, breakMin) { return { phase: 'focus', running: false, remainingMs: focusMin * 60000, focusMin: focusMin, breakMin: breakMin, cycles: 0 }; }
  function pomoTick(st, dtMs) {
    var s = Object.assign({}, st);
    if (!s.running || dtMs <= 0) return s;
    s.remainingMs -= dtMs;
    while (s.remainingMs <= 0) {
      if (s.phase === 'focus') { s.cycles += 1; s.phase = 'break'; s.remainingMs += s.breakMin * 60000; }
      else { s.phase = 'focus'; s.remainingMs += s.focusMin * 60000; }
    }
    return s;
  }
  function pomoToggle(st) { var s = Object.assign({}, st); s.running = !s.running; return s; }
  function pomoReset(st, focusMin, breakMin) { return pomoCreate(focusMin || st.focusMin, breakMin || st.breakMin); }
  function pomoSkip(st) { var s = Object.assign({}, st); if (s.phase === 'focus') { s.phase = 'break'; s.cycles += 1; s.remainingMs = s.breakMin * 60000; } else { s.phase = 'focus'; s.remainingMs = s.focusMin * 60000; } return s; }
  function pomoLabel(st) { var t = Math.max(0, Math.ceil(st.remainingMs / 1000)); return pad(Math.floor(t / 60)) + ':' + pad(t % 60); }
  function pomoProgress(st) { var total = (st.phase === 'focus' ? st.focusMin : st.breakMin) * 60000; return clamp(1 - st.remainingMs / total, 0, 1); }
  function parseTodos(text) { return String(text || '').split(/[;；\n]/).map(function (x) { return x.trim(); }).filter(Boolean).slice(0, 5); }
  function countdownDays(dateStr, now) {
    var m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(String(dateStr || '').trim());
    if (!m) return null;
    var t = new Date(+m[1], +m[2] - 1, +m[3]); if (isNaN(t) || t.getMonth() !== +m[2] - 1) return null;
    var n = new Date(now.getFullYear(), now.getMonth(), now.getDate());
    return Math.round((t - n) / 86400000);
  }
  // 天气卡只做占位：不联网、不取定位
  function weatherPlaceholder(city) { return { city: String(city || '城市').slice(0, 12), temp: '--°', note: '占位：接入天气源后显示' }; }
  // 刷新策略（借鉴 Übersicht 的 refreshFrequency）：不显示秒且番茄钟没在跑 → 每分钟重画一次
  function refreshInterval(p, pomoRunning) { return (p.showSeconds || pomoRunning) ? 1000 : 60000; }
  // 布局：按短边缩放，横屏一行三列 + 待办，竖屏纵向堆叠
  function layout(w, h) {
    var u = Math.min(w, h) / 1080, m = Math.round(64 * u), g = Math.round(28 * u), portrait = h > w;
    var R = {};
    if (!portrait) {
      var cw = Math.round(620 * u), ch = Math.round(300 * u);
      R.clock = { x: m, y: m, w: cw, h: ch };
      R.pomo = { x: m, y: m + ch + g, w: Math.round(300 * u), h: Math.round(300 * u) };
      R.weather = { x: m + Math.round(300 * u) + g, y: m + ch + g, w: cw - Math.round(300 * u) - g, h: Math.round(140 * u) };
      R.count = { x: R.weather.x, y: R.weather.y + R.weather.h + g, w: R.weather.w, h: Math.round(300 * u) - R.weather.h - g };
      R.todo = { x: w - m - Math.round(420 * u), y: m, w: Math.round(420 * u), h: Math.round(360 * u) };
    } else {
      var fw = w - 2 * m;
      R.clock = { x: m, y: Math.round(h * 0.12), w: fw, h: Math.round(300 * u) };
      R.pomo = { x: m, y: R.clock.y + R.clock.h + g, w: Math.round((fw - g) / 2), h: Math.round((fw - g) / 2) };
      R.weather = { x: m + R.pomo.w + g, y: R.pomo.y, w: R.pomo.w, h: Math.round((R.pomo.h - g) / 2) };
      R.count = { x: R.weather.x, y: R.weather.y + R.weather.h + g, w: R.pomo.w, h: R.pomo.h - R.weather.h - g };
      R.todo = { x: m, y: R.pomo.y + R.pomo.h + g, w: fw, h: Math.round(380 * u) };
    }
    return { u: u, rects: R, portrait: portrait };
  }
  function overlaps(a, b) { return a.x < b.x + b.w && b.x < a.x + a.w && a.y < b.y + b.h && b.y < a.y + a.h; }
  function layoutProblems(w, h) {
    var L = layout(w, h), R = L.rects, keys = Object.keys(R), bad = [];
    keys.forEach(function (k) { var r = R[k]; if (r.x < 0 || r.y < 0 || r.x + r.w > w || r.y + r.h > h || r.w <= 0 || r.h <= 0) bad.push(k + ' 出界'); });
    for (var i = 0; i < keys.length; i++) for (var j = i + 1; j < keys.length; j++) if (overlaps(R[keys[i]], R[keys[j]])) bad.push(keys[i] + '×' + keys[j] + ' 重叠');
    return bad;
  }
  function rng(seed) { var s = seed >>> 0 || 1; return function () { s ^= s << 13; s >>>= 0; s ^= s >> 17; s ^= s << 5; s >>>= 0; return s / 4294967296; }; }
  function rr(ctx, x, y, w, h, r) { ctx.beginPath(); ctx.moveTo(x + r, y); ctx.arcTo(x + w, y, x + w, y + h, r); ctx.arcTo(x + w, y + h, x, y + h, r); ctx.arcTo(x, y + h, x, y, r); ctx.arcTo(x, y, x + w, y, r); ctx.closePath(); }
  var FONT = '"Noto Sans CJK SC","PingFang SC","Microsoft YaHei",system-ui,sans-serif';
  var MONO = 'ui-monospace,"SFMono-Regular",Menlo,Consolas,monospace';
  function panel(ctx, r, T, u) {
    ctx.save(); ctx.shadowColor = T.shade; ctx.shadowBlur = 40 * u; ctx.shadowOffsetY = 14 * u;
    rr(ctx, r.x, r.y, r.w, r.h, 26 * u); ctx.fillStyle = T.panel; ctx.fill(); ctx.restore();
    var g = ctx.createLinearGradient(r.x, r.y, r.x, r.y + r.h); g.addColorStop(0, 'rgba(255,255,255,0.35)'); g.addColorStop(0.45, 'rgba(255,255,255,0.05)'); g.addColorStop(1, 'rgba(255,255,255,0.12)');
    rr(ctx, r.x, r.y, r.w, r.h, 26 * u); ctx.fillStyle = g; ctx.fill();
    ctx.lineWidth = Math.max(1, 2 * u); ctx.strokeStyle = T.edge; ctx.stroke();
  }
  function label(ctx, txt, x, y, size, color, font, weight) { ctx.fillStyle = color; ctx.font = (weight || 500) + ' ' + Math.round(size) + 'px ' + (font || FONT); ctx.fillText(txt, x, y); }
  function fitText(ctx, txt, maxW) { if (ctx.measureText(txt).width <= maxW) return txt; while (txt.length > 1 && ctx.measureText(txt + '…').width > maxW) txt = txt.slice(0, -1); return txt + '…'; }
  // 背景：铬面反光带 + 可复现的像素点（同一 seed 每次一样，导出不同分辨率时图案一致）
  function drawBackground(ctx, w, h, T, p, seed) {
    var g = ctx.createLinearGradient(0, 0, w * 0.35, h);
    g.addColorStop(0, T.bg[0]); g.addColorStop(0.38, T.bg[1]); g.addColorStop(0.62, T.bg[2]); g.addColorStop(1, T.bg[3]);
    ctx.fillStyle = g; ctx.fillRect(0, 0, w, h);
    ctx.save(); ctx.globalAlpha = 0.5;
    for (var i = 0; i < 3; i++) {
      var y0 = h * (0.25 + i * 0.27), band = ctx.createLinearGradient(0, y0 - h * 0.06, 0, y0 + h * 0.06);
      band.addColorStop(0, 'rgba(255,255,255,0)'); band.addColorStop(0.5, 'rgba(255,255,255,0.55)'); band.addColorStop(1, 'rgba(255,255,255,0)');
      ctx.fillStyle = band; ctx.beginPath(); ctx.moveTo(0, y0 - h * 0.05);
      ctx.bezierCurveTo(w * 0.3, y0 - h * 0.14, w * 0.6, y0 + h * 0.1, w, y0 - h * 0.03);
      ctx.lineTo(w, y0 + h * 0.05); ctx.bezierCurveTo(w * 0.6, y0 + h * 0.16, w * 0.3, y0 - h * 0.04, 0, y0 + h * 0.06); ctx.closePath(); ctx.fill();
    }
    ctx.restore();
    var r = rng(seed || 27), n = Math.round(p.pixelDensity * 2.4), u = Math.min(w, h) / 1080;
    ctx.fillStyle = T.pixel;
    for (var k = 0; k < n; k++) { var s = Math.round((4 + Math.floor(r() * 3) * 4) * u); var x = Math.floor(r() * w / s) * s, y = Math.floor(r() * h / s) * s; ctx.globalAlpha = 0.35 + r() * 0.55; ctx.fillRect(x, y, s, s); }
    ctx.globalAlpha = 1;
  }
  function render(ctx, w, h, params, state) {
    var p = normalize(params), T = Object.assign({}, themeOf(p)); T.accent = p.accent || T.accent;
    var now = state && state.now ? state.now : new Date(), pomo = (state && state.pomo) || pomoCreate(p.focusMin, p.breakMin);
    var L = layout(w, h), R = L.rects, u = L.u, pd = 30 * u;
    ctx.clearRect(0, 0, w, h); drawBackground(ctx, w, h, T, p, state && state.seed);
    // 只要背景：静态 PNG 不画会过期的时间和番茄钟
    if (state && state.bgOnly) return { layout: L, bgOnly: true };
    ctx.textBaseline = 'alphabetic';
    // 时钟
    panel(ctx, R.clock, T, u);
    label(ctx, formatDate(now), R.clock.x + pd, R.clock.y + pd + 26 * u, 30 * u, T.sub);
    var clk = formatClock(now, p.clock24, p.showSeconds);
    var size = 150 * u; ctx.font = '600 ' + Math.round(size) + 'px ' + MONO;
    while (ctx.measureText(clk).width > R.clock.w - 2 * pd && size > 40 * u) { size -= 4 * u; ctx.font = '600 ' + Math.round(size) + 'px ' + MONO; }
    label(ctx, clk, R.clock.x + pd, R.clock.y + R.clock.h - pd - 10 * u, size, T.ink, MONO, 600);
    ctx.fillStyle = T.pixel; ctx.fillRect(R.clock.x + R.clock.w - pd - 16 * u, R.clock.y + pd, 16 * u, 16 * u);
    // 番茄钟
    var P = R.pomo; panel(ctx, P, T, u);
    var cx = P.x + P.w / 2, cy = P.y + P.h / 2 + 8 * u, rad = Math.min(P.w, P.h) * 0.34;
    ctx.lineWidth = 12 * u; ctx.strokeStyle = 'rgba(127,140,146,0.25)'; ctx.beginPath(); ctx.arc(cx, cy, rad, 0, Math.PI * 2); ctx.stroke();
    ctx.strokeStyle = T.accent; ctx.lineCap = 'butt'; ctx.beginPath(); ctx.arc(cx, cy, rad, -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * pomoProgress(pomo)); ctx.stroke();
    ctx.textAlign = 'center';
    label(ctx, pomoLabel(pomo), cx, cy + 16 * u, 48 * u, T.ink, MONO, 600);
    label(ctx, (pomo.phase === 'focus' ? '专注' : '休息') + ' · 第 ' + (pomo.cycles + 1) + ' 轮', cx, P.y + pd + 10 * u, 24 * u, T.sub);
    ctx.textAlign = 'left';
    // 天气占位
    var W = R.weather, wp = weatherPlaceholder(p.city); panel(ctx, W, T, u);
    label(ctx, wp.city, W.x + pd, W.y + pd + 22 * u, 28 * u, T.sub);
    label(ctx, wp.temp, W.x + pd, W.y + W.h - pd, 52 * u, T.ink, MONO, 600);
    ctx.font = '500 ' + Math.round(18 * u) + 'px ' + FONT; ctx.textAlign = 'right'; label(ctx, '占位', W.x + W.w - pd, W.y + pd + 20 * u, 20 * u, T.accent); ctx.textAlign = 'left';
    // 倒计时
    var C = R.count, days = countdownDays(p.countdownDate, now); panel(ctx, C, T, u);
    ctx.font = '500 ' + Math.round(24 * u) + 'px ' + FONT;
    label(ctx, fitText(ctx, p.countdownLabel || '倒计时', C.w - 2 * pd), C.x + pd, C.y + pd + 18 * u, 24 * u, T.sub);
    label(ctx, days === null ? '日期格式不对' : (days >= 0 ? '还有 ' + days + ' 天' : '已过 ' + (-days) + ' 天'), C.x + pd, C.y + C.h - pd + 4 * u, (days === null ? 26 : 40) * u, days === null ? T.pixel : T.ink, FONT, 600);
    // 待办
    var D = R.todo, todos = parseTodos(p.todos); panel(ctx, D, T, u);
    label(ctx, '今天要做', D.x + pd, D.y + pd + 24 * u, 28 * u, T.sub);
    var ty = D.y + pd + 82 * u;
    if (!todos.length) label(ctx, '（空）', D.x + pd, ty, 26 * u, T.sub);
    todos.forEach(function (t, i) {
      ctx.fillStyle = i === 0 ? T.pixel : T.accent; ctx.fillRect(D.x + pd, ty - 18 * u, 14 * u, 14 * u);
      ctx.font = '500 ' + Math.round(26 * u) + 'px ' + FONT;
      label(ctx, fitText(ctx, t, D.w - 2 * pd - 30 * u), D.x + pd + 30 * u, ty, 26 * u, T.ink);
      ty += 52 * u;
    });
    return { layout: L, todos: todos.length, days: days };
  }
  function exportName(res, themeIdx, withWidgets) { return 'desk27-' + THEME_KEYS[themeIdx || 0] + (withWidgets ? '-widgets' : '') + '-' + res.w + 'x' + res.h + '.png'; }
  return { THEMES: THEMES, THEME_KEYS: THEME_KEYS, RESOLUTIONS: RESOLUTIONS, PARAMS: PARAMS, defaults: defaults, normalize: normalize,
    formatClock: formatClock, formatDate: formatDate, pomoCreate: pomoCreate, pomoTick: pomoTick, pomoToggle: pomoToggle, pomoReset: pomoReset, pomoSkip: pomoSkip,
    pomoLabel: pomoLabel, pomoProgress: pomoProgress, parseTodos: parseTodos, countdownDays: countdownDays, weatherPlaceholder: weatherPlaceholder,
    refreshInterval: refreshInterval, layout: layout, layoutProblems: layoutProblems, render: render, exportName: exportName };
});
