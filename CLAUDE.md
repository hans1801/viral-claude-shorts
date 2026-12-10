# viral-claude-shorts

This repo turns the audio of a script (a narration: recorded or generated) into an animated 9:16 short, synced to what it says. The user may be a beginner: explain each step in one plain line, in the user's language, with no jargon.

## When the user gives you an audio

A short message is enough: "anima este audio", "make a video from this", a dragged-in file with an idea, etc. Treat it as the production prompt: read `prompts/production.md` and follow its steps exactly, filling its blanks from the message:

- **Audio:** the file they gave you. If there's none, ask for it (that's the only thing you can't infer); in `roblox-style`, offer the script first (see below).
- **Style:** `flat2d` unless they ask for another one in `styles/` (for example `3d`, `2.5d_cartoon` or `roblox-style`). If they don't say and the topic has volume (machines, vehicles, physics), suggest `3d` in one line; if it's a story with people (history, everyday situations, a funny anecdote), suggest `2.5d_cartoon` (2.5D: drawn characters in a painted 3D world) in one line. `roblox-style` (block characters in a 3D town, made with Blender) is for when they ask for it: "bloques", "Blender", "tipo Roblox" (always with the project's original characters), "en este pueblo…" stories.
- **Idea:** what they said they want to get across. If they didn't say it, infer it from the transcription and tell them in one line.
- **Assets and notes:** only if they gave them.

Make it in one go: design and test the video's world first (`plan.md`, the world file and `core/world.ts`: characters with their states, sets, camera shots), then cut the audio into scenes that use it. The world test and the storyboard are your own working tools, so check them yourself, fix what's wrong and don't stop to ask for approval. Characters from existing series, movies, games, comics or brands are never drawn, not even "similar" versions: design original ones of the same genre (step 3 of `prompts/production.md`). At the end, open (or reuse) the live preview with `node core/preview.ts videos/<topic>` and deliver `final.mp4`, the preview link and the storyboard; the user asks for changes by panel number.

**Only in `roblox-style`:** the final is slow, so the user approves a draft first. Work on your own up to the draft (`node core/render.ts videos/<topic> --draft`), open the draft for the user with `node core/preview.ts videos/<topic>` (it plays in their video player, with the number of each scene in the corner), show the storyboard, and stop there. There is no localhost preview in this style. They ask for changes by scene number: make them in a new draft (only the scenes that changed are rendered again) and open it. Run `node core/render.ts videos/<topic> --approved` only when they say the draft is approved, and open the final the same way: it has no numbers.

## When they want a `roblox-style` video and have no audio yet

"Quiero una animación tipo Roblox", "dame un guion para Roblox", "dame un guion para bloques", an idea in one line or the link of a viral short: don't just ask for the audio. Help them with the script first. **Reading `styles/roblox-style/SCRIPT.md` is mandatory before proposing ideas or writing any script for this style**, even if the request looks simple: it has the formula of these stories, and without it the script comes out generic. Propose ideas if they have none, write the script ready for the voice, and wait for the audio.

## If something is missing

If `node_modules`, `.venv` or a tool (Node 22.18+, ffmpeg, Python 3.10 to 3.14) is missing, the project isn't set up yet: tell the user and offer to run the steps in `prompts/setup-<style>.md` first. The same goes for a style they ask for whose `styles/<style>/node_modules` is missing (`roblox-style` has none: it needs Blender 4.2 or later).
