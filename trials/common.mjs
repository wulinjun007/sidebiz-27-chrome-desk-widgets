// common.mjs — 测试共用：本机 Chromium（Playwright 自带）+ 只绑 127.0.0.1 的静态服务器
import { chromium } from 'playwright-core'; import os from 'node:os'; import path from 'node:path';
export const CHROME = path.join(os.homedir(), '.cache/ms-playwright/chromium-1259/chrome-linux64/chrome');
export async function launch() { return chromium.launch({ executablePath: CHROME, args: ['--no-sandbox'] }); }
export { serve } from './serve.mjs';
