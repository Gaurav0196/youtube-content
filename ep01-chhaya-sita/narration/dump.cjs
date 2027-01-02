global.window = global; global.IA = { W: 1920, H: 1080, C: {} };
require('../scenes.js');
const out = IA.EPISODE.map(s => ({ id: s.id, text: s.text || '', min: s.min || null, dur: s.dur || null }));
require('fs').writeFileSync(__dirname + '/scenes.json', JSON.stringify(out, null, 1));
out.forEach((s, i) => console.log(i + 1, s.id, s.min, s.dur, s.text.split(/\s+/).length, 'words'));
