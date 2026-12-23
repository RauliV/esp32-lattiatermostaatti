import bpy, sys, math
from mathutils import Vector, Matrix
args = sys.argv[sys.argv.index("--")+1:]
out, loc, tgt = args[0], Vector(map(float, args[1].split(","))), Vector(map(float, args[2].split(",")))
items = args[3:]
bpy.ops.wm.read_factory_settings(use_empty=True)
for it in items:
    path, col, ofs = it.split("|")
    bpy.ops.wm.stl_import(filepath=path)
    ob = bpy.context.selected_objects[0]
    ob.color = tuple(float(c) for c in col.split(",")) + (1,)
    ob.location = Vector(map(float, ofs.split(",")))
sc = bpy.context.scene
sc.render.engine = "BLENDER_WORKBENCH"; sc.display.shading.light = "STUDIO"; sc.display.shading.color_type = "OBJECT"
sc.display.shading.show_cavity = True; sc.display.shading.show_object_outline = True
sc.render.resolution_x, sc.render.resolution_y = 1100, 800
sc.world = bpy.data.worlds.new("w"); sc.world.color = (0.85, 0.85, 0.84); sc.display.shading.background_type = "WORLD"
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
f = (tgt - loc).normalized(); r = f.cross(Vector((0, 0, 1))).normalized(); u = r.cross(f)
cam.location = loc; cam.rotation_euler = Matrix((r, u, -f)).transposed().to_euler(); cam.data.lens = 45
sc.render.filepath = out; bpy.ops.render.render(write_still=True)
