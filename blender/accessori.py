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
    """Simbolo del clone delle foto in rilievo su un tasto (largo circa 6 mm, linea 0,9 mm):
    triangolo con lo spigolo centrale, quadrato a cubo, cerchio doppio, croce a più."""
    r = 3.0
    def line(pts):
        sweep(bm, [Vector((cx + x, cy + y, z)) for x, y in pts], Vector((0, 0, 1)), 0.2, 0.45, mat_index, n=8)
    def ring(ox, oy, rr):
        line([(ox + rr * math.cos(2 * math.pi * k / 20), oy + rr * math.sin(2 * math.pi * k / 20)) for k in range(21)])
    if shape == "triangolo":                                    # prisma visto di tre quarti
        line([(0, r), (-r * 0.9, -r * 0.55), (r * 0.9, -r * 0.55), (0, r)])
        line([(0, r), (0.3, -r * 0.55)])
    elif shape == "quadrato":                                   # cubo: esagono con i tre spigoli
        h = [(r * 0.9 * math.cos(math.radians(90 + 60 * k)), r * 0.9 * math.sin(math.radians(90 + 60 * k))) for k in range(7)]
        line(h)
        for k in (1, 3, 5):
            line([(0, 0), h[k]])
    elif shape == "cerchio":                                    # due cerchi sovrapposti
        ring(-0.7, 0.4, 2.0); ring(0.8, -0.3, 2.0)
    else:                                                       # croce a più, contornata
        a, b = r * 0.95, r * 0.35
        line([(b, b), (b, a), (-b, a), (-b, b), (-a, b), (-a, -b), (-b, -b), (-b, -a), (b, -a), (b, -b), (a, -b), (a, b), (b, b)])


def shell_outline():
    """Sagoma del controller vista dalla faccia (X larghezza, Y dal fondo delle impugnature alle
    spalle): bordo alto dritto, spalle allargate, fianchi che scendono nelle impugnature, arco
    centrale in basso. Angoli arrotondati con tre passate di Chaikin."""
    half = [(0, 45), (52, 45), (62, 43), (71, 36), (77, 22), (79, 6), (78, -14), (74, -32), (68, -46), (62, -54),
            (55, -55), (49, -48), (43, -34), (35, -24), (22, -19), (0, -18)]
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
    lo = [bm.verts.new((x, y, -12)) for x, y in poly]
    hi = [bm.verts.new((x, y, 17)) for x, y in poly]
    n = len(poly)
    for k in range(n):
        bm.faces.new((lo[k], lo[(k + 1) % n], hi[(k + 1) % n], hi[k]))
    bm.faces.new(lo[::-1]); bm.faces.new(hi)
    for s in (-1, 1):
        a, m, b = Vector((s * 62, 14, -6)), Vector((s * 65, -12, -14)), Vector((s * 61, -42, -20))
        for p, q, r0, r1 in ((a, m, 18, 16.5), (m, b, 16.5, 14)):
            put(bm, cone(r0, r1, 32), segment(p, q) @ Matrix.Diagonal((1, 1, (q - p).length, 1)), 0)
        for p, r in ((a, 18), (m, 16.5), (b, 14)):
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


def dualsense(c, black, grey, colors, stripe, white):
    """Controller nero in stile DualSense, come quello delle foto: 160 × 106 × 66 mm, corpo largo
    quanto il controller con le ali arrotondate, impugnature a banana che scendono dietro la faccia,
    levette in basso simmetriche, croce direzionale tonda, tasti neri con i simboli colorati
    (triangolo verde, cerchio rosso, croce blu, quadrato rosa), riga grigio-azzurra sul fianco.
    Assi locali: X larghezza, Y dal fondo delle impugnature (-) ai grilletti (+), Z verso la faccia
    (a Z 17); il fondo del corpo fra le impugnature è a Y -18."""
    from mathutils.bvhtree import BVHTree
    bm = shell(c)
    tree = BVHTree.FromBMesh(bm)
    put(bm, rounded_cube(65, 37, 1.2, 3.5), Matrix.Translation((0, 27.5, 17.1)), 1)   # cornice del touchpad
    put(bm, rounded_cube(63, 35, 2, 3), Matrix.Translation((0, 27.5, 17.6)), 0)       # touchpad
    for s in (-1, 1):
        # riga grigio-azzurra lungo il bordo esterno, appoggiata sul guscio
        guide = [Vector((s * 80, y, z)) for y, z in ((34, 3), (22, 2), (8, 0), (-6, -4), (-20, -8), (-32, -12),
                                                      (-42, -15), (-50, -17), (-56, -18))]
        pts = []
        for p in guide:
            loc, nor, _, _ = tree.find_nearest(p)
            pts.append(loc + nor * 0.4)
        sweep(bm, pts, Vector((1, 0, 0)), 0.3, 0.6, 6, n=8)
        # levette: base bombata, asta e testa in gomma col bordo arrotondato
        put(bm, sphere(12.5), Matrix.Translation((s * 27, -3, 16)) @ Matrix.Diagonal((1, 1, 0.22, 1)), 1)
        put(bm, cylinder(4, 7, 16), Matrix.Translation((s * 27, -3, 20.5)), 1)
        put(bm, cylinder(8.5, 2.6, 32), Matrix.Translation((s * 27, -3, 24.3)), 1)
        sweep(bm, [Vector((s * 27 + 8.6 * math.cos(2 * math.pi * k / 32), -3 + 8.6 * math.sin(2 * math.pi * k / 32), 24.3))
                   for k in range(33)], Vector((0, 0, 1)), 1.3, 1.3, 1, n=12)
        # spalle: L1/R1 sul bordo alto, L2/R2 a becco che avvolgono il dorso
        put(bm, rounded_cube(25, 7, 7, 2.5), Matrix.Translation((s * 50, 47, 6)), 0)
        put(bm, rounded_cube(24, 13, 21, 5), Matrix.Translation((s * 52, 43, -14)) @ Matrix.Rotation(math.radians(-22), 4, 'X'), 0)
        put(bm, rounded_cube(4, 7, 2, 1.5), Matrix.Translation((s * 37, 35, 17.5)), 1)  # create / options
    # croce direzionale del clone: disco con quattro settori in rilievo e le frecce
    put(bm, cylinder(13.5, 1.6, 40), Matrix.Translation((-53, 17, 17.2)), 1)
    for k in range(4):
        rot = Matrix.Translation((-53, 17, 18.2)) @ Matrix.Rotation(math.radians(90 * k), 4, 'Z')
        put(bm, rounded_cube(9.5, 9, 1.4, 2.5), rot @ Matrix.Translation((0, 7.2, 0)), 0)
        tri = bmesh.new()
        v = [tri.verts.new(p) for p in ((-1.1, 0, 0), (1.1, 0, 0), (0, 1.6, 0))]
        tri.faces.new(v)
        put(bm, tri, rot @ Matrix.Translation((0, 7.6, 0.75)), 1)
    # tasti a destra: simboli colorati sui tasti neri
    for shape, (dx, dy), mi in (("triangolo", (0, 12), 2), ("cerchio", (12, 0), 3),
                                ("croce", (0, -12), 4), ("quadrato", (-12, 0), 5)):
        put(bm, cylinder(5.2, 3, 24), Matrix.Translation((53 + dx, 17 + dy, 18)), 0)
        symbol(bm, shape, 53 + dx, 17 + dy, 19.55, mi)
    # tasto home con la casetta bianca
    put(bm, cylinder(4.5, 2, 24), Matrix.Translation((0, -8, 17.2)), 0)
    house = bmesh.new()
    hv = [house.verts.new(p) for p in ((-1.4, -1.6, 0), (1.4, -1.6, 0), (1.4, 0.3, 0), (2.1, 0.3, 0), (0, 2.1, 0), (-2.1, 0.3, 0), (-1.4, 0.3, 0))]
    house.faces.new(hv)
    put(bm, house, Matrix.Translation((0, -8, 18.25)), 7)
    for i in range(3):                                                              # griglia: sei fessure
        for j in range(2):
            put(bm, rounded_cube(3, 1.2, 0.8, 0.4), Matrix.Translation((-4.2 + 4.2 * i, 7 - 2.2 * j, 17.1)), 1)
    put(bm, rounded_cube(7, 2.5, 1, 1), Matrix.Translation((0, -17, 17)), 1)        # TURBO
    for x in (40, 44):                                                              # led accanto a R1
        put(bm, cylinder(0.8, 1, 12), Matrix.Translation((x, 42, 17.2)), 7)
    # USB-C: apertura scura sul bordo alto, sul guscio
    loc, nor, _, _ = tree.find_nearest(Vector((0, 50, 2)))
    put(bm, rounded_cube(8.5, 0.6, 2.8, 1.0), Matrix.Translation(loc + nor * 0.1), 1)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return add_object(PREFIX + "DualSense", bm, [black, grey] + colors + [stripe, white], c)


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
    black = material("M_ACC_nero", (0.03, 0.03, 0.03), 0.55)
    grey = material("M_ACC_grigio", (0.07, 0.07, 0.075))
    ps = [material("M_ACC_" + n, rgb) for n, rgb in (("verde", (0.1, 0.65, 0.45)), ("rosso", (0.9, 0.2, 0.25)),
                                                     ("blu", (0.25, 0.4, 0.95)), ("rosa", (0.9, 0.4, 0.7)))]
    ds = dualsense(c, black, material("M_ACC_grigio_scuro", (0.12, 0.12, 0.13), 0.7), ps,
                   material("M_ACC_riga", (0.16, 0.20, 0.23)), white)
    if controller_matrix is None:
        # faccia verso il davanti, inclinata di 23°; impugnature giù, davanti al braccio
        a = math.radians(23)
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
# facendo scendere il controller (faccia a 23°) finché tocca il sostegno (minimo a X -4,5), più 0,3 mm
CONTROLLER_AT = Vector((-4.5, 0.0, 204.9))

if __name__ == "__main__":
    build()
