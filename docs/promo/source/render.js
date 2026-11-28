#!/usr/bin/env node
/**
 * render.js — 把 index.html 的确定性时间轴逐帧渲染成 PNG 序列。
 *
 * 关键点：页面暴露 window.render(t)，纯函数、不依赖真实时钟，
 * 所以任意一帧都能独立重放——这是「片子可重跑」的前提。
 *
 * 用法:
 *   node tools/render.js --out out/frames --fps 30 --dur 30
 *   CHROME=/path/to/chrome node tools/render.js
 */
const fs = require('fs');
const path = require('path');
const puppeteer = require(process.env.PPT || '/tmp/node_modules/puppeteer-core');

const args = process.argv.slice(2);
const get = (k, d) => {
  const i = args.indexOf('--' + k);
  return i >= 0 ? args[i + 1] : d;
};

const OUT = path.resolve(get('out', 'out/frames'));
const FPS = parseInt(get('fps', '30'), 10);
const DUR = parseFloat(get('dur', '30'));
const W = parseInt(get('width', '1920'), 10);
const H = parseInt(get('height', '1080'), 10);
const CHROME = process.env.CHROME ||
  '/root/.cache/puppeteer/chrome/linux-155.0.8059.39/chrome-linux64/chrome';
const PAGE = path.resolve(__dirname, '..', 'index.html');

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const total = Math.round(FPS * DUR);
  const t0 = Date.now();

  const browser = await puppeteer.launch({
    executablePath: CHROME,
    headless: 'new',
    args: ['--no-sandbox', '--disable-gpu', '--hide-scrollbars',
           '--font-render-hinting=none', `--window-size=${W},${H}`],
  });
  const page = await browser.newPage();
  await page.setViewport({ width: W, height: H, deviceScaleFactor: 1 });
  await page.goto('file://' + PAGE, { waitUntil: 'networkidle0' });
  await page.evaluate(() => document.fonts.ready);

  for (let i = 0; i < total; i++) {
    const t = i / FPS;
    await page.evaluate((tt) => window.render(tt), t);
    const file = path.join(OUT, String(i).padStart(4, '0') + '.png');
    await page.screenshot({ path: file, type: 'png', optimizeForSpeed: true });
    if (i % 60 === 0) {
      const el = ((Date.now() - t0) / 1000).toFixed(1);
      process.stdout.write(`\r  ${i}/${total}  帧  ${el}s`);
    }
  }
  await browser.close();
  const secs = ((Date.now() - t0) / 1000).toFixed(1);
  console.log(`\r[+] ${total} 帧 → ${OUT}  用时 ${secs}s`);
})().catch((e) => {
  console.error('[!] 渲染失败:', e.message);
  process.exit(1);
});
