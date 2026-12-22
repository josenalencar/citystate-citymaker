# trucks.py : the trailers and cabs of Industrial Campus in other liveries, so a truck yard has colour and needs no other mod
TD = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'trucks')
for k_, v_ in {'livred': (.52, .11, .08), 'livblue': (.10, .22, .42), 'livgreen': (.14, .33, .19), 'livwhite': (.82, .82, .80), 'livyellow': (.80, .58, .10)}.items(): PAL.setdefault(k_, v_)
SIDE = {'red': (5131, 2064, 5623, 3052, 1), 'green': (6102, 2064, 7155, 2545, 0), 'blue': (6102, 2567, 7155, 3052, 0)}
def livery(src, name, body, side=None):
    for far in ('', ' far'):
        for o in list(bpy.data.objects): bpy.data.objects.remove(o)
        bpy.ops.import_scene.fbx(filepath=os.path.join(TD, src + far + '.fbx')); o = [q for q in bpy.context.scene.objects if q.type == 'MESH'][0]; me = o.data; o.name = me.name = name + far
        W = o.matrix_world.copy(); co = [W @ v.co for v in me.vertices]; u = me.uv_layers[0].data; tint = 'C_2b4f93' if src.startswith('Semi') else 'C_d1d1cc'; U = uv_for(body)
        big = [p for p in me.polygons if me.materials[p.material_index].name.startswith('Prop_0') and p.area > 1]; ys = [co[i].y for p in big for i in p.vertices]; zs = [co[i].z for p in big for i in p.vertices]
        Y0, Y1, Z0, Z1 = (min(ys), max(ys), min(zs), max(zs)) if big else (0, 1, 0, 1)
        for p in me.polygons:
            mn = me.materials[p.material_index].name
            if mn.startswith(tint):
                for l in p.loop_indices: u[l].uv = U
            elif side and mn.startswith('Prop_0') and big:
                x0, y0, x1, y1, rot = SIDE[side]; m_ = 14
                for l in p.loop_indices:
                    c = co[me.loops[l].vertex_index]; a = min(1, max(0, (c.y - Y0) / (Y1 - Y0))); a = 1 - a if (W.to_3x3() @ p.normal).x < 0 else a; b = min(1, max(0, (c.z - Z0) / (Z1 - Z0)))
                    if rot: a, b = 1 - a, 1 - b   # this one lies the other way up in the atlas
                    q = (x0 + m_ + (x1 - x0 - 2 * m_) * b, y0 + m_ + (y1 - y0 - 2 * m_) * a) if rot else (x0 + m_ + (x1 - x0 - 2 * m_) * a, y1 - m_ - (y1 - y0 - 2 * m_) * b)
                    u[l].uv = (q[0] / 8192, 1 - q[1] / 8192)
        for q in bpy.context.scene.objects: q.select_set(q == o)
        bpy.context.view_layer.objects.active = o; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, name + far + '.fbx'), use_selection=True, apply_unit_scale=True, bake_space_transform=False, object_types={'MESH'}, mesh_smooth_type='FACE', add_leaf_bones=False); print('PROP', name + far, len(me.polygons), 'faces')
for c_ in ('red', 'blue', 'green'): livery('Reefer trailer', 'PC Trailer ' + c_, 'liv' + c_, c_)
livery('Reefer trailer', 'PC Trailer white', 'livwhite')
for c_ in ('red', 'white', 'green', 'yellow', 'blue'): livery('Semi tractor', 'PC Cab ' + c_, 'liv' + c_)
