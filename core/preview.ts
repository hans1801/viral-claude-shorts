#!/usr/bin/env node
// Live preview: builds the video's project and makes sure the style's preview server is running.
//   usage: node core/preview.ts videos/<topic> [--stop]
//   If the server is already open (from the setup or an earlier chat) it reuses it: the page reloads by itself with this video.
//   If not, it starts it in the background and opens the browser. It stays open after the chat ends and always shows
//   the last video built (storyboard, render or this command). --stop closes it.
//   Styles reviewed in drafts (roblox-style) have no server: it opens the draft, or the final if it's newer, in the computer's player.
//   Each draft shown is kept as drafts/draft-<n>.mp4, so a player that still has the last one open doesn't get in the way.
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { load } from './style.ts';

const argv = process.argv.slice(2);
if (!argv[0] || argv[0].startsWith('--')) { console.error('usage: node core/preview.ts videos/<topic> [--stop]'); process.exit(2); }
const { v, E, A } = await load(argv[0]);
if (A.draft) {
  if (argv.includes('--stop')) { console.log('nothing to close: this style opens the video in your player'); process.exit(0); }
  const time = (f: string) => fs.existsSync(f) ? fs.statSync(f).mtimeMs : 0;
  const draft = path.join(v, 'draft.mp4'), final = path.join(v, 'final.mp4');
  if (!time(draft) && !time(final)) { console.error(`there is no draft yet: node core/render.ts ${argv[0]} --draft`); process.exit(1); }
  let file = final;
  if (time(draft) > time(final)) {
    const dir = path.join(v, 'drafts'); fs.mkdirSync(dir, { recursive: true });
    const n = Math.max(0, ...fs.readdirSync(dir).map((f) => Number(/^draft-(\d+)\.mp4$/.exec(f)?.[1] ?? 0)));
    file = path.join(dir, `draft-${n}.mp4`);
    if (time(file) < time(draft)) { file = path.join(dir, `draft-${n + 1}.mp4`); fs.copyFileSync(draft, file); }   // a new one since the last time
  }
  const [cmd, args] = process.platform === 'darwin' ? ['open', [file]] : process.platform === 'win32' ? ['explorer.exe', [file]] : ['xdg-open', [file]];
  if (!process.env.NO_OPEN) await new Promise<void>((ok) => { const p = spawn(cmd, args, { detached: true, stdio: 'ignore' }); p.on('spawn', () => { p.unref(); ok(); }).on('error', () => { console.log('it could not be opened by itself: open the file by hand'); ok(); }); });
  console.log(`video to watch: ${file}`);
  process.exit(0);
}
if (!A.preview || !A.stopPreview) { console.error(`the style "${E.style}" has no live preview`); process.exit(1); }
if (argv.includes('--stop')) { A.stopPreview(); console.log('preview closed'); process.exit(0); }
const p = await A.preview(v);
console.log(`preview ${p.started ? 'opened' : 'already open, reloaded with this video'}: ${p.url}`);
if (p.note) console.log('note: ' + p.note);
console.log('it stays open in the background (even if you close the chat); close it with: node core/preview.ts ' + argv[0] + ' --stop');
