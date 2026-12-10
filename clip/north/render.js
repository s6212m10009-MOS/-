// เรนเดอร์คลิปภาคเหนือเป็นวิดีโอ (Chromium ของ Playwright + ffmpeg)
// ใช้: ในโฟลเดอร์ clip/north เปิด  python3 -m http.server 8765  แล้ว  node render.js [fps=30] [out=out/north.mp4]
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs');
const FPS = +(process.argv[2] || 30), OUT = process.argv[3] || 'out/north.mp4';
const TOTAL = JSON.parse(fs.readFileSync(__dirname + '/timeline.json', 'utf8')).total;
fs.mkdirSync(require('path').dirname(OUT), { recursive: true });
(async () => {
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  p.on('pageerror', e => console.log('PAGEERR', e.message));
  await p.goto('http://localhost:8765/web/index.html');
  await p.waitForFunction('window.READY', null, { timeout: 180000 });
  const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-c:v', 'mjpeg', '-framerate', String(FPS), '-i', '-',
    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20', '-preset', 'medium', OUT], { stdio: ['pipe', 'inherit', 'inherit'] });
  const el = await p.$('#out'), n = Math.round(TOTAL * FPS);
  for (let i = 0; i < n; i++) {
    await p.evaluate(t => window.renderAt(t), i / FPS);
    const buf = await el.screenshot({ type: 'jpeg', quality: 90 });
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    if (i % 60 === 0) console.log(`frame ${i}/${n}`);
  }
  ff.stdin.end(); await new Promise(r => ff.on('close', r)); await b.close();
  // ใส่เสียง (พากย์ + SFX) ถ้ามี audio/mix.wav
  const mix = __dirname + '/audio/mix.wav';
  if (fs.existsSync(mix)) {
    const fin = OUT.replace(/\.mp4$/, '_av.mp4');
    require('child_process').execFileSync('ffmpeg', ['-v', 'error', '-y', '-i', OUT, '-i', mix, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', fin]);
    console.log('done', fin);
  } else console.log('done', OUT);
})();
