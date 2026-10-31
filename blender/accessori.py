"""Stand controller PS5 · accessori di riferimento (solo per vedere gli ingombri).

Crea nella collezione RIFERIMENTI un DualSense, cinque penne nel portapenne e
delle cuffie d'esempio sul gancio. Non sono pezzi da stampare: forme semplificate.
Si lancia nel .blend aperto (Alt+P sul testo accessori.py) o in fondo a costruisci.py.

Misure: DualSense 160 × 66 × 106 mm (Sony); penne Ø9 × 140 mm.
"""
import bpy, bmesh, math
from mathutils import Matrix, Vector

PREFIX = "ACC_"
CUP = Vector((-63.5, 0.0, 10.0))          # centro del fondo interno del portapenne
CUP_R_IN, CUP_TOP = 19.5, 98.0          # bordo del portapenne: foro Ø39 in cima
HOOK_X, HOOK_TOP = 72.0, 240.0            # centro e piano della sella del gancio cuffie (X 48…98, fra due labbri)


def collection():
    c = bpy.data.collections.get("RIFERIMENTI")
    if c is None:
        c = bpy.data.collections.new("RIFERIMENTI")
        bpy.context.scene.collection.children.link(c)
    return c


def material(name, rgb, roughness=0.5):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.diffuse_color = (*rgb, 1)
    m.roughness = roughness
    m.use_nodes = True
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs[0].default_value = (*rgb, 1)
    bsdf.inputs["Roughness"].default_value = roughness
    return m


def add_object(name, bm, mats, c):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    for m in mats:
        me.materials.append(m)
    o = bpy.data.objects.new(name, me)
    c.objects.link(o)
    for p in me.polygons:
        p.use_smooth = True
    me.set_sharp_from_angle(angle=math.radians(40))      # facce piatte (touchpad, croce) senza aloni
    return o


def put(bm, geom_bm, matrix, mat_index):
    """Copia geom_bm in bm trasformata, con l'indice di materiale dato."""
    me = bpy.data.meshes.new("tmp")
    geom_bm.to_mesh(me); geom_bm.free()
    me.transform(matrix)
    for p in me.polygons:
        p.material_index = mat_index
    bm.from_mesh(me)
    bpy.data.meshes.remove(me)


def cube(sx, sy, sz):
    b = bmesh.new()
    bmesh.ops.create_cube(b, size=1.0)
    bmesh.ops.scale(b, vec=(sx, sy, sz), verts=b.verts)
    return b


def rounded_cube(sx, sy, sz, r):
    b = cube(sx, sy, sz)
    bmesh.ops.bevel(b, geom=b.edges[:], offset=r, segments=4, affect='EDGES', profile=0.5)
    return b


def cylinder(r, h, seg=32):
    b = bmesh.new()
    bmesh.ops.create_cone(b, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=h)
    return b


def cone(r0, r1, seg=32):
    """Tronco di cono alto 1 senza tappi: raggio r0 a Z -0,5, r1 a Z +0,5 (da unire a sfere)."""
    b = bmesh.new()
    bmesh.ops.create_cone(b, cap_ends=False, segments=seg, radius1=r0, radius2=r1, depth=1)
    return b


def sphere(r):
    b = bmesh.new()
    bmesh.ops.create_uvsphere(b, u_segments=32, v_segments=16, radius=r)
    return b


def segment(p0, p1):
    """Matrice che porta l'asse Z di un cilindro alto 1 sul segmento p0-p1."""
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    q = d.normalized().to_track_quat('Z', 'Y')
    return Matrix.Translation((p0 + p1) / 2) @ q.to_matrix().to_4x4()


def symbol(bm, shape, cx, cy, z, mat_index):
    """Simbolo PlayStation in rilievo su un tasto (largo circa 6 mm, linea 0,9 mm): triangolo,
    cerchio, croce a X e quadrato, tutti a contorno."""
    r = 3.2
    def line(pts):
        sweep(bm, [Vector((cx + x, cy + y, z)) for x, y in pts], Vector((0, 0, 1)), 0.2, 0.5, mat_index, n=8)
    if shape == "triangolo":
        line([(0, r), (-r * 0.87, -r * 0.5), (r * 0.87, -r * 0.5), (0, r)])
    elif shape == "quadrato":
        a = r * 0.75
        line([(a, a), (-a, a), (-a, -a), (a, -a), (a, a)])
    elif shape == "cerchio":
        line([(r * 0.9 * math.cos(2 * math.pi * k / 24), r * 0.9 * math.sin(2 * math.pi * k / 24)) for k in range(25)])
    else:                                                       # croce a X
        a = r * 0.8
        line([(-a, -a), (a, a)]); line([(-a, a), (a, -a)])


def rrect(w, h, r, seg=6):
    """Rettangolo w × h centrato, con gli angoli di raggio r, in senso antiorario."""
    pts = []
    for cx, cy, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        for i in range(seg + 1):
            a = math.radians(a0 + 90 * i / seg)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def slab(poly, h):
    """Prisma alto h (da Z 0) sul contorno poly."""
    b = bmesh.new()
    lo = [b.verts.new((x, y, 0)) for x, y in poly]
    hi = [b.verts.new((x, y, h)) for x, y in poly]
    n = len(poly)
    for i in range(n):
        b.faces.new((lo[i], lo[(i + 1) % n], hi[(i + 1) % n], hi[i]))
    b.faces.new(lo[::-1]); b.faces.new(hi)
    return b


def paddle(profile, w, r, taper=None):
    """Tasto dorsale: profilo laterale (u = verso il dorso, v = Y) arrotondato con Chaikin, estruso
    largo w lungo X (centrato) con gli spigoli dei fianchi raccordati di r. taper(u) dà la scala
    della larghezza lungo il profilo (punta a lingua)."""
    for _ in range(1):
        profile = [q for a, b in zip(profile, profile[1:] + profile[:1])
                   for q in ((0.75 * a[0] + 0.25 * b[0], 0.75 * a[1] + 0.25 * b[1]),
                             (0.25 * a[0] + 0.75 * b[0], 0.25 * a[1] + 0.75 * b[1]))]
    b = slab(profile, w)
    caps = [e for e in b.edges if all(abs(v.co.z) < 1e-6 or abs(v.co.z - w) < 1e-6 for v in e.verts)
            and abs(e.verts[0].co.z - e.verts[1].co.z) < 1e-6]
    bmesh.ops.bevel(b, geom=caps, offset=r, segments=3, affect='EDGES', profile=0.5)
    for v in b.verts:                                       # slab: x = u, y = Y, z = larghezza -> locale
        k = taper(v.co.x) if taper else 1.0
        v.co = Vector(((v.co.z - w / 2) * k, v.co.y, -v.co.x))
    return b


def shell_outline():
    """Sagoma del controller vista dalla faccia (X larghezza, Y dal fondo delle impugnature alle
    spalle): bordo alto dritto, spalle allargate, fianchi che scendono nelle impugnature, arco
    centrale in basso. Angoli arrotondati con tre passate di Chaikin."""
    half = [(0, 45), (28, 45), (38, 43), (54, 40), (64, 37), (71, 32), (77, 22), (79, 6), (78, -14), (73, -32),
            (68, -45), (63, -52), (57, -51), (51, -46), (44, -36), (35, -25), (22, -22), (0, -21)]
    poly = half + [(-x, y) for x, y in reversed(half[1:-1])]
    for _ in range(3):
        poly = [p for a, b in zip(poly, poly[1:] + poly[:1])
                for p in ((0.75 * a[0] + 0.25 * b[0], 0.75 * a[1] + 0.25 * b[1]),
                          (0.25 * a[0] + 0.75 * b[0], 0.25 * a[1] + 0.75 * b[1]))]
    return poly


def shell(c):
    """Guscio unico: sagoma estrusa dalla faccia (Z 17) al dorso (Z -12) più le impugnature a banana
    che scendono dietro, fusi con un remesh a voxel e lisciati, così non ci sono gradini fra corpo
    e impugnature."""
    bm = bmesh.new()
    poly = shell_outline()
    n = len(poly)
    # sezioni: dorso più stretto, fianchi pieni, faccia appena rientrata (scala attorno a Y 12)
    # sotto le levette (Y < -15) la faccia rientra verso il dorso: di lato il bordo scende quasi dritto
    # e sulle impugnature (|X| > 50, sotto i tasti) il bordo esterno della faccia si arrotonda verso il dorso
    def drop(x, y, d, e):
        return d * max(0.0, -15 - y) + e * max(0.0, abs(x) - 50) * min(1.0, max(0.0, (5 - y) / 15))
    rings = [[bm.verts.new((x * k, 12 + (y - 12) * k, z - drop(x, y, d, e))) for x, y in poly]
             for z, k, d, e in ((-12, 0.90, 0, 0), (-7, 1.0, 0, 0), (9, 1.0, 0.15, 0.06), (17, 0.94, 0.2, 0.15))]
    for lo, hi in zip(rings, rings[1:]):
        for k in range(n):
            bm.faces.new((lo[k], lo[(k + 1) % n], hi[(k + 1) % n], hi[k]))
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
    for s in (-1, 1):
        a, m, b = Vector((s * 62, 14, -5)), Vector((s * 64, -12, -9)), Vector((s * 62, -45, -11))
        for p, q, r0, r1 in ((a, m, 15.5, 14.5), (m, b, 14.5, 14)):
            put(bm, cone(r0, r1, 32), segment(p, q) @ Matrix.Diagonal((1, 1, (q - p).length, 1)), 0)
        for p, r in ((a, 15.5), (m, 14.5), (b, 14)):
            put(bm, sphere(r), Matrix.Translation(p), 0)
    me = bpy.data.meshes.new("tmp_guscio"); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new("tmp_guscio", me); c.objects.link(o)
    rm = o.modifiers.new("remesh", 'REMESH'); rm.mode = 'VOXEL'; rm.voxel_size = 1.0
    sm = o.modifiers.new("liscia", 'CORRECTIVE_SMOOTH')
    sm.factor, sm.iterations, sm.smooth_type, sm.use_only_smooth = 1.0, 80, 'SIMPLE', True
    o.modifiers.new("alleggerisci", 'DECIMATE').ratio = 0.12           # resta liscio, pesa poco nella guida
    out = bmesh.new()
    out.from_object(o, bpy.context.evaluated_depsgraph_get())
    bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
    return out


def touch_band(tree, w, r, out, grow):
    """Fascia larga w (angoli r) incollata al guscio: righe proiettate con raggi verso -Z sulla
    faccia (da Y 10, sopra le levette) e poi, attorno al bordo alto, con raggi da (0, 32, 4) che ruotano fino a 70°
    verso Y. Spessa da 0,5 sotto la superficie a out sopra; grow allunga le due estremità."""
    rows = [("f", 10 - grow + 1.5 * i) for i in range(int((20.5 + grow) / 1.5) + 1)]
    rows += [("a", math.radians(a)) for a in range(0, 71, 7)] + [("a", math.radians(70) + grow * 0.09)]

    def hit(x, kind, p):
        if kind == "f":
            o, d = Vector((x, p, 60)), Vector((0, 0, -1))
        else:
            d = -Vector((0, math.sin(p), math.cos(p)))
            o = Vector((x, 32, 4)) - d * 60
        loc, nor, _, _ = tree.ray_cast(o, d)
        return loc, nor

    mid = [hit(0, k, p)[0] for k, p in rows]
    s = [0.0]
    for a, b in zip(mid, mid[1:]):
        s.append(s[-1] + (b - a).length)
    n, b = 24, bmesh.new()
    grid = []
    for (k, p), si in zip(rows, s):
        d = min(si, s[-1] - si, r)
        hw = w / 2 - r + math.sqrt(max(0.0, r * r - (r - d) ** 2))
        row = []
        for j in range(n + 1):
            loc, nor = hit(-hw + 2 * hw * j / n, k, p)
            row.append((b.verts.new(loc + nor * out), b.verts.new(loc - nor * 0.5)))
        grid.append(row)
    for i in range(len(grid) - 1):
        for j in range(n):
            q = (grid[i][j], grid[i][j + 1], grid[i + 1][j + 1], grid[i + 1][j])
            b.faces.new([v[0] for v in q]); b.faces.new([v[1] for v in reversed(q)])
    rim = [row[0] for row in grid] + grid[-1][1:] + [row[-1] for row in reversed(grid)][1:] + grid[0][::-1][1:-1]
    for p, q in zip(rim, rim[1:] + rim[:1]):
        b.faces.new((p[0], q[0], q[1], p[1]))
    return b


def dualsense(c, black, grey, colors, stripe, white):
    """Controller nero in stile DualSense, come quello delle foto: 160 × 106 × 66 mm, corpo largo
    quanto il controller con le ali arrotondate, impugnature a banana che scendono dietro la faccia,
    levette in basso simmetriche, croce direzionale tonda, tasti neri con i simboli colorati
    (triangolo verde, cerchio rosso, croce blu, quadrato rosa), riga grigio-azzurra sul fianco.
    Assi locali: X larghezza, Y dal fondo delle impugnature (-) ai grilletti (+), Z verso la faccia
    (a Z 17); il fondo del corpo fra le impugnature è a Y -21."""
    from mathutils.bvhtree import BVHTree
    bm = shell(c)
    tree = BVHTree.FromBMesh(bm)
    # touchpad: fascia che segue il guscio, sale lungo la faccia, gira sul bordo alto e continua
    # sul lato superiore; sotto, un po' più larga e più bassa, la fuga
    put(bm, touch_band(tree, 63, 5, 0.3, 1.0), Matrix(), 1)
    put(bm, touch_band(tree, 61, 4, 0.6, 0.0), Matrix(), 0)
    for s in (-1, 1):
        # riga grigio-azzurra lungo il bordo esterno, appoggiata sul guscio
        ctrl = ((34, 3), (22, 2), (8, 0), (-6, -1.5), (-20, -3.5), (-32, -6), (-44, -9), (-52, -11), (-57, -11))
        guide = []
        for (y0, z0), (y1, z1) in zip(ctrl, ctrl[1:]):
            steps = max(1, round((y0 - y1) / 6))
            guide += [Vector((s * 80, y0 + (y1 - y0) * i / steps, z0 + (z1 - z0) * i / steps)) for i in range(steps)]
        guide.append(Vector((s * 80, *ctrl[-1])))
        pts = []
        for p in guide:
            loc, nor, _, _ = tree.find_nearest(p)
            pts.append(loc + nor * 0.06)
        sweep(bm, pts, Vector((1, 0, 0)), 0.6, 0.3, 6, n=8)
        # levette: base bombata, asta e testa in gomma col bordo arrotondato
        put(bm, sphere(11.5), Matrix.Translation((s * 28.5, -3, 16)) @ Matrix.Diagonal((1, 1, 0.23, 1)), 1)
        put(bm, cylinder(3.7, 6, 16), Matrix.Translation((s * 28.5, -3, 20.3)), 1)
        put(bm, cylinder(9.0, 2.4, 40), Matrix.Translation((s * 28.5, -3, 24.6)), 1)   # testa: fondo della conca a Z 25,8
        sweep(bm, [Vector((s * 28.5 + 8.8 * math.cos(2 * math.pi * k / 40), -3 + 8.8 * math.sin(2 * math.pi * k / 40), 25.9))
                   for k in range(41)], Vector((0, 0, 1)), 0.55, 0.45, 1, n=12)                # bordo in gomma
        # spalle: escono dall'interno del guscio (base a Y 30) col sopra bombato e una scanalatura
        # fra i due. L1/R1 a metà spessore, L2/R2 subito dietro che si incurva in basso oltre il
        # dorso e si stringe in una punta a lingua
        l1 = [(-7, 27), (4, 27), (4, 40), (2.5, 43), (-3.5, 44), (-6, 42)]
        l2 = [(5.2, 27), (11, 27), (15, 31), (21, 35), (24, 39), (24, 42), (20, 43), (13, 41), (7, 43), (5.2, 41)]
        put(bm, paddle(l1, 27, 1.0, lambda u: 1 - 0.12 * min(1.0, max(0.0, (u + 2) / 6))),
            Matrix.Translation((s * 55, 0, 0)), 8)
        put(bm, paddle(l2, 28, 1.0, lambda u: 1 - 0.10 * min(1.0, max(0.0, (u - 11) / 12))),
            Matrix.Translation((s * 55, 0, 0)), 8)
        put(bm, rounded_cube(4.3, 8, 1.6, 1.5), Matrix.Translation((s * 37, 32.5, 17.5)), 1)  # create / options
    # croce direzionale del clone: disco scuro con anello di bordo, sopra una croce grigia a bracci
    # larghi 9,2 con le punte sul cerchio e conche scure r 4,5 negli angoli, frecce piccole
    put(bm, cylinder(12.7, 1.6, 48), Matrix.Translation((-53, 17, 17.2)), 9)
    sweep(bm, [Vector((-53 + 12.4 * math.cos(2 * math.pi * k / 48), 17 + 12.4 * math.sin(2 * math.pi * k / 48), 18.0))
               for k in range(49)], Vector((0, 0, 1)), 0.6, 0.6, 0, n=12)
    w, R, r = 4.3, 11.9, 4.2
    tip = math.degrees(math.asin(w / R))
    quad = [(R * math.sin(math.radians(t)), R * math.cos(math.radians(t)))       # punta del braccio in alto
            for t in [-tip + 2 * tip * i / 6 for i in range(7)]]
    quad += [(w + r + r * math.cos(math.radians(a)), w + r + r * math.sin(math.radians(a)))
             for a in range(180, 271, 10)]                                       # conca fra braccio alto e destro
    prof = []
    for k in range(4):                                                           # percorso orario, senza intrecci
        rot = Matrix.Rotation(math.radians(-90 * k), 2)
        prof += [tuple(rot @ Vector(p)) for p in quad]
    put(bm, slab(prof, 1.0), Matrix.Translation((-53, 17, 18.0)), 1)
    for k in range(4):
        rot = Matrix.Translation((-53, 17, 18.0)) @ Matrix.Rotation(math.radians(90 * k), 4, 'Z')
        tri = bmesh.new()
        v = [tri.verts.new(p) for p in ((-0.9, 0, 0), (0.9, 0, 0), (0, 1.3, 0))]
        tri.faces.new(v)
        put(bm, tri, rot @ Matrix.Translation((0, 8.6, 1.06)), 9)
    # tasti a destra: simboli colorati sui tasti neri
    for shape, (dx, dy), mi in (("triangolo", (0, 12.5), 2), ("cerchio", (12.5, 0), 3),
                                ("croce", (0, -12.5), 4), ("quadrato", (-12.5, 0), 5)):
        put(bm, cylinder(6.3, 0.5, 28), Matrix.Translation((53 + dx, 17 + dy, 17.0)), 9)   # sede scura
        put(bm, cylinder(5.6, 3, 28), Matrix.Translation((53 + dx, 17 + dy, 18)), 8)
        symbol(bm, shape, 53 + dx, 17 + dy, 19.55, mi)
    # tasto home con la casetta bianca
    put(bm, cylinder(5.1, 0.5, 24), Matrix.Translation((0, -8, 17.0)), 9)               # sede scura
    put(bm, cylinder(4.5, 2, 24), Matrix.Translation((0, -8, 17.2)), 8)
    house = bmesh.new()
    hv = [house.verts.new((1.35 * x, 1.35 * y, 0)) for x, y in ((-1.4, -1.6), (1.4, -1.6), (1.4, 0.3), (2.1, 0.3), (0, 2.1), (-2.1, 0.3), (-1.4, 0.3))]
    house.faces.new(hv)
    put(bm, house, Matrix.Translation((0, -8, 18.25)), 7)
    put(bm, cube(1.1, 1.8, 0.1), Matrix.Translation((0, -9.3, 18.32)), 9)          # porta
    for i in range(3):                                                              # griglia: sei fessure
        for j in range(2):
            put(bm, slab(rrect(3.0, 1.2, 0.55, 3), 0.25), Matrix.Translation((-4.0 + 4.0 * i, 5.5 - 2.1 * j, 16.95)), 9)
    def on_face(x, y):
        """Punto e orientamento del guscio sotto (x, y), per i dettagli dove la faccia scende."""
        loc, nor, _, _ = tree.ray_cast(Vector((x, y, 60)), Vector((0, 0, -1)))
        return loc, nor, Matrix.Translation(loc) @ Vector((0, 0, 1)).rotation_difference(nor).to_matrix().to_4x4()
    _, _, m = on_face(0, -17)
    put(bm, rounded_cube(7, 2.5, 1.4, 0.6), m, 1)                                  # TURBO, mezzo affondato
    loc, nor, m = on_face(37, 38.5)
    put(bm, cylinder(0.55, 0.3, 12), m, 7)                                          # unico led, sopra Options
    # USB-C: apertura scura sul bordo alto, sul guscio, appena sopra la superficie
    loc, nor, _, _ = tree.find_nearest(Vector((0, 50, 2)))
    q = Vector((0, 0, 1)).rotation_difference(nor).to_matrix().to_4x4()
    put(bm, slab(rrect(8, 2.8, 1.2), 0.1), Matrix.Translation(loc + nor * 0.05) @ q, 8)      # contorno
    put(bm, slab(rrect(6.8, 1.6, 0.7), 0.1), Matrix.Translation(loc + nor * 0.10) @ q, 9)    # interno quasi nero
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return add_object(PREFIX + "DualSense", bm, [black, grey] + colors + [stripe, white,
                      material("M_ACC_nero_lucido", (0.025, 0.025, 0.025), 0.28),
                      material("M_ACC_buio", (0.004, 0.004, 0.004), 0.9)], c)


def pens(c, colors):
    """Cinque penne appoggiate sul fondo e inclinate verso il bordo opposto, lontano dalla colonna."""
    out = []
    for k, (ang, rgb) in enumerate(zip((10, 55, -45, 100, -95), colors)):
        a = math.radians(ang)
        foot = CUP + Vector((8 * math.cos(a), 8 * math.sin(a), 4.5))
        rim = CUP + Vector((-(CUP_R_IN - 4.5) * math.cos(a), -(CUP_R_IN - 4.5) * math.sin(a), CUP_TOP - CUP.z))
        d = (rim - foot).normalized()
        tip = foot + d * 140
        bm = bmesh.new()
        put(bm, cylinder(4.5, 1, 16), segment(foot, tip) @ Matrix.Diagonal((1, 1, 140, 1)), 0)
        put(bm, cylinder(4.8, 1, 16), segment(tip - d * 28, tip) @ Matrix.Diagonal((1, 1, 28, 1)), 1)  # cappuccio
        out.append(add_object(PREFIX + f"Penna_{k + 1}", bm, [material(f"M_ACC_penna_{k}", rgb),
                                                              material("M_ACC_nero", (0.03, 0.03, 0.03))], c))
    return out


def sweep(bm, pts, side, hw, ht, mat_index, n=16):
    """Nastro a sezione arrotondata (hw × ht di semiassi) lungo la polilinea pts; side è l'asse
    della larghezza, la profondità è perpendicolare a side e alla tangente."""
    rings = []
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        v = side.cross(t).normalized()
        ring = []
        for k in range(n):
            a = 2 * math.pi * k / n
            cu, cv = math.cos(a), math.sin(a)
            u, w = math.copysign(abs(cu) ** 0.5, cu), math.copysign(abs(cv) ** 0.5, cv)   # superellisse
            ring.append(bm.verts.new(p + side * (u * hw) + v * (w * ht)))
        rings.append(ring)
    faces = [bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k])) for a, b in zip(rings, rings[1:]) for k in range(n)]
    faces += [bm.faces.new(rings[0][::-1]), bm.faces.new(rings[-1])]
    for f in faces:
        f.material_index = mat_index


def cup_profile():
    """Padiglione a triangolo arrotondato (ROG Delta S): 100 mm in larghezza, 112 in altezza,
    largo in alto e con la punta in basso molto smussata."""
    poly = [(-50, 32), (-40, 52), (40, 52), (50, 32), (46, -12), (26, -52), (0, -62), (-26, -52), (-46, -12)]
    for _ in range(4):                                     # angoli arrotondati (Chaikin)
        poly = [p for a, b in zip(poly, poly[1:] + poly[:1])
                for p in ((0.75 * a[0] + 0.25 * b[0], 0.75 * a[1] + 0.25 * b[1]),
                          (0.25 * a[0] + 0.75 * b[0], 0.25 * a[1] + 0.75 * b[1]))]
    return poly


def loft(bm, poly, cx, cz, layers, mat_index):
    """Solido a strati (y, scala) del profilo poly nel piano XZ, chiuso alle estremità."""
    rings = [[bm.verts.new((cx + s * x, y, cz + s * z)) for x, z in poly] for y, s in layers]
    n = len(poly)
    faces = [bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k])) for a, b in zip(rings, rings[1:]) for k in range(n)]
    faces += [bm.faces.new(rings[0][::-1]), bm.faces.new(rings[-1])]
    for f in faces:
        f.material_index = mat_index


def headphones(c, black, grey, white):
    """Cuffie ASUS ROG Delta S misurate sulle foto: archetto imbottito 40 × 22 mm sulla sella del
    gancio, padiglioni a goccia 92 × 112 mm spessi 60 (cuscinetto 28 + guscio 32). Appese al
    gancio si chiudono: i cuscinetti si toccano al centro, fra 4 e 15 cm dalla base. Gli archetti
    bianchi sono a U attorno alla metà alta dei padiglioni ma inclinati: in cima stanno larghi
    quanto le estremità dell'archetto, i perni sono sul guscio."""
    CUP_X, CUP_Z = HOOK_X - 9, 104.0    # centro dei padiglioni: più avanti del gancio, quasi contro il montante
    Y_IN, Y_SHELL, Y_OUT = 1.0, 29.0, 61.0     # cuscinetto, inizio guscio, esterno (per lato)
    Y_PIVOT = 55.0                      # perni degli archetti bianchi, sul guscio
    YOKE_RX = 51.0                      # semiapertura della U, attorno al padiglione
    BAND_Y, BAND_Z = 76.0, 172.0        # estremità dell'archetto imbottito, dove comincia la U
    bm = bmesh.new()
    # archetto: mezza ellisse che appoggia sui due spigoli della sella (Y ±34,3), fino alle estremità
    b = (HOOK_TOP + 11 - BAND_Z) / math.sqrt(1 - (34.3 / BAND_Y) ** 2)
    pts = [Vector((CUP_X + (HOOK_X - CUP_X) * math.cos(t), BAND_Y * math.sin(t), BAND_Z + b * math.cos(t)))
           for t in (math.pi / 2 * (-1 + 2 * i / 40) for i in range(41))]
    sweep(bm, pts, Vector((1, 0, 0)), 20, 11, 0)
    prof = cup_profile()
    for s in (-1, 1):
        # guscio e cuscinetto (nero opaco), con i bordi arrotondati
        loft(bm, prof, CUP_X, CUP_Z, [(s * Y_OUT, 0.8), (s * (Y_OUT - 3), 0.95), (s * (Y_OUT - 9), 1.0), (s * Y_SHELL, 1.0)], 0)
        loft(bm, prof, CUP_X, CUP_Z, [(s * (Y_SHELL + 1), 0.96), (s * (Y_IN + 6), 0.96), (s * Y_IN, 0.82)], 1)
        # archetto bianco a U: dalla cima (estremità dell'archetto) scende ai perni sul guscio
        arc = [Vector((CUP_X + YOKE_RX * math.cos(a), s * (Y_PIVOT + (BAND_Y - Y_PIVOT) * max(0.0, math.sin(a)) ** 2),
                       CUP_Z + (BAND_Z - CUP_Z) * math.sin(a)))
               for a in (math.radians(-10 + 200 * i / 30) for i in range(31))]
        sweep(bm, arc, Vector((0, 1, 0)), 4, 5, 2)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return add_object(PREFIX + "Cuffie_esempio", bm, [black, grey, white], c)


def build(controller_matrix=None):
    c = collection()
    for o in [o for o in bpy.data.objects if o.name.startswith(PREFIX)]:
        bpy.data.objects.remove(o)
    white = material("M_ACC_bianco", (0.92, 0.92, 0.9))
    black = material("M_ACC_nero", (0.03, 0.03, 0.03), 0.34)
    grey = material("M_ACC_grigio", (0.07, 0.07, 0.075))
    ps = [material("M_ACC_" + n, rgb) for n, rgb in (("verde", (0.1, 0.65, 0.45)), ("rosso", (0.9, 0.2, 0.25)),
                                                     ("blu", (0.25, 0.4, 0.95)), ("rosa", (0.9, 0.4, 0.7)))]
    ds = dualsense(c, black, material("M_ACC_grigio_scuro", (0.055, 0.055, 0.06), 0.55), ps,
                   material("M_ACC_riga", (0.18, 0.20, 0.22)), white)
    if controller_matrix is None:
        # faccia verso il davanti, inclinata di 20°; impugnature giù, davanti al braccio
        a = math.radians(20)
        xl, yl = Vector((0, -1, 0)), Vector((math.sin(a), 0, math.cos(a)))
        zl = xl.cross(yl)
        controller_matrix = Matrix.Translation(CONTROLLER_AT) @ Matrix((xl, yl, zl)).transposed().to_4x4() \
            @ Matrix.Translation((0, 19, 0))
    ds.matrix_world = controller_matrix
    pens(c, [(0.1, 0.25, 0.75), (0.8, 0.1, 0.1), (0.1, 0.55, 0.2), (0.95, 0.75, 0.1), (0.05, 0.05, 0.05)])
    headphones(c, black, grey, white)
    fb = bpy.data.objects.get("RIF_FreeBuds3_custodia")
    if fb:
        fb.data.materials.clear(); fb.data.materials.append(white)
    return ds


# bordo anteriore del corpo (fra le impugnature) nella culla del braccio alto: quota trovata
# facendo scendere il controller (faccia a 20°) finché tocca il sostegno (minimo a X -4,5), più 0,3 mm
CONTROLLER_AT = Vector((-4.5, 0.0, 205.5))

if __name__ == "__main__":
    build()
