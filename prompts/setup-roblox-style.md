# Setup prompt: Roblox-style (Blender)

The only thing you install yourself is Claude Code. Open Claude Code in an empty folder, paste this prompt once and Claude does the rest: it installs the programs, downloads the project, makes you a basic animation with block characters (no voice) as a test and opens it in your video player. When it plays, everything is ready, and Claude ends with a summary: what it installed, how to open your animation again and how to get familiar with the project.

---

```text
I want to set up the Roblox-style (Blender) look of the project https://github.com/hans1801/viral-claude-shorts on my computer (it turns the audio of a script into an animated short). I'm a beginner: do everything yourself and explain each step in one plain line, no jargon.

1. Check which system I'm on (macOS, Windows or Linux).
2. Check for Git, Node.js 22.18 or later, ffmpeg, Blender 4.2 or later and Python 3.10 to 3.14 (3.12 is the safest; newer ones, like 3.15, can't install the transcription yet). Install whatever is missing (or update Node if it's older):
   - macOS: with Homebrew (`brew install git node ffmpeg python@3.12` and `brew install --cask blender`). If Homebrew isn't there, its installer asks for the Mac's password and you can't type it: give me the exact command to paste into the Terminal app, warn me that the password doesn't show while I type it, and wait until I say "done". Then install the rest yourself.
   - Windows: with `winget install` (Git.Git, OpenJS.NodeJS.LTS, Gyan.FFmpeg, Python.Python.3.12, BlenderFoundation.Blender).
   - Linux: with the package manager (Blender with `sudo snap install blender --classic`, because the version of the package manager can be too old); if it asks for a password (sudo), give me the command and wait.
   Then check the versions again. If something you just installed doesn't show up, look for it in its install path before asking me to restart anything. If I already have Blender open, leave it alone: the project uses its own, in the background.
3. Get the project, so that every new chat I open in this same folder already knows it:
   - if this folder is the project already (or has it inside), run `git pull` there so `styles/roblox-style` is there;
   - if this folder is empty (hidden files like `.DS_Store` or `.claude` don't count), download the project directly into it, without a subfolder: `git init`, `git remote add origin https://github.com/hans1801/viral-claude-shorts.git`, `git fetch origin` and `git checkout -B main origin/main`;
   - if it has other files of mine, don't mix them: use `git clone https://github.com/hans1801/viral-claude-shorts.git`, work inside `viral-claude-shorts`, and tell me in the summary that my new chats have to be opened in that subfolder.
4. Install the dependencies without bumping versions (they're pinned on purpose):
   - transcription: a `.venv` environment at the root with `faster-whisper`, made with a Python from 3.10 to 3.14: `python3 -m venv .venv` if `python3 --version` is in that range, otherwise `python3.12 -m venv .venv` (on Windows `py -3.12 -m venv .venv`); then its `pip install faster-whisper`;
   - TypeScript checks: `npm install` at the root. The style itself has nothing else to install.
5. Make me a basic animation with no voice (about 6 seconds) to test that everything works. First read `styles/roblox-style/USAGE.md` and look at the example in `videos/roblox-demo/` (`scenes.json`, `world_roblox.py` and `visuals_roblox.py`). Then, in `videos/hello-roblox/`:
   - write `scenes.json` with style `roblox-style`, fps 24 and `"duration": 6`, and 2 scenes. There is no voice, so instead of word indices every scene after the first gives its start in seconds with `"t0"`, and every key its moment with `"t"`;
   - write `visuals_roblox.py` (and `world_roblox.py` if you need something new): cheerful and simple, with one or two characters (for example somebody who walks in, waves and jumps in the street, then laughs at home);
   - validate it with `node core/scenes.ts videos/hello-roblox`, fixing it until there are no errors;
   - make the storyboard with `node core/storyboard.ts videos/hello-roblox`, look at `videos/hello-roblox/storyboard.png` yourself, fix whatever looks wrong and show it to me;
   - make the draft with `node core/render.ts videos/hello-roblox --draft`. Don't make the final: this style makes it only when I approve a draft.
6. Open it for me with `node core/preview.ts videos/hello-roblox`: the draft plays in my video player, with the number of each scene in the corner (only drafts have it). This style has no localhost preview. If it doesn't open by itself, give me the full path of the file it prints.
7. If something fails, fix it without changing the style's technique and tell me what you changed.
8. **Always** finish with this summary, even if something failed or you had to stop halfway (then start it with what's missing and the exact step to finish it). Write it in my language, for someone who has never programmed: short lines, no jargon, and every command in its own block so I can copy it.
   - **What got done:** each program (installed now or already there, one line each, with what it's for in a few words) and the full path of the project folder.
   - **Your test animation:** the full path of the video that just opened. If it plays, everything works. It has no sound because it has no voice; my videos will have the voice, the music and the effects. To open it again another day, give me this command, and tell me it's run from inside the project folder (the `cd` to get there first, with the full path):
     `node core/preview.ts videos/hello-roblox`.
   - **Get familiar (5 minutes):**
     - watch the example, with these two commands: `node core/render.ts videos/roblox-demo --draft` makes its draft and `node core/preview.ts videos/roblox-demo` opens it;
     - open `videos/roblox-demo/storyboard.png`: that's the storyboard, one picture per scene, that I get with each video so I can ask for changes by panel number;
     - the folder that matters is `videos/`: each video lives in its own folder (`videos/<topic>/`), my audio goes in and `final.mp4` comes out. I don't need to touch anything else;
     - Claude makes the storyboard and a draft in low quality, with the audio, and opens it. Each scene has its number in the corner: I ask for changes by number ("in 3, make him jump higher") and I get new drafts, fast. When I say it's approved, Claude makes `final.mp4` in full quality and without numbers.
   - **Next step:** open a NEW chat in Claude Code in the project folder (the same one as this chat, if the project was downloaded directly into it). Everything is already installed, so from now on each new chat can be a new animation; the project already tells Claude the whole process. Give me the two ways to start, each message in its own block:
     - I don't have a script: "Quiero una animación tipo Roblox, dame ideas para el guion". Claude proposes stories with the formula of the viral ones and writes the one I choose, ready for ElevenLabs;
     - I already have the audio (recorded or generated): I drag it in and write "Genera una animación tipo Roblox en base a este audio".
   - **If something breaks later:** open a chat in the project folder and say what I see, or paste this same setup prompt again: it only installs what's missing.
```
