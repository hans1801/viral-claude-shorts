# Audio-driven animation

You give it **the script's audio** (a narration: yours, someone else's or a generated one, with or without music) and the AI builds a 9:16 animated video synced to what it says. Optionally you pass **assets** (a logo, screenshots) and **notes** (colors, tone, specific scenes).

It's all code and it renders locally: no paid templates, no stock footage, nothing uploaded to the cloud. The code is TypeScript that Node runs directly, with no build step.

## Styles

| style | framework | good for |
|---|---|---|
| [Flat 2D](styles/flat2d/USAGE.md) | [HyperFrames](https://github.com/heygen-com/hyperframes) (HTML + SVG + GSAP) | flat, saturated vector: science, fun facts, explainers |
| [3D](styles/3d/USAGE.md) | [HyperFrames](https://github.com/heygen-com/hyperframes) + [Three.js](https://threejs.org) | low-poly with textured heroes (fur, wood, soil): physics, machines, vehicles, animals, "how it works" with volume |
| [2.5D cartoon](styles/2.5d_cartoon/USAGE.md) | the 3D engine + [postprocessing](https://github.com/pmndrs/postprocessing) | 2.5D: flat drawn characters in a painted 3D world, ink lines, day or golden hour, lens blur: stories with people (history, everyday situations, anecdotes) |
| [Roblox-style](styles/roblox-style/USAGE.md) | [Blender](https://www.blender.org) in the background | toy-block characters in a colorful 3D town, a camera that shows the whole body and the place, one word at a time: stories in first person, jokes, mysteries |

More styles are coming.

## Channel kit (in Spanish)

[`kit-canal/`](kit-canal/README.md) has the 7 Claude Code agents, the script-writing skill and the rules I use to run a shorts channel, ready to adapt to your niche. It also includes the [results of my first 124 reels](https://hans1801.github.io/viral-claude-shorts/kit-canal/datos/), the ones almost nobody watched too. It's optional: the generator works without it.

## How it works

```
audio (+ assets, notes) + style
 1. Transcribe    every word with its timing                core/transcribe.py   (faster-whisper, local)
 2. Analyze       phrases, pauses, numbers                  core/analyze.ts
 3. World         characters (and their states), sets,      plan.md + world3d.ts / world-cartoon.ts / world.ts
                  camera shots, tested with no scenes yet   core/world.ts -> world.png
 4. Scenes        the AI cuts the audio into scenes.json    (the agent, validated with core/scenes.ts)
 5. Storyboard    one frame per scene, checked by the AI    core/storyboard.ts  (+ live preview: core/preview.ts)
 6. Render        the style's framework                     core/render.ts
 7. Review        sync, loudness, text, cuts                core/review.ts
 → videos/<topic>/final.mp4 + report.md
```

The contract is `scenes.json`: a list of scenes that point at **words** in the audio (not at seconds). The style turns that file into animation:
- its **library** ships generic scenes per type (question, object, process, comparison, stat, map, asset, closing);
- the AI builds each video's **world** first (`videos/<topic>/world.ts`, `world3d.ts` in 3D, `world-cartoon.ts` in cartoon: its characters with their states, sets and camera shots) and tests it on its own with `core/world.ts`;
- then each scene's **visuals** (`videos/<topic>/visuals.ts`, `visuals3d.ts` in 3D, `visuals-cartoon.ts` in cartoon) only assemble that world over the audio's timing.

On top sits a **titles layer**: a label, a title whose key word gets highlighted when you say it, and a card with the stat.

## Start from zero

You install just one thing by hand: Claude Code. Everything else (Git, Node, ffmpeg, Python, the project and its dependencies) Claude installs for you.

**1. Install Claude Code.** You need a Claude account (Pro or Max plan). Pick one:
- **Desktop app:** download it from [claude.ai/download](https://claude.ai/download) and open the **Code** tab.
- **Terminal:** on macOS or Linux paste `curl -fsSL https://claude.ai/install.sh | bash`. On Windows follow [the official guide](https://docs.claude.com/en/docs/claude-code/setup). Then type `claude`.

**2. Open Claude Code in an empty folder.** The project will be downloaded there: directly in it with Roblox-style, or in a `viral-claude-shorts` folder inside it with the other styles.

**3. Paste the setup prompt** of the style you want: copy the block in [prompts/setup-flat2d.md](prompts/setup-flat2d.md), [prompts/setup-3d.md](prompts/setup-3d.md), [prompts/setup-2.5d_cartoon.md](prompts/setup-2.5d_cartoon.md) or [prompts/setup-roblox-style.md](prompts/setup-roblox-style.md) (this one also installs Blender) and send it. Claude installs whatever is missing, downloads the project and makes you a basic test animation (no voice). It opens in a preview in your browser (http://localhost:3002 for Flat 2D, http://localhost:3003 for 3D, http://localhost:3004 for cartoon, or the one it tells you if that port is busy); in Roblox-style, the video opens in your player. When it plays, you're ready. It ends with a summary of what it did and how to get familiar with the project. If at some point it needs your computer's password, it tells you what to paste and where.

**4. Make your video**: open a new chat in Claude Code in the project's folder (the one with `CLAUDE.md`), one chat per video, drag the script's audio in and say what you want, for example *"anima este audio, la idea es explicar por qué el pan se pone duro"* (add *"en 3D"*, *"en 2.5D"* or *"tipo Roblox"* for those styles). The project's `CLAUDE.md` tells Claude the whole process, and it does it in one go: it designs an art plan (every object, set and camera move), checks a storyboard itself and delivers `videos/<topic>/final.mp4` with the preview link and the storyboard, so you can ask for changes by panel number. No script for a Roblox-style video? Ask *"quiero una animación tipo Roblox, dame ideas para el guion"*: Claude knows the formula of these stories ([SCRIPT.md](styles/roblox-style/SCRIPT.md)). There you first get a draft in low quality with the number of each scene in the corner, and the final, without numbers, is made when you approve it. Want more control (assets, colors, specific scenes)? Use the template in [prompts/production.md](prompts/production.md).

<details>
<summary>Doing it by hand, without Claude Code</summary>

With Git, Node 22.18+, ffmpeg and Python 3.10 to 3.14 installed (3.15 can't install the transcription yet: use `python3.12` in its place), from the repo folder:

```bash
python3 -m venv .venv && .venv/bin/pip install faster-whisper
```

```bash
npm install && cd styles/flat2d && npm install
```

For the 3D style, instead (or as well):

```bash
npm install && cd styles/3d && npm install
```

For the 2.5D cartoon style (`2.5d_cartoon`):

```bash
npm install && cd styles/2.5d_cartoon && npm install
```

Roblox-style only needs the root `npm install` and Blender 4.2 or later ([INSTALL.md](styles/roblox-style/INSTALL.md)). Its render has two steps: `node core/render.ts videos/my-topic --draft`, and `--approved` when the draft is right.

One video, with your audio at `videos/my-topic/audio.wav`:

```bash
.venv/bin/python core/transcribe.py videos/my-topic
node core/analyze.ts videos/my-topic
# (write videos/my-topic/plan.md, world.ts and world.json, or world3d.ts in 3D)
node core/world.ts videos/my-topic
# (write videos/my-topic/scenes.json and visuals.ts, or visuals3d.ts in 3D)
node core/scenes.ts videos/my-topic
npm run typecheck
node core/storyboard.ts videos/my-topic
node core/render.ts videos/my-topic
```

To watch it moving with its audio: `node core/preview.ts videos/my-topic` opens http://localhost:3002 (3003 in 3D, 3004 in 2.5d_cartoon), or reuses it if it's already open. It stays open in the background; `--stop` closes it. In Roblox-style it opens the last draft (or the final) in your video player.

Transcription assumes Spanish; for another language add `--language en` (or its code) to `transcribe.py`.

No recorded audio? `node core/voice.ts videos/my-topic` generates it from `script.json` with your cloned voice on a local [voicebox](http://127.0.0.1:17493) server, in a single take so the intonation flows.

</details>

**Two rules that make it feel smooth:**
- **Cuts land in the pauses.** Short connectors stay as the tail of the previous scene.
- **No animation is left half done.** The validator rejects keys closer than 0.7 s to the cut, and the title highlight never starts that late.

## Structure

```
core/            transcribe, analyze, world (world test), scenes (contract), score (sound vocabulary), storyboard, preview, render, mix, music, tune (a new song per video, in Roblox-style), review, voice, typecheck, types
styles/          flat2d/ — adapter, engine, theme, library, INSTALL.md, USAGE.md
                 3d/ — adapter, engine, theme, library (simple pieces), detail (textures, fur, shared set), INSTALL.md, USAGE.md
                 2.5d_cartoon/ — the 3D engine plus src/ (drawn characters, ink, lens blur, grade, painted world), INSTALL.md, USAGE.md
                 roblox-style/ — adapter, engine/ (Python for Blender: characters, places, camera, captions), INSTALL.md, USAGE.md, SCRIPT.md (how to write its stories)
videos/<topic>/  audio.wav, plan.md, world.ts, world3d.ts, world-cartoon.ts or world_roblox.py, world.json, world.png, scenes.json, visuals.ts, visuals3d.ts, visuals-cartoon.ts or visuals_roblox.py, storyboard.png, final.mp4, report.md
                 blue-sky/, aviones/, detail-demo/ (simple + textured 3D, no voice), cartoon-demo/ (cartoon, no voice) and roblox-demo/ (Roblox-style, no voice) are the examples; hello/, hello-3d/, hello-cartoon/ and hello-roblox/ are the setups' test animations (made on your computer)
prompts/         setup-flat2d.md, setup-3d.md, setup-2.5d_cartoon.md, setup-roblox-style.md, production.md
CLAUDE.md        what Claude reads in every chat here: a short request with an audio runs the whole production process
```

## References

Libraries and tools the project uses. npm and pip install them separately (they don't ship inside the repo).

| what | for |
|---|---|
| [HyperFrames](https://github.com/heygen-com/hyperframes) | frame-by-frame rendering of the page |
| [GSAP](https://gsap.com) | the animation timeline (the 2D art and the titles) |
| [Three.js](https://threejs.org) | the 3D scenes |
| [Blender](https://www.blender.org) | the Roblox-style look |
| [Lilita One](https://fonts.google.com/specimen/Lilita+One) | the captions of the Roblox-style look (it does ship in the repo, with its OFL license) |
| [faster-whisper](https://github.com/SYSTRAN/faster-whisper) | transcribes the audio with every word's timing |
| [ffmpeg](https://ffmpeg.org) | encodes the video and mixes the audio |
| [TypeScript](https://www.typescriptlang.org) | types for the whole project (`npm run typecheck`) |
| [esbuild](https://esbuild.github.io) | strips the types from the files that run in the browser |

Roblox is a trademark of Roblox Corporation. This project isn't affiliated with, sponsored or endorsed by Roblox: "Roblox-style" only describes the look, and its characters are original.
