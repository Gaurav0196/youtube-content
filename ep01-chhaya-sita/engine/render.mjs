// Renders the episode to frames / video using headless Chromium + ffmpeg.
//   node render.mjs info                     -> print duration + scene timings, write subtitles
//   node render.mjs stills 3,12.5,40 [out]   -> PNG stills at those times (seconds)
//   node render.mjs sheet [out.png]          -> contact sheet, one frame from the middle of each scene
//   node render.mjs video [out.webm] [workers]
// Env: CHROME, FFMPEG, PW_CORE override the binary / module paths.
import { spawn } from 'child_process';
import fs from 'fs';
import path from 'path';
import { fileURLToPath, pathToFileURL } from 'url';

const here = path.dirname(fileURLToPath(import.meta.url));
// PAGE=<path to an episode's index.html> renders that page instead; outputs go next to it.
const PAGE = process.env.PAGE ? path.resolve(process.env.PAGE) : path.join(here, 'index.html');
const root = process.env.PAGE ? path.dirname(PAGE) : path.resolve(here, '..');
const PW = process.env.PW_CORE || '/inner_container/opt/toolchains/.nvm/versions/node/v24.24.0/lib/node_modules/@playwright/mcp/node_modules/playwright-core/index.mjs';
const CHROME = process.env.CHROME || '/inner_container/opt/playwright/chromium_headless_shell-1232/chrome-headless-shell-linux64/chrome-headless-shell';
const FFMPEG = process.env.FFMPEG || '/inner_container/opt/playwright/ffmpeg-1011/ffmpeg-linux';
let chromium;
try { ({ chromium } = await import(pathToFileURL(PW).href)); } catch { ({ chromium } = await import('playwright-core')); }

async function openPage(browser) {
  const page = await browser.newPage({ viewport: { width: 1280, height: 1280 } });
  page.on('pageerror', (e) => console.error('PAGE ERROR', e));
  await page.goto(pathToFileURL(PAGE).href);
  await page.waitForFunction('window.IA && IA.ready === true');
  return page;
}
const launch = () => chromium.launch({ executablePath: fs.existsSync(CHROME) ? CHROME : undefined, args: ['--no-sandbox', '--disable-gpu'] });
const fmt = (s) => { const h = Math.floor(s / 3600), m = Math.floor(s / 60) % 60, x = s % 60; return `${String(h).padStart(2, '0')}:${String(m).padStart(2, '0')}:${x.toFixed(3).padStart(6, '0').replace('.', ',')}`; };

const [mode = 'info', a1, a2] = process.argv.slice(2);
const browser = await launch();
const page = await openPage(browser);
const info = await page.evaluate(() => ({ total: IA.total, frames: IA.frames, fps: IA.FPS, scenes: IA.scenes.map((s) => ({ id: s.id, start: s.start, dur: s.dur, text: s.text || '', chapter: s.chapter || '' })) }));

if (mode === 'info') {
  console.log(`duration ${info.total.toFixed(1)}s (${(info.total / 60).toFixed(2)} min), ${info.frames} frames`);
  let srt = '', n = 1, chapters = '';
  for (const s of info.scenes) {
    console.log(`${s.start.toFixed(1).padStart(7)}s  ${s.dur.toFixed(1).padStart(5)}s  ${s.id}`);
    if (s.chapter) chapters += `${Math.floor(s.start / 60)}:${String(Math.floor(s.start % 60)).padStart(2, '0')} ${s.chapter}\n`;
    // split narration into subtitle cues by sentence, timed by word count
    const sent = s.text.split(/(?<=[।?!])\s+/).filter(Boolean);
    const words = sent.map((x) => x.split(/\s+/).length), tot = words.reduce((a, b) => a + b, 0) || 1;
    let t = s.start + 0.4; const span = s.dur - 1.2;
    sent.forEach((x, i) => { const d = (words[i] / tot) * span; srt += `${n++}\n${fmt(t)} --> ${fmt(t + d)}\n${x}\n\n`; t += d; });
  }
  fs.writeFileSync(path.join(root, 'subtitles_hi.srt'), srt);
  fs.writeFileSync(path.join(root, 'chapters.txt'), chapters);
  fs.writeFileSync(path.join(root, 'timings.json'), JSON.stringify(info.scenes.map(({ text, ...r }) => r), null, 1));
  console.log('wrote subtitles_hi.srt, chapters.txt, timings.json');
} else if (mode === 'stills') {
  const out = a2 || path.join(root, 'stills'); fs.mkdirSync(out, { recursive: true });
  for (const t of a1.split(',').map(Number)) {
    const d = await page.evaluate((t) => IA.grab(t, 'image/png'), t);
    fs.writeFileSync(path.join(out, `t${String(t).padStart(6, '0')}.png`), Buffer.from(d.split(',')[1], 'base64'));
  }
  console.log('stills ->', out);
} else if (mode === 'sheet') {
  const times = info.scenes.map((s) => s.start + s.dur * 0.6);
  const d = await page.evaluate((times) => IA.sheet(times), times);
  const out = a1 || path.join(root, 'contact_sheet.jpg');
  fs.writeFileSync(out, Buffer.from(d.split(',')[1], 'base64')); console.log('sheet ->', out);
} else if (mode === 'thumb') {
  const d = await page.evaluate(() => IA.thumbnail());
  const out = a1 || path.join(root, 'thumbnail.png');
  fs.writeFileSync(out, Buffer.from(d.split(',')[1], 'base64')); console.log('thumb ->', out);
} else if (mode === 'video') {
  const out = a1 || path.join(root, 'video.webm');
  const workers = Number(a2 || 6);
  const dir = path.join(root, '.frames'); fs.mkdirSync(dir, { recursive: true });
  const N = info.frames, per = Math.ceil(N / workers);
  const t0 = Date.now(); let done = 0;
  const work = async (w) => {
    const pg = w === 0 ? page : await openPage(browser);
    for (let f = w * per; f < Math.min(N, (w + 1) * per); f++) {
      const fp = path.join(dir, `f${String(f).padStart(6, '0')}.jpg`);
      if (fs.existsSync(fp)) { done++; continue; }
      const d = await pg.evaluate((f) => IA.grab(f / IA.FPS, 'image/jpeg', 0.93), f);
      fs.writeFileSync(fp + '.tmp', Buffer.from(d.split(',')[1], 'base64')); fs.renameSync(fp + '.tmp', fp);
      if (++done % 300 === 0) console.log(`${done}/${N} frames, ${((Date.now() - t0) / done).toFixed(0)} ms/frame`);
    }
  };
  await Promise.all([...Array(workers).keys()].map(work));
  console.log('encoding…');
  const ff = spawn(FFMPEG, ['-y', '-f', 'image2pipe', '-framerate', String(info.fps), '-c:v', 'mjpeg', '-i', 'pipe:0',
    '-c:v', 'libvpx', '-b:v', '14M', '-maxrate', '20M', '-bufsize', '28M', '-qmin', '2', '-qmax', '30', '-deadline', 'good', '-cpu-used', '2', '-threads', '8', '-auto-alt-ref', '1', '-lag-in-frames', '16', out], { stdio: ['pipe', 'ignore', 'inherit'] });
  for (let f = 0; f < N; f++) {
    const buf = fs.readFileSync(path.join(dir, `f${String(f).padStart(6, '0')}.jpg`));
    if (!ff.stdin.write(buf)) await new Promise((r) => ff.stdin.once('drain', r));
  }
  ff.stdin.end(); await new Promise((r) => ff.on('close', r));
  console.log('video ->', out, ((Date.now() - t0) / 60000).toFixed(1), 'min');
}
await browser.close();
