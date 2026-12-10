// Blocks: block people in a 3D town, drawn by Blender in the background (its window never opens). Same interface as every other style:
//   build(video): checks the video's Python files    frames(video, times, dir): one PNG per time (storyboard)
//   video(video): the silent MP4 in 1080x1920        draft(video): the same in 540x960, to review before the final
//   preview(video): a local page with the draft, the storyboard and the numbered scenes (server.ts)
// Every scene is rendered on its own and kept in videos/<topic>/render/<draft|final>/ under a fingerprint of what it depends on
// (its function, the pieces of the world it uses, its words and the engine), so a change only renders the scenes it touches.
import { spawn, spawnSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import type { Adapter, Plan, Scene, Words } from '../../core/types.ts';

const HERE = import.meta.dirname, ENGINE = path.join(HERE, 'engine'), PROJ = path.join(HERE, 'project'), PORT = 3005;
const FONT = path.join(HERE, 'fonts', 'LilitaOne-Regular.ttf');
const QUALITY = { draft: { width: 540, height: 960, samples: 8 }, final: { width: 1080, height: 1920, samples: 32 }, still: { width: 1080, height: 1920, samples: 12 } };
type Quality = keyof typeof QUALITY;
const sha = (s: string) => createHash('sha1').update(s).digest('hex').slice(0, 12);
const read = (f: string) => fs.existsSync(f) ? fs.readFileSync(f, 'utf8') : '';

// Blender: BLENDER (its full path) if it's set, then the usual places of each system, then the PATH
let blenderPath: string | undefined;
function blender(): string {
  if (blenderPath) return blenderPath;
  const win = [process.env.ProgramFiles, process.env.LOCALAPPDATA && path.join(process.env.LOCALAPPDATA, 'Programs')].flatMap((b) => {
    const d = b && path.join(b, 'Blender Foundation');
    return d && fs.existsSync(d) ? fs.readdirSync(d).sort((x, y) => y.localeCompare(x, 'en', { numeric: true })).map((x) => path.join(d, x, 'blender.exe')) : [];
  });
  const found = [process.env.BLENDER, '/Applications/Blender.app/Contents/MacOS/Blender', path.join(os.homedir(), 'Applications/Blender.app/Contents/MacOS/Blender'), ...win, '/snap/bin/blender']
    .find((f) => f && fs.existsSync(f)) ?? 'blender';
  const v = /Blender (\d+)\.(\d+)/.exec(spawnSync(found, ['--version'], { encoding: 'utf8' }).stdout || '');
  if (!v) throw new Error('Blender is not installed (or not found). Install it (styles/blocks/INSTALL.md) or set BLENDER to its full path.');
  if (+v[1] * 100 + +v[2] < 402) throw new Error(`Blender ${v[1]}.${v[2]} is too old: this style needs 4.2 or later`);
  return (blenderPath = found);
}

// ---- what each scene depends on. A Python file is cut into its top-level pieces; a scene uses its own @scene piece, plus every
// piece whose name (or quoted name, as in @prop('dog')) appears in what it already uses. Loose statements count for every scene.
interface Piece { text: string; names: string[]; scene?: string }
function pieces(code: string): Piece[] {
  const out: string[][] = []; let open = false;   // open: after a decorator, the def that follows belongs to it
  for (const l of code.split(/\r?\n/)) {
    if (/^[^\s#)\]}'"]/.test(l) && !open) out.push([l]); else if (out.length) out[out.length - 1].push(l); else out.push([l]);
    if (/^@/.test(l)) open = true; else if (/^(def|class)\b/.test(l)) open = false;
  }
  return out.map((ls) => {
    const text = ls.filter((l) => !/^\s*(#.*)?$/.test(l)).join('\n');
    const scene = /^@scene\(\s*['"]([^'"]+)/m.exec(text)?.[1];
    const names = [/^(?:def|class)\s+(\w+)/m.exec(text)?.[1], /^@(?:prop|place|extra)\(\s*['"]([^'"]+)/m.exec(text)?.[1], /^character\(\s*['"]([^'"]+)/.exec(text)?.[1], /^(\w+)\s*=/.exec(text)?.[1]].filter((x) => x !== undefined);
    return { text, names, scene };
  });
}
function uses(all: Piece[], id: string): string {
  const inn = new Set(all.filter((p) => p.scene === id || (!p.scene && !p.names.length)));
  for (let grew = true; grew;) {
    grew = false;
    const words = new Set([...inn].flatMap((p) => p.text.match(/[\p{L}\p{N}_]+/gu) || [])), text = [...inn].map((p) => p.text).join('\n');
    for (const p of all) if (!inn.has(p) && !p.scene && p.names.some((n) => words.has(n) || text.includes(`'${n}'`) || text.includes(`"${n}"`))) { inn.add(p); grew = true; }
  }
  return all.filter((p) => inn.has(p)).map((p) => p.text).join('\n');
}

interface Job { id: string; f0: number; n: number; t1: number; keys: { id: string; t: number }[]; words: Words['words']; strong: string[] }
function plan(v: string) {
  const E: Plan = JSON.parse(fs.readFileSync(path.join(v, 'scenes.json'), 'utf8')), fps = E.fps || 24;
  const words: Words['words'] = fs.existsSync(path.join(v, 'words.json')) ? JSON.parse(read(path.join(v, 'words.json'))).words : [];
  const files = ['world_blocks.py', 'visuals_blocks.py'].map((f) => path.join(v, f)).filter((f) => fs.existsSync(f));
  const last = Math.round(E.duration * fps), all = files.flatMap((f) => pieces(read(f)));
  const engine = sha(fs.readdirSync(ENGINE).filter((f) => f.endsWith('.py')).sort().map((f) => read(path.join(ENGINE, f))).join('\n'));
  const jobs = E.scenes.map((s: Scene, i): Job => {
    const f0 = Math.round(s.t0 * fps), f1 = i + 1 < E.scenes.length ? Math.round(E.scenes[i + 1].t0 * fps) : last;
    const rel = (t: number) => +(t - f0 / fps).toFixed(3);   // in seconds from the scene's first frame
    return { id: s.id, f0, n: f1 - f0, t1: (f1 - f0) / fps, keys: (s.keys || []).map((k) => ({ id: k.id, t: rel(k.t) })),
      words: words.slice(s.from ?? 0, E.scenes[i + 1]?.from ?? words.length).map((w) => ({ w: w.w, t0: Math.max(0, rel(w.t0)), t1: rel(w.t1) })), strong: (s.highlight || '').split(/\s+/).filter(Boolean) };
  });
  const print = (j: Job) => sha(JSON.stringify([engine, uses(all, j.id), fps, { ...j, f0: 0 }]));
  return { fps, files, all, jobs, print };
}

// runs Blender on some scenes; resolves with the problems its checks found
function run(v: string, name: string, q: Quality, p: ReturnType<typeof plan>, scenes: (Job & { shots: [number, string][] })[]): Promise<string[]> {
  const dir = path.join(v, 'render'); fs.mkdirSync(dir, { recursive: true });
  const job = path.join(dir, `${name}.json`);
  fs.writeFileSync(job, JSON.stringify({ files: p.files, fps: p.fps, ...QUALITY[q], font: FONT, scenes }));
  return new Promise((ok, fail) => {
    const b = spawn(blender(), ['-b', '--factory-startup', '--python-exit-code', '1', '--python', path.join(ENGINE, 'run.py'), '--', job]);
    let log = '';
    for (const s of [b.stdout, b.stderr]) s.setEncoding('utf8').on('data', (x: string) => { log += x; });
    b.on('error', fail);
    b.on('close', (code) => {
      fs.rmSync(job, { force: true });
      const lines = log.split(/\r?\n/), done = lines.filter((l) => l.startsWith('DONE ')).length;
      if (code !== 0 || done !== scenes.length) { const i = lines.findIndex((l) => /^(Traceback|ERROR )/.test(l)); fail(new Error('Blender stopped:\n' + lines.slice(i >= 0 ? i : -25).slice(0, 40).join('\n'))); }
      else ok(lines.filter((l) => l.startsWith('CHECK ')).map((l) => l.slice(6)));
    });
  });
}
const ffmpeg = (args: string[]) => { const r = spawnSync('ffmpeg', ['-y', '-v', 'error', ...args], { encoding: 'utf8' }); if (r.status !== 0) throw new Error('ffmpeg failed:\n' + r.stderr); };
const report = (found: string[]) => { for (const c of found) console.log('  check', c); if (!found.length) console.log('  checks ok: faces visible, nobody cut off or standing inside somebody'); };

async function render(v: string, q: 'draft' | 'final'): Promise<string> {
  const p = plan(v), dir = path.join(v, 'render', q); fs.mkdirSync(dir, { recursive: true });
  const clips = p.jobs.map((j) => ({ j, print: p.print(j), out: path.join(dir, `${j.id}-${p.print(j)}.mp4`) }));
  if (q === 'final') {   // the final shows exactly what the draft showed
    const seen: string[] = JSON.parse(read(path.join(v, 'render', 'draft', 'seen.json')) || '[]');
    const unseen = clips.filter((c) => !seen.includes(c.print)).map((c) => c.j.id);
    if (unseen.length) throw new Error(`these scenes changed after the last draft: ${unseen.join(', ')}. Make the draft again (node core/render.ts videos/<topic> --draft) and show it to the user first.`);
  }
  const todo = clips.filter((c) => !fs.existsSync(c.out)), t0 = Date.now();
  console.log(`${q}: ${todo.length} of ${clips.length} scenes to render${todo.length ? ` (${todo.map((c) => c.j.id).join(', ')})` : ''}`);
  // the longest scenes first, a few Blenders at a time (BLOCKS_JOBS changes how many)
  const queue = [...todo].sort((a, b) => b.j.n - a.j.n);
  const worker = async () => {
    for (let c = queue.shift(); c; c = queue.shift()) {
      const tmp = path.join(dir, `_${c.j.id}`); fs.rmSync(tmp, { recursive: true, force: true }); fs.mkdirSync(tmp, { recursive: true });
      const shots = Array.from({ length: c.j.n }, (_, f): [number, string] => [f, path.join(tmp, `${String(f).padStart(5, '0')}.png`)]);
      const found = await run(v, `${q}-${c.j.id}`, q, p, [{ ...c.j, shots }]);
      const part = c.out.replace(/\.mp4$/, '.part.mp4');
      ffmpeg(['-framerate', String(p.fps), '-i', path.join(tmp, '%05d.png'), '-c:v', 'libx264', '-preset', 'medium', '-crf', '14', '-pix_fmt', 'yuv420p', part]);
      fs.renameSync(part, c.out); fs.rmSync(tmp, { recursive: true, force: true });
      fs.writeFileSync(c.out.replace(/\.mp4$/, '.json'), JSON.stringify(found));
      console.log(`  ${c.j.id}: ${c.j.n} frames (${((Date.now() - t0) / 1000).toFixed(0)} s)`);
    }
  };
  blender();
  await Promise.all(Array.from({ length: Math.max(1, Number(process.env.BLOCKS_JOBS) || 3) }, worker));
  const keep = new Set(clips.flatMap((c) => [c.out, c.out.replace(/\.mp4$/, '.json')]));
  for (const f of fs.readdirSync(dir)) if (/-[0-9a-f]{12}\.(mp4|json)$/.test(f) && !keep.has(path.join(dir, f))) fs.rmSync(path.join(dir, f));
  report(clips.flatMap((c) => JSON.parse(read(c.out.replace(/\.mp4$/, '.json')) || '[]')));
  const list = path.join(dir, 'list.txt'), out = path.join(dir, 'silent.mp4');
  fs.writeFileSync(list, clips.map((c) => `file '${path.basename(c.out)}'`).join('\n'));
  ffmpeg(['-f', 'concat', '-safe', '0', '-i', list, '-c', 'copy', out]);
  if (q === 'draft') fs.writeFileSync(path.join(dir, 'seen.json'), JSON.stringify(clips.map((c) => c.print)));
  return out;
}

// ---- the preview page: server.ts, in the background, always showing the last video built (project/current.json)
const STATE = path.join(PROJ, 'server.json');
const alive = async (): Promise<number | null> => {
  const s = JSON.parse(read(STATE) || 'null');
  try { return s && (await (await fetch(`http://127.0.0.1:${s.port}/id`, { signal: AbortSignal.timeout(800) })).text()) === s.id ? s.port : null; } catch { return null; }
};

const adapter: Adapter = {
  engine: 'Blender (EEVEE)',
  build(v) {
    const p = plan(v);
    if (!p.files.length) throw new Error('there is no world_blocks.py or visuals_blocks.py in ' + v);
    const missing = p.jobs.filter((j) => !p.all.some((x) => x.scene === j.id)).map((j) => j.id);
    if (missing.length) throw new Error(`these scenes have no @scene function: ${missing.join(', ')}`);
    fs.mkdirSync(PROJ, { recursive: true });
    const f = path.join(PROJ, 'current.json'); fs.writeFileSync(f, JSON.stringify({ video: v }));
    return f;
  },
  async frames(v, times, dir) {
    const p = plan(v), out = times.map((_, i) => path.join(dir, `p${String(i + 1).padStart(2, '0')}.png`));
    const scenes = p.jobs.map((j) => ({ ...j, shots: times.flatMap((t, i): [number, string][] => { const f = Math.round(t * p.fps) - j.f0; return f >= 0 && f < j.n ? [[f, out[i]]] : []; }) })).filter((s) => s.shots.length);
    report(await run(v, 'storyboard', 'still', p, scenes));
    return out;
  },
  video: (v) => render(v, 'final'),
  draft: (v) => render(v, 'draft'),
  async preview(v) {
    adapter.build(v);
    const open = await alive();
    if (open) return { url: `http://localhost:${open}`, started: false };
    fs.rmSync(STATE, { force: true });
    spawn(process.execPath, [path.join(HERE, 'server.ts'), String(PORT)], { detached: true, stdio: 'ignore' }).unref();
    let port: number | null = null;
    for (let i = 0; i < 40 && !port; i++) { await new Promise((r) => setTimeout(r, 150)); port = await alive(); }
    if (!port) throw new Error('the preview did not start');
    const url = `http://localhost:${port}`;
    const [cmd, args] = process.platform === 'darwin' ? ['open', [url]] : process.platform === 'win32' ? ['cmd', ['/c', 'start', '', url]] : ['xdg-open', [url]];
    if (!process.env.NO_OPEN) spawn(cmd, args, { detached: true, stdio: 'ignore' }).on('error', () => {}).unref();
    return { url, started: true, note: port === PORT ? undefined : `port ${PORT} was busy (another program is using it), so the preview opened on ${port} instead` };
  },
  async stopPreview() {
    const port = await alive();
    if (port) await fetch(`http://127.0.0.1:${port}/stop`, { method: 'POST', headers: { 'x-blocks': JSON.parse(read(STATE)).id } }).catch(() => {});
    fs.rmSync(STATE, { force: true });
  },
};
export default adapter;
