// Places each scene's clip at its start + lead, writes narration.m4a and sentence-timed subtitles_hi.srt.
const fs = require('fs'), { execFileSync } = require('child_process'), path = require('path');
const FF = path.join(__dirname, '../../tools/ffmpeg'), plan = require('./plan.json');
const total = plan.at(-1).start + plan.at(-1).dur;
const args = ['-v', 'error', '-y'], f = [];
plan.forEach((p, i) => { args.push('-i', path.join(__dirname, p.id + '.mp3')); const ms = Math.round(p.voiceAt * 1000); f.push(`[${i}:a]aresample=48000,adelay=${ms}:all=1[a${i}]`); });
f.push(plan.map((_, i) => `[a${i}]`).join('') + `amix=inputs=${plan.length}:normalize=0,apad,atrim=0:${total.toFixed(3)},loudnorm=I=-16:TP=-1.5:LRA=11[out]`);
args.push('-filter_complex', f.join(';'), '-map', '[out]', '-ar', '48000', '-c:a', 'aac', '-b:a', '192k', path.join(__dirname, 'narration.m4a'));
execFileSync(FF, args, { stdio: 'inherit' });
const fmt = (s) => { const ms = Math.round(s * 1000), h = Math.floor(ms / 3600000), m = Math.floor(ms / 60000) % 60, x = Math.floor(ms / 1000) % 60;
  return `${String(h).padStart(2, '0')}:${String(m).padStart(2, '0')}:${String(x).padStart(2, '0')},${String(ms % 1000).padStart(3, '0')}`; };
const cues = [];
for (const p of plan) for (const w of require(`./${p.id}.words.json`)) cues.push([p.voiceAt + w.o, p.voiceAt + w.o + w.d + 0.25, w.w]);
cues.forEach((c, i) => { if (cues[i + 1]) c[1] = Math.min(c[1], cues[i + 1][0] - 0.05); });
let srt = '', n = 1;
for (const [a, b, x] of cues) srt += `${n++}\n${fmt(a)} --> ${fmt(b)}\n${x}\n\n`;
fs.writeFileSync(path.join(__dirname, '../subtitles_hi.srt'), srt);
console.log('narration.m4a', total.toFixed(2), 's;', n - 1, 'cues');
