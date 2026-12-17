# -*- coding: utf-8 -*-
# _gen_site.py — 生成 index.html / diagrams/*.svg / report.md / samples/ranked-repos.json
import json, os, html, base64, datetime
from _content import *
from _repos import *
ROOT = os.path.dirname(os.path.abspath(__file__))
P = lambda *a: os.path.join(ROOT, *a)
E = html.escape
def rj(p, d=None):
    try: return json.load(open(P(p), encoding='utf-8'))
    except Exception: return d
meta = {r['fn']: r for r in rj('samples/verified-repos-part1.json', [])}
for r in rj('samples/verified-repos-part2.json', []): meta[r['fn']] = r
T = {k: rj('trials/%s_result.json' % k) for k in ['t1', 't2', 't3', 't4', 't5', 't6']}
ROUNDS = rj('iterations/rounds.json', [])

def sh_time(iso):
    if not iso: return '—'
    t = datetime.datetime.fromisoformat(iso.replace('Z', '+00:00')) + datetime.timedelta(hours=8)
    return t.strftime('%Y-%m-%d %H:%M')

ranked = []
for fn, b, c, r_, m, tag, what, mech, use in REPO_SCORES:
    mt_ = meta.get(fn, {})
    ranked.append(dict(fn=fn, biz=b, collab=c, run=r_, maint=m, total=b + c + r_ + m, tag=tag, what=what, mech=mech, use=use,
                       stars=mt_.get('stars'), license=mt_.get('license') or 'API 未返回', sha=mt_.get('sha'), date=mt_.get('date'), msg=mt_.get('msg')))
ranked.sort(key=lambda x: -x['total'])
for i, x in enumerate(ranked): x['rank'] = i + 1
json.dump(ranked, open(P('samples/ranked-repos.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

TAGC = {'实测通过': '#007f8c', '实测受限': '#b0007f', '源码或文档可见': '#4a5960', '官方演示可见': '#2f6870', '待核验': '#7a6000'}
def svg_repo(x):
    w, h = 560, 250
    bars = [('业务适配', x['biz'], 40), ('本地远程协同', x['collab'], 30), ('运行追踪恢复', x['run'], 20), ('维护许可', x['maint'], 10)]
    s = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" role="img" aria-labelledby="t d"><title id="t">%s 评分图</title><desc id="d">总分 %d，%s</desc>' % (w, h, E(x['fn']), x['total'], E(x['tag']))]
    s.append('<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset=".5" stop-color="#e3e8ea"/><stop offset="1" stop-color="#cfd6d9"/></linearGradient></defs>')
    s.append('<rect x="1" y="1" width="%d" height="%d" rx="18" fill="url(#g)" stroke="#9aa6ab"/>' % (w - 2, h - 2))
    s.append('<rect x="18" y="20" width="10" height="10" fill="#ff2bd6"/><text x="36" y="30" font-size="15" font-family="ui-monospace,monospace" fill="#1d2427">#%d %s</text>' % (x['rank'], E(x['fn'])))
    s.append('<text x="%d" y="30" text-anchor="end" font-size="22" font-weight="700" font-family="ui-monospace,monospace" fill="#1d2427">%d</text>' % (w - 20, x['total']))
    s.append('<text x="18" y="56" font-size="13" fill="#4a5960" font-family="sans-serif">%s</text>' % E(x['what'][:34]))
    for i, (n, v, mx) in enumerate(bars):
        y = 78 + i * 30
        s.append('<text x="18" y="%d" font-size="13" fill="#1d2427" font-family="sans-serif">%s</text>' % (y + 13, n))
        s.append('<rect x="120" y="%d" width="300" height="14" rx="3" fill="#ffffff" stroke="#b9c3c7"/>' % y)
        s.append('<rect x="120" y="%d" width="%d" height="14" rx="3" fill="#00b8c8"/>' % (y, round(300 * v / mx)))
        s.append('<text x="430" y="%d" font-size="13" font-family="ui-monospace,monospace" fill="#1d2427">%d / %d</text>' % (y + 12, v, mx))
    s.append('<rect x="18" y="204" width="%d" height="28" rx="6" fill="%s"/>' % (14 * len(x['tag']) + 20, TAGC[x['tag']]))
    s.append('<text x="28" y="223" font-size="14" fill="#ffffff" font-family="sans-serif">%s</text>' % E(x['tag']))
    s.append('<text x="%d" y="223" text-anchor="end" font-size="12" fill="#4a5960" font-family="ui-monospace,monospace">%s · %s · %s</text>' % (w - 20, E(x['license']), E(x['sha'] or ''), sh_time(x['date'])[:10]))
    s.append('</svg>')
    return ''.join(s)
os.makedirs(P('diagrams'), exist_ok=True)
for x in ranked: open(P('diagrams/repo-%02d.svg' % x['rank']), 'w', encoding='utf-8').write(svg_repo(x))

def svg_flow():
    w, h = 900, 330
    s = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" role="img" aria-labelledby="ft fd"><title id="ft">三分支流程图</title><desc id="fd">正常、超时、人工退回三条路径</desc>' % (w, h)]
    s.append('<rect x="1" y="1" width="%d" height="%d" rx="18" fill="#eef2f3" stroke="#9aa6ab"/>' % (w - 2, h - 2))
    s.append('<rect x="30" y="135" width="150" height="60" rx="12" fill="#fff" stroke="#1d2427"/><text x="105" y="160" text-anchor="middle" font-size="15" font-family="sans-serif">组件加载</text><text x="105" y="181" text-anchor="middle" font-size="12" fill="#4a5960" font-family="sans-serif">读参数</text>')
    cols = ['#007f8c', '#9a5c00', '#b0007f']
    for i, (name, txt) in enumerate(THREE_BRANCH):
        y = 30 + i * 100
        s.append('<path d="M180 165 C 230 165, 230 %d, 270 %d" fill="none" stroke="%s" stroke-width="3"/>' % (y + 30, y + 30, cols[i]))
        s.append('<rect x="270" y="%d" width="110" height="60" rx="10" fill="%s"/><text x="325" y="%d" text-anchor="middle" font-size="17" fill="#fff" font-family="sans-serif">%s</text>' % (y, cols[i], y + 36, name))
        s.append('<rect x="395" y="%d" width="480" height="60" rx="10" fill="#fff" stroke="%s"/>' % (y, cols[i]))
        parts = [txt[i0:i0 + 32] for i0 in range(0, len(txt), 32)][:3]
        for j, p in enumerate(parts):
            s.append('<text x="410" y="%d" font-size="13" fill="#1d2427" font-family="sans-serif">%s</text>' % (y + 20 + j * 17, E(p)))
    s.append('</svg>')
    return ''.join(s)
open(P('diagrams/flow-3branch.svg'), 'w', encoding='utf-8').write(svg_flow())

def b64(p): return 'data:image/jpeg;base64,' + base64.b64encode(open(P(p), 'rb').read()).decode()
IMG = {k: b64('assets/%s-sm.jpg' % k) for k in ['hero', 'desk', 'texture']}

TBL = [0]
def table(head, rows, cls=''):
    TBL[0] += 1
    h = '<div class="tw" tabindex="0" role="region" aria-label="表格 %d：%s"><table class="%s"><thead><tr>%s</tr></thead><tbody>' % (TBL[0], E('、'.join(head[:3])), cls, ''.join('<th scope="col">%s</th>' % E(x) for x in head))
    for r in rows: h += '<tr>' + ''.join('<td>%s</td>' % (c if str(c).startswith('<') else E(str(c))) for c in r) + '</tr>'
    return h + '</tbody></table></div>'
def res(k):
    t = T.get(k)
    return ('%d/%d' % (t['pass'], t['total'])) if t else '未运行'
t2 = T.get('t2') or {}
t5 = T.get('t5') or {}
def met(lbl, key):
    for m in t2.get('metrics', []):
        if m['label'].startswith(lbl): return m[key]
    return '—'
uhd = next((n for n in t5.get('native', []) if n['w'] == 3840), {})
FENCE = '~~~'

S = []
S.append('''<header class="hero" id="top"><div class="hero-txt"><p class="kicker"><span class="px"></span>副业方向 27 · 调研与样板 · 上海时间 %s</p>
<h1>Desk27<br><span>铬面桌面组件与壁纸套装</span></h1>
<p class="lead">一个能调参数、能按 6 种分辨率导出 PNG 的桌面组件预览器，加上 Lively、Übersicht、Scriptable 三个可下载模板。全部图形由代码画出，没有任何 IP。</p>
<ul class="facts"><li><b>%d</b>个仓库核验最新提交</li><li><b>1 + 2</b>Top 3：1 个实测通过，2 个实测受限</li><li><b>%s ms</b>本机无头 Chromium、1080p：每帧重画 10 秒的主线程耗时；改成每秒重画是 %s ms（t2）</li><li><b>0</b>销售数据，价格都是建议值</li></ul>
<p><a class="btn" href="#tool">打开预览器</a> <a class="btn ghost" href="#templates">下载模板</a></p></div>
<figure class="hero-img"><img src="%s" alt="AI 生成的示意图：银色液态金属背景上浮着三块磨砂玻璃卡片" width="1280" height="720"><figcaption><span class="ai">AI 生成</span> 氛围示意，不是产品截图</figcaption></figure></header>''' % (
    datetime.datetime.now().strftime('%Y-%m-%d'), len(ranked), met('对照', 'taskMs'), met('番茄钟在跑', 'taskMs'), IMG['hero']))

S.append('''<section id="tool" class="sec tool"><h2><span class="no">00</span>桌面小组件预览器</h2>
<p class="note">参数改动立即重画；导出时每个分辨率按原尺寸重新绘制，不是把预览放大。参数存在你浏览器本地，不上传。</p>
<div class="tool-grid"><div class="stage"><div class="stage-top"><label for="dk-res">预览分辨率</label> <select id="dk-res"></select></div>
<canvas id="dk-canvas" role="img" aria-label="桌面预览"></canvas>
<div class="pomo-bar"><button type="button" id="dk-start" class="btn" aria-pressed="false">开始</button><button type="button" id="dk-skip" class="btn ghost">跳过本段</button><button type="button" id="dk-reset" class="btn ghost">重置番茄钟</button><span id="dk-pomo-state" class="mono" aria-live="polite"></span></div>
<p id="dk-refresh" class="mono small"></p></div>
<div class="panel-side"><fieldset><legend>参数（与 Lively 的 LivelyProperties.json 同一份描述）</legend><div id="dk-controls"></div>
<button type="button" id="dk-defaults" class="btn ghost small">恢复默认</button></fieldset>
<fieldset><legend>导出壁纸 PNG</legend><div id="dk-picks" class="picks"></div><label class="dk-inc"><input type="checkbox" id="dk-include"> 把组件也画进 PNG（时间、番茄钟会停在导出那一刻）</label><button type="button" id="dk-export" class="btn">生成 PNG</button>
<p id="dk-export-msg" class="small" aria-live="polite"></p><ul id="dk-files" class="files"></ul></fieldset>
<fieldset><legend>带走当前参数</legend><button type="button" id="dk-lively" class="btn ghost">生成 LivelyProperties.json</button> <a id="dk-lively-link" download="LivelyProperties.json" hidden></a></fieldset></div></div></section>''')

s = '<section id="s1" class="sec"><h2><span class="no">01</span>专家 4 问，重写需求</h2><div class="qa">'
for i, (q, a, ev) in enumerate(EXPERT_Q):
    s += '<article class="card"><h3>Q%d　%s</h3><p>%s</p><p class="ev">%s</p></article>' % (i + 1, E(q), E(a), E(ev))
s += '</div><h3>重写后的需求</h3>' + ''.join('<p>%s</p>' % E(x) for x in REWRITE)
s += '<h3>和已有方向的分工</h3>' + table(['方向', '关系', '怎么用'], RELATION)
s += '<h3>① 买家和付费触发点</h3>' + table(['买家', '为什么换桌面', '对交互的期待', '付费触发点', '对应交付'], BUYERS)
s += '<h3>② MVP 交付清单</h3>' + table(['交付', '内容', '验证'], MVP) + '<p><b>不做：</b></p><ul class="px-list">' + ''.join('<li>%s</li>' % E(x) for x in NOT_DO) + '</ul>'
s += '<h3>③ 定价阶梯（建议值）</h3>' + table(['档位', '包含', '价格（建议值）', '说明'], PRICES) + '<p><b>售后边界：</b></p><ul class="px-list">' + ''.join('<li>%s</li>' % E(x) for x in AFTERSALE) + '</ul>'
s += '<h3>④ 7 天验证</h3>' + table(['天', '做什么', '产出'], PLAN7) + '<p class="line ok">%s</p><p class="line stop">%s</p>' % (E(SUCCESS), E(STOPLOSS))
s += '<h3>⑤ 标题、录屏结构、风险</h3><ol>' + ''.join('<li>%s</li>' % E(t) for t in TITLES) + '</ol>' + table(['时段', '画面'], DEMO) + '<ul class="px-list">' + ''.join('<li>%s</li>' % E(x) for x in RISKS5) + '</ul>'
s += '<figure class="inline-img"><img src="%s" alt="AI 生成的示意图：白色桌面上的笔记本和显示器，屏幕是银色与冰青色的壁纸" width="900" height="675" loading="lazy"><figcaption><span class="ai">AI 生成</span> 使用场景示意；商品图请用预览器导出的真实 PNG</figcaption></figure></section>' % IMG['desk']
S.append(s)

S.append('<section id="s2" class="sec"><h2><span class="no">02</span>年薪四档的 AI 思维（推断）</h2>' + table(['档位', 'AI 用法', '评估闭环', '对抗检查', '目标函数'], AI_TIERS) + '<p class="note">四档内容都是推断，用来对照自己现在处在哪种用法。</p></section>')

s = '<section id="s3" class="sec"><h2><span class="no">03</span>GitHub 仓库调研（%d 个，按分排序）</h2>' % len(ranked)
s += '<p class="note">评分：业务适配 40 / 本地远程协同 30 / 运行追踪恢复 20 / 维护许可 10。最新提交时间已换算成上海时间，核验于 2026-12-17。star 数为核验时的 API 返回值。</p>'
rows = []
for x in ranked:
    rows.append(['%d' % x['rank'], '<a href="https://github.com/%s">%s</a>' % (x['fn'], E(x['fn'])), '%d' % x['total'], '<span class="tag">%s</span>' % E(x['tag']), E(x['license']), str(x['stars']), '<span>%s<br><span class="small mono">%s</span></span>' % (sh_time(x['date']), E(x['sha'] or ''))])
s += table(['#', '仓库', '总分', '标签', '许可证', 'star', '最新提交（上海时间）'], rows, 'repo-t')
s += '<h3>Top 3 实测</h3><div class="top3">'
top = {
 'lively-community/lively': '实测受限：%s。模板的 LivelyProperties.json 通过 Lively 官方 JSON Schema；在 Chromium 里按 wiki 的方式逐个调用 livelyPropertyListener，参数全部生效；点击番茄钟区域能开始计时。没有 Windows，没在 Lively 本体里加载。' % res('t2'),
 'bubkoo/html-to-image': '实测通过：%s。v%s 在 Chromium 里导出 3840×2160 用时 %s ms，磨砂模糊保留了下来。但它是把同一个 DOM 等比放大，21:9 和竖屏需要重新排版，所以本站导出用原生 Canvas 按尺寸重画（4K 单张 %s ms，%s KB）。' % (res('t5'), t5.get('htmlToImageVersion', '?'), (t5.get('htmlToImage') or {}).get('ms', '—'), uhd.get('ms', '—'), uhd.get('kb', '—')),
 'felixhageloh/uebersicht': '实测受限：%s。.jsx 模板用 esbuild 编译、react-dom/server 渲染，导出字段齐全，状态机（开始、跨入休息、暂停、重置）全部符合预期。uebersicht 自带的 css 用替身，没有 Mac，没在 Übersicht 里运行。' % res('t3'),
}
for x in ranked[:3]:
    s += '<article class="card"><h4>#%d %s <span class="tag">%s</span></h4><p>%s</p><p><b>可移植机制：</b>%s</p><pre tabindex="0"><code>%s</code></pre></article>' % (x['rank'], E(x['fn']), E(x['tag']), E(top[x['fn']]), E(x['mech']), E('\n'.join(TOP3_CMDS[x['fn']])))
s += '</div><p class="line ok"><b>最值得移植的机制：</b>Lively 的 LivelyProperties.json：一份参数描述，同时驱动设置面板和回调。本站已移植：lib/desk-core.js 里的 PARAMS 既生成预览器控件，又原样导出给 Lively；再配合 Übersicht 的“组件自己声明刷新频率”（本站按内容在每秒和每分钟之间切换）和 Lively 的“被遮挡就暂停”（visibilitychange）。</p>'
s += '<figure class="flow"><img src="diagrams/flow-3branch.svg" alt="三分支流程：正常、超时、人工退回" width="900" height="330"><figcaption>三分支：正常 / 超时 / 人工退回</figcaption></figure>'
s += '<h3>每个仓库的评分图与取舍</h3><div class="cards">'
for x in ranked:
    s += '<article class="card repo"><img src="diagrams/repo-%02d.svg" alt="%s 评分图，总分 %d" width="560" height="250" loading="lazy"><p><b>机制：</b>%s</p><p><b>取舍：</b>%s</p><p class="small mono">最新提交信息：%s</p></article>' % (x['rank'], E(x['fn']), x['total'], E(x['mech']), E(x['use']), E(x['msg'] or ''))
s += '</div><h3>未列入的仓库</h3>' + table(['仓库', '原因'], EXCLUDED_OTHER) + '</section>'
S.append(s)

S.append('<section id="s4" class="sec"><h2><span class="no">04</span>第一性原理 7 问</h2><ol class="fp">' + ''.join('<li><b>%s</b> %s</li>' % (E(q), E(a)) for q, a in FP7) + '</ol><p class="line ok">%s</p></section>' % E(FP_CONCLUSION))

S.append('''<section id="templates" class="sec"><h2><span class="no">05</span>可下载的组件模板</h2><p class="note">都是单文件或小文件夹，右键另存即可。只在本机能验证的部分做了测试，其余标“受限”。</p><div class="cards three">
<article class="card"><h3>网页组件（Lively / 浏览器 / Mac 网址壁纸）</h3><ul><li><a href="templates/web-widget/index.html" download>index.html</a></li><li><a href="templates/web-widget/desk-core.js" download>desk-core.js</a></li><li><a href="templates/web-widget/LivelyProperties.json" download>LivelyProperties.json</a></li><li><a href="templates/web-widget/README.md">安装说明</a></li></ul><p class="small">在线试用：<a href="templates/web-widget/index.html">打开网页组件</a>（点番茄钟开始，双击重置）。Chromium 实测 %s；Lively 本体受限。</p></article>
<article class="card"><h3>Übersicht 组件（macOS）</h3><ul><li><a href="templates/uebersicht/desk27-pomodoro.jsx" download>desk27-pomodoro.jsx</a></li><li><a href="templates/uebersicht/README.md">安装说明</a></li></ul><p class="small">编译与渲染实测 %s；Übersicht 本体受限。</p></article>
<article class="card"><h3>Scriptable 组件（iOS）</h3><ul><li><a href="templates/scriptable/desk27-countdown.js" download>desk27-countdown.js</a></li><li><a href="templates/scriptable/README.md">安装说明</a></li></ul><p class="small">替身 API 实测 %s；iOS 受限。</p></article></div>
<figure class="inline-img small-fig"><img src="%s" alt="AI 生成的示意图：银色液态金属纹理和品红色像素点" width="640" height="640" loading="lazy"><figcaption><span class="ai">AI 生成</span> 质感参考，不进商品包（AI 图的商用授权需你确认）</figcaption></figure></section>''' % (res('t2'), res('t3'), res('t4'), IMG['texture']))

S.append('<section id="s6" class="sec"><h2><span class="no">06</span>100 倍放大分析（只分析，不改代码）</h2>' + table(['放大什么', '会出什么问题', '现在的差距'], X100) + '</section>')
S.append('<section id="s7" class="sec"><h2><span class="no">07</span>20 项风险，对照 HMI 求职主线</h2>' + table(['#', '风险', '程度', '应对', '和 HMI 主线的关系'], [[str(i + 1)] + list(r) for i, r in enumerate(RISKS20)]) + '</section>')
S.append('<section id="s8" class="sec"><h2><span class="no">08</span>20 个思维模型 + 补充</h2><div class="models">' + ''.join('<div class="m"><b>%02d %s</b><span>%s</span></div>' % (i + 1, E(n), E(t)) for i, (n, t) in enumerate(MODELS)) + '</div><h3>补充模型</h3><div class="models">' + ''.join('<div class="m"><b>+ %s</b><span>%s</span></div>' % (E(n), E(t)) for n, t in EXTRA_MODELS) + '</div></section>')
s = '<section id="s9" class="sec"><h2><span class="no">09</span>去 AI 味 5 轮</h2><p class="note">每轮查出一个真实问题并修掉，完整记录见 <a href="iterations/ROUND_LOG.md">iterations/ROUND_LOG.md</a>。</p>'
s += table(['轮', '查出的问题', '改了什么', '复查'], [['R%d %s' % (i + 1, r['name']), r['found'], r['fix'], r['check']] for i, r in enumerate(ROUNDS)]) if ROUNDS else '<p>（生成时尚未完成）</p>'
S.append(s + '</section>')

v = '<section id="verify" class="sec verify"><h2><span class="no">10</span>验证</h2><p class="note">本节只放验证结果。所有测试在本机（Linux 无头 Chromium）运行，结果文件在 trials/。</p>'
vrows = [['t1 核心逻辑（时钟、番茄钟、倒计时、参数夹紧、10 种尺寸布局）', res('t1'), 'trials/t1_result.json'],
        ['t2 Lively 模板：官方 schema + 属性回调 + 刷新策略', res('t2'), 'trials/t2_result.json'],
        ['t3 Übersicht 模板：编译 + 渲染 + 状态机', res('t3'), 'trials/t3_result.json'],
        ['t4 Scriptable 模板：替身 API', res('t4'), 'trials/t4_result.json'],
        ['t5 导出对照：原生 Canvas 6 种分辨率 vs html-to-image', res('t5'), 'trials/t5_result.json'],
        ['t6 页面：预览器交互、导出、axe、390px 不溢出', res('t6'), 'trials/t6_result.json']]
live = rj('trials/t6_live_result.json')
if live: vrows.append(['t6（线上 GitHub Pages）', '%d/%d' % (live['pass'], live['total']), 'trials/t6_live_result.json'])
v += table(['测试', '结果', '文件'], vrows)
if t2.get('metrics'):
    v += '<h3>刷新策略的主线程耗时（本机无头 Chromium，1920×1080）</h3>' + table(['情形', '时长', '重画次数', '主线程耗时'], [[m['label'], '%d 秒' % m['seconds'], str(m['draws']), '%d ms' % m['taskMs']] for m in t2['metrics']])
t6 = T.get('t6') or {}
if t6:
    v += '<h3>可访问性与窄屏</h3>' + table(['检查', '结果'], [['axe 违规（首页，含预览器）', str(t6.get('axeViolations', '—'))], ['390px 宽度横向溢出像素', str(t6.get('overflow390', '—'))], ['测试浏览器', t6.get('ua', '—')[:80]]])
v += '<p class="small">受限项：Lively（Windows）、Übersicht（macOS）、Scriptable（iOS）本体都没有运行；Wallpaper Engine、KWGT 未涉及；没有任何销售数据。</p></section>'
S.append(v)

NAV = [('tool', '预览器'), ('s1', '需求'), ('s2', '四档'), ('s3', '仓库'), ('s4', '七问'), ('templates', '模板'), ('s6', '100×'), ('s7', '风险'), ('s8', '模型'), ('s9', '去 AI 味'), ('verify', '验证')]
page = '''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>%s</title><meta name="description" content="原创 Y2K 铬面桌面组件：预览器、多分辨率导出、Lively / Übersicht / Scriptable 模板与调研报告"><link rel="icon" href="data:,"><link rel="stylesheet" href="styles.css"></head><body>
<a class="skip" href="#tool">跳到预览器</a><nav class="top" aria-label="章节"><a class="logo mono" href="#top">DESK27</a>%s<a href="report.md">报告</a><a href="https://github.com/wulinjun007/%s">仓库</a></nav><main>
%s</main><footer><p>方向 27 · 代码 MIT（见 LICENSE）· 主题图形与套装授权待你确认 · 不含任何第三方 IP</p></footer>
<script src="lib/desk-core.js"></script><script src="app.js"></script></body></html>''' % (E(TITLE), ''.join('<a href="#%s">%s</a>' % (a, b) for a, b in NAV), REPO, '\n'.join(S))
open(P('index.html'), 'w', encoding='utf-8').write(page)

def mt(head, rows): return '| ' + ' | '.join(head) + ' |\n|' + '---|' * len(head) + '\n' + ''.join('| ' + ' | '.join(str(c).replace('|', '／').replace('\n', ' ') for c in r) + ' |\n' for r in rows) + '\n'
R = ['# %s — 完整报告\n\n在线页面：%s\n仓库：https://github.com/wulinjun007/%s\n\n> 全部图形由代码绘制，无 IP；价格与阈值为建议值，判断标推断；时间为上海时间。AI 生成图 3 张，页面上均标注。\n\n' % (TITLE, URL, REPO)]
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
R.append('## 05 网站与模板\n\n- 预览器：首页 #tool（lib/desk-core.js + app.js）\n- 模板：templates/web-widget、templates/uebersicht、templates/scriptable\n- AI 生成图：media/hero-ai.jpg、media/desk-ai.jpg、media/texture-ai.jpg（页面用压缩版，均标注）\n- 生成：python3 _gen_site.py\n\n')
R.append('## 06 100 倍放大\n\n' + mt(['放大什么', '会出什么问题', '现在的差距'], X100))
R.append('## 07 20 项风险\n\n' + mt(['#', '风险', '程度', '应对', 'HMI 主线'], [[i + 1] + list(r) for i, r in enumerate(RISKS20)]))
R.append('## 08 思维模型\n\n' + ''.join('%d. **%s**：%s\n' % (i + 1, n, t) for i, (n, t) in enumerate(MODELS)) + '\n补充：\n\n' + ''.join('- **%s**：%s\n' % (n, t) for n, t in EXTRA_MODELS) + '\n')
R.append('## 09 去 AI 味 5 轮\n\n' + (mt(['轮', '问题', '改动', '复查'], [['R%d %s' % (i + 1, r['name']), r['found'], r['fix'], r['check']] for i, r in enumerate(ROUNDS)]) if ROUNDS else '') + '详见 iterations/ROUND_LOG.md。\n\n')
R.append('## 10 验证\n\n' + mt(['测试', '结果', '文件'], vrows) + ('刷新策略：\n\n' + mt(['情形', '重画', '主线程耗时'], [[m['label'], m['draws'], '%d ms' % m['taskMs']] for m in t2.get('metrics', [])]) if t2 else ''))
R.append('## 需要你确认\n\n- 在 Windows 装 Lively 试一次网页组件；在 Mac 试 Übersicht（我这边都受限）\n- 主题图形与套装的授权条款（代码是 MIT）\n- AI 生成图是否可以用在商品页（目前只做氛围示意）\n- 是否发布、价格是否采用建议值\n')
open(P('report.md'), 'w', encoding='utf-8').write(''.join(R))
print('ok', len(page), 'bytes; repos', len(ranked), 'top3', [x['fn'] for x in ranked[:3]])
