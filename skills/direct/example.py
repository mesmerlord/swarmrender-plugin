import math
import bpy
from mathutils import Vector

# ── A clean scene ──
for thing in list(bpy.data.objects):
    bpy.data.objects.remove(thing, do_unlink=True)
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.samples, scene.cycles.use_denoising = 128, True
scene.render.resolution_x, scene.render.resolution_y = 1920, 1080
scene.render.fps = 24
scene.render.use_motion_blur = True
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"


# ── Tools: the same in Blender 4.2 to 5.3 ──
def add(name, data, at=(0, 0, 0)):
    thing = bpy.data.objects.new(name, data)
    thing.location = at
    scene.collection.objects.link(thing)
    return thing


def aim(thing, target):
    """Points a camera or a light: both look down their own -Z."""
    thing.rotation_euler = (Vector(target) - thing.location).to_track_quat("-Z", "Y").to_euler()


def material(name, color, roughness=0.4, metallic=0.0, **more):
    """`more`: any other input of Principled BSDF, by name: **{"Coat Weight": 1.0}"""
    made = bpy.data.materials.new(name)
    made.use_nodes = True
    shader = next(n for n in made.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    values = {"Base Color": (*color, 1), "Roughness": roughness, "Metallic": metallic, **more}
    for key, value in values.items():
        shader.inputs[key].default_value = value
    return made


def turned(name, profile, look, at=(0, 0, 0), sides=48):
    """A shape turned on a lathe from (radius, height) points: bottles, cups, lamps, chess pieces."""
    rings = len(profile)
    spots = [(r * math.cos(a), r * math.sin(a), z) for a in (2 * math.pi * i / sides for i in range(sides)) for r, z in profile]
    faces = [(i * rings + k, (i + 1) % sides * rings + k, (i + 1) % sides * rings + k + 1, i * rings + k + 1) for i in range(sides) for k in range(rings - 1)]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(spots, [], faces)
    mesh.materials.append(look)
    mesh.shade_smooth()
    thing = add(name, mesh, at)
    thing.modifiers.new("Close the ends", "WELD").merge_threshold = 1e-5
    bevel = thing.modifiers.new("Round every edge", "BEVEL")  # nothing real is razor sharp
    bevel.width, bevel.segments, bevel.limit_method, bevel.angle_limit = 0.0005, 2, "ANGLE", math.radians(35)
    smooth = thing.modifiers.new("Smooth", "SUBSURF")
    smooth.levels = smooth.render_levels = 2
    return thing


def softbox(name, at, target, size, watts, color=(1, 1, 1)):
    light = bpy.data.lights.new(name, "AREA")
    light.shape, light.size, light.size_y = "RECTANGLE", size[0], size[1]
    light.energy, light.color = watts, color
    thing = add(name, light, at)
    aim(thing, target)
    return thing


def curves(thing):
    """Its animation curves. Blender 5 moved them into layers."""
    action = thing.animation_data.action
    if hasattr(action, "fcurves"):
        return action.fcurves
    return action.layers[0].strips[0].channelbag(thing.animation_data.action_slot).fcurves


def move(thing, path, keys, easing="SINE"):
    """keys: {frame: value}. Eases in and out between them."""
    for frame, value in keys.items():
        setattr(thing, path, value)
        thing.keyframe_insert(path, frame=frame)
    for curve in curves(thing):
        for key in curve.keyframe_points:
            key.interpolation, key.easing = easing, "EASE_IN_OUT"


def shot(name, first, start, end, look_at, frames, lens=50, fstop=2.8):
    """A camera that glides from `start` to `end` with its eye on one spot, and a cut to it at frame `first`."""
    data = bpy.data.cameras.new(name)
    data.lens, data.clip_start = lens, 0.001
    camera = add(name, data, start)
    target = add(f"{name} target", None, look_at)
    eye = camera.constraints.new("TRACK_TO")
    eye.target, eye.track_axis, eye.up_axis = target, "TRACK_NEGATIVE_Z", "UP_Y"
    data.dof.use_dof, data.dof.focus_object, data.dof.aperture_fstop = True, target, fstop
    move(camera, "location", {first: start, first + frames - 1: end})
    scene.timeline_markers.new(name, frame=first).camera = camera
    return camera


# ── The set: real sizes, in metres ──
ivory = material("Ivory", (0.78, 0.69, 0.55), roughness=0.28, **{"Coat Weight": 0.6, "Coat Roughness": 0.08})
ebony = material("Ebony", (0.012, 0.009, 0.008), roughness=0.24, **{"Coat Weight": 0.8, "Coat Roughness": 0.06})
board = material("Board", (0.5, 0.3, 0.16), roughness=0.3, **{"Coat Weight": 0.4})
nodes, links = board.node_tree.nodes, board.node_tree.links
squares = nodes.new("ShaderNodeTexChecker")
squares.inputs["Scale"].default_value = 20  # squares of 5 cm
squares.inputs["Color1"].default_value, squares.inputs["Color2"].default_value = (0.42, 0.24, 0.12, 1), (0.05, 0.022, 0.012, 1)
place = nodes.new("ShaderNodeTexCoord")
links.new(place.outputs["Object"], squares.inputs["Vector"])
links.new(squares.outputs["Color"], next(n for n in nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"])

bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, -0.01))
slab = bpy.context.object
slab.scale = (0.4, 0.4, 0.02)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
slab.data.materials.append(board)
edge = slab.modifiers.new("Round every edge", "BEVEL")
edge.width, edge.segments = 0.003, 4
bpy.ops.mesh.primitive_plane_add(size=6, location=(0, 0, -0.02))
bpy.context.object.data.materials.append(material("Table", (0.02, 0.018, 0.017), roughness=0.45))

FOOT = [(0, 0), (0.0165, 0), (0.017, 0.003), (0.0155, 0.007), (0.0125, 0.009), (0.0135, 0.012), (0.009, 0.016)]
PAWN = FOOT + [(0.0065, 0.026), (0.006, 0.032), (0.0095, 0.034), (0.006, 0.036), (0.0085, 0.041), (0.0095, 0.046), (0.0085, 0.051), (0.005, 0.0545), (0, 0.0555)]
KING = FOOT + [(0.0072, 0.035), (0.0065, 0.058), (0.0115, 0.061), (0.0075, 0.064), (0.0105, 0.082), (0.011, 0.086), (0.006, 0.09), (0.0025, 0.0915), (0.0032, 0.095), (0, 0.0985)]


def square(file, rank):
    return ((file - 3.5) * 0.05, (rank - 3.5) * 0.05, 0)


for file, rank in ((1, 2), (2, 1), (4, 2), (5, 1), (6, 2)):
    turned("White pawn", PAWN, ivory, square(file, rank))
for file, rank in ((0, 5), (2, 6), (5, 6), (7, 5)):
    turned("Black pawn", PAWN, ebony, square(file, rank))
turned("White king", KING, ivory, square(3, 3))
king = turned("Black king", KING, ebony, square(4, 5))

# ── Light: one big soft key from the side, a cool rim from behind, and hardly anything else ──
softbox("Key", (-0.7, -0.25, 0.75), (0, 0, 0.03), (0.6, 0.6), 9, (1, 0.9, 0.78))
softbox("Rim", (0.5, 0.8, 0.45), (0, 0, 0.05), (0.8, 0.25), 8, (0.7, 0.83, 1))
scene.world = scene.world or bpy.data.worlds.new("World")
scene.world.use_nodes = True
air = next(n for n in scene.world.node_tree.nodes if n.type == "BACKGROUND")
air.inputs["Color"].default_value, air.inputs["Strength"].default_value = (0.05, 0.06, 0.08, 1), 0.4

# ── The film: three shots, each with one thing to look at ──
kx, ky, _ = king.location
shot("1 the board", 1, (0.4, -0.5, 0.24), (0.27, -0.5, 0.2), (0, 0, 0.035), 72, lens=50, fstop=8)
shot("2 face to face", 73, (0.4, -0.3, 0.1), (0.36, -0.34, 0.085), (0, 0.025, 0.058), 60, lens=85, fstop=11)
shot("3 the end", 133, (0.26, -0.22, 0.12), (0.22, -0.2, 0.085), (kx + 0.035, ky, 0.045), 84, lens=55, fstop=8)

# The king falls, turning on the edge of his foot: slowly, then all at once, with one small bounce.
foot = add("Foot", None, (kx + 0.0165, ky, 0))
king.parent, king.location = foot, (-0.0165, 0, 0)
down = math.radians(88)
move(foot, "rotation_euler", {150: (0, 0, 0), 174: (0, down, 0), 179: (0, down - 0.09, 0), 185: (0, down, 0)}, "QUAD")
for curve in curves(foot):
    curve.keyframe_points[0].easing = "EASE_IN"

scene.frame_start, scene.frame_end = 1, 216
scene.camera = scene.timeline_markers[0].camera
