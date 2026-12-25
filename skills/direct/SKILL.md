---
name: direct
description: Make a short 3D film from an idea. Plans the shots, writes one Blender build script with the models, materials, light, cameras and motion, previews it, fixes what's wrong, then gets a price and renders it with SwarmRender after the user agrees. Use when the user describes a scene, a clip, a product shot or an animation they'd like and has no 3D file.
---

# Direct a short film

Plan the shots, build a single Blender scene and show the user preview frames before quoting the animation.

The `swarmrender` skill has the commands, the errors and the rule on spending: **no render without the user's yes to its price.** Everything here before that is free.

## Plan the shots

For confidential work, set `--lane private` when submitting the script and uploading assets. Never use `--open-private`. If the CLI reports `outside_files`, get approval before passing `--from <folder>`.

1. **Say it in one line.** "A black king falls on a chess board, and it's over." If you can't, the film isn't clear yet. Ask at most one question, about what matters most: the mood, the length or where it will be shown.
2. **Plan 2 to 4 shots**, 2 to 4 seconds each. For each: what we look at, the lens, how the camera moves, what changes. Wide to say where we are, close to make us feel it, then the thing that happens.
3. **Write one build script.** Start from [example.py](example.py): read all of it, keep its tools and replace the set and the shots. It runs in Blender 4.2 to 5.3.
4. **Make the scene and look**: `swarmrender scene film.py --json`, then `swarmrender preview scn_… --frames 1-181x60 --json`. With MCP, `scene(action="create", source={"type": "script", "code": …})`, then `preview(scene_id=…, frames=[…])`. One frame from the middle of each shot, and the frame where the thing happens.
5. **Judge the pictures** with the list below. Change the script and look again: two or three rounds is normal. Fix the worst thing first.
6. **Show the user the frames** and explain each shot. Get a quote, ask for approval and render. If the job stops, follow `problem.code` in the `swarmrender` skill. Only `over_max_credits` needs a higher total.

## How the script runs

SwarmRender runs the build script once in Blender’s default scene without network access. Every GPU opens the saved result, so procedural variations made during the build are the same on every frame.

- Work in metres and in real sizes: light falloff and depth of field only look right that way.
- Files it opens must be sent along: `--include textures/`, or an upload's `manifest_id`. They're in the working folder under the same names.
- Bake simulations and use keyframes. Consecutive frames can run on different machines, so don’t rely on a handler’s state carrying over.
- `scene.camera`, `frame_start` and `frame_end` must be set. Cuts are timeline markers with cameras, as in the example: one render, one film, nothing to join.

SwarmRender's Blender comes with a starter kit of public-domain skies and materials. `import swarm_kit as kit`, then `kit.light("studio_small_09")`, or `kit.apply(thing, "oak_veneer_01")`. There are studios (`studio_small_03`, `brown_photostudio_02`, `cyclorama_hard_light`), skies (`kloofendal_48d_partly_cloudy_puresky`, `overcast_soil_puresky`, `belfast_sunset_puresky`, `dikhololo_night`) and materials such as `dark_wood`, `marble_01`, `brown_leather`, `concrete_floor_worn_001` and `rusty_metal_02`. It isn't in a Blender on the user's computer.

## What makes it look good

**Composition.** One subject per shot, and it's the brightest or sharpest thing in it. Put it a third of the way across, with room in the direction it faces or falls. Something soft in the foreground and something dark behind give depth. Keep the horizon out of the subject's head.

**Light.** One big soft key from the side, about 45° round and above. A thin cool rim from behind to cut the subject from the background. Fill with almost nothing. Bigger lights are softer; shiny things show the light's shape, so make it a nice shape. Dark subjects are drawn by their reflections: light what they reflect. Never light from the camera.

**Camera.** 35 mm for a place, 50 for a thing, 85 for a face or a product. Low angles make things grand. Move slowly and for a reason: a push in, a slide past, a rise. 5 to 15 cm of travel is plenty for something you could hold. Ease in and out, and cut while things are still moving.

**Motion.** Things have weight. A fall starts slowly and ends fast, then one small bounce. Overlap: the camera settles after the subject does. Hold the last picture for a second.

**Material.** Nothing is perfectly smooth, clean or sharp: bevel every edge, and keep roughness between 0.2 and 0.6 unless it's meant to be a mirror. Black is 0.01, white is 0.8. Two or three colours in the whole film.

## Small things worth copying

Read this frame's framing without rendering: where a point lands in the picture, 0 to 1 from the bottom left.

```python
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

def in_view(thing, frame):
    scene = bpy.context.scene
    scene.frame_set(frame)
    corners = [thing.matrix_world @ Vector(c) for c in thing.bound_box]
    spots = [world_to_camera_view(scene, scene.camera, c) for c in corners]
    return all(0.03 < s.x < 0.97 and 0.03 < s.y < 0.97 and s.z > 0 for s in spots)

for thing in bpy.context.scene.objects:
    if thing.type == "MESH":
        print(thing.name, in_view(thing, bpy.context.scene.frame_start))
```

A roughness that isn't the same everywhere, which is most of what makes a surface real:

```python
import bpy

def worn(material, low=0.25, high=0.5, scale=12):
    nodes, links = material.node_tree.nodes, material.node_tree.links
    shader = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
    noise, spread, place = (nodes.new(f"ShaderNode{n}") for n in ("TexNoise", "MapRange", "TexCoord"))
    noise.inputs["Scale"].default_value, noise.inputs["Detail"].default_value = scale, 8
    spread.inputs["To Min"].default_value, spread.inputs["To Max"].default_value = low, high
    links.new(place.outputs["Object"], noise.inputs["Vector"])
    links.new(noise.outputs["Fac"], spread.inputs["Value"])
    links.new(spread.outputs["Result"], shader.inputs["Roughness"])

for material in bpy.data.materials:
    if material.node_tree and any(n.type == "BSDF_PRINCIPLED" for n in material.node_tree.nodes):
        worn(material)
```

A title in the film, facing the camera of its shot:

```python
import bpy

scene = bpy.context.scene
words = bpy.data.curves.new("Title", "FONT")
words.body, words.align_x, words.align_y = "Checkmate", "CENTER", "CENTER"
words.size, words.extrude, words.bevel_depth = 0.02, 0.0008, 0.0002
title = bpy.data.objects.new("Title", words)
title.parent, title.location = scene.camera, (0, -0.06, -0.4)  # 40 cm in front of the lens
glow = bpy.data.materials.new("Title")
glow.use_nodes = True
shader = next(n for n in glow.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
shader.inputs["Emission Color"].default_value, shader.inputs["Emission Strength"].default_value = (1, 0.95, 0.85, 1), 2
words.materials.append(glow)
scene.collection.objects.link(title)
```

## What goes wrong

| You see | It's usually | Do |
| --- | --- | --- |
| Black | The camera is inside something, or a light points the wrong way | `turnaround` shows the scene from outside; aim lights at the subject |
| Everything blurred | Real depth of field up close: at 30 cm even f/2.8 is a sliver | f/8 to f/11 for small things, and focus on an object, not a distance |
| Flat and grey | Light from the front, or too much world light | One key from the side; world strength under 0.5 |
| Plastic toys | No bevels, one roughness, pure colours | Bevel, `worn`, darker and less saturated |
| Burnt white | Lights too strong for their distance | Halve the watts: a lamp 70 cm away needs about 10 W |
| Facets on round things | Too few points | `shade_smooth()` and a Subdivision modifier |
| It floats | No contact shadow | Put it on the ground: check its lowest point's z |
| The subject is cut off | A guess at the framing | `in_view` for the first and last frame of each shot |
| Speckles in the dark | Tiny bright lights, glass, few samples | Bigger lights; `standard` and up are denoised |
| `Action` has no attribute `fcurves` | Blender 5 moved animation into layers | Use `curves()` from the example |

## Sound

The render is silent. To add music, `ffmpeg -i film.mp4 -i music.wav -c:v copy -c:a aac -shortest out.mp4` here, or let SwarmRender do it, which is free: `swarmrender upload music.wav --json` gives the file's `sha256`, and then `assemble(job_ids=[…], audio_sha256=…)`. `assemble` also joins separate renders in order. Only use music the user has the right to.
