# Setup prompt: blocks (Blender)

The only thing you install yourself is Claude Code. Open Claude Code in any folder (your Desktop, for example), paste this prompt once and Claude does the rest: it installs the programs, downloads the project, makes you a basic animation with block characters (no voice) as a test and opens it in a preview in your browser. When the preview plays, everything is ready, and Claude ends with a summary: what it installed, how to open your animation again and how to get familiar with the project.

---

```text
I want to set up the blocks (Blender) style of the project https://github.com/hans1801/viral-claude-shorts on my computer (it turns the audio of a script into an animated short). I'm a beginner: do everything yourself and explain each step in one plain line, no jargon.

1. Check which system I'm on (macOS, Windows or Linux).
2. Check for Git, Node.js 22.18 or later, ffmpeg, Blender 4.2 or later and Python 3.10 to 3.14 (3.12 is the safest; newer ones, like 3.15, can't install the transcription yet). Install whatever is missing (or update Node if it's older):
   - macOS: with Homebrew (`brew install git node ffmpeg python@3.12` and `brew install --cask blender`). If Homebrew isn't there, its installer asks for the Mac's password and you can't type it: give me the exact command to paste into the Terminal app, warn me that the password doesn't show while I type it, and wait until I say "done". Then install the rest yourself.
   - Windows: with `winget install` (Git.Git, OpenJS.NodeJS.LTS, Gyan.FFmpeg, Python.Python.3.12, BlenderFoundation.Blender).
   - Linux: with the package manager (Blender with `sudo snap install blender --classic`, because the version of the package manager can be too old); if it asks for a password (sudo), give me the command and wait.
   Then check the versions again. If something you just installed doesn't show up, look for it in its install path before asking me to restart anything. If I already have Blender open, leave it alone: the project uses its own, in the background.
3. If this folder isn't the project already, download it here with `git clone https://github.com/hans1801/viral-claude-shorts.git` and work inside `viral-claude-shorts`. If I already have the project, run `git pull` so the blocks style is there.
4. Install the dependencies without bumping versions (they're pinned on purpose):
   - transcription: a `.venv` environment at the root with `faster-whisper`, made with a Python from 3.10 to 3.14: `python3 -m venv .venv` if `python3 --version` is in that range, otherwise `python3.12 -m venv .venv` (on Windows `py -3.12 -m venv .venv`); then its `pip install faster-whisper`;
   - TypeScript checks: `npm install` at the root. The style itself has nothing else to install.
5. Make me a basic animation with no voice (about 6 seconds) to test that everything works. First read `styles/blocks/USAGE.md` and look at the example in `videos/blocks-demo/` (`scenes.json`, `world_blocks.py` and `visuals_blocks.py`). Then, in `videos/hello-blocks/`:
   - write `scenes.json` with style `blocks`, fps 24 and `"duration": 6`, and 2 scenes. There is no voice, so instead of word indices every scene after the first gives its start in seconds with `"t0"`, and every key its moment with `"t"`;
   - write `visuals_blocks.py` (and `world_blocks.py` if you need something new): cheerful and simple, with one or two characters (for example somebody who walks in, waves and jumps in the street, then laughs at home);
   - validate it with `node core/scenes.ts videos/hello-blocks`, fixing it until there are no errors;
   - make the storyboard with `node core/storyboard.ts videos/hello-blocks`, look at `videos/hello-blocks/storyboard.png` yourself, fix whatever looks wrong and show it to me;
   - make the draft with `node core/render.ts videos/hello-blocks --draft`. Don't make the final: this style makes it only when I approve a draft.
6. Open the preview with `node core/preview.ts videos/hello-blocks`. It tries http://localhost:3005 first; if another program is using that port, it opens on the next free one and prints a note. Use the link it prints, and if it isn't 3005, tell me in one line why.
7. If something fails, fix it without changing the style's technique and tell me what you changed.
8. **Always** finish with this summary, even if something failed or you had to stop halfway (then start it with what's missing and the exact step to finish it). Write it in my language, for someone who has never programmed: short lines, no jargon, and every command in its own block so I can copy it.
   - **What got done:** each program (installed now or already there, one line each, with what it's for in a few words) and the full path of the project folder.
   - **Your test animation:** the link the preview printed (normally http://localhost:3005). There I press play, or click a scene to jump to it. It stays open in the background even if I close this chat, and it always shows the last video built (with my videos I'll hear their audio there too). To close it, and to open it again another day, give me these two commands, and tell me they're run from inside the project folder (the `cd` to get there first, with the full path):
     `node core/preview.ts videos/hello-blocks --stop` and `node core/preview.ts videos/hello-blocks`.
   - **Get familiar (5 minutes):**
     - watch the examples in the preview, one command each (the preview switches to that video): `node core/preview.ts videos/blocks-demo` (the blocks example: first make its draft with `node core/render.ts videos/blocks-demo --draft`);
     - open `videos/blocks-demo/storyboard.png`: that's the storyboard, one picture per scene, that I get with each video so I can ask for changes by panel number;
     - the folder that matters is `videos/`: each video lives in its own folder (`videos/<topic>/`), my audio goes in and `final.mp4` comes out. I don't need to touch anything else;
     - Claude makes the storyboard and a draft in low quality, with the audio, and gives me the preview link. I ask for changes by scene number and I get new drafts, fast. When I say it's approved, Claude makes `final.mp4` in full quality.
   - **Next step:** have the script's audio ready (recorded or generated), open a NEW chat in Claude Code in the project folder, drag the audio in and say what I want, mentioning the style (for example "anima este audio con bloques en Blender, la idea es…"); the project already tells Claude the whole process. That chat will find the preview already open (or open it again if it's closed).
   - **If something breaks later:** open a chat in the project folder and say what I see, or paste this same setup prompt again: it only installs what's missing.
```
