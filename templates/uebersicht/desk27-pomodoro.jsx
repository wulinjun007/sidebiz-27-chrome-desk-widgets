// desk27-pomodoro.jsx — Übersicht 组件模板（macOS）。放进 Übersicht 的 widgets 文件夹即可。
// 写法按 Übersicht README：command / refreshFrequency / initialState / updateState / render / className。
// 不执行任何 shell 命令：command 是函数，只派发一个时间事件。点击按钮需要在 Übersicht 里设置 interaction shortcut 并授予辅助功能权限（README 原文要求）。
import { css } from "uebersicht";

export const FOCUS_MIN = 25;
export const BREAK_MIN = 5;
export const refreshFrequency = 1000;
export const command = (dispatch) => dispatch({ type: "TICK", now: Date.now() });
export const initialState = { phase: "focus", running: false, remainingMs: FOCUS_MIN * 60000, cycles: 0, last: null, now: null };

export const updateState = (event, s) => {
  if (event.type === "TICK") {
    const dt = s.last && s.running ? event.now - s.last : 0;
    let next = { ...s, now: event.now, last: event.now, remainingMs: s.remainingMs - dt };
    while (next.remainingMs <= 0) {
      if (next.phase === "focus") next = { ...next, phase: "break", cycles: next.cycles + 1, remainingMs: next.remainingMs + BREAK_MIN * 60000 };
      else next = { ...next, phase: "focus", remainingMs: next.remainingMs + FOCUS_MIN * 60000 };
    }
    return next;
  }
  if (event.type === "TOGGLE") return { ...s, running: !s.running, last: event.now };
  if (event.type === "RESET") return { ...initialState, now: s.now };
  return s;
};

const pad = (n) => String(n).padStart(2, "0");
export const label = (ms) => { const t = Math.max(0, Math.ceil(ms / 1000)); return pad(Math.floor(t / 60)) + ":" + pad(t % 60); };

export const className = { top: 40, left: 40, fontFamily: "ui-monospace, Menlo, monospace" };
const card = css`
  width: 260px; padding: 20px 22px; border-radius: 22px; color: #1d2427;
  background: rgba(255,255,255,.46); backdrop-filter: blur(18px) saturate(1.3);
  border: 1px solid rgba(255,255,255,.9); box-shadow: 0 14px 40px rgba(60,72,80,.2);
`;
const big = css`font-size: 56px; font-weight: 600; letter-spacing: 1px; margin: 6px 0 10px;`;
const dot = css`display:inline-block;width:10px;height:10px;background:#ff2bd6;margin-right:8px;`;
const btn = css`font: inherit; padding: 6px 14px; margin-right: 8px; border-radius: 10px; border: 1px solid #00b8c8; background: rgba(255,255,255,.6); color: #06363d;`;

export const render = (s, dispatch) => {
  const now = new Date(s.now || Date.now());
  return (
    <div className={card}>
      <div><span className={dot} />{pad(now.getHours())}:{pad(now.getMinutes())} · {s.phase === "focus" ? "专注" : "休息"} 第 {s.cycles + 1} 轮</div>
      <div className={big}>{label(s.remainingMs)}</div>
      <button className={btn} onClick={() => dispatch({ type: "TOGGLE", now: Date.now() })}>{s.running ? "暂停" : "开始"}</button>
      <button className={btn} onClick={() => dispatch({ type: "RESET" })}>重置</button>
    </div>
  );
};
