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


def material(name, rgb):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.diffuse_color = (*rgb, 1)
    m.use_nodes = True
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs[0].default_value = (*rgb, 1)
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


def dualsense(c, white, black):
    """Assi locali: X larghezza, Y dal fondo delle impugnature (-) ai grilletti (+), Z verso la faccia."""
    bm = bmesh.new()
    I = Matrix.Identity(4)
    put(bm, rounded_cube(112, 62, 28, 9), Matrix.Translation((0, 14, 0)), 0)        # corpo
    put(bm, rounded_cube(64, 46, 3, 1.5), Matrix.Translation((0, 4, 14)), 1)       # placca nera
    put(bm, rounded_cube(46, 26, 3, 2), Matrix.Translation((0, 30, 15)), 0)        # touchpad
    for s in (-1, 1):
        a, b = (s * 50, 28, 0), (s * 60, -40, -6)
        put(bm, cylinder(19, 1), segment(a, b) @ Matrix.Diagonal((1, 1, (Vector(b) - Vector(a)).length, 1)), 0)
        put(bm, sphere(19), Matrix.Translation(b), 0)                               # punta impugnatura
        put(bm, cylinder(8.5, 10), Matrix.Translation((s * 21, -4, 19)), 1)        # levette
        put(bm, cylinder(10, 3), Matrix.Translation((s * 21, -4, 15)), 1)
        put(bm, rounded_cube(24, 12, 16, 3), Matrix.Translation((s * 48, 48, 4)), 1)   # grilletti
        put(bm, cube(16, 16, 2), Matrix.Translation((s * 44, 16, 15)), 1)              # croce / tasti
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return add_object(PREFIX + "DualSense", bm, [white, black], c)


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
    black = material("M_ACC_nero", (0.03, 0.03, 0.03))
    grey = material("M_ACC_grigio", (0.07, 0.07, 0.075))
    ds = dualsense(c, white, black)
    if controller_matrix is None:
        # faccia verso il davanti, inclinata di 35°; impugnature giù, davanti al braccio
        a = math.radians(35)
        xl, yl = Vector((0, -1, 0)), Vector((math.sin(a), 0, math.cos(a)))
        zl = xl.cross(yl)
        controller_matrix = Matrix.Translation(CONTROLLER_AT) @ Matrix((xl, yl, zl)).transposed().to_4x4() \
            @ Matrix.Translation((0, 15, 0))
    ds.matrix_world = controller_matrix
    pens(c, [(0.1, 0.25, 0.75), (0.8, 0.1, 0.1), (0.1, 0.55, 0.2), (0.95, 0.75, 0.1), (0.05, 0.05, 0.05)])
    headphones(c, black, grey, white)
    fb = bpy.data.objects.get("RIF_FreeBuds3_custodia")
    if fb:
        fb.data.materials.clear(); fb.data.materials.append(white)
    return ds


# bordo anteriore del corpo (fra le impugnature) nella culla del braccio alto: quota trovata
# facendo scendere il controller finché tocca il sostegno (minimo a X -13), più 0,3 mm
CONTROLLER_AT = Vector((-13.0, 0.0, 205.0))

if __name__ == "__main__":
    build()
