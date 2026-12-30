// write the on-screen subtitle cues (same timing rule as subs() in web/ui.js) to an .srt file
const fs = require('fs');
global.window = {}; eval(fs.readFileSync(__dirname + '/web/vo_data.js', 'utf8'));
const cues = window.VO.cues;
const ts = s => { const ms = Math.round(s * 1000); const h = Math.floor(ms / 3600000), m = Math.floor(ms / 60000) % 60, sec = Math.floor(ms / 1000) % 60, r = ms % 1000;
  return `${String(h).padStart(2, '0')}:${String(m).padStart(2, '0')}:${String(sec).padStart(2, '0')},${String(r).padStart(3, '0')}`; };
let prevEnd = 0;
const out = cues.map((c, i) => { const nx = cues[i + 1]; const end = Math.min(c.t1 + 0.22, nx ? nx.t0 : 1e9);
  const start = Math.max(0, c.t0 - 0.02, prevEnd); prevEnd = end;   // the earlier cue stays on screen until the next one starts
  return `${i + 1}\n${ts(start)} --> ${ts(end)}\n${c.text.replace(/[{}]/g, '')}\n`; }).join('\n');
fs.writeFileSync(process.argv[2], out);
console.log(cues.length + ' cues -> ' + process.argv[2]);
