// The preview page of the Blocks style: the draft (or the final), the storyboard and the numbered scenes of the last video built.
// The adapter starts it in the background; it only answers to this computer. The page refreshes itself when the files change.
import { randomUUID } from 'node:crypto';
import fs from 'node:fs';
import http from 'node:http';
import path from 'node:path';

const PROJ = path.join(import.meta.dirname, 'project'), id = randomUUID();
const json = (f: string) => { try { return JSON.parse(fs.readFileSync(f, 'utf8')); } catch { return null; } };
const when = (f: string) => { try { return fs.statSync(f).mtimeMs; } catch { return 0; } };
const FILES: Record<string, string> = { '/draft.mp4': 'video/mp4', '/final.mp4': 'video/mp4', '/storyboard.png': 'image/png' };

function state() {
  const v: string | undefined = json(path.join(PROJ, 'current.json'))?.video;
  if (!v) return null;
  const E = json(path.join(v, 'scenes.json')), at = (f: string) => when(path.join(v, f));
  return { name: path.basename(v), draft: at('draft.mp4'), final: at('final.mp4'), storyboard: at('storyboard.png'),
    scenes: (E?.scenes || []).map((s: { id: string; t0: number; t1: number; visual?: string }) => ({ id: s.id, t0: s.t0, t1: s.t1, visual: s.visual || '' })) };
}

const PAGE = `<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Blocks preview</title>
<style>
:root{color-scheme:dark}body{margin:0;background:#15131c;color:#f3eff8;font:15px/1.45 system-ui,sans-serif}
main{display:grid;grid-template-columns:auto minmax(280px,1fr);gap:28px;max-width:1200px;margin:24px auto;padding:0 20px}
video{height:min(82vh,860px);aspect-ratio:9/16;background:#000;border-radius:14px;display:block}
h1{font-size:20px;margin:0 0 4px}p{margin:0 0 16px;color:#b3acc2}
button{display:flex;gap:12px;width:100%;text-align:left;background:#211e2c;color:inherit;border:1px solid transparent;border-radius:10px;padding:9px 12px;margin:0 0 6px;font:inherit;cursor:pointer}
button:hover{background:#2b2739}button.on{border-color:#ffd928}b{color:#ffd928;min-width:22px}small{display:block;color:#a49cb5}img{width:100%;border-radius:12px;margin-top:14px}
@media(max-width:760px){main{grid-template-columns:1fr}video{height:auto;width:100%}}
</style><main><div><video id="v" controls playsinline></video></div><div><h1 id="n"></h1><p id="k"></p><div id="s"></div><img id="b" alt="storyboard"></div></main>
<script>
const $=i=>document.getElementById(i);let last='',src='',S=[];
async function look(){let d;try{d=await(await fetch('/state')).json()}catch{return}
 const now=JSON.stringify(d);if(!d||now===last)return;last=now;S=d.scenes;$('n').textContent=d.name;
 const kind=d.final&&d.final>=d.draft?'final':d.draft?'draft':'';
 $('k').textContent=kind==='final'?'Final video (1080x1920)':kind?'Draft in low quality: ask for changes by scene number':'There is no draft yet: this is the storyboard';
 const u=kind?'/'+kind+'.mp4?'+d.name+d[kind]:'';if(u!==src){src=u;const t=$('v').currentTime;if(u){$('v').src=u;$('v').currentTime=t}else $('v').removeAttribute('src')}
 $('b').style.display=d.storyboard?'':'none';if(d.storyboard)$('b').src='/storyboard.png?'+d.name+d.storyboard;
 $('s').replaceChildren(...S.map((s,i)=>{const b=document.createElement('button'),n=document.createElement('b'),x=document.createElement('span'),m=document.createElement('small');
  n.textContent=i+1;x.textContent=s.id+'  '+s.t0.toFixed(1)+' s';m.textContent=s.visual;x.append(m);b.append(n,x);b.onclick=()=>{$('v').currentTime=s.t0+.02;$('v').play()};return b}))}
$('v').ontimeupdate=()=>{const t=$('v').currentTime;[...$('s').children].forEach((b,i)=>b.classList.toggle('on',t>=S[i].t0&&t<S[i].t1))};
look();setInterval(look,1500)
</script></html>`;

const server = http.createServer((q, r) => {
  const host = (q.headers.host || '').replace(/:\d+$/, ''), url = (q.url || '/').split('?')[0];
  if (host !== 'localhost' && host !== '127.0.0.1') { r.writeHead(403).end(); return; }
  if (url === '/id') { r.end(id); return; }
  if (url === '/stop' && q.method === 'POST' && q.headers['x-blocks'] === id) { r.end('bye', () => process.exit(0)); return; }
  if (url === '/state') { r.writeHead(200, { 'content-type': 'application/json', 'cache-control': 'no-store' }).end(JSON.stringify(state())); return; }
  if (url === '/') { r.writeHead(200, { 'content-type': 'text/html; charset=utf-8' }).end(PAGE); return; }
  const v = json(path.join(PROJ, 'current.json'))?.video, f = v && FILES[url] ? path.join(v, url.slice(1)) : '';
  if (!f || !when(f)) { r.writeHead(404).end(); return; }
  // browsers ask for pieces of the video to be able to jump around in it
  const size = fs.statSync(f).size, m = /^bytes=(\d+)-(\d*)/.exec(q.headers.range || ''), a = m ? +m[1] : 0, b = m && m[2] ? Math.min(+m[2], size - 1) : size - 1;
  if (a > b) { r.writeHead(416, { 'content-range': `bytes */${size}` }).end(); return; }
  r.writeHead(m ? 206 : 200, { 'content-type': FILES[url], 'accept-ranges': 'bytes', 'cache-control': 'no-store', 'content-length': b - a + 1, ...(m ? { 'content-range': `bytes ${a}-${b}/${size}` } : {}) });
  fs.createReadStream(f, { start: a, end: b }).on('error', () => r.destroy()).pipe(r);
});
let port = Number(process.argv[2]) || 3005; const top = port + 20;
server.on('error', (e: NodeJS.ErrnoException) => { if (e.code === 'EADDRINUSE' && port < top) server.listen(++port, '127.0.0.1'); else process.exit(1); });
server.on('listening', () => { fs.mkdirSync(PROJ, { recursive: true }); fs.writeFileSync(path.join(PROJ, 'server.json'), JSON.stringify({ port, id })); });
server.listen(port, '127.0.0.1');
