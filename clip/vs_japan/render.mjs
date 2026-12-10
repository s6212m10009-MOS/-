// เรนเดอร์คลิป ไทย vs ญี่ปุ่น: เปิด web/index.html ใน Edge แบบ headless แล้วดึงทีละเฟรมส่งเข้า ffmpeg
// ใช้:  node render.mjs                -> out/vs_japan.mp4 (เต็มคลิป)
//       node render.mjs --stills 1,8,15 -> out/still_XX.jpg (ภาพตัวอย่างบางวินาที)
//       node render.mjs --fps 15 --out out/draft.mp4  (ร่างเร็ว)
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { spawn } from 'node:child_process';
import puppeteer from 'puppeteer-core';
import { fileURLToPath } from 'node:url';

const ROOT = path.dirname(fileURLToPath(import.meta.url));
const arg = (k, d) => { const i = process.argv.indexOf('--' + k); return i > 0 ? process.argv[i + 1] : d; };
const FPS = +arg('fps', 30);
const OUT = path.join(ROOT, arg('out', 'out/vs_japan.mp4'));
const STILLS = arg('stills', null);
fs.mkdirSync(path.join(ROOT, 'out'), { recursive: true });

const types = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.jpg': 'image/jpeg', '.ttf': 'font/ttf' };
const server = http.createServer((req, res) => {
  const u = decodeURIComponent(req.url.split('?')[0]);
  const f = u === '/timeline.json' ? path.join(ROOT, 'timeline.json') : path.join(ROOT, 'web', u === '/' ? 'index.html' : u);
  fs.readFile(f, (e, d) => {
    if (e) { res.writeHead(404); return res.end(); }
    res.writeHead(200, { 'Content-Type': types[path.extname(f)] || 'application/octet-stream' }); res.end(d);
  });
}).listen(0, '127.0.0.1');
await new Promise(r => server.once('listening', r));
const url = `http://127.0.0.1:${server.address().port}/`;

const browser = await puppeteer.launch({
  executablePath: process.env.BROWSER || 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',
  headless: true,
  args: [...(process.env.BROWSER ? ['--no-sandbox','--use-angle=swiftshader','--use-gl=angle','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'] : ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist', '--enable-unsafe-swiftshader'])],
});
const page = await browser.newPage();
page.on('console', m => console.log('[page]', m.text()));
page.on('pageerror', e => console.log('[page error]', e.message));
await page.setViewport({ width: 1080, height: 1920 });
await page.goto(url);
await page.waitForFunction('window.READY === true', { timeout: 120000 });
console.log('GPU:', await page.evaluate(() => {
  const g = document.createElement('canvas').getContext('webgl2'); const e = g.getExtension('WEBGL_debug_renderer_info');
  return e ? g.getParameter(e.UNMASKED_RENDERER_WEBGL) : 'unknown';
}));
const T = await page.evaluate('window.TOTAL');
const grab = async t => Buffer.from((await page.evaluate(t => window.renderAt(t), t)).split(',')[1], 'base64');

if (STILLS) {
  for (const s of STILLS.split(',').map(Number)) {
    fs.writeFileSync(path.join(ROOT, `out/still_${String(s).padStart(4, '0')}.jpg`), await grab(s));
    console.log('still', s, JSON.stringify(await page.evaluate('window.DBG()')));
  }
} else {
  const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-c:v', 'mjpeg', '-framerate', String(FPS), '-i', '-',
    '-i', path.join(ROOT, 'audio/mix.wav'), '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p',
    '-r', '30', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT], { stdio: ['pipe', 'inherit', 'inherit'] });
  const n = Math.ceil(T * FPS); const t0 = Date.now();
  for (let i = 0; i < n; i++) {
    const buf = await grab(i / FPS);
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    if (i % 60 === 0) console.log(`frame ${i}/${n}  ${((Date.now() - t0) / 1000).toFixed(0)}s`);
  }
  ff.stdin.end(); await new Promise(r => ff.on('close', r));
  console.log('done ->', OUT);
}
await browser.close(); server.close();
