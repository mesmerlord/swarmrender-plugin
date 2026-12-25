---
name: render-my-blend
description: Render somebody's own .blend with SwarmRender exactly as they made it, with every texture, library, cache and font it uses and none of their settings changed. Use when the user has a Blender file or project of their own to render, wants an animation rendered faster than on their computer, or asks why it looks different when it's rendered elsewhere.
---

# Render my .blend

Keep the user’s file intact. Compare the preview with the result they expect before quoting.

The `swarmrender` skill has the commands, the errors and the rule on spending: **no render without the user's yes to its price.**

## Hands off

- Never save, repack or "clean up" their file. Don't open it in Blender to change something. Everything below only reads it.
- Don't change samples, resolution, engine, colour management, frame range or outputs to make it cheaper. If something has to change, say what and why, and let them choose.
- A change they agree to goes in a patch: it makes a new scene on our side, and their file stays as it is.

## 1. Choose a lane

For confidential projects, use `--lane private` from the first upload. If the CLI reports `opens_private_files`, keep the upload private. Never pass `--open-private` on the owner’s behalf.

## 2. Check it

```bash
swarmrender scene shot.blend --json
```

It reads the .blend without Blender, follows linked libraries, and stops before uploading if a file isn't there. The answer's `upload` has `moved` (files from outside the scene's folder) and `warnings`.

- **Missing files** (`files_missing`): `missing` says which, and what uses them. Ask where they are. They may be on another drive, or in Dropbox and not downloaded. If the path is another computer's, putting the file in the scene's folder is enough: it's found by the end of its path. `--include` adds files the .blend can't name.
- For `outside_files`, show the folders in `outside` and get approval for each one. Repeat the command with `--from <folder>` for each approved folder. This covers referenced files directly in that folder for one command.
- **Files that were left out** (`left_out` in `missing`): they're there, but hidden or not what the scene uses them as. Show the user each path and ask before naming it with `--include`: a scene from somebody else can point at private files.
- **A sequence with holes** gives the numbers that are missing. Those frames of the film would be wrong.
- **A project in one folder**: `swarmrender scene ./project --entry shots/010.blend --json` keeps its own layout.
- **Several scenes or cameras inside**: it renders the active ones. Name another with `--scene` or `--camera` on the quote.

Then compare `report` with what they expect: `frames`, `fps`, `resolution`, `samples`, the camera, the engine. These come from the file, so a surprise here is worth a question. `saved_with` set means another Blender version will open it: say so, and look harder at the previews.

These need a decision from them:

| In the report | Means |
| --- | --- |
| `needs` has `graphics` | It's an EEVEE scene. It needs a private lane. Cycles would look different, so don't switch by yourself. |
| `needs` has `optix` | OSL shaders or the OptiX denoiser: a private lane, or a patch to another denoiser. |
| A warning that something isn't baked | Consecutive frames can run on different GPUs. Ask the user to bake the simulation to disk and include the cache. |
| `scripts` | Drivers and Python inside the file. They run, without a network. `--no-scripts` turns them off, which can break rigs. |

## 3. Look at it

```bash
swarmrender preview scn_… --frames 1-241x80 --json
```

Open every picture. Look for magenta (a missing texture), a missing hair or particle system, wrong fonts, washed-out colour, things in the wrong place. If they have a frame from their own computer, ask for it and compare the two.

## 4. Quality and price

- **`master`** is their own samples and settings, untouched. Offer it first when they say "exactly as it is". It needs a credit pack.
- **`standard`** uses SwarmRender’s sample count at full resolution. Compare its preview and price with the user’s settings.
- **`draft`** is three-quarter size, for checking motion.

Quote the scene once. Show the available presets and their samples in `images` side by side. Use `--option name=value` for app settings and check `swarmrender runtimes` for available options.

For compositing, ask for what they need on the quote: `--format exr_multilayer` keeps passes and layers, `--format png,mp4` is the default. `--transparent` turns the background off, which an MP4 can't keep.

Get approval and follow the `swarmrender` skill. If the job stops, read `problem.code`. Only `over_max_credits` needs a higher total.

## 5. Hand it over

`swarmrender download rnd_… --get all --json` brings the film and the frames. Frames are kept for a shorter time than the film. Check the first, last and a few middle frames, count them against the range, and tell them what it charged.

## Patches they may agree to

`swarmrender scene scn_… --patch fix.py --json`, or `scene(action="create", scene_id=…, patch={"type": "bpy", "code": …})`. Then preview the new scene: it has its own id.

Use a camera that's there but not active:

```python
import bpy

scene = bpy.context.scene
scene.camera = scene.camera or next(thing for thing in scene.objects if thing.type == "CAMERA")
```

Denoise on any GPU instead of only with OptiX:

```python
import bpy

cycles = bpy.context.scene.cycles
if cycles.use_denoising and cycles.denoiser == "OPTIX":
    cycles.denoiser = "OPENIMAGEDENOISE"
```

Make big textures smaller when it doesn't fit in the GPU's memory. This can be seen up close, so preview it:

```python
import bpy

scene = bpy.context.scene
scene.render.use_simplify = True
scene.cycles.texture_limit_render = "4096"
```
