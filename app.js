/* app.js — 首页 #tool 桌面小组件预览器（与 LivelyProperties.json 同一份 PARAMS） */
(function () {
  'use strict';
  var C = window.DeskCore, KEY = 'desk27.params.v1';
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var reduceMotion = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var params = load(), pomo = C.pomoCreate(params.focusMin, params.breakMin), lastTick = Date.now(), timer = null, redraws = 0;
  var cv = $('#dk-canvas'), ctx = cv.getContext('2d'), resSel = $('#dk-res');
  var objectUrls = [];

  function load() { try { return C.normalize(JSON.parse(localStorage.getItem(KEY) || '{}')); } catch (e) { return C.defaults(); } }
  function save() { try { localStorage.setItem(KEY, JSON.stringify(params)); } catch (e) {} }
  function currentRes() { return C.RESOLUTIONS.filter(function (r) { return r.id === resSel.value; })[0] || C.RESOLUTIONS[0]; }

  // 预览：按所选分辨率的比例画在较小画布上（布局按短边缩放，所以和导出一致）
  function sizePreview() {
    var r = currentRes(), maxW = cv.parentElement.clientWidth || 640, maxH = 520;
    var s = Math.min(maxW / r.w, maxH / r.h), dpr = Math.min(window.devicePixelRatio || 1, 2);
    cv.style.width = Math.round(r.w * s) + 'px'; cv.style.height = Math.round(r.h * s) + 'px';
    cv.width = Math.round(r.w * s * dpr); cv.height = Math.round(r.h * s * dpr);
  }
  function syncThemeUi() {
    var i = String(params.theme);
    $$('.dk-dot').forEach(function (b) { var on = b.getAttribute('data-theme') === i; b.classList.toggle('is-active', on); b.setAttribute('aria-pressed', String(on)); });
  }
  function draw() {
    var now = new Date(), t = Date.now(); pomo = C.pomoTick(pomo, t - lastTick); lastTick = t;
    C.render(ctx, cv.width, cv.height, params, { now: now, pomo: pomo, seed: 27 });
    redraws++;
    $('#dk-pomo-state').textContent = (pomo.running ? '进行中' : '已暂停') + ' · ' + (pomo.phase === 'focus' ? '专注' : '休息') + ' ' + C.pomoLabel(pomo);
    $('#dk-start').textContent = pomo.running ? '暂停' : '开始';
    $('#dk-start').setAttribute('aria-pressed', String(pomo.running));
    var iv = C.refreshInterval(params, pomo.running);
    $('#dk-refresh').textContent = '刷新间隔：' + (iv === 1000 ? '每秒' : '每分钟') + ' · 已重画 ' + redraws + ' 次';
    cv.setAttribute('aria-label', '桌面预览：' + C.formatClock(now, params.clock24, params.showSeconds) + '，番茄钟 ' + C.pomoLabel(pomo) + '，' + C.parseTodos(params.todos).length + ' 条待办');
    syncThemeUi();
    schedule(iv);
  }
  function schedule(iv) { clearTimeout(timer); if (document.hidden) return; timer = setTimeout(draw, iv === 1000 ? 1000 - (Date.now() % 1000) + 5 : 60000 - (Date.now() % 60000) + 5); }
  document.addEventListener('visibilitychange', function () { if (document.hidden) { clearTimeout(timer); } else { lastTick = Date.now(); draw(); } });

  // 控件由 PARAMS 生成：和 Lively 的 LivelyProperties.json 同一份描述，按使用场景分组
  var GROUPS = [
    { legend: '外观', keys: ['theme', 'accent', 'pixelDensity'] },
    { legend: '时钟与番茄钟', keys: ['clock24', 'showSeconds', 'focusMin', 'breakMin'] },
    { legend: '桌面内容', keys: ['city', 'todos', 'countdownLabel', 'countdownDate'] }
  ];
  function buildRow(k) {
    var s = C.PARAMS[k], id = 'dk-p-' + k, row = document.createElement('div');
    row.className = 'dk-row dk-' + s.type;
    var lab = document.createElement('label'); lab.htmlFor = id; lab.textContent = s.text; var el;
    if (s.type === 'slider') { el = document.createElement('input'); el.type = 'range'; el.min = s.min; el.max = s.max; el.step = s.step; el.value = params[k]; }
    else if (s.type === 'checkbox') { el = document.createElement('input'); el.type = 'checkbox'; el.checked = params[k]; }
    else if (s.type === 'dropdown') { el = document.createElement('select'); s.items.forEach(function (it, i) { var o = document.createElement('option'); o.value = i; o.textContent = it; el.appendChild(o); }); el.value = params[k]; }
    else if (s.type === 'color') { el = document.createElement('input'); el.type = 'color'; el.value = params[k]; }
    else { el = document.createElement('input'); el.type = 'text'; el.value = params[k]; el.maxLength = 120; }
    el.id = id; el.name = k;
    var out = document.createElement('output'); out.htmlFor = id; out.className = 'dk-out';
    function show() { out.textContent = s.type === 'slider' ? params[k] : ''; }
    var evt = (s.type === 'textbox' || s.type === 'slider') ? 'input' : 'change';
    el.addEventListener(evt, function () { set(k, s.type === 'checkbox' ? el.checked : el.value); show(); });
    show();
    if (s.type === 'checkbox') { row.appendChild(el); row.appendChild(lab); } else { row.appendChild(lab); row.appendChild(el); row.appendChild(out); }
    return row;
  }
  function buildControls() {
    var box = $('#dk-controls'); box.innerHTML = '';
    GROUPS.forEach(function (g) {
      var fs = document.createElement('fieldset'); fs.className = 'dk-group';
      var lg = document.createElement('legend'); lg.textContent = g.legend; fs.appendChild(lg);
      var rows = document.createElement('div'); rows.className = 'dk-rows';
      g.keys.forEach(function (k) { rows.appendChild(buildRow(k)); });
      fs.appendChild(rows); box.appendChild(fs);
    });
  }
  function set(k, v) {
    var before = params.focusMin + '/' + params.breakMin;
    var o = Object.assign({}, params); o[k] = v; params = C.normalize(o);
    if (k === 'theme') { var th = C.THEMES[C.THEME_KEYS[params.theme]]; params.accent = th.accent; var a = $('#dk-p-accent'); if (a) a.value = params.accent; }
    if (params.focusMin + '/' + params.breakMin !== before && !pomo.running) pomo = C.pomoCreate(params.focusMin, params.breakMin);
    save(); draw();
  }
  function setTheme(i, scroll) {
    var sel = $('#dk-p-theme'); if (!sel) return;
    sel.value = String(i);
    sel.dispatchEvent(new Event('change', { bubbles: true }));
    if (scroll) { var tool = $('#tool'); if (tool) tool.scrollIntoView({ behavior: reduceMotion ? 'auto' : 'smooth', block: 'start' }); }
  }
  $('#dk-start').addEventListener('click', function () { lastTick = Date.now(); pomo = C.pomoToggle(pomo); draw(); });
  $('#dk-skip').addEventListener('click', function () { pomo = C.pomoSkip(pomo); draw(); });
  $('#dk-reset').addEventListener('click', function () { pomo = C.pomoCreate(params.focusMin, params.breakMin); draw(); });
  $('#dk-defaults').addEventListener('click', function () { params = C.defaults(); save(); buildControls(); pomo = C.pomoCreate(params.focusMin, params.breakMin); draw(); });
  C.RESOLUTIONS.forEach(function (r) { var o = document.createElement('option'); o.value = r.id; o.textContent = r.label; resSel.appendChild(o); });
  var picks = $('#dk-picks');
  C.RESOLUTIONS.forEach(function (r, i) {
    var l = document.createElement('label'); l.className = 'dk-pick'; l.title = r.label;
    var c = document.createElement('input'); c.type = 'checkbox'; c.value = r.id; c.checked = i < 2;
    l.appendChild(c); l.appendChild(document.createTextNode(r.w + '×' + r.h)); picks.appendChild(l);
  });
  resSel.addEventListener('change', function () { sizePreview(); draw(); });
  window.addEventListener('resize', function () { sizePreview(); draw(); });
  $$('.dk-dot').forEach(function (b) { b.addEventListener('click', function () { setTheme(b.getAttribute('data-theme'), false); }); });
  $$('[data-set-theme]').forEach(function (b) { b.addEventListener('click', function () { setTheme(b.getAttribute('data-set-theme'), true); }); });

  // 导出：每个分辨率在离屏画布上按原尺寸重画，不是把预览放大
  $('#dk-export').addEventListener('click', function () {
    var ids = Array.prototype.map.call(picks.querySelectorAll('input:checked'), function (c) { return c.value; });
    var list = $('#dk-files'); list.innerHTML = '';
    if (!ids.length) { $('#dk-export-msg').textContent = '先勾选至少一个分辨率。'; return; }
    $('#dk-export-msg').textContent = '正在生成 ' + ids.length + ' 张…';
    objectUrls.forEach(function (u) { try { URL.revokeObjectURL(u); } catch (e) {} }); objectUrls = [];
    var done = 0, now = new Date(), withW = $('#dk-include').checked;
    ids.forEach(function (id) {
      var r = C.RESOLUTIONS.filter(function (x) { return x.id === id; })[0], off = document.createElement('canvas'); off.width = r.w; off.height = r.h;
      C.render(off.getContext('2d'), r.w, r.h, params, { now: now, pomo: pomo, seed: 27, bgOnly: !withW });
      off.toBlob(function (b) {
        var url = URL.createObjectURL(b); objectUrls.push(url);
        var a = document.createElement('a'), li = document.createElement('li'); a.href = url; a.download = C.exportName(r, params.theme, withW);
        a.textContent = a.download; a.dataset.w = r.w; a.dataset.h = r.h; a.dataset.bytes = b.size;
        li.appendChild(a); li.appendChild(document.createTextNode(' · ' + Math.round(b.size / 1024) + ' KB')); list.appendChild(li);
        if (++done === ids.length) $('#dk-export-msg').textContent = '已生成 ' + done + ' 张，点文件名下载。';
      }, 'image/png');
    });
  });
  // 当前参数 → LivelyProperties.json（value 换成当前值）
  $('#dk-lively').addEventListener('click', function () {
    var o = JSON.parse(JSON.stringify(C.PARAMS)); Object.keys(o).forEach(function (k) { o[k].value = params[k]; });
    var b = new Blob([JSON.stringify(o, null, 2)], { type: 'application/json' }), a = $('#dk-lively-link');
    a.href = URL.createObjectURL(b); a.hidden = false; a.textContent = '下载 LivelyProperties.json（当前参数）';
  });
  buildControls(); resSel.value = 'fhd'; sizePreview(); draw();
  window.__desk27 = { get params() { return params; }, get pomo() { return pomo; }, get redraws() { return redraws; }, setPomo: function (p) { pomo = p; draw(); }, setTheme: function (i) { setTheme(i, false); } };
})();
