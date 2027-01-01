// Sets each scene's `dur` in scenes.js from its narration clip, and writes narration/plan.json.
const fs = require('fs'), { execFileSync } = require('child_process'), path = require('path');
const FF = path.join(__dirname, '../../tools/ffmpeg'), LEAD = 0.4, TAIL = 0.8;
const scenes = JSON.parse(fs.readFileSync(__dirname + '/scenes.json'));
const len = (f) => { let o = ''; try { execFileSync(FF, ['-i', f], { stdio: 'pipe' }); } catch (e) { o = String(e.stderr); }
  const m = o.match(/Duration: (\d+):(\d+):([\d.]+)/); return +m[1] * 3600 + +m[2] * 60 + +m[3]; };
let src = fs.readFileSync(__dirname + '/../scenes.js', 'utf8'), t = 0; const plan = [];
for (const s of scenes) {
  const a = len(path.join(__dirname, s.id + '.mp3'));
  const dur = +Math.max(s.min || 5, LEAD + a + TAIL).toFixed(2);
  const re = new RegExp(`(id: '${s.id}',)(?: dur: [\\d.]+,)?`);
  if (!re.test(src)) throw new Error('no scene ' + s.id);
  src = src.replace(re, `$1 dur: ${dur},`);
  plan.push({ id: s.id, start: +t.toFixed(3), dur, audio: a, voiceAt: +(t + LEAD).toFixed(3) }); t += dur;
}
fs.writeFileSync(__dirname + '/../scenes.js', src);
fs.writeFileSync(__dirname + '/plan.json', JSON.stringify(plan, null, 1));
console.log('total', t.toFixed(2), 's');
