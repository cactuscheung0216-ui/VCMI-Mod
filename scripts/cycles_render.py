import bpy, math, os
from mathutils import Vector, Matrix, Euler
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

def setup_cycles_stage(w, h, scale_px, origin_px, az=0.48, el=0.115, samples=20):
    """Configure RTX 3090 Cycles OPTIX stage with exact orthographic projection matching HoMM3 sprite anchors."""
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    prefs = bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type = 'OPTIX'
    prefs.get_devices()
    for d in prefs.devices:
        d.use = (d.type == 'OPTIX')
    sc.cycles.device = 'GPU'
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    sc.cycles.denoiser = 'OPTIX'
    sc.cycles.max_bounces = 4
    sc.cycles.diffuse_bounces = 2
    sc.cycles.glossy_bounces = 2
    sc.cycles.transmission_bounces = 2
    sc.cycles.transparent_max_bounces = 4
    sc.render.use_persistent_data = False
    sc.render.resolution_x = w
    sc.render.resolution_y = h
    sc.render.resolution_percentage = 100
    sc.render.film_transparent = True
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGBA'
    sc.render.image_settings.compression = 15
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'AgX - Punchy'
    sc.view_settings.exposure = 0.48

    # World skylight (cool astral blue-violet shadow fill + warm ground bounce)
    world = bpy.data.worlds.get('CyclesStageWorld') or bpy.data.worlds.new('CyclesStageWorld')
    sc.world = world
    world.use_nodes = True
    nt = world.node_tree
    bg = nt.nodes.get('Background')
    bg.inputs['Color'].default_value = (0.28, 0.25, 0.44, 1.0)
    bg.inputs['Strength'].default_value = 0.72

    # Remove old lights/cams if any
    for o in list(bpy.data.objects):
        if o.type in ('LIGHT', 'CAMERA'):
            bpy.data.objects.remove(o, do_unlink=True)

    # 1. Warm heroic top-left key sun (casts crisp self-shadows on face, armor, wings!)
    sun_d = bpy.data.lights.new('HeroSun', type='SUN')
    sun_d.energy = 4.8
    sun_d.color = (1.0, 0.94, 0.84)
    sun_d.angle = math.radians(6.0)
    sun_o = bpy.data.objects.new('HeroSun', sun_d)
    bpy.context.collection.objects.link(sun_o)
    sun_o.rotation_euler = Euler((math.radians(46), math.radians(-16), math.radians(-32)))

    # 2. Cool astral side-back rim light (sculpts dark purple/black silhouettes)
    rim_d = bpy.data.lights.new('AstralRim', type='AREA')
    rim_d.energy = 110.0
    rim_d.color = (0.64, 0.58, 1.0)
    rim_d.size = 3.5
    rim_o = bpy.data.objects.new('AstralRim', rim_d)
    bpy.context.collection.objects.link(rim_o)
    rim_o.location = (-2.8, 3.2, 2.8)
    rim_o.rotation_euler = (Vector((0, 0, 1.1)) - rim_o.location).to_track_quat('-Z', 'Y').to_euler()

    # 3. Soft front-low bounce fill so faces are luminous & readable
    fill_d = bpy.data.lights.new('FaceFill', type='AREA')
    fill_d.energy = 42.0
    fill_d.color = (0.98, 0.92, 0.90)
    fill_d.size = 2.8
    fill_o = bpy.data.objects.new('FaceFill', fill_d)
    bpy.context.collection.objects.link(fill_o)
    fill_o.location = (2.6, -2.6, 1.6)
    fill_o.rotation_euler = (Vector((0, 0, 1.3)) - fill_o.location).to_track_quat('-Z', 'Y').to_euler()

    # Exact orthographic camera matching studio.py's cam matrix:
    # right = (cos(az), sin(az), 0)
    # up    = (-sin(az)*sin(el), cos(az)*sin(el), cos(el))
    # fwd   = (-sin(az)*cos(el), cos(az)*cos(el), -sin(el))  (camera looks along -Z)
    cam_d = bpy.data.cameras.new('HeroCam')
    cam_d.type = 'ORTHO'
    cam_d.sensor_fit = 'HORIZONTAL'
    cam_d.ortho_scale = w / float(scale_px)
    cam_d.shift_x = (w * 0.5 - origin_px[0]) / float(w)
    cam_d.shift_y = (origin_px[1] - h * 0.5) / float(w)
    cam_o = bpy.data.objects.new('HeroCam', cam_d)
    bpy.context.collection.objects.link(cam_o)
    sc.camera = cam_o
    set_camera_angle(cam_o, az, el)
    return sc, cam_o

def set_camera_angle(cam_o, az, el):
    rx = Vector((math.cos(az), math.sin(az), 0.0))
    uy = Vector((-math.sin(az) * math.sin(el), math.cos(az) * math.sin(el), math.cos(el)))
    # Camera local +Z points TOWARD viewer (opposite of look direction)
    cz = Vector((-math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), -math.sin(el)))
    # Wait: in studio.py, view depth is (sin(az)*cos(el), -cos(az)*cos(el), sin(el)), check right x up:
    cz = rx.cross(uy).normalized()
    dist = 10.0
    cam_o.location = cz * dist
    rot_m = Matrix((
        (rx.x, uy.x, cz.x),
        (rx.y, uy.y, cz.y),
        (rx.z, uy.z, cz.z),
    ))
    cam_o.rotation_euler = rot_m.to_euler()

def render_cycles_img(tmp_path):
    sc = bpy.context.scene
    sc.render.filepath = str(Path(tmp_path).resolve())
    bpy.ops.render.render(write_still=True)
    return Image.open(tmp_path).convert('RGBA')
