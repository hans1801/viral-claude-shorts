# Roblox-style (Blender): install

**Framework:** [Blender](https://www.blender.org) 4.2 or later, free and open source. It runs in the background (its window never opens) and draws with EEVEE, its fast engine. The characters, the town and the camera are Python code in `engine/`: there are no models to download, and no add-ons or MCP to set up.

## Requirements
- Blender 4.2 or later (made and tested with 5.3)
- Node.js 22.18 or later
- ffmpeg
- Python 3.10 to 3.14, only for the transcription (Blender brings its own)

## Steps
Blender, if you don't have it:
- **macOS**
```bash
brew install --cask blender
```
- **Windows**
```bash
winget install BlenderFoundation.Blender
```
- **Linux**
```bash
sudo snap install blender --classic
```

You can also download it from [blender.org](https://www.blender.org/download/). From the project root (the core), if you haven't done it for another style:
```bash
python3 -m venv .venv && .venv/bin/pip install faster-whisper
```
```bash
npm install
```
This style has no packages of its own: nothing to install in `styles/roblox-style`.

## Check that it works
```bash
node core/storyboard.ts videos/roblox-demo
```
```bash
node core/render.ts videos/roblox-demo --draft
```
```bash
node core/preview.ts videos/roblox-demo
```
The draft opens in your video player, with the number of each scene in the corner.

## Common problems
- **`Blender is not installed (or not found)`:** it's looked for in the usual folder of each system and in the PATH. If yours is somewhere else, put its full path in the `BLENDER` environment variable.
- **The computer gets slow or runs out of memory while rendering:** three Blenders work at the same time. Use fewer with `ROBLOX_JOBS=1`.
- **Linux without a screen (a server):** EEVEE needs a graphics driver; from Blender 4.2 it works without a display, but slowly if there's no GPU.
