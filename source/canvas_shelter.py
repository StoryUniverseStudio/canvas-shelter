"""The canvas shelter: how the sheet hangs, and where every rope and peg goes. Imported by build.py.

drape.json holds the resting shape of a plain grid of cloth, simulated once by drape.py. Everything else is worked out from it. Nothing moves at run time.
"""
import json, math, os, random
import bpy
from mathutils import Vector

NAME = 'Canvas shelter'
HERE = os.path.dirname(os.path.abspath(__file__))
SHEET = dict(Width=3.1, Length=3.05, Strip_width=.78, Hem=.04, Hole_spacing=.77, Patches=2, Seed=1)
TREES, TRUNK = 2.35, .14        # each trunk's distance from the middle, and its radius at rope height
ROPE, CORD = .012, .005         # thickness
RIDGE, SAG = 1.2, .07           # height of the rope near the trees, and how far it dips
PEG_NAMES = ('Peg 300 A', 'Peg 300 B', 'Peg 300 C')
D = json.load(open(os.path.join(HERE, 'drape.json'), encoding='utf-8')); NX, NY = D['nx'], D['ny']
P = [Vector(D['points'][i:i + 3]) for i in range(0, len(D['points']), 3)]


def ridge(x): return RIDGE - SAG * (1 - (x / 2.1) ** 2)


def on_cloth(x, y):   # a place on the flat sheet: where it is now, and which way the cloth faces
    u, v = (x / D['width'] + .5) * NX, (y / D['length'] + .5) * NY; i, j = min(int(u), NX - 1), min(int(v), NY - 1); u -= i; v -= j; a, b, c, d = (P[(j + n) * (NX + 1) + i + m] for m, n in ((0, 0), (1, 0), (1, 1), (0, 1)))
    return a.lerp(b, u).lerp(d.lerp(c, u), v), ((b - a).cross(d - a)).normalized()


def smooth(points, step=.0015):   # a rounded path through the points
    out = []
    for i in range(len(points) - 1):
        a, b, c, d = points[max(i - 1, 0)], points[i], points[i + 1], points[min(i + 2, len(points) - 1)]; n = max(int((c - b).length / step / 4), 3); k = [max((q - p).length, 1e-5) ** .5 for p, q in ((a, b), (b, c), (c, d))]
        m1 = ((b - a) / k[0] - (c - a) / (k[0] + k[1]) + (c - b) / k[1]) * k[1] if a != b else c - b; m2 = ((c - b) / k[1] - (d - b) / (k[1] + k[2]) + (d - c) / k[2]) * k[1] if d != c else c - b
        for s in range(n): t = s / n; out.append(b * (2 * t ** 3 - 3 * t * t + 1) + m1 * (t ** 3 - 2 * t * t + t) + c * (3 * t * t - 2 * t ** 3) + m2 * (t ** 3 - t * t))
    return out + [points[-1]]


def hitch(at, along, thick, turns, side, tail, droop):   # turns wound round a rope that passes through `at`, then a loose end
    along = along.normalized(); a = side - along * side.dot(along); a.normalize(); b = along.cross(a); r = thick * 1.02; n = int(turns * 10)
    pts = [at + along * (thick * 1.12 * i / 10) + (a * math.cos(math.tau * i / 10) + b * math.sin(math.tau * i / 10)) * r for i in range(n + 1)]; last = pts[-1]; out = (last - at - along * (last - at).dot(along)).normalized()
    return pts + [last + out * tail * .25 + along * tail * .3, last + out * tail * .35 + along * tail * .5 - Vector((0, 0, droop * .45)), last + out * tail * .4 + along * tail * .6 - Vector((0, 0, droop))]


def ridge_rope():
    ends = []
    for k in (-1, 1):
        r = TRUNK + ROPE * .55; knot = Vector((k * (TREES - TRUNK - .24), 0, 0)); knot.z = ridge(knot.x); z = ridge(k * (TREES - TRUNK)) + .01; back = [knot, Vector((k * (TREES - TRUNK * 1.25), TRUNK * .62, z))]
        back += [Vector((k * (TREES + r * math.sin(a)), r * math.cos(a), z + .012 * math.sin(a * 2))) for a in [math.radians(q) for q in range(-25, 206, 15)]]
        back += [Vector((k * (TREES - TRUNK * 1.25), -TRUNK * .62, z - .006)), knot + Vector((k * .035, -ROPE * 1.4, -.002))]; ends.append(back + hitch(knot, Vector((-k, 0, k * (ridge(knot.x - .01) - ridge(knot.x)) * 100 * -k)), ROPE, 3.2, Vector((0, -1, 0)), .13, .10))
    line = [Vector((x / 100, 0, ridge(x / 100))) for x in range(-180, 181, 20)]
    return smooth(ends[0][::-1] + line + ends[1])


def pegs_and_cords():
    R = random.Random(8); ex, ey = SHEET['Width'] / 2 - SHEET['Hem'] / 2, SHEET['Length'] / 2 - SHEET['Hem'] / 2; out = []
    for side in (-1, 1):
        for i in range(5):
            x = -ex + i * ex / 2; hole, n = on_cloth(x, side * ey); edge = on_cloth(x, side * (ey + .019))[0]; away = (edge - hole).normalized()
            reach = .15 + R.uniform(-.02, .03); foot = Vector((hole.x * 1.0 + (i - 2) * .018 + R.uniform(-.015, .015), hole.y + side * reach, 0)); flat = Vector((foot.x - hole.x, foot.y - hole.y, 0)).normalized(); lean = .30 + R.uniform(-.08, .08); turn = math.atan2(flat.y, flat.x)
            up = Vector((flat.x * math.sin(lean), flat.y * math.sin(lean), math.cos(lean))); face = Vector((flat.x * math.cos(lean), flat.y * math.cos(lean), -math.sin(lean))); across = up.cross(face); c = foot + up * .0575; r = .0142 + CORD * .55
            round_peg = [c + across * (math.cos(a) * r) + face * (math.sin(a) * r * (.62 if math.sin(a) > 0 else 1.)) for a in [math.radians(q) for q in range(-10, 191, 20)]]
            top = [hole + away * .034 + n * .0075, hole + away * .012 + n * .0078, hole + away * .001 + n * .003, hole - away * .001 - n * .003, hole + away * .012 - n * .0078, hole + away * .034 - n * .0075]
            a, b = top[0], round_peg[0]; knot = a.lerp(b, .62); start = knot + (b - a).normalized() * .004
            path = [start, a.lerp(b, .3)] + top + [top[-1].lerp(round_peg[-1], .5)] + round_peg[::-1]; path += [start + (b - a).normalized() * .012 + face * CORD * .9] + hitch(knot, a - b, CORD, 3.2, face, .035, .018)
            out.append((foot, (0, lean, turn), PEG_NAMES[(i * 2 + (side > 0)) % 3], smooth(path, .0008)))
    return out


def cage(collection):   # the resting grid that the sheet is bent to match
    me = bpy.data.meshes.new('Resting shape'); me.from_pydata(P, [], [(j * (NX + 1) + i, j * (NX + 1) + i + 1, (j + 1) * (NX + 1) + i + 1, (j + 1) * (NX + 1) + i) for j in range(NY) for i in range(NX)])
    at = me.attributes.new('flat', 'FLOAT_VECTOR', 'POINT'); at.data.foreach_set('vector', [c for j in range(NY + 1) for i in range(NX + 1) for c in ((i / NX - .5) * D['width'], (j / NY - .5) * D['length'], 0.)])
    o = bpy.data.objects.new('Resting shape', me); collection.objects.link(o); o.hide_render = True; o.display_type = 'WIRE'; return o


def drape_nodes():   # a modifier that moves a flat sheet onto the resting shape
    g = bpy.data.node_groups.new('Drape', 'GeometryNodeTree'); g.is_modifier = True; I = g.interface; I.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry'); I.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); I.new_socket('Resting shape', in_out='INPUT', socket_type='NodeSocketObject'); N, L = g.nodes, g.links.new
    gi, go = N.new('NodeGroupInput'), N.new('NodeGroupOutput'); ob = N.new('GeometryNodeObjectInfo'); ob.transform_space = 'RELATIVE'; L(gi.outputs[1], ob.inputs[0]); su = N.new('GeometryNodeSubdivisionSurface'); su.inputs['Boundary Smooth'].default_value = 'Keep Corners'; su.inputs['Level'].default_value = 2; L(ob.outputs['Geometry'], su.inputs[0])
    pos = N.new('GeometryNodeInputPosition'); xyz = N.new('ShaderNodeSeparateXYZ'); L(pos.outputs[0], xyz.inputs[0]); flat = N.new('ShaderNodeCombineXYZ')
    for i, size in enumerate((D['width'], D['length'])):   # the hem sticks out a hair past the grid
        c = N.new('ShaderNodeClamp'); c.inputs[1].default_value, c.inputs[2].default_value = -size / 2 + 1e-4, size / 2 - 1e-4; L(xyz.outputs[i], c.inputs[0]); L(c.outputs[0], flat.inputs[i])
    at = N.new('GeometryNodeInputNamedAttribute'); at.data_type = 'FLOAT_VECTOR'; at.inputs[0].default_value = 'flat'; got = []
    for field in (pos.outputs[0], N.new('GeometryNodeInputNormal').outputs[0]):
        s = N.new('GeometryNodeSampleUVSurface'); s.data_type = 'FLOAT_VECTOR'; L(su.outputs[0], s.inputs['Mesh']); L(field, s.inputs['Value']); L(at.outputs[0], s.inputs['UV Map'] if 'UV Map' in s.inputs else s.inputs['Source UV Map']); L(flat.outputs[0], s.inputs['Sample UV']); got.append(s.outputs[0])
    up = N.new('ShaderNodeVectorMath'); up.operation = 'SCALE'; L(got[1], up.inputs[0]); L(xyz.outputs[2], up.inputs['Scale']); ad = N.new('ShaderNodeVectorMath'); ad.operation = 'ADD'; L(got[0], ad.inputs[0]); L(up.outputs[0], ad.inputs[1])
    over = N.new('ShaderNodeVectorMath'); over.operation = 'SUBTRACT'; z0 = N.new('ShaderNodeCombineXYZ'); L(xyz.outputs[0], z0.inputs[0]); L(xyz.outputs[1], z0.inputs[1]); L(z0.outputs[0], over.inputs[0]); L(flat.outputs[0], over.inputs[1]); ad2 = N.new('ShaderNodeVectorMath'); ad2.operation = 'ADD'; L(ad.outputs[0], ad2.inputs[0]); L(over.outputs[0], ad2.inputs[1])
    sp = N.new('GeometryNodeSetPosition'); L(gi.outputs[0], sp.inputs['Geometry']); L(ad2.outputs[0], sp.inputs['Position']); L(sp.outputs[0], go.inputs[0]); return g


def curve(name, points):
    c = bpy.data.curves.new(name, 'CURVE'); c.dimensions = '3D'; s = c.splines.new('POLY'); s.points.add(len(points) - 1); s.points.foreach_set('co', [v for p in points for v in (*p, 1)]); return c
