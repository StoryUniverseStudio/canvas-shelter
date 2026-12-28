"""Rebuilds every .blend file in this repository.

Run from the repository folder:
    blender -b --factory-startup --python-exit-code 1 -P source/build.py

It needs these repositories in folders beside this one: canvas, cloth-sheet, hemp, rope, wood-oak and wooden-peg.
Change the layout in canvas_shelter.py. To hang the sheet differently, change drape.py and run that first. Don't edit the .blend files by hand.
"""
import ast, bmesh, bpy, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.environ.get('OUT', os.path.dirname(HERE)); sys.path.insert(0, HERE)
import canvas_shelter as model
BESIDE = os.path.dirname(os.path.dirname(HERE)); PARTS = {'cloth-sheet': 'Cloth sheet', 'rope': 'Rope', 'wooden-peg': 'Wooden peg'}


def load(path, kind, names, link):
    path = os.path.join(BESIDE, path + '.blend')
    if not os.path.exists(path): sys.exit(f'Missing {os.path.basename(path)}. Get it with asset_tool.py fetch, from the asset-format repository.')
    with bpy.data.libraries.load(path, link=link) as (src, dst):
        lost = set(names) - set(getattr(src, kind))
        if lost: sys.exit(f'{os.path.basename(path)} has no {sorted(lost)}')
        setattr(dst, kind, list(names))
    return dict(zip(names, getattr(dst, kind)))


def fresh(): bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.unit_settings.system = 'METRIC'; return s


def materials(background):   # linked, so the pictures are only stored once
    m = {}
    for path, names in (('canvas/Canvas' + (' - 1K' if background else ''), ['Canvas', 'Linen thread']), ('hemp/Hemp', ['Hemp']), ('wood-oak/Oak wood' + (' - 1K' if background else ' - 4K'), ['Oak', 'Oak end grain'])): m |= load(path, 'materials', names, True)
    return m


def peg_settings():   # read from the script that made the ready-made pegs
    tree = ast.parse(open(os.path.join(BESIDE, 'wooden-peg', 'source', 'build.py'), encoding='utf-8').read()); rows = next(n.value for n in tree.body if isinstance(n, ast.Assign) and n.targets[0].id == 'READY_MADE')
    return {ast.literal_eval(r.elts[0]): {'Seed': i + 1, **{k.arg: ast.literal_eval(k.value) for k in r.elts[1].keywords}} for i, r in enumerate(rows.elts)}


def modifier(o, group, **k):
    md = o.modifiers.new(group.name, 'NODES'); md.node_group = group; ids = {s.name: s.identifier for s in group.interface.items_tree if s.item_type == 'SOCKET' and s.in_out == 'INPUT'}
    for n, v in k.items(): getattr(md.properties.inputs, ids[n.replace('_', ' ')]).value = v


def assemble(s, level, m, groups):
    col = bpy.data.collections.new(model.NAME); s.collection.children.link(col); mid = bpy.data.objects.new(model.NAME, None); mid.empty_display_type = 'PLAIN_AXES'; mid.empty_display_size = .5; col.objects.link(mid)
    def add(name, data): o = bpy.data.objects.new(f'{model.NAME}, {name}', data); col.objects.link(o); o.parent = mid; return o
    cage = model.cage(col); cage.parent = mid; sheet = add('sheet', bpy.data.meshes.new('Draped sheet')); modifier(sheet, groups['Cloth sheet'], Detail=level, Cloth=m['Canvas'], Thread=m['Linen thread'], **model.SHEET); modifier(sheet, groups['Drape'], Resting_shape=cage)
    rope = add('ridge rope', model.curve('Ridge rope', model.ridge_rope())); modifier(rope, groups['Rope'], Detail=level, Thickness=model.ROPE, Seed=1, Fibre=m['Hemp']); pegs, how = [], peg_settings()
    for i, (foot, turn, name, path) in enumerate(model.pegs_and_cords()):
        o = add(f'cord {i + 1}', model.curve(f'Cord {i + 1}', path)); modifier(o, groups['Rope'], Detail=level, Thickness=model.CORD, Seed=i + 2, Frayed_ends=.6, Fibre=m['Hemp']); p = add(f'peg {i + 1}', bpy.data.meshes.new(name)); p.location = foot; p.rotation_euler = turn; pegs.append((p, name))
        modifier(p, groups['Wooden peg'], Detail=level, Wood=m['Oak'], End_grain=m['Oak end grain'], **how[name])
    return col, mid, cage, pegs


def bake(o):   # swaps an object for the mesh its modifiers make
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); me.name = o.data.name + ' mesh'
    bm = bmesh.new(); bm.from_mesh(me); gaps = sum(len(e.link_faces) != 2 for e in bm.edges); vol = bm.calc_volume(signed=True); bm.free()
    if gaps or vol <= 0 or not len(me.polygons): sys.exit(f'{o.name} is not a closed surface: {gaps} gaps')
    keep = [m for m in me.materials if m]; to = [keep.index(m) if m else 0 for m in me.materials]; idx = [to[f.material_index] for f in me.polygons]   # drops the empty slot
    if any(not me.materials[f.material_index] for f in me.polygons): sys.exit(f'{o.name} has faces with no material')
    me.materials.clear(); [me.materials.append(m) for m in keep]; me.polygons.foreach_set('material_index', idx)
    n = bpy.data.objects.new(o.name, me); o.users_collection[0].objects.link(n); n.parent = o.parent; name = o.name; bpy.data.objects.remove(o); n.name = name; return n


def save(name): bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, name + '.blend'), compress=True, relative_remap=True)


def groups_for(): g = {t: load(f'{r}/{t}', 'node_groups', [t], False)[t] for r, t in PARTS.items()}; [x.asset_clear() for x in g.values()]; return g | {'Drape': model.drape_nodes()}


def tidy():
    for x in [x for x in bpy.data.materials if not x.library]: bpy.data.materials.remove(x)


want = os.environ.get('LEVELS', 'Adjustable,Hero,Standard,Background').split(',')
if 'Adjustable' in want:   # every piece keeps its own modifiers
    s = fresh(); g = groups_for(); col, *_ = assemble(s, 'Standard', materials(False), g); col.asset_mark(); tidy(); save(model.NAME)
for level in ('Hero', 'Standard', 'Background'):   # the light ones: pegs stay linked, the sheet and ropes are fixed shapes
    if level not in want: continue
    s = fresh(); g = groups_for(); m = materials(level == 'Background'); col, mid, cage, pegs = assemble(s, level, m, g); bpy.context.view_layer.update(); shapes = load(f'wooden-peg/Wooden peg - {level}', 'meshes', model.PEG_NAMES, True)
    for p, name in pegs:
        p.modifiers.clear(); p.data = shapes[name]
        for slot, was in zip(p.material_slots, list(p.data.materials)): slot.link = 'OBJECT'; slot.material = m[{'Wood': 'Oak', 'End grain': 'Oak end grain'}[was.name.split('.')[0]]]
    made = [bake(o) for o in list(col.objects) if o.modifiers]; bpy.data.objects.remove(cage)
    for x in list(bpy.data.node_groups):
        if not x.library: bpy.data.node_groups.remove(x)
    tidy(); bpy.data.orphans_purge(do_recursive=True); col.asset_mark(); empty = [o.name for o in col.objects for q in o.material_slots if not q.material]
    if empty: sys.exit(f'No material on {empty}')
    print('SHELTER', level, len(col.objects) - 1, 'pieces', sum(len(o.data.polygons) for o in col.objects if o.type == 'MESH'), 'faces'); save(f'{model.NAME} - {level}')
