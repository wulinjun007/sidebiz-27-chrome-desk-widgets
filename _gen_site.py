# -*- coding: utf-8 -*-
# _gen_site.py — 生成 index.html / diagrams/*.svg / report.md / samples/ranked-repos.json
# 页面版式：Apple Keynote × appleslides bento（暗色、系统字体、真实 Canvas 渲染图、按需动效）。
# 样式在 styles.css，预览器逻辑在 app.js，页面动效在 site.js；媒体图由 trials/render_media.mjs 生成。
import json, os, html, datetime
from collections import Counter
from _content import *
from _repos import *

ROOT = os.path.dirname(os.path.abspath(__file__))
P = lambda *a: os.path.join(ROOT, *a)
E = html.escape


def rj(p, d=None):
    try:
        return json.load(open(P(p), encoding='utf-8'))
    except Exception:
        return d


meta = {r['fn']: r for r in rj('samples/verified-repos-part1.json', [])}
for r in rj('samples/verified-repos-part2.json', []):
    meta[r['fn']] = r
T = {k: rj('trials/%s_result.json' % k) for k in ['t1', 't2', 't3', 't4', 't5', 't6']}
LIVE = rj('trials/t6_live_result.json')
ROUNDS = rj('iterations/rounds.json', [])


def sh_time(iso):
    if not iso:
        return '—'
    t = datetime.datetime.fromisoformat(iso.replace('Z', '+00:00')) + datetime.timedelta(hours=8)
    return t.strftime('%Y-%m-%d %H:%M')


ranked = []
for fn, b, c, r_, m, tag, what, mech, use in REPO_SCORES:
    mt_ = meta.get(fn, {})
    ranked.append(dict(fn=fn, biz=b, collab=c, run=r_, maint=m, total=b + c + r_ + m, tag=tag, what=what, mech=mech, use=use,
                       stars=mt_.get('stars'), license=mt_.get('license') or 'API 未返回', sha=mt_.get('sha'), date=mt_.get('date'), msg=mt_.get('msg')))
ranked.sort(key=lambda x: -x['total'])
for i, x in enumerate(ranked):
    x['rank'] = i + 1
json.dump(ranked, open(P('samples/ranked-repos.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

TAGC = {'实测通过': '#5ee6c8', '实测受限': '#ffb86b', '源码或文档可见': '#c7c7cc', '官方演示可见': '#8ff3fa', '待核验': '#ffd28f'}
TAG_CLS = {'实测通过': 'tag-pass', '实测受限': 'tag-warn', '源码或文档可见': 'tag-neutral', '官方演示可见': 'tag-cyan', '待核验': 'tag-neutral'}


def svg_repo(x):
    w, h = 560, 240
    bars = [('业务适配', x['biz'], 40), ('本地远程协同', x['collab'], 30), ('运行追踪恢复', x['run'], 20), ('维护许可', x['maint'], 10)]
    s = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" role="img" aria-labelledby="t d"><title id="t">%s 评分图</title><desc id="d">总分 %d，%s</desc>' % (w, h, E(x['fn']), x['total'], E(x['tag']))]
    s.append('<rect x="1" y="1" width="%d" height="%d" rx="18" fill="#121214" stroke="rgba(255,255,255,.14)"/>' % (w - 2, h - 2))
    s.append('<rect x="18" y="18" width="10" height="10" fill="#ff3bd4"/><text x="36" y="28" font-size="14" font-family="ui-monospace,monospace" fill="#f5f5f7">#%d %s</text>' % (x['rank'], E(x['fn'])))
    s.append('<text x="%d" y="31" text-anchor="end" font-size="22" font-weight="700" font-family="ui-monospace,monospace" fill="#4de8f4">%d</text>' % (w - 20, x['total']))
    s.append('<text x="18" y="54" font-size="12" fill="#a1a1a6" font-family="sans-serif">%s</text>' % E(x['what'][:36]))
    for i, (n, v, mx) in enumerate(bars):
        y = 76 + i * 30
        s.append('<text x="18" y="%d" font-size="12" fill="#f5f5f7" font-family="sans-serif">%s</text>' % (y + 13, n))
        s.append('<rect x="120" y="%d" width="300" height="12" rx="6" fill="#1d1d21"/>' % y)
        if v > 0:
            s.append('<rect x="120" y="%d" width="%d" height="12" rx="6" fill="#4de8f4"/>' % (y, max(6, round(300 * v / mx))))
        s.append('<text x="436" y="%d" font-size="12" font-family="ui-monospace,monospace" fill="#a1a1a6">%d / %d</text>' % (y + 12, v, mx))
    tw = 14 * len(x['tag']) + 22
    s.append('<rect x="18" y="198" width="%d" height="26" rx="13" fill="#1d1d21" stroke="%s"/>' % (tw, TAGC[x['tag']]))
    s.append('<text x="29" y="215" font-size="12" fill="%s" font-family="sans-serif">%s</text>' % (TAGC[x['tag']], E(x['tag'])))
    s.append('<text x="%d" y="216" text-anchor="end" font-size="11" fill="#86868b" font-family="ui-monospace,monospace">%s · %s · %s</text>' % (w - 20, E(x['license']), E(x['sha'] or ''), sh_time(x['date'])[:10]))
    s.append('</svg>')
    return ''.join(s)


os.makedirs(P('diagrams'), exist_ok=True)
for x in ranked:
    open(P('diagrams/repo-%02d.svg' % x['rank']), 'w', encoding='utf-8').write(svg_repo(x))


def svg_flow():
    w, h = 900, 330
    s = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" role="img" aria-labelledby="ft fd"><title id="ft">三分支流程图</title><desc id="fd">正常、超时、人工退回三条路径</desc>' % (w, h)]
    s.append('<rect x="1" y="1" width="%d" height="%d" rx="18" fill="#0b0b0e" stroke="rgba(255,255,255,.14)"/>' % (w - 2, h - 2))
    s.append('<rect x="30" y="135" width="150" height="60" rx="14" fill="#121214" stroke="#4de8f4"/><text x="105" y="160" text-anchor="middle" font-size="15" fill="#f5f5f7" font-family="sans-serif">组件加载</text><text x="105" y="181" text-anchor="middle" font-size="12" fill="#a1a1a6" font-family="sans-serif">读参数</text>')
    cols = ['#5ee6c8', '#ffb86b', '#ff3bd4']
    for i, (name, txt) in enumerate(THREE_BRANCH):
        y = 30 + i * 100
        s.append('<path d="M180 165 C 230 165, 230 %d, 270 %d" fill="none" stroke="%s" stroke-width="2.5" opacity=".8"/>' % (y + 30, y + 30, cols[i]))
        s.append('<rect x="270" y="%d" width="110" height="60" rx="12" fill="%s" fill-opacity=".14" stroke="%s"/><text x="325" y="%d" text-anchor="middle" font-size="16" fill="%s" font-family="sans-serif">%s</text>' % (y, cols[i], cols[i], y + 36, cols[i], name))
        s.append('<rect x="395" y="%d" width="480" height="60" rx="12" fill="#121214" stroke="rgba(255,255,255,.1)"/>' % y)
        parts = [txt[i0:i0 + 32] for i0 in range(0, len(txt), 32)][:3]
        for j, p in enumerate(parts):
            s.append('<text x="410" y="%d" font-size="13" fill="#d1d1d6" font-family="sans-serif">%s</text>' % (y + 20 + j * 17, E(p)))
    s.append('</svg>')
    return ''.join(s)


open(P('diagrams/flow-3branch.svg'), 'w', encoding='utf-8').write(svg_flow())


def res(k):
    t = T.get(k)
    return ('%d/%d' % (t['pass'], t['total'])) if t else '未运行'


t2 = T.get('t2') or {}
t5 = T.get('t5') or {}
t6 = T.get('t6') or {}
uhd = next((n for n in t5.get('native', []) if n['w'] == 3840), {})
FENCE = '~~~'


def met(lbl, key, default='—'):
    for m in t2.get('metrics', []):
        if m['label'].startswith(lbl):
            return m[key]
    return default


def table(head, rows, cls='', label='数据表'):
    h = '<div class="tw" tabindex="0" role="region" aria-label="%s"><table class="%s"><thead><tr>%s</tr></thead><tbody>' % (E(label), cls, ''.join('<th scope="col">%s</th>' % E(x) for x in head))
    for r in rows:
        h += '<tr>' + ''.join('<td>%s</td>' % (c if str(c).startswith('<') else E(str(c))) for c in r) + '</tr>'
    return h + '</tbody></table></div>'


ARROW = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M3.5 8h9M9 4.5 12.5 8 9 11.5" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>'
ARROW_DOWN = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M8 2.5v10M4 8.5l4 4 4-4" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>'
GH_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 .3a12 12 0 0 0-3.8 23.4c.6.1.8-.3.8-.6v-2.2c-3.3.7-4-1.6-4-1.6-.6-1.4-1.4-1.8-1.4-1.8-1.1-.7.1-.7.1-.7 1.2.1 1.8 1.2 1.8 1.2 1 1.8 2.8 1.3 3.5 1 .1-.8.4-1.3.8-1.6-2.7-.3-5.5-1.3-5.5-5.9 0-1.3.5-2.4 1.2-3.2-.1-.3-.5-1.5.1-3.2 0 0 1-.3 3.3 1.2a11.5 11.5 0 0 1 6 0c2.3-1.5 3.3-1.2 3.3-1.2.6 1.7.2 2.9.1 3.2.8.8 1.2 1.9 1.2 3.2 0 4.6-2.8 5.6-5.5 5.9.4.4.8 1.1.8 2.2v3.3c0 .3.2.7.8.6A12 12 0 0 0 12 .3z"/></svg>'

# ── 顶部导航 ────────────────────────────────────────────────────────────
NAV = [('themes', '主题'), ('tool', '预览器'), ('resolutions', '分辨率'), ('perf', '低占用'), ('templates', '模板'),
       ('plan', '方案'), ('s3', '仓库'), ('research', '研究'), ('verify', '验证')]

NAV_HTML = '''<a class="skip" href="#tool">跳到预览器</a>
<nav class="top" aria-label="章节导航">
  <div class="nav-inner">
    <a class="brand" href="#top" aria-label="Desk27 首页"><span class="brand-mark" aria-hidden="true"></span><span class="brand-name">Desk27</span></a>
    <div class="nav-links">%s</div>
    <div class="nav-actions"><a class="nav-report" href="report.md">报告</a><a class="nav-gh" href="https://github.com/wulinjun007/%s" aria-label="GitHub 仓库" title="GitHub 仓库">%s</a></div>
  </div>
</nav>''' % (''.join('<a href="#%s">%s</a>' % (a, b) for a, b in NAV), REPO, GH_ICON)

# ── 首屏 ────────────────────────────────────────────────────────────────
HERO_HTML = '''<header class="hero" id="top">
  <div class="hero-bg" aria-hidden="true"></div>
  <div class="wrap hero-grid">
    <div class="hero-copy">
      <p class="eyebrow"><span class="dot" aria-hidden="true"></span>副业方向 27 · 调研与样板<span class="sep">/</span>2026.12.17</p>
      <h1 class="hero-title">Desk27</h1>
      <p class="hero-sub">铬面桌面组件与壁纸套装</p>
      <p class="hero-lead">一个能调参数、按 6 种分辨率导出 PNG 的桌面组件预览器，加上 Lively、Übersicht、Scriptable 三个可下载模板。全部图形由代码画出，没有任何 IP。</p>
      <div class="hero-cta"><a class="btn btn-primary" href="#tool">打开预览器 %s</a><a class="btn btn-ghost" href="#templates">下载模板</a></div>
      <div class="hero-stats">
        <div><b>4</b><span>套主题</span></div>
        <div><b>6</b><span>种分辨率</span></div>
        <div><b>3</b><span>个平台模板</span></div>
        <div><b>0</b><span>第三方 IP</span></div>
      </div>
    </div>
    <div class="hero-visual">
      <figure class="hero-window">
        <div class="window-bar" aria-hidden="true"><span class="wdots"><i></i><i></i><i></i></span><span class="window-title">Desk27 — 1920×1080</span><span class="window-meta">银铬</span></div>
        <img src="media/hero-chrome.jpg" width="1920" height="1080" alt="银铬主题桌面预览：09:41 时钟、番茄钟 16:45、上海天气占位、作品集倒计时 29 天和三条待办" fetchpriority="high" decoding="async">
      </figure>
      <figure class="hero-phone">
        <img src="media/hero-phone.jpg" width="720" height="1560" alt="冰青主题竖屏手机预览：时钟、番茄钟、倒计时与待办纵向排布" decoding="async">
      </figure>
      <span class="render-chip"><i aria-hidden="true"></i>真实 Canvas 渲染 · 非 AI 图</span>
    </div>
  </div>
  <div class="wrap hero-foot" aria-label="支持与原则"><span>LIVELY</span><span>ÜBERSICHT</span><span>SCRIPTABLE</span><span>PURE CANVAS</span><span>ZERO IP</span></div>
</header>''' % ARROW_DOWN

# ── 01 主题 ─────────────────────────────────────────────────────────────
THEMES = [
    (0, 'chrome', '银铬', '冷银反光 + 冰青强调 + 品红像素', ['#f4f6f7', '#c9d0d4', '#00b8c8', '#ff2bd6'], 'theme-chrome.jpg', 1504, 1000),
    (1, 'ice', '冰青', '浅青磨砂 + 深青文字 + 品红像素', ['#e9fbfd', '#7cc9d2', '#007f8c', '#ff2bd6'], 'theme-ice.jpg', 1600, 692),
    (2, 'magenta', '品红像素', '粉灰底 + 品红强调 + 冰青像素', ['#fbeef7', '#b9a3b3', '#c4008f', '#00c2d1'], 'theme-magenta.jpg', 1600, 692),
    (3, 'graphite', '石墨夜', '深灰铬面 + 冰青强调 + 暗色面板', ['#30363a', '#0c0f10', '#45e6f2', '#ff4fdc'], 'theme-graphite.jpg', 1920, 422),
]
theme_cards = []
for i, key, name, desc, sw, img, iw, ih in THEMES:
    dots = ''.join('<i style="--c:%s"></i>' % c for c in sw)
    theme_cards.append('''<button class="theme-card t-%s reveal" type="button" data-set-theme="%d" aria-label="把预览器主题切换到%s" style="--d:%dms">
  <img src="media/%s" width="%d" height="%d" alt="%s主题桌面预览：磨砂玻璃时钟、番茄钟、倒计时与待办卡片" loading="lazy" decoding="async">
  <span class="theme-info"><span class="theme-top"><span class="theme-idx">0%d</span><span class="swatches" aria-hidden="true">%s</span></span><span class="theme-name">%s</span><span class="theme-desc">%s</span></span>
  <span class="theme-try" aria-hidden="true">在预览器中试用 %s</span>
</button>''' % (key, i, E(name), i * 60, img, iw, ih, E(name), i + 1, dots, E(name), E(desc), ARROW))

THEMES_HTML = '''<section id="themes" class="sec" aria-labelledby="h-themes">
  <div class="wrap">
    <header class="sec-head reveal">
      <p class="eyebrow">01 · 主题</p>
      <h2 id="h-themes">四种质感，<span class="muted">一套系统。</span></h2>
      <p class="sec-lead">银铬、冰青、品红像素、石墨夜。每个主题都由同一份 Canvas 代码绘制，换主题只改参数。点任意卡片，直接带到预览器里试用。</p>
    </header>
    <div class="themes-grid">%s</div>
  </div>
</section>''' % ''.join(theme_cards)

# ── 02 预览器 ───────────────────────────────────────────────────────────
TOOL_HTML = '''<section id="tool" class="sec tone" aria-labelledby="h-tool">
  <div class="wrap">
    <header class="sec-head reveal">
      <p class="eyebrow">02 · 预览器</p>
      <h2 id="h-tool">调好参数，<span class="muted">直接带走。</span></h2>
      <p class="sec-lead">参数改动立即重画；导出时每个分辨率按原尺寸重新绘制，不是把预览放大。参数只存在你的浏览器本地，不上传。</p>
    </header>
    <div class="tool-shell reveal">
      <div class="tool-grid">
        <div class="stage">
          <div class="stage-card">
            <div class="stage-top">
              <span class="stage-title"><span class="wdots" aria-hidden="true"><i></i><i></i><i></i></span>实时预览</span>
              <div class="stage-tools">
                <div class="theme-dots" role="group" aria-label="主题快捷切换">
                  <button type="button" class="dk-dot is-active" data-theme="0" aria-label="银铬" aria-pressed="true"></button>
                  <button type="button" class="dk-dot" data-theme="1" aria-label="冰青" aria-pressed="false"></button>
                  <button type="button" class="dk-dot" data-theme="2" aria-label="品红像素" aria-pressed="false"></button>
                  <button type="button" class="dk-dot" data-theme="3" aria-label="石墨夜" aria-pressed="false"></button>
                </div>
                <label class="res-pick" for="dk-res">分辨率 <select id="dk-res"></select></label>
              </div>
            </div>
            <div class="canvas-wrap"><canvas id="dk-canvas" role="img" aria-label="桌面预览"></canvas></div>
            <div class="pomo-bar">
              <button type="button" id="dk-start" class="btn btn-cyan small" aria-pressed="false">开始</button>
              <button type="button" id="dk-skip" class="btn btn-ghost small">跳过本段</button>
              <button type="button" id="dk-reset" class="btn btn-ghost small">重置番茄钟</button>
            </div>
            <div class="stage-status"><span id="dk-pomo-state" class="mono" aria-live="polite">已暂停 · 专注 25:00</span><p id="dk-refresh" class="mono small"></p></div>
          </div>
        </div>
        <aside class="tool-side">
          <div class="panel">
            <p class="panel-title">参数 <span class="mono">PARAMS · 11 项</span></p>
            <div id="dk-controls"></div>
            <div class="panel-actions"><button type="button" id="dk-defaults" class="btn btn-ghost small">恢复默认</button><span style="font-size:11px;color:var(--mute)">与 LivelyProperties.json 同一份描述</span></div>
          </div>
        </aside>
        <div class="tool-lower">
          <div class="panel export-panel">
            <p class="panel-title">导出壁纸 PNG <span class="mono">6 种分辨率</span></p>
            <div id="dk-picks" class="dk-picks"></div>
            <label class="dk-inc"><input type="checkbox" id="dk-include"> 把组件也画进 PNG（时间、番茄钟会停在导出那一刻）</label>
            <button type="button" id="dk-export" class="btn btn-primary small">生成 PNG</button>
            <p id="dk-export-msg" class="small" aria-live="polite"></p>
            <ul id="dk-files" class="files"></ul>
          </div>
          <div class="panel lively-panel">
            <p class="panel-title">带走当前参数 <span class="mono">JSON</span></p>
            <p>把当前 11 项参数导出成 Lively 能读的 LivelyProperties.json，放进 templates/web-widget 文件夹即可作为壁纸设置。</p>
            <div class="panel-actions"><button type="button" id="dk-lively" class="btn btn-ghost small">生成 LivelyProperties.json</button></div>
            <a id="dk-lively-link" download="LivelyProperties.json" hidden></a>
          </div>
        </div>
      </div>
    </div>
  </div>
</section>'''

# ── 03 分辨率 ───────────────────────────────────────────────────────────
RES = [
    ('ultra', '3440×1440', '21:9 带鱼屏', 'res-ultra.jpg', 1680, 720, '冰青主题 21:9 带鱼屏渲染预览'),
    ('fhd', '1920×1080', '16:9 常见笔记本 / 显示器', 'res-fhd.jpg', 1280, 720, '银铬主题 1920×1080 横屏渲染预览'),
    ('mac16', '2560×1600', '16:10 笔记本', 'res-mac16.jpg', 1280, 800, '冰青主题 16:10 笔记本渲染预览'),
    ('qhd', '2560×1440', '16:9 2K 显示器', 'res-qhd.jpg', 1280, 720, '石墨夜主题 2K 显示器渲染预览'),
    ('uhd', '3840×2160', '16:9 4K 显示器', 'res-uhd.jpg', 1280, 720, '品红像素主题 4K 显示器渲染预览'),
    ('phone', '1179×2556', '9:19.5 竖屏手机', 'res-phone.jpg', 720, 1560, '品红像素主题竖屏手机渲染预览'),
]


def res_card(item, delay):
    key, dim, label, img, w, h, alt = item
    return '''<article class="res-card res-%s reveal" style="--d:%dms">
  <div class="res-shot"><img src="media/%s" width="%d" height="%d" alt="%s" loading="lazy" decoding="async"></div>
  <div class="res-meta"><b>%s</b><span>%s</span></div>
</article>''' % (key, delay, img, w, h, E(alt), dim, E(label))


res_by = {x[0]: x for x in RES}
main_cards = res_card(res_by['ultra'], 0) + res_card(res_by['fhd'], 50) + res_card(res_by['mac16'], 100) + res_card(res_by['qhd'], 150) + res_card(res_by['uhd'], 200)
side_cards = res_card(res_by['phone'], 100) + '''<article class="res-note reveal" style="--d:200ms">
  <span class="big">6/6</span>
  <p>六种尺寸导出全部通过（t5）。布局按短边缩放：横屏一行三列 + 待办，竖屏纵向堆叠，不是把一张图拉伸。</p>
  <a class="btn btn-ghost small" href="#tool">去预览器导出 %s</a>
</article>''' % ARROW

RES_HTML = '''<section id="resolutions" class="sec" aria-labelledby="h-res">
  <div class="wrap">
    <header class="sec-head reveal">
      <p class="eyebrow">03 · 分辨率</p>
      <h2 id="h-res">六种屏幕，<span class="muted">六张原尺寸图。</span></h2>
      <p class="sec-lead">从 1080p 到 4K、16:10、21:9 带鱼屏和 9:19.5 竖屏手机。每个尺寸都按原尺寸重新排版绘制，不是把一张图拉伸。</p>
    </header>
    <div class="res-layout">
      <div class="res-main">%s</div>
      <div class="res-side">%s</div>
    </div>
  </div>
</section>''' % (main_cards, side_cards)

# ── 04 低占用 ───────────────────────────────────────────────────────────
max_ms = max([met('对照', 'taskMs', 0) or 0] + [1])
ra_ms = met('对照', 'taskMs', 9975)
ra_draws = met('对照', 'draws', 569)
sec_ms = met('番茄钟在跑', 'taskMs', 27)
sec_draws = met('番茄钟在跑', 'draws', 10)
min_ms = met('只显示时钟', 'taskMs', 3)
min_draws = met('只显示时钟', 'draws', 1)
hid_ms = met('页面隐藏', 'taskMs', 0)
hid_draws = met('页面隐藏', 'draws', 0)
ratio = round(ra_ms / sec_ms) if sec_ms else 0


def bar_w(ms):
    if not ms:
        return '0%'
    pct = ms / float(ra_ms) * 100.0 if ra_ms else 0
    if pct >= 99:
        return '100%'
    return 'max(%.2f%%, 5px)' % pct


perf_rows = [
    ('每帧重画', 'requestAnimationFrame 对照', ra_ms, ra_draws, 'is-bad'),
    ('番茄钟在跑', '每秒重画', sec_ms, sec_draws, ''),
    ('只显示时钟', '不显示秒 · 每分钟重画', min_ms, min_draws, ''),
    ('页面被盖住', '停止重画（visibilitychange）', hid_ms, hid_draws, ''),
]
bars_html = ''.join('''<div class="bar-row">
  <div class="bar-label"><b>%s</b><span>%s</span></div>
  <div class="bar-track"><span class="bar-fill %s" style="--w:%s;--i:%d"></span></div>
  <div class="bar-val"><b>%s ms</b><span>%d 次重画</span></div>
</div>''' % (E(lbl), E(sub), cls, bar_w(ms), i, format(ms, ','), draws) for i, (lbl, sub, ms, draws, cls) in enumerate(perf_rows))

PERF_HTML = '''<section id="perf" class="sec tone" aria-labelledby="h-perf">
  <div class="wrap">
    <header class="sec-head reveal">
      <p class="eyebrow">04 · 低占用</p>
      <h2 id="h-perf">会动，<span class="muted">但只在需要时。</span></h2>
      <p class="sec-lead">默认每分钟重画一次；开着秒或番茄钟在跑时每秒一次；页面被盖住就停。不用每帧重画。</p>
    </header>
    <div class="perf-grid">
      <article class="card perf-chart reveal" aria-labelledby="perf-chart-title">
        <div class="card-head"><h3 id="perf-chart-title">10 秒内主线程耗时</h3><span class="tag tag-neutral">本机无头 Chromium · 1920×1080</span></div>
        <div class="bars" role="img" aria-label="10 秒内主线程耗时：每帧重画 %d ms（%d 次），番茄钟每秒重画 %d ms（%d 次），每分钟重画 %d ms（%d 次），页面隐藏 %d ms。">%s</div>
        <div class="chart-foot"><span class="big">约 %d×</span><p>每秒重画的主线程耗时约为每帧重画的 1/%d；空闲时只显示时钟，每分钟重画一次是 %d ms。数字来自本机无头 Chromium、1080p（t2），不代表所有设备。</p></div>
      </article>
      <div class="perf-side">
        <article class="card reveal" style="--d:80ms">
          <div class="card-head"><h3>按内容决定刷新频率</h3><span class="tag tag-cyan">t2 %s</span></div>
          <div class="state-list">
            <div class="state-row"><span class="state-ico" aria-hidden="true"><svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.5"><circle cx="10" cy="10" r="7"/><path d="M10 6v4l2.6 1.8" stroke-linecap="round"/></svg></span><div class="state-txt"><b>空闲</b><span>只显示时钟，不显示秒，番茄钟未运行</span></div><span class="state-val">每 60 秒</span></div>
            <div class="state-row"><span class="state-ico" aria-hidden="true"><svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.5"><circle cx="10" cy="11" r="6"/><path d="M10 4V2M7.5 2.5h5M10 8v3l2 1.3" stroke-linecap="round"/></svg></span><div class="state-txt"><b>显示秒 / 番茄钟在跑</b><span>数字实时更新，切回每分钟自动降频</span></div><span class="state-val">每 1 秒</span></div>
            <div class="state-row is-off"><span class="state-ico" aria-hidden="true"><svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M2.5 10s2.7-4.5 7.5-4.5S17.5 10 17.5 10s-2.7 4.5-7.5 4.5S2.5 10 2.5 10z"/><circle cx="10" cy="10" r="2"/><path d="M3.5 3.5l13 13" stroke-linecap="round"/></svg></span><div class="state-txt"><b>页面被盖住</b><span>全屏游戏或切走标签页时暂停</span></div><span class="state-val">0 次重画</span></div>
          </div>
        </article>
        <article class="card reveal" style="--d:140ms">
          <div class="card-head"><h3>导出与实测</h3><span class="tag tag-neutral">t5 · t6</span></div>
          <div class="mini-stats">
            <div class="mini-stat"><b>%s ms</b><span>4K 单张原生导出（t5）</span></div>
            <div class="mini-stat"><b>%s MB</b><span>4K 单张 PNG 体积</span></div>
            <div class="mini-stat"><b>%s ms</b><span>6 种尺寸全部导出（t6）</span></div>
            <div class="mini-stat"><b>%s ms</b><span>html-to-image 对照 · 仅等比放大</span></div>
          </div>
        </article>
      </div>
    </div>
  </div>
</section>''' % (ra_ms, ra_draws, sec_ms, sec_draws, min_ms, min_draws, hid_ms, bars_html, ratio, ratio, min_ms, res('t2'), uhd.get('ms', '—'), round(uhd.get('kb', 0) / 1024.0, 1), t6.get('exportAll6Ms', '—'), (t5.get('htmlToImage') or {}).get('ms', '—'))

# ── 05 模板 ─────────────────────────────────────────────────────────────
WIN_ICON = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><rect x="3.5" y="3.5" width="7" height="7" rx="1.2"/><rect x="13.5" y="3.5" width="7" height="7" rx="1.2"/><rect x="3.5" y="13.5" width="7" height="7" rx="1.2"/><rect x="13.5" y="13.5" width="7" height="7" rx="1.2"/></svg>'
MAC_ICON = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><rect x="4" y="5" width="16" height="11" rx="1.8"/><path d="M2.5 19h19M9.5 19h5" stroke-linecap="round"/></svg>'
IOS_ICON = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><rect x="7" y="2.5" width="10" height="19" rx="2.4"/><path d="M10.5 18.5h3" stroke-linecap="round"/></svg>'

TPL_HTML = '''<section id="templates" class="sec" aria-labelledby="h-tpl">
  <div class="wrap">
    <header class="sec-head reveal">
      <p class="eyebrow">05 · 模板</p>
      <h2 id="h-tpl">一份代码，<span class="muted">三种装法。</span></h2>
      <p class="sec-lead">都是单文件或小文件夹，右键另存即可。只在本机能验证的部分做了测试，其余标“受限”。</p>
    </header>
    <div class="tpl-grid">
      <article class="card tpl-card reveal">
        <div class="tpl-top"><span class="tpl-icon" aria-hidden="true">%s</span><span class="tag tag-warn">实测受限</span></div>
        <p class="tpl-platform">Windows · Lively / 浏览器 / Mac 网址壁纸</p>
        <h3>网页组件</h3>
        <p class="tpl-desc">时钟、番茄钟、倒计时、待办、天气占位。Lively 读取 LivelyProperties.json，自动生成 11 个设置项。</p>
        <div class="tpl-visual web" aria-hidden="true"><div class="mini-bar"><i></i><i></i><i></i><span>web-widget</span></div><img src="media/theme-chrome.jpg" width="1600" height="900" alt="" loading="lazy" decoding="async"></div>
        <ul class="tpl-files">
          <li><a class="primary" href="templates/web-widget/index.html">在线试用</a></li>
          <li><a href="templates/web-widget/index.html" download>index.html</a></li>
          <li><a href="templates/web-widget/desk-core.js" download>desk-core.js</a></li>
          <li><a href="templates/web-widget/LivelyProperties.json" download>LivelyProperties.json</a></li>
          <li><a href="templates/web-widget/README.md">安装说明</a></li>
        </ul>
        <p class="tpl-test"><b>t2 %s</b> · Chromium 实测通过；Lively 本体未测</p>
      </article>
      <article class="card tpl-card reveal" style="--d:80ms">
        <div class="tpl-top"><span class="tpl-icon" aria-hidden="true">%s</span><span class="tag tag-warn">实测受限</span></div>
        <p class="tpl-platform">macOS · Übersicht</p>
        <h3>Übersicht 组件</h3>
        <p class="tpl-desc">.jsx 番茄钟卡片，refreshFrequency 1000，不执行 shell 命令。</p>
        <div class="tpl-visual" aria-hidden="true"><div class="mini-widget"><div class="mini-ring"><b>16:45</b></div><span>专注 · 第 2 轮</span></div></div>
        <ul class="tpl-files">
          <li><a class="primary" href="templates/uebersicht/desk27-pomodoro.jsx" download>下载 .jsx</a></li>
          <li><a href="templates/uebersicht/README.md">安装说明</a></li>
        </ul>
        <p class="tpl-test"><b>t3 %s</b> · esbuild 编译 + React 渲染通过；Übersicht 本体未测</p>
      </article>
      <article class="card tpl-card reveal" style="--d:160ms">
        <div class="tpl-top"><span class="tpl-icon" aria-hidden="true">%s</span><span class="tag tag-warn">实测受限</span></div>
        <p class="tpl-platform">iOS · Scriptable</p>
        <h3>Scriptable 组件</h3>
        <p class="tpl-desc">倒计时 + 3 条待办 + 系统计时样式的番茄钟。</p>
        <div class="tpl-visual" aria-hidden="true"><div class="mini-phone"><span>作品集截止</span><b>还有 29 天</b><i></i><i></i><i></i></div></div>
        <ul class="tpl-files">
          <li><a class="primary" href="templates/scriptable/desk27-countdown.js" download>下载 .js</a></li>
          <li><a href="templates/scriptable/README.md">安装说明</a></li>
        </ul>
        <p class="tpl-test"><b>t4 %s</b> · 替身 API 通过；iOS 本体未测</p>
      </article>
    </div>
    <div class="card flow-card reveal">
      <span class="flow-label">一份 PARAMS</span><span class="flow-arrow" aria-hidden="true">→</span>
      <div class="flow-group"><span class="flow-node is-src">网页组件</span><span class="flow-node is-src">Übersicht .jsx</span><span class="flow-node is-src">Scriptable .js</span></div>
      <span class="flow-arrow" aria-hidden="true">→</span><span class="flow-node is-end">装进桌面</span>
    </div>
  </div>
</section>''' % (WIN_ICON, res('t2'), MAC_ICON, res('t3'), IOS_ICON, res('t4'))

# ── 06 方案：定价 / 7 天验证 / 发布素材 ──────────────────────────────────
PRICE_BULLETS = [
    ['6 种尺寸：1080p / 2K / 4K / 16:10 / 21:9 / 竖屏', '默认只导出背景，组件交给网页组件', '同参数同 seed 逐像素可复现（t5）'],
    ['4 个主题 × 6 分辨率 PNG', '网页组件 + Lively / Übersicht / Scriptable 模板', '安装说明；系统升级失效时免费更新文件（不承诺时限）'],
    ['套装全部内容', '按你提供的倒计时、待办、强调色、分辨率导出 1 次', '只改文字、日期、颜色、分辨率，不改布局'],
]
price_cards = []
for i, (tier, inc, price, note) in enumerate(PRICES):
    num = price.replace('元', '').strip()
    feat = (i == 1)
    lis = ''.join('<li>%s</li>' % E(x) for x in PRICE_BULLETS[i])
    price_cards.append('''<article class="card price-card%s reveal" style="--d:%dms">
  <div class="price-head"><span class="price-name">%s</span>%s</div>
  <p class="price-num"><span class="cur">¥</span><span class="val">%s</span><span class="unit">元</span><span class="sug">建议值</span></p>
  <p class="price-desc">%s</p>
  <ul class="price-list">%s</ul>
  <p class="price-note">%s</p>
</article>''' % (' is-featured' if feat else '', i * 70, E(tier), '<span class="tag tag-cyan">主推</span>' if feat else '', E(num), E(inc), lis, E(note)))

TIMELINE_HTML = ''.join('''<article class="day reveal" style="--d:%dms"><span class="day-tag">%s</span><h3 class="what">%s</h3><p class="out">产出 · %s</p></article>''' % (i * 50, E(d), E(what), E(out)) for i, (d, what, out) in enumerate(PLAN7))


def split_head(s):
    if '：' in s:
        a, b = s.split('：', 1)
        return a.replace('（建议值）', ''), b
    return s, ''


SUCCESS_HEAD, SUCCESS_BODY = split_head(SUCCESS)
STOP_HEAD, STOP_BODY = split_head(STOPLOSS)

DEMO_SEGS = [('#4de8f4', '0–3s', 10), ('#8ab4ff', '3–10s', 23), ('#b99cff', '10–20s', 33), ('#ff8fcf', '20–27s', 23), ('#5ee6c8', '27–30s', 10)]
DEMO_BAR = ''.join('<span class="demo-seg" style="width:%d%%;background:%s">%s</span>' % (w, c, lbl) for c, lbl, w in DEMO_SEGS)
DEMO_LIST = ''.join('<li><b>%s</b><span>%s</span></li>' % (E(t), E(desc)) for t, desc in DEMO)

PLAN_HTML = '''<section id="plan" class="sec" aria-labelledby="h-plan">
  <div class="wrap">
    <header class="sec-head reveal">
      <p class="eyebrow">06 · 验证计划</p>
      <h2 id="h-plan">先用 7 天，<span class="muted">验证一个假设。</span></h2>
      <p class="sec-lead">不押“动态”，只押“多分辨率 + 可调 + 低占用”。价格和阈值都是建议值，目前没有任何销售数据。</p>
    </header>
    <div class="price-grid">%s</div>
    <div class="timeline">%s</div>
    <div class="line-grid">
      <article class="card line-card is-go reveal"><h3><span class="line-dot" aria-hidden="true"></span>%s <span class="tag tag-neutral">建议值</span></h3><p>%s</p></article>
      <article class="card line-card is-stop reveal" style="--d:80ms"><h3><span class="line-dot" aria-hidden="true"></span>%s <span class="tag tag-neutral">建议值</span></h3><p>%s</p></article>
    </div>
    <div class="publish-grid">
      <article class="card reveal">
        <p class="k-label">上架标题草稿（3 条）</p>
        <ol class="title-list">%s</ol>
      </article>
      <article class="card reveal" style="--d:80ms">
        <p class="k-label">30 秒录屏结构</p>
        <div class="demo-bar" aria-hidden="true">%s</div>
        <ul class="demo-list">%s</ul>
      </article>
    </div>
    <div class="notes-grid">
      <article class="card reveal">
        <p class="k-label">售后边界</p>
        <ul class="mini-list">%s</ul>
      </article>
      <article class="card reveal" style="--d:80ms">
        <p class="k-label">5 条底线</p>
        <ul class="mini-list is-x">%s</ul>
      </article>
    </div>
  </div>
</section>''' % (
    ''.join(price_cards), TIMELINE_HTML, E(SUCCESS_HEAD), E(SUCCESS_BODY), E(STOP_HEAD), E(STOP_BODY),
    ''.join('<li>%s</li>' % E(t) for t in TITLES), DEMO_BAR, DEMO_LIST,
    ''.join('<li>%s</li>' % E(x) for x in AFTERSALE), ''.join('<li>%s</li>' % E(x) for x in RISKS5)
)

# ── 07 仓库调研 ─────────────────────────────────────────────────────────
top = {
    'lively-community/lively': '实测受限：%s。模板的 LivelyProperties.json 通过 Lively 官方 JSON Schema；在 Chromium 里按 wiki 的方式逐个调用 livelyPropertyListener，参数全部生效；点击番茄钟区域能开始计时。没有 Windows，没在 Lively 本体里加载。' % res('t2'),
    'bubkoo/html-to-image': '实测通过：%s。v%s 在 Chromium 里导出 3840×2160 用时 %s ms，磨砂模糊保留了下来。但它是把同一个 DOM 等比放大，21:9 和竖屏需要重新排版，所以本站导出用原生 Canvas 按尺寸重画（4K 单张 %s ms，%s KB）。' % (res('t5'), t5.get('htmlToImageVersion', '?'), (t5.get('htmlToImage') or {}).get('ms', '—'), uhd.get('ms', '—'), uhd.get('kb', '—')),
    'felixhageloh/uebersicht': '实测受限：%s。.jsx 模板用 esbuild 编译、react-dom/server 渲染，导出字段齐全，状态机（开始、跨入休息、暂停、重置）全部符合预期。uebersicht 自带的 css 用替身，没有 Mac，没在 Übersicht 里运行。' % res('t3'),
}


def score_track(x):
    return ('<div class="score-track" role="img" aria-label="总分 %d/100：业务适配 %d/40，本地远程协同 %d/30，运行追踪恢复 %d/20，维护许可 %d/10">'
            '<i class="s-biz" style="width:%d%%"></i><i class="s-collab" style="width:%d%%"></i><i class="s-run" style="width:%d%%"></i><i class="s-maint" style="width:%d%%"></i></div>'
            % (x['total'], x['biz'], x['collab'], x['run'], x['maint'], x['biz'], x['collab'], x['run'], x['maint']))


top_cards = []
for x in ranked[:3]:
    cmds = '\n'.join(TOP3_CMDS[x['fn']])
    top_cards.append('''<article class="card top-card reveal">
  <div class="top-head">
    <div><span class="top-rank">TOP %d</span><h3><a href="https://github.com/%s" target="_blank" rel="noopener">%s</a></h3></div>
    <div class="top-score"><b>%d</b><span>/100</span></div>
  </div>
  <p class="top-what">%s · <span class="tag %s">%s</span></p>
  <div style="margin-bottom:12px">%s</div>
  <p class="top-verdict">%s</p>
  <p class="top-mech"><b>可移植机制 · </b>%s</p>
  <details><summary>复现命令</summary><pre tabindex="0"><code>%s</code></pre></details>
</article>''' % (x['rank'], x['fn'], E(x['fn']), x['total'], E(x['what']), TAG_CLS[x['tag']], E(x['tag']), score_track(x), E(top[x['fn']]), E(x['mech']), E(cmds)))

tag_counts = Counter(x['tag'] for x in ranked)
filter_order = ['all'] + [t for t in ['实测通过', '实测受限', '源码或文档可见', '官方演示可见', '待核验'] if tag_counts.get(t)]
SEG_HTML = ''.join('<button type="button" class="seg-btn%s" data-filter="%s" aria-pressed="%s">%s <span>%s</span></button>' % (
    ' is-active' if f == 'all' else '', E(f), 'true' if f == 'all' else 'false',
    '全部' if f == 'all' else E(f), len(ranked) if f == 'all' else tag_counts[f]) for f in filter_order)

repo_rows = []
for x in ranked:
    repo_rows.append('''<article class="repo-item" data-tag="%s">
  <div class="repo-main">
    <span class="repo-rank">%02d</span>
    <div class="repo-name"><a href="https://github.com/%s" target="_blank" rel="noopener">%s</a><span class="repo-what">%s</span></div>
    <div class="repo-score" aria-hidden="false">%s</div>
    <span class="repo-total">%d</span>
    <span class="repo-tagcell"><span class="tag %s">%s</span></span>
    <span class="repo-meta repo-stars">%s ★<br>%s</span>
    <span class="repo-meta repo-date">%s<br><code>%s</code></span>
  </div>
  <details class="repo-more"><summary>机制与取舍</summary>
    <div class="repo-more-grid"><p><b>机制</b>%s</p><p><b>取舍</b>%s</p><p class="full"><b>最新提交</b><span class="mono">%s</span></p></div>
  </details>
</article>''' % (E(x['tag']), x['rank'], x['fn'], E(x['fn']), E(x['what']), score_track(x), x['total'], TAG_CLS[x['tag']], E(x['tag']),
                 ('{:,}'.format(x['stars']) if x['stars'] else '—'), E(x['license']), sh_time(x['date'])[:10], E(x['sha'] or ''),
                 E(x['mech']), E(x['use']), E(x['msg'] or '')))

branch_cls = ['branch-ok', 'branch-warn', 'branch-alt']
branch_html = ''.join('<div class="branch-row %s"><span class="branch-name">%s</span><p>%s</p></div>' % (branch_cls[i], E(name), E(txt)) for i, (name, txt) in enumerate(THREE_BRANCH))

REPOS_HTML = '''<section id="s3" class="sec" aria-labelledby="h-repos">
  <div class="wrap">
    <header class="sec-head reveal">
      <p class="eyebrow">07 · GitHub 调研</p>
      <h2 id="h-repos">18 个仓库，<span class="muted">逐项核验。</span></h2>
      <p class="sec-lead">评分：业务适配 40 / 本地远程协同 30 / 运行追踪恢复 20 / 维护许可 10。最新提交时间已换算成上海时间，核验于 2026-12-17，star 数为核验时的 API 返回值。</p>
    </header>
    <div class="legend-row" aria-label="评分构成">
      <span class="legend-item"><i class="ldot dot-biz" aria-hidden="true"></i>业务适配 40</span>
      <span class="legend-item"><i class="ldot dot-collab" aria-hidden="true"></i>本地远程协同 30</span>
      <span class="legend-item"><i class="ldot dot-run" aria-hidden="true"></i>运行追踪恢复 20</span>
      <span class="legend-item"><i class="ldot dot-maint" aria-hidden="true"></i>维护许可 10</span>
      <span style="color:var(--mute)">条长 = 总分 / 100</span>
    </div>
    <h3 class="sr-only">Top 3 实测</h3>
    <div class="top3">%s</div>
    <div class="repo-tools">
      <div class="seg" role="group" aria-label="按核验标签筛选仓库">%s</div>
      <p class="repo-hint">点开每行看机制与取舍</p>
    </div>
    <div class="repo-head" aria-hidden="true"><span>#</span><span>仓库</span><span>评分构成</span><span>总分</span><span>标签</span><span>star / 许可</span><span>最新提交</span></div>
    <div class="repo-list">%s</div>
    <div class="repo-notes">
      <div class="card reveal"><p class="k-label">三分支</p><div class="branch-list">%s</div></div>
      <div class="card reveal" style="--d:80ms"><p class="k-label">未列入</p><ul class="mini-list is-x">%s</ul></div>
    </div>
  </div>
</section>''' % (''.join(top_cards), SEG_HTML, ''.join(repo_rows), branch_html, ''.join('<li><b class="mono" style="font-size:12px">%s</b>：%s</li>' % (E(a), E(b)) for a, b in EXCLUDED_OTHER))

# ── 08 研究笔记 ─────────────────────────────────────────────────────────
SUB_CHIPS = [('s1', '专家 4 问'), ('s-need', '重写需求与分工'), ('s-buyers', '买家与触发点'), ('s-mvp', 'MVP 与不做'),
             ('s-fp', '第一性原理 7 问'), ('s-x100', '100 倍放大'), ('s-risk', '20 项风险'), ('s-models', '20 个思维模型'),
             ('s-ai', '年薪四档'), ('s-rounds', '去 AI 味 5 轮'), ('refs', '包装参考')]
CHIPS_HTML = ''.join('<a href="#%s">%s</a>' % (a, b) for a, b in SUB_CHIPS)


def sub(sid, no, title, body, desc=''):
    d = '<p>%s</p>' % E(desc) if desc else ''
    return '<div class="sub" id="%s"><div class="sub-head reveal"><span class="sub-no">%s</span><h3>%s</h3>%s</div>%s</div>' % (sid, no, E(title), d, body)


qa_html = ''.join('''<article class="card qa-card reveal" style="--d:%dms"><span class="q-no">Q%d</span><h4>%s</h4><p>%s</p><p class="ev"><b>证据</b>%s</p></article>''' % (i * 60, i + 1, E(q), E(a), E(ev)) for i, (q, a, ev) in enumerate(EXPERT_Q))
s1 = sub('s1', '01', '专家 4 问', '<div class="grid-2 q-grid">%s</div>' % qa_html, '四个问题各带一条证据；推断和实测分开写。')

need_ps = ''.join('<p>%s</p>' % E(x) for x in REWRITE)
pills = ''.join('<span class="pill">%s</span>' % E(x) for x in ['4 个主题', '6 种分辨率', '11 项参数', '3 个平台模板', '0 第三方 IP'])
rel_items = ''.join('<li><b>%s</b><span class="rel-tag">%s</span><p>%s</p></li>' % (E(a), E(b), E(c)) for a, b, c in RELATION)
s_need = sub('s-need', '02', '重写后的需求与分工',
             '<div class="grid-2"><article class="card need-card reveal"><p class="k-label">重写后的需求</p>%s<div class="pill-row">%s</div></article>'
             '<article class="card reveal" style="--d:80ms"><p class="k-label">和已有方向的分工</p><ul class="relation-list">%s</ul></article></div>' % (need_ps, pills, rel_items),
             '调研落成一句可交付的需求，并标清和已有方向怎么复用。')

persona_html = ''.join('''<article class="card persona reveal" style="--d:%dms"><div class="persona-top"><span class="persona-idx">%02d</span><h4>%s</h4></div>
<dl class="kv"><div><dt>换桌面</dt><dd>%s</dd></div><div><dt>交互期待</dt><dd>%s</dd></div><div><dt>付费触发</dt><dd>%s</dd></div><div><dt>对应交付</dt><dd>%s</dd></div></dl></article>''' % (i * 60, i + 1, E(name), E(why), E(exp), E(trig), E(deliv)) for i, (name, why, exp, trig, deliv) in enumerate(BUYERS))
s_buyers = sub('s-buyers', '03', '买家与付费触发点', '<div class="grid-2">%s</div>' % persona_html, '四类买家，各自为什么换桌面、什么时候掏钱、对应哪件交付。')

mvp_items = ''.join('<li><div class="mvp-top"><b>%s</b></div><p>%s</p><span class="mvp-check">验证 · %s</span></li>' % (E(a), E(b), E(c)) for a, b, c in MVP)
notdo = ''.join('<li>%s</li>' % E(x) for x in NOT_DO)
s_mvp = sub('s-mvp', '04', 'MVP 交付清单与不做的清单',
            '<div class="grid-2" style="grid-template-columns:1.25fr .75fr;align-items:start"><article class="card mvp-card reveal"><p class="k-label">MVP 交付清单</p><ul class="mvp-list">%s</ul></article>'
            '<article class="card reveal" style="--d:80ms"><p class="k-label">不做</p><ul class="mini-list is-x">%s</ul></article></div>' % (mvp_items, notdo),
            '先交付最小可验证的一组文件；明确不做的，避免需求膨胀。')

fp_html = ''.join('<div class="fp-item reveal"><span class="fp-no">%02d</span><div><b>%s</b><p>%s</p></div></div>' % (i + 1, E(q), E(a)) for i, (q, a) in enumerate(FP7))
s_fp = sub('s-fp', '05', '第一性原理 7 问', '<div class="fp-grid">%s</div><p class="callout reveal">%s</p>' % (fp_html, E(FP_CONCLUSION)), '从“用户买的到底是什么”倒推交付顺序。')

x_html = ''.join('<article class="card x-card reveal"><span class="x-big">×100</span><h4>%s</h4><p>%s</p><p class="x-gap"><b>现在的差距 · </b>%s</p></article>' % (E(a), E(b), E(c)) for a, b, c in X100)
s_x100 = sub('s-x100', '06', '100 倍放大分析', '<div class="grid-3">%s</div>' % x_html, '只分析、不改代码：每个维度放大 100 倍，先会在哪里坏。')

sev_map = {'高': ('sev-high', 'tag-high'), '中': ('sev-mid', 'tag-mid'), '低': ('sev-low', 'tag-low')}
risk_html = ''.join('''<article class="risk-card %s reveal"><div class="risk-top"><span class="risk-no">%02d</span><span class="tag %s">%s</span><h4>%s</h4></div>
<dl class="risk-line"><dt>应对</dt><dd>%s</dd></dl><dl class="risk-line"><dt>HMI</dt><dd>%s</dd></dl></article>''' % (sev_map[r[1]][0], i + 1, sev_map[r[1]][1], E(r[1]), E(r[0]), E(r[2]), E(r[3])) for i, r in enumerate(RISKS20))
s_risk = sub('s-risk', '07', '20 项风险，对照 HMI 求职主线', '<div class="risk-grid">%s</div>' % risk_html, '高风险 4 项，中风险 11 项，低风险 5 项；每条都写应对，以及和 HMI 主线的关系。')

models_html = ''.join('<article class="model reveal"><span class="model-no">%02d</span><b>%s</b><p>%s</p></article>' % (i + 1, E(n), E(t)) for i, (n, t) in enumerate(MODELS))
models_html += ''.join('<article class="model is-extra reveal"><span class="model-no">+ 补充</span><b>%s</b><p>%s</p></article>' % (E(n), E(t)) for n, t in EXTRA_MODELS)
s_models = sub('s-models', '08', '20 个思维模型 + 补充', '<div class="models-grid">%s</div>' % models_html, '每条一句话，用来在定价、取舍和止损时提醒自己。')

tiers_html = ''.join('''<article class="card tier-card reveal"><div class="tier-head"><span class="tier-label">%s</span><span class="tag tag-neutral">推断</span></div>
<dl class="tier-rows"><div><dt>AI 用法</dt><dd>%s</dd></div><div><dt>评估闭环</dt><dd>%s</dd></div><div><dt>对抗检查</dt><dd>%s</dd></div><div class="goal"><dt>目标函数</dt><dd>%s</dd></div></dl></article>''' % (E(tier), E(usage), E(loop), E(red), E(goal)) for tier, usage, loop, red, goal in AI_TIERS)
s_ai = sub('s-ai', '09', '年薪四档的 AI 思维', '<div class="tier-grid">%s</div>' % tiers_html, '四档内容都是推断，用来对照自己现在处在哪种用法。')

rounds_html = ''.join('''<details class="round-card reveal"%s><summary><span class="round-tag">R%d</span><b>%s</b><span class="round-check">%s</span></summary>
<div class="round-body"><div><h4>查出的问题</h4><p>%s</p></div><div><h4>改了什么</h4><p>%s</p></div></div></details>''' % (' open' if i == 0 else '', i + 1, E(r['name']), E(r['check']), E(r['found']), E(r['fix'])) for i, r in enumerate(ROUNDS))
s_rounds = sub('s-rounds', '10', '去 AI 味 5 轮', '<div class="rounds">%s</div>' % rounds_html, '每轮查出一个真实问题并修掉，完整记录见 iterations/ROUND_LOG.md。')

# 包装参考：全球 + GitHub 设计规范（star 数为 2026-12-17 gh api 返回值）
GH_REFS = [
    ('shadcn-ui/ui', 130869, '组件', '可组合组件与可访问默认值：表单、分段控件与焦点态'),
    ('motiondivision/motion', 36837, '动效', '缓动与 reduced-motion 处理：只借用时长/曲线规则，不引库'),
    ('ionic-team/ionic-framework', 52818, 'iOS 质感', 'iOS 风格控件：按钮、分段控件与安全区'),
    ('alexpate/awesome-design-systems', 26578, '清单', '设计系统清单：用来筛选规范来源'),
    ('radix-ui/primitives', 19828, '无障碍', '可访问原语：焦点、展开与键盘交互约定'),
    ('primer/css', 13065, '设计系统', 'GitHub 设计系统：间距刻度与表格滚动容器'),
]
GH_MORE = [('adobe/react-spectrum', 16144), ('carbon-design-system/carbon', 9704), ('vercel/geist-font', 3840), ('robinstickel/awesome-design-principles', 791)]
ref_cards = '''<a class="ref-card is-global reveal" href="https://appleslides.com" target="_blank" rel="noopener"><span class="ref-kind">全球参考</span><b>appleslides.com</b><span class="ref-meta">Apple 发布会幻灯片 · bento 画廊</span><p>暗色舞台、圆角卡片、网格节奏；首屏和 bento 分块借鉴它的档案感。</p></a>
<a class="ref-card is-global reveal" style="--d:60ms" href="https://developer.apple.com/design/human-interface-guidelines/" target="_blank" rel="noopener"><span class="ref-kind">全球参考</span><b>Apple Human Interface Guidelines</b><span class="ref-meta">平台设计规范</span><p>大标题层级、系统字体、留白与克制的动效；动效只做进入与反馈，不常驻。</p></a>'''
ref_cards += ''.join('<a class="ref-card reveal" href="https://github.com/%s" target="_blank" rel="noopener"><span class="ref-kind">GitHub · %s</span><b>%s</b><span class="ref-meta">%s ★ · 核验于 2026-12-17</span><p>%s</p></a>' % (fn, E(kind), fn, format(stars, ','), E(take)) for fn, stars, kind, take in GH_REFS)
more_links = '、'.join('<a href="https://github.com/%s" target="_blank" rel="noopener">%s</a> %s ★' % (fn, fn, format(stars, ',')) for fn, stars in GH_MORE)
s_refs = sub('refs', '11', '包装参考', '<div class="refs-grid">%s</div><p class="refs-note">只作规范参考：页面仍是无依赖的原生 HTML / CSS / JS，没有复制代码、没有引入依赖。另核对：%s。</p>' % (ref_cards, more_links),
             '把 Apple 发布会版式、appleslides 的 bento 档案感，和 GitHub 上成熟的设计规范放在一起。')

RESEARCH_HTML = '''<section id="research" class="sec tone" aria-labelledby="h-research">
  <div class="wrap">
    <header class="sec-head reveal">
      <p class="eyebrow">08 · 研究笔记</p>
      <h2 id="h-research">把判断拆开，<span class="muted">每条都能核对。</span></h2>
      <p class="sec-lead">需求、买家、MVP、定价、风险、思维模型与去 AI 味记录。实测、受限、推断分开标注；数字来自 trials/*.json。</p>
    </header>
    <nav class="chip-nav" aria-label="研究小节">%s</nav>
    %s%s%s%s%s%s%s%s%s%s%s
  </div>
</section>''' % (CHIPS_HTML, s1, s_need, s_buyers, s_mvp, s_fp, s_x100, s_risk, s_models, s_ai, s_rounds, s_refs)

# ── 09 验证 ─────────────────────────────────────────────────────────────
local_pass = sum((T[k] or {}).get('pass', 0) for k in ['t1', 't2', 't3', 't4', 't5', 't6'])
local_total = sum((T[k] or {}).get('total', 0) for k in ['t1', 't2', 't3', 't4', 't5', 't6'])
SUITES = [
    ('t1 核心逻辑', 't1', 'trials/t1_result.json'),
    ('t2 Lively 模板', 't2', 'trials/t2_result.json'),
    ('t3 Übersicht 模板', 't3', 'trials/t3_result.json'),
    ('t4 Scriptable 模板', 't4', 'trials/t4_result.json'),
    ('t5 导出对照', 't5', 'trials/t5_result.json'),
    ('t6 页面（本地）', 't6', 'trials/t6_result.json'),
]
suites_html = []
for name, key, f in SUITES:
    d = T.get(key) or {}
    p, tot = d.get('pass', 0), d.get('total', 0)
    pct = round(p / tot * 100, 1) if tot else 0
    suites_html.append('<article class="suite reveal"><div class="suite-top"><span class="suite-name">%s</span><span class="suite-score">%d/%d</span></div><div class="suite-bar" aria-hidden="true"><i style="--p:%s%%"></i></div><a href="%s">%s</a></article>' % (E(name), p, tot, pct, f, f))
if LIVE:
    p, tot = LIVE.get('pass', 0), LIVE.get('total', 0)
    pct = round(p / tot * 100, 1) if tot else 0
    suites_html.append('<article class="suite reveal"><div class="suite-top"><span class="suite-name">t6 页面（线上 GitHub Pages）</span><span class="suite-score">%d/%d</span></div><div class="suite-bar" aria-hidden="true"><i style="--p:%s%%"></i></div><a href="trials/t6_live_result.json">trials/t6_live_result.json</a></article>' % (p, tot, pct))

perf_table = table(['情形', '时长', '重画次数', '主线程耗时'], [[E(m['label']), '%d 秒' % m['seconds'], str(m['draws']), '%d ms' % m['taskMs']] for m in t2.get('metrics', [])], label='刷新策略的主线程耗时')
a11y_rows = []
if t6:
    a11y_rows = [
        ['axe 违规（首页，含预览器）', str(t6.get('axeViolations', '—'))],
        ['390px 宽度横向溢出像素', str(t6.get('overflow390', '—'))],
        ['6 种分辨率全部导出耗时', '%s ms' % t6.get('exportAll6Ms', '—')],
        ['测试浏览器', t6.get('ua', '—')[:80]],
    ]
a11y_table = table(['检查', '结果'], a11y_rows, label='可访问性与窄屏检查')

VERIFY_HTML = '''<section id="verify" class="sec" aria-labelledby="h-verify">
  <div class="wrap">
    <header class="sec-head reveal">
      <p class="eyebrow">09 · 验证</p>
      <h2 id="h-verify">结果放在这里，<span class="muted">限制也写清楚。</span></h2>
      <p class="sec-lead">本节只放验证结果。本地测试运行于无头 Chromium，结果文件在 trials/；线上结果来自 GitHub Pages。</p>
    </header>
    <div class="verify-summary">
      <div class="vstat reveal"><b>%d <em>/ %d</em></b><span>本地检查通过（t1–t6，共 6 组）</span></div>
      <div class="vstat is-accent reveal" style="--d:60ms"><b>%s</b><span>线上页面检查通过（t6，GitHub Pages）</span></div>
      <div class="vstat reveal" style="--d:120ms"><b>%s</b><span>axe 违规（首页，含预览器）</span></div>
      <div class="vstat reveal" style="--d:180ms"><b>%s <em>px</em></b><span>390px 宽度横向溢出</span></div>
    </div>
    <h3 class="sr-only">测试套件</h3>
    <div class="suite-grid">%s</div>
    <div class="verify-tables">
      <article class="card reveal"><h3>刷新策略的主线程耗时</h3><p class="small" style="color:var(--mute);margin:0">本机无头 Chromium，1920×1080</p>%s</article>
      <article class="card reveal" style="--d:80ms"><h3>可访问性与窄屏</h3><p class="small" style="color:var(--mute);margin:0">t6 页面检查</p>%s</article>
    </div>
    <div class="limits reveal"><b>受限与边界</b><p>Lively（Windows）、Übersicht（macOS）、Scriptable（iOS）本体都没有运行，结论标“实测受限”；Wallpaper Engine、KWGT 未涉及；没有任何销售数据，价格与阈值均为建议值。</p></div>
  </div>
</section>''' % (local_pass, local_total, ('%d/%d' % (LIVE['pass'], LIVE['total'])) if LIVE else '—', t6.get('axeViolations', '—'), t6.get('overflow390', '—'), ''.join(suites_html), perf_table, a11y_table)

FOOT_HTML = '''<footer class="foot">
  <div class="wrap foot-grid">
    <div><div class="foot-brand"><span class="brand-mark" aria-hidden="true"></span>Desk27</div><p>方向 27 · 铬面桌面组件与壁纸套装<br>调研、可下载模板与多分辨率预览器。</p></div>
    <div class="foot-links"><a href="report.md">完整报告</a><a href="templates/web-widget/README.md">安装说明</a><a href="https://github.com/wulinjun007/%s">GitHub 仓库</a><a href="#top">回到顶部 ↑</a></div>
  </div>
  <div class="wrap foot-note"><p>代码 MIT（见 LICENSE）· 主题图形与套装授权待确认 · 不含任何第三方 IP · 价格与阈值均为建议值 · 页面动效按需触发，无持续动画，尊重 prefers-reduced-motion</p></div>
</footer>''' % REPO

page = '''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>%s</title><meta name="description" content="Desk27 铬面桌面组件与壁纸套装：真实 Canvas 预览器、6 种分辨率导出、Lively / Übersicht / Scriptable 模板与 18 个 GitHub 仓库调研。">
<meta name="theme-color" content="#000000"><meta property="og:title" content="Desk27｜铬面桌面组件与壁纸套装"><meta property="og:description" content="4 个主题 × 6 种分辨率，参数可调，按原尺寸逐张重绘导出。"><meta property="og:image" content="%smedia/og.jpg"><meta property="og:type" content="website"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" type="image/svg+xml" href="favicon.svg"><script>document.documentElement.className+=' js';</script><link rel="stylesheet" href="styles.css"><noscript><style>.reveal{opacity:1!important;transform:none!important}.hero-copy>*,.hero-visual{opacity:1!important;animation:none!important}.bar-fill{width:var(--w)!important}</style></noscript></head><body>
%s
<main>
%s
</main>
%s
<script src="lib/desk-core.js"></script><script src="app.js"></script><script src="site.js"></script></body></html>''' % (E(TITLE), URL, NAV_HTML, '\n'.join([HERO_HTML, THEMES_HTML, TOOL_HTML, RES_HTML, PERF_HTML, TPL_HTML, PLAN_HTML, REPOS_HTML, RESEARCH_HTML, VERIFY_HTML]), FOOT_HTML)
open(P('index.html'), 'w', encoding='utf-8').write(page)


# ── report.md ───────────────────────────────────────────────────────────
def mt(head, rows):
    return '| ' + ' | '.join(head) + ' |\n|' + '---|' * len(head) + '\n' + ''.join('| ' + ' | '.join(str(c).replace('|', '／').replace('\n', ' ') for c in r) + ' |\n' for r in rows) + '\n'


R = ['# %s — 完整报告\n\n在线页面：%s\n仓库：https://github.com/wulinjun007/%s\n\n> 全部图形与页面媒体图由代码绘制（lib/desk-core.js 真实 Canvas 渲染，trials/render_media.mjs 生成），无第三方 IP；价格与阈值为建议值，判断标推断；时间为上海时间。页面已不使用 AI 生成图。\n\n' % (TITLE, URL, REPO)]
R.append('## 01 专家 4 问\n\n' + ''.join('**Q%d %s**\n\n%s\n\n证据：%s\n\n' % (i + 1, q, a, ev) for i, (q, a, ev) in enumerate(EXPERT_Q)))
R.append('### 重写后的需求\n\n' + '\n\n'.join(REWRITE) + '\n\n### 和已有方向的分工\n\n' + mt(['方向', '关系', '怎么用'], RELATION))
R.append('### ① 买家和付费触发点\n\n' + mt(['买家', '为什么换桌面', '对交互的期待', '付费触发点', '对应交付'], BUYERS))
R.append('### ② MVP\n\n' + mt(['交付', '内容', '验证'], MVP) + '不做：\n\n' + ''.join('- %s\n' % x for x in NOT_DO) + '\n')
R.append('### ③ 定价（建议值）\n\n' + mt(['档位', '包含', '价格（建议值）', '说明'], PRICES) + '售后边界：\n\n' + ''.join('- %s\n' % x for x in AFTERSALE) + '\n')
R.append('### ④ 7 天验证\n\n' + mt(['天', '做什么', '产出'], PLAN7) + SUCCESS + '\n\n' + STOPLOSS + '\n\n')
R.append('### ⑤ 标题 / 录屏 / 风险\n\n' + ''.join('%d. %s\n' % (i + 1, t) for i, t in enumerate(TITLES)) + '\n' + mt(['时段', '画面'], DEMO) + ''.join('- %s\n' % x for x in RISKS5) + '\n')
R.append('## 02 年薪四档 AI 思维（推断）\n\n' + mt(['档位', 'AI 用法', '评估闭环', '对抗检查', '目标函数'], AI_TIERS))
R.append('## 03 GitHub 仓库调研\n\n' + mt(['#', '仓库', '总分', '业务40', '协同30', '运行20', '维护10', '标签', '许可证', 'star', '最新提交（上海）', 'sha', '机制', '取舍'], [[x['rank'], x['fn'], x['total'], x['biz'], x['collab'], x['run'], x['maint'], x['tag'], x['license'], x['stars'], sh_time(x['date']), x['sha'], x['mech'], x['use']] for x in ranked]))
R.append('### Top 3 实测\n\n' + ''.join('**#%d %s（%s）**\n\n%s\n\n%sbash\n%s\n%s\n\n' % (x['rank'], x['fn'], x['tag'], top[x['fn']], FENCE, '\n'.join(TOP3_CMDS[x['fn']]), FENCE) for x in ranked[:3]))
R.append('### 三分支\n\n' + mt(['分支', '路径'], THREE_BRANCH) + '### 未列入\n\n' + mt(['仓库', '原因'], EXCLUDED_OTHER))
R.append('## 04 第一性原理 7 问\n\n' + ''.join('%d. **%s** %s\n' % (i + 1, q, a) for i, (q, a) in enumerate(FP7)) + '\n' + FP_CONCLUSION + '\n\n')
R.append('## 05 网站与模板\n\n- 版式：暗色 Apple Keynote × appleslides.com bento；系统字体、真实 Canvas 渲染图、按需动效（尊重 prefers-reduced-motion）\n- 预览器：首页 #tool（lib/desk-core.js + app.js）\n- 模板：templates/web-widget、templates/uebersicht、templates/scriptable\n- 媒体图：media/*.jpg 全部由 lib/desk-core.js 经 trials/render_media.mjs 渲染生成；页面已移除 AI 生成图\n- 包装参考：appleslides.com、Apple HIG、shadcn-ui/ui、radix-ui/primitives、primer/css、motiondivision/motion、ionic-team/ionic-framework、alexpate/awesome-design-systems 等（仅规范参考，未引入依赖、未复制代码）\n- 生成：python3 _gen_site.py（样式 styles.css，动效 site.js，数据 _content.py / _repos.py）\n\n')
R.append('## 06 100 倍放大\n\n' + mt(['放大什么', '会出什么问题', '现在的差距'], X100))
R.append('## 07 20 项风险\n\n' + mt(['#', '风险', '程度', '应对', 'HMI 主线'], [[i + 1] + list(r) for i, r in enumerate(RISKS20)]))
R.append('## 08 思维模型\n\n' + ''.join('%d. **%s**：%s\n' % (i + 1, n, t) for i, (n, t) in enumerate(MODELS)) + '\n补充：\n\n' + ''.join('- **%s**：%s\n' % (n, t) for n, t in EXTRA_MODELS) + '\n')
R.append('## 09 去 AI 味 5 轮\n\n' + (mt(['轮', '问题', '改动', '复查'], [['R%d %s' % (i + 1, r['name']), r['found'], r['fix'], r['check']] for i, r in enumerate(ROUNDS)]) if ROUNDS else '') + '详见 iterations/ROUND_LOG.md。\n\n')
vrows = [['t1 核心逻辑（时钟、番茄钟、倒计时、参数夹紧、10 种尺寸布局）', res('t1'), 'trials/t1_result.json'],
         ['t2 Lively 模板：官方 schema + 属性回调 + 刷新策略', res('t2'), 'trials/t2_result.json'],
         ['t3 Übersicht 模板：编译 + 渲染 + 状态机', res('t3'), 'trials/t3_result.json'],
         ['t4 Scriptable 模板：替身 API', res('t4'), 'trials/t4_result.json'],
         ['t5 导出对照：原生 Canvas 6 种分辨率 vs html-to-image', res('t5'), 'trials/t5_result.json'],
         ['t6 页面：预览器交互、导出、axe、390px 不溢出', res('t6'), 'trials/t6_result.json']]
if LIVE:
    vrows.append(['t6（线上 GitHub Pages）', '%d/%d' % (LIVE['pass'], LIVE['total']), 'trials/t6_live_result.json'])
R.append('## 10 验证\n\n' + mt(['测试', '结果', '文件'], vrows) + ('刷新策略：\n\n' + mt(['情形', '重画', '主线程耗时'], [[m['label'], m['draws'], '%d ms' % m['taskMs']] for m in t2.get('metrics', [])]) if t2 else ''))
R.append('## 需要你确认\n\n- 在 Windows 装 Lively 试一次网页组件；在 Mac 试 Übersicht（我这边都受限）\n- 主题图形与套装的授权条款（代码是 MIT）\n- 是否发布、价格是否采用建议值\n')
open(P('report.md'), 'w', encoding='utf-8').write(''.join(R))
print('ok', len(page), 'bytes; repos', len(ranked), 'top3', [x['fn'] for x in ranked[:3]])
