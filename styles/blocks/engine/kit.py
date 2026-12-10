"""The building pieces every character, prop and place is made of: colors, materials and meshes (all generated, no files).

Units: 1 = about half a person (a character is ~1.9 tall). Z is up. Characters and fronts of things face -Y, where the camera is.
"""
import math
import random

import bmesh
import bpy
from mathutils import Vector

_mats, _meshes = {}, {}


def reset():
    """An empty file for each scene."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _mats.clear()
    _meshes.clear()


def rgb(c):
    """'#ff8800' -> linear RGBA (Blender works in linear light)."""
    if not isinstance(c, str):
        return (*c[:3], 1.0)
    c = c.lstrip('#')
    v = [int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return (*[x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in v], 1.0)


def mat(color, rough=0.62, glow=0.0, metal=0.0, noise=0.0, scale=6.0):
    """A material. glow > 0: it shines (lamps, lit windows, captions). noise: soft variation of the color (grass, wood, plaster)."""
    key = (color, rough, glow, metal, noise, scale)
    if key in _mats:
        return _mats[key]
    m = bpy.data.materials.new(str(key))
    if m.node_tree is None or not m.node_tree.nodes:
        m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    if glow:
        n = nt.nodes.new('ShaderNodeEmission')
        n.inputs['Color'].default_value = rgb(color)
        n.inputs['Strength'].default_value = glow
        nt.links.new(n.outputs[0], out.inputs['Surface'])
    else:
        n = nt.nodes.new('ShaderNodeBsdfPrincipled')
        n.inputs['Base Color'].default_value = rgb(color)
        n.inputs['Roughness'].default_value = rough
        n.inputs['Metallic'].default_value = metal
        if noise:
            tc, tx, rp = (nt.nodes.new(x) for x in ('ShaderNodeTexCoord', 'ShaderNodeTexNoise', 'ShaderNodeValToRGB'))
            tx.inputs['Scale'].default_value = scale
            tx.inputs['Detail'].default_value = 3
            base = rgb(color)
            rp.color_ramp.elements[0].position, rp.color_ramp.elements[1].position = 0.35, 0.65
            rp.color_ramp.elements[0].color = (*[x * (1 - noise) for x in base[:3]], 1)
            rp.color_ramp.elements[1].color = (*[min(1, x * (1 + noise)) for x in base[:3]], 1)
            nt.links.new(tc.outputs['Object'], tx.inputs['Vector'])
            nt.links.new(tx.outputs[0], rp.inputs[0])
            nt.links.new(rp.outputs['Color'], n.inputs['Base Color'])
        nt.links.new(n.outputs[0], out.inputs['Surface'])
    _mats[key] = m
    return m


def paint(bands, high):
    """Painted cloth for a block this high: colors in bands from the bottom up, with soft folds and darker edges.
    bands: [(where it starts, 0..1; color; 1 = cloth, 0 = smooth, like skin), ...]"""
    key = ('paint', tuple(bands), high)
    if key in _mats:
        return _mats[key]
    m = bpy.data.materials.new('paint')
    if m.node_tree is None or not m.node_tree.nodes:
        m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N, L = nt.nodes.new, nt.links.new

    def op(kind, a, b=None):
        n = N('ShaderNodeMath')
        n.operation = kind
        for i, v in enumerate((a, b)):
            if v is not None and not isinstance(v, (int, float)):
                L(v, n.inputs[i])
            elif v is not None:
                n.inputs[i].default_value = v
        return n.outputs[0]

    def span(v, a, b, c, d):
        n = N('ShaderNodeMapRange')
        n.interpolation_type = 'SMOOTHSTEP'
        L(v, n.inputs[0])
        for i, x in enumerate((a, b, c, d)):
            n.inputs[i + 1].default_value = x
        return n.outputs[0]
    tc, at, gen, ramp = N('ShaderNodeTexCoord'), N('ShaderNodeSeparateXYZ'), N('ShaderNodeSeparateXYZ'), N('ShaderNodeValToRGB')
    L(tc.outputs['Object'], at.inputs[0])
    L(tc.outputs['Generated'], gen.inputs[0])
    L(op('ADD', op('DIVIDE', at.outputs[2], high), 0.5), ramp.inputs[0])
    cr = ramp.color_ramp
    cr.interpolation = 'CONSTANT'
    cr.elements.remove(cr.elements[1])
    for i, (pos, color, cloth) in enumerate(sorted(bands)):
        e = cr.elements[0] if i == 0 else cr.elements.new(pos)
        e.position, e.color = pos, (*rgb(color)[:3], cloth)
    # folds: noise stretched across the block; edges: the middle one of the three distances to the sides
    mp, tx = N('ShaderNodeMapping'), N('ShaderNodeTexNoise')
    mp.inputs['Rotation'].default_value = (0, 0.5, 0)
    mp.inputs['Scale'].default_value = (1.6, 1.6, 3.4)
    tx.inputs['Scale'].default_value, tx.inputs['Detail'].default_value, tx.inputs['Distortion'].default_value = 1.6, 1, 0.3
    L(tc.outputs['Object'], mp.inputs[0])
    L(mp.outputs[0], tx.inputs['Vector'])
    a, b, c = (op('SUBTRACT', 0.5, op('ABSOLUTE', op('SUBTRACT', gen.outputs[i], 0.5))) for i in range(3))
    edge = op('MAXIMUM', op('MINIMUM', a, b), op('MINIMUM', op('MAXIMUM', a, b), c))
    tone = op('MULTIPLY', span(tx.outputs[0], 0.3, 0.7, 0.87, 1.05), span(edge, 0.0, 0.1, 0.72, 1.0))
    tone = op('ADD', op('MULTIPLY', op('SUBTRACT', tone, 1.0), ramp.outputs['Alpha']), 1.0)
    sc, bs, out = N('ShaderNodeVectorMath'), N('ShaderNodeBsdfPrincipled'), N('ShaderNodeOutputMaterial')
    sc.operation = 'SCALE'
    L(ramp.outputs['Color'], sc.inputs[0])
    L(tone, sc.inputs['Scale'])
    L(sc.outputs[0], bs.inputs['Base Color'])
    bs.inputs['Roughness'].default_value = 0.75
    L(bs.outputs[0], out.inputs['Surface'])
    _mats[key] = m
    return m


def empty(name, parent=None, at=(0, 0, 0)):
    o = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(o)
    o.parent = parent
    o.location = at
    return o


def obj(mesh, m, parent=None, at=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1), name=None):
    """An object from a mesh. The material sits on the object, so many objects share one mesh. rot in degrees."""
    o = bpy.data.objects.new(name or mesh.name, mesh)
    bpy.context.scene.collection.objects.link(o)
    if not mesh.materials:
        mesh.materials.append(None)
    o.material_slots[0].link = 'OBJECT'
    o.material_slots[0].material = m if not isinstance(m, str) else mat(m)
    o.parent, o.location, o.scale = parent, at, scale
    o.rotation_euler = [math.radians(a) for a in rot]
    return o


def _from_bmesh(bm, key, normals=None, smooth=True):
    me = bpy.data.meshes.new(str(key))
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = smooth
    if normals:
        me.normals_split_custom_set_from_vertices(normals(me))
    _meshes[key] = me
    return me


def box_mesh(x, y, z, r=0.05, taper=1.0):
    """A rounded box centered on the origin. taper: how wide the bottom is compared with the top."""
    r = min(r, 0.49 * min(x, y, z))
    key = ('box', round(x, 4), round(y, 4), round(z, 4), round(r, 4), round(taper, 3))
    if key in _meshes:
        return _meshes[key]
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        v.co = Vector((v.co.x * x, v.co.y * y, v.co.z * z))
    if r > 1e-4:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=r, segments=3, profile=0.5, affect='EDGES')

    def normals(me):
        # a rounded box's exact normal: away from the inner box. It keeps the faces flat and the edges soft
        out = []
        core = [x / 2 - r, y / 2 - r, z / 2 - r]
        for v in me.vertices:
            d = Vector([c - max(-k, min(k, c)) for c, k in zip(v.co, core)])
            out.append(d.normalized() if d.length > 1e-6 else Vector((0, 0, 1)))
        if taper != 1.0:
            for v in me.vertices:
                k = 1 + (taper - 1) * (0.5 - v.co.z / z)
                v.co.x *= k
                v.co.y *= 1 + (k - 1) * 0.5
        return out
    return _from_bmesh(bm, key, normals if r > 1e-4 else None, smooth=r > 1e-4)


def box(size, m, parent=None, at=(0, 0, 0), rot=(0, 0, 0), r=0.05, taper=1.0, name=None):
    return obj(box_mesh(*size, r, taper), m, parent, at, rot, name=name)


def ball(size, m, parent=None, at=(0, 0, 0), rot=(0, 0, 0), name=None):
    """An ellipsoid: size is its full width, depth and height."""
    key = ('ball',)
    me = _meshes.get(key)
    if me is None:
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=14, radius=0.5)
        me = _from_bmesh(bm, key)
    size = (size,) * 3 if isinstance(size, (int, float)) else size
    return obj(me, m, parent, at, rot, size, name)


def tube(r, h, m, parent=None, at=(0, 0, 0), rot=(0, 0, 0), top=None, sides=20, name=None):
    """A cylinder (or a cone, with top = the radius above) centered on the origin."""
    top = r if top is None else top
    key = ('tube', round(r, 4), round(h, 4), round(top, 4), sides)
    me = _meshes.get(key)
    if me is None:
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=sides, radius1=r, radius2=max(top, 1e-4), depth=h)
        me = _from_bmesh(bm, key, smooth=False)
        for p in me.polygons:
            p.use_smooth = len(p.vertices) == 4
        for e in me.edges:      # sharp rims, smooth side
            e.use_edge_sharp = abs(me.vertices[e.vertices[0]].co.z - me.vertices[e.vertices[1]].co.z) < 1e-5
    return obj(me, m, parent, at, rot, name=name)


def flat(points, m, parent=None, at=(0, 0, 0), rot=(0, 0, 0), name=None):
    """A flat shape drawn on the XZ plane, facing -Y (faces, signs, decals). points: its outline, [(x, z), ...]."""
    key = ('flat', tuple((round(a, 4), round(b, 4)) for a, b in points))
    me = _meshes.get(key)
    if me is None:
        area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(points, points[1:] + points[:1]))
        pts = points if area > 0 else points[::-1]
        me = bpy.data.meshes.new('flat')
        me.from_pydata([(x, 0, z) for x, z in pts], [], [tuple(range(len(pts)))])
        _meshes[key] = me
    return obj(me, m, parent, at, rot, name=name)


def oval(w, h, n=28, a0=0.0, a1=360.0):
    """The outline of an ellipse (or of a piece of it, from a0 to a1 degrees)."""
    full = abs(a1 - a0) >= 360
    k = n if full else n + 1
    return [(w / 2 * math.cos(math.radians(a0 + (a1 - a0) * i / n)), h / 2 * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(k)]


def arc(w, h, thick, n=16):
    """A curved stroke with round ends: h > 0 smiles, h < 0 frowns."""
    mid = [(w * (i / n - 0.5), h * ((2 * i / n - 1) ** 2) - h / 2) for i in range(n + 1)]
    up, dn = [], []
    for i, (x, z) in enumerate(mid):
        a, b = mid[max(0, i - 1)], mid[min(n, i + 1)]
        dx, dz = b[0] - a[0], b[1] - a[1]
        q = math.hypot(dx, dz)
        t = thick / 2 * math.sqrt(max(0.12, 1 - abs(2 * i / n - 1) ** 6))
        up.append((x - dz / q * t, z + dx / q * t))
        dn.append((x + dz / q * t, z - dx / q * t))
    return dn + up[::-1]


_font = {}


def text(body, m, parent=None, at=(0, 0, 0), rot=(90, 0, 0), size=0.3, depth=0.0, outline=0.0, font=None):
    """Real text (signs, captions), centered. It stands up facing -Y by default."""
    cu = bpy.data.curves.new('text', 'FONT')
    cu.body, cu.size = body, size
    cu.align_x, cu.align_y = 'CENTER', 'CENTER'
    cu.extrude, cu.offset = depth, outline
    cu.resolution_u = 5
    path = font or _font.get('path')
    if path:
        cu.font = bpy.data.fonts.load(path, check_existing=True)
    o = bpy.data.objects.new('text', cu)
    bpy.context.scene.collection.objects.link(o)
    cu.materials.append(m if not isinstance(m, str) else mat(m))
    o.parent, o.location = parent, at
    o.rotation_euler = [math.radians(a) for a in rot]
    return o


def use_font(path):
    _font['path'] = path


def rng(*seed):
    """Randomness that is the same in every frame and on every computer."""
    return random.Random('/'.join(map(str, seed)))


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def smooth(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


def pop(x, over=1.6):
    """0 -> 1 going a little past the end and back: what makes a move feel alive."""
    x = clamp(x)
    return 1 + (over + 1) * (x - 1) ** 3 + over * (x - 1) ** 2


def mix(a, b, k):
    return a + (b - a) * k
