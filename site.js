/* site.js — 首页动效与交互：滚动出现、导航高亮、主题卡视差、仓库筛选。不引第三方库。 */
(function () {
  'use strict';
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };

  // 滚动出现：进入视口才加 .in，之后不再观察；无 IntersectionObserver 时全部显示
  var reveals = $$('.reveal');
  if (reduce || !('IntersectionObserver' in window)) {
    reveals.forEach(function (el) { el.classList.add('in'); });
  } else {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) { en.target.classList.add('in'); io.unobserve(en.target); }
      });
    }, { threshold: 0.12, rootMargin: '0px 0px -6% 0px' });
    reveals.forEach(function (el) { io.observe(el); });
  }

  // 导航高亮：以视口中线附近最近的 section 为准
  var links = $$('.nav-links a[href^="#"]');
  var ids = links.map(function (a) { return a.getAttribute('href').slice(1); });
  var sections = ids.map(function (id) { return document.getElementById(id); }).filter(Boolean);
  if ('IntersectionObserver' in window && sections.length) {
    var visible = {};
    var navIo = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) { visible[en.target.id] = en.isIntersecting; });
      var active = null;
      sections.forEach(function (s) { if (visible[s.id]) active = s.id; });
      links.forEach(function (a) {
        var on = a.getAttribute('href') === '#' + active;
        a.classList.toggle('is-active', on);
        if (on) a.setAttribute('aria-current', 'true'); else a.removeAttribute('aria-current');
      });
    }, { rootMargin: '-42% 0px -52% 0px', threshold: 0 });
    sections.forEach(function (s) { navIo.observe(s); });
  }

  // 首屏视差：指针在 hero 内移动时，窗口与手机做小幅位移（触屏和减弱动效时跳过）
  var hero = document.querySelector('.hero');
  var finePointer = window.matchMedia && window.matchMedia('(pointer: fine)').matches;
  if (hero && finePointer && !reduce) {
    var raf = 0, px = 0, py = 0;
    var apply = function () { raf = 0; hero.style.setProperty('--px', px.toFixed(3)); hero.style.setProperty('--py', py.toFixed(3)); };
    hero.addEventListener('pointermove', function (e) {
      var r = hero.getBoundingClientRect();
      px = Math.max(-1, Math.min(1, ((e.clientX - r.left) / r.width) * 2 - 1));
      py = Math.max(-1, Math.min(1, ((e.clientY - r.top) / r.height) * 2 - 1));
      if (!raf) raf = requestAnimationFrame(apply);
    });
    hero.addEventListener('pointerleave', function () { px = 0; py = 0; if (!raf) raf = requestAnimationFrame(apply); });
  }

  // 仓库调研筛选
  var filterBtns = $$('.seg-btn[data-filter]');
  var items = $$('.repo-item');
  if (filterBtns.length && items.length) {
    filterBtns.forEach(function (btn) {
      btn.addEventListener('click', function () {
        var f = btn.getAttribute('data-filter');
        filterBtns.forEach(function (b) { var on = b === btn; b.classList.toggle('is-active', on); b.setAttribute('aria-pressed', String(on)); });
        items.forEach(function (it) { it.hidden = !(f === 'all' || it.getAttribute('data-tag') === f); });
      });
    });
  }
})();
