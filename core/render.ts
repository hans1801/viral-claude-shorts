#!/usr/bin/env node
// Pipeline steps 5 + 6: full render with the style's framework, mix with the voice and the music, review.
//   usage: node core/render.ts videos/<topic> [--no-music] [--music -16]
//   -> videos/<topic>/final.mp4 and videos/<topic>/report.md
//   Styles with a slow final (roblox-style) are reviewed in drafts first:
//     --draft     low quality, with its audio -> videos/<topic>/draft.mp4
//     --approved  the final, only after the user approved the draft
import { spawnSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { load, ROOT } from './style.ts';

const argv = process.argv.slice(2);
const noMusic = argv.includes('--no-music');
const mi = argv.indexOf('--music');
if (!argv[0] || argv[0].startsWith('--')) { console.error('usage: node core/render.ts videos/<topic>'); process.exit(2); }
const { v, E, A } = await load(argv[0]);
const musicDb = mi >= 0 ? argv[mi + 1] : E.style === 'roblox-style' ? '-6' : '-16';   // in the stories of roblox-style the tune is heard between the words
const draft = argv.includes('--draft');
if (draft && !A.draft) { console.error(`the style "${E.style}" has no drafts: watch it with node core/preview.ts ${argv[0]}`); process.exit(2); }
if (A.draft && !draft && !argv.includes('--approved')) { console.error(`the style "${E.style}" is reviewed in drafts first: node core/render.ts ${argv[0]} --draft\nWhen the user approves the draft, run this again with --approved.`); process.exit(2); }
const t0 = Date.now();
const node = (script: string, ...a: string[]) => { const r = spawnSync(process.execPath, [path.join(ROOT, 'core', script), ...a], { stdio: 'inherit' }); if (r.status !== 0) process.exit(r.status || 1); };
console.log(`== ${path.basename(v)}: style ${E.style} (${A.engine})`);
A.build(v);
const silent = await (draft ? A.draft!(v) : A.video(v));
if (draft && !['wav', 'mp3', 'm4a'].some((x) => fs.existsSync(path.join(v, `audio.${x}`)))) {   // an example without its voice
  fs.copyFileSync(silent, path.join(v, 'draft.mp4')); console.log(`draft without sound: ${path.join(argv[0], 'draft.mp4')}`); process.exit(0);
}
// music: yours (own-music.wav/.mp3) if you added it; otherwise the one synthesized from the scenes
if (noMusic) fs.rmSync(path.join(v, 'music.wav'), { force: true });
else if (!['wav', 'mp3', 'm4a'].some((x) => fs.existsSync(path.join(v, `own-music.${x}`)))) node('music.ts', v);
node('mix.ts', v, silent, '--music', musicDb, ...(draft ? ['--out', 'draft.mp4'] : []));
console.log(`render: ${((Date.now() - t0) / 1000).toFixed(0)} s`);
if (!draft) node('review.ts', v);
