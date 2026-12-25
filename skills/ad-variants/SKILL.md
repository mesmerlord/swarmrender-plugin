---
name: ad-variants
description: Make many versions of one 3D ad or product shot with SwarmRender under a single budget, changing the headline, colours, label, product or format while everything else stays the same. Use when the user wants variants, localized versions, A/B tests, several aspect ratios, or the same render for a list of products.
---

# Ad variants

Get the base scene approved before making variants. Show the cost of each version and the maximum for the full batch.

The `swarmrender` skill has the commands and the errors. **No render without the user's yes to the total.**

## 1. Get the base right

Check whether the assets are confidential before uploading. For private work, pass `--lane private` on the first upload. Never use `--open-private`. If the CLI reports `outside_files`, get approval for each folder before passing `--from <folder>`.

Make or upload the scene, preview it, and have the user approve the picture before any variant exists: a mistake here is paid for in every version. See the `direct` skill for a new scene and `render-my-blend` for theirs. Things that will change need names of their own, such as `Headline`, `Paint` and `Label`.

## 2. Write the list

A table with a short name per version and what changes. Show it to the user.

| Name | Headline | Paint | Format |
| --- | --- | --- | --- |
| `red-wide` | Fast. | red | 16:9 |
| `red-tall` | Fast. | red | 9:16 |
| `de-blue-tall` | Schnell. | blue | 9:16 |

Count first. Five colours, three sizes and four languages is sixty films, and usually six of them answer the question. Say which you'd start with. Change one thing at a time if they want to learn what works.

## 3. One patch per version

A patch is a script that runs once on the base and makes a new scene. The base never changes. Write one file per version, named after it, from this one, and keep only what it needs:

```python
import bpy

HEADLINE, PAINT, SIZE = "Schnell.", (0.02, 0.09, 0.6), (1080, 1920)
scene = bpy.context.scene

# The words: a text object keeps its font, size and material.
bpy.data.objects["Headline"].data.body = HEADLINE

# The colour, in linear light: a brand's #hex has to be converted.
shader = next(n for n in bpy.data.materials["Paint"].node_tree.nodes if n.type == "BSDF_PRINCIPLED")
socket = shader.inputs["Base Color"]
for link in list(socket.links):
    bpy.data.materials["Paint"].node_tree.links.remove(link)
socket.default_value = (*PAINT, 1)

# The format. HORIZONTAL keeps the same things in view from side to side, and adds room above and below.
scene.render.resolution_x, scene.render.resolution_y = SIZE
for lens in bpy.data.cameras:  # every one: the film may cut between them
    lens.sensor_fit = "HORIZONTAL"
```

A brand colour from its hex code:

```python
def linear(code):
    parts = [int(code.lstrip("#")[i : i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in parts)

print(linear("#f0ff66"))
```

Another label or product picture is sent with the patch. It opens it by the path from the patch's own folder, so keep the patches beside `labels/`, not in a folder of their own:

```python
import bpy

node = next(n for n in bpy.data.materials["Label"].node_tree.nodes if n.type == "TEX_IMAGE")
new = bpy.data.images.load("labels/de.png")
new.colorspace_settings.name = node.image.colorspace_settings.name if node.image else "sRGB"
node.image = new
```

Then, for each:

```bash
swarmrender scene scn_BASE --patch de-blue-tall.py --include labels/de.png --name de-blue-tall --json
swarmrender preview scn_… --frames 1 --json
```

Leave `--include` out when the patch opens no file. With MCP: `scene(action="create", scene_id=…, patch={"type": "bpy", "code": …}, manifest_id=…, name="de-blue-tall")`, where `manifest_id` is the upload with the files, `labels/de.png` among them.

**Look at every version**, not a sample. What breaks: long words leaving the frame, a headline off screen in 9:16, a dark product on a dark background, a label upside down or stretched. Tall and square formats often need the camera further back or the headline moved: do it in the patch.

## 4. One price, one yes

Quote each version. The frame range, lane and outputs are set here:

```bash
swarmrender quote scn_… --frames 1-120 --json
```

Show the estimate and `credits_max` for each variant at the requested preset. Add up the approved base limits plus any contingency per render. Ask for approval of the total before submitting. If it exceeds the budget, offer fewer versions, fewer frames or a cheaper preset.

Quote after the user approves the pictures. Check `expires_at` before submitting. On `rate_limited`, wait as directed.

## 5. Render them together

```bash
swarmrender render qt_… qt_… qt_… --preset standard --max-credits "$APPROVED_BASE_TOTAL" --yes --out ads --json
```

`--max-credits` sets the batch’s base budget. `--contingency` adds to that limit per render. With MCP, start each render with its own limit and verify the combined total before spending.

Check each render individually. Use `problem.code` to explain a stop. Follow the `swarmrender` skill and ask again before resuming. Only `over_max_credits` needs a higher total.

## 6. Hand them over

Each comes back in its own folder in `ads/`, named after its version. Check a frame of each against the table: the right words in the right language, the right colour, the right format. Give the user the table again with a file and the credits charged on each line.
