// common.mjs — 测试共用：本机 Chromium（Playwright 自带）+ 只绑 127.0.0.1 的静态服务器
import { chromium } from 'playwright-core'; import os from 'node:os'; import path from 'node:path'; import fs from 'node:fs';
export const CHROME = [process.env.CHROME_PATH, path.join(os.homedir(), '.cache/ms-playwright/chromium-1259/chrome-linux64/chrome'), path.join(os.homedir(), 'Library/Caches/ms-playwright/chromium-1259/chrome-mac-arm64/Google Chrome for Testing.app/Contents/MacOS/Google Chrome for Testing'), '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'].filter(Boolean).find(p => fs.existsSync(p));
export async function launch() { return chromium.launch({ ...(CHROME ? { executablePath: CHROME } : {}), args: ['--no-sandbox'] }); }
export { serve } from './serve.mjs';
