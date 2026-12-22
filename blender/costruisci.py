"""Stand controller PS5 · costruzione dei pezzi dal modello originale.

Uso (dalla cartella del progetto):
    blender -b --factory-startup --python blender/costruisci.py

Legge originale/base_originale.stl e originale/holder_originale.stl (mesh dei 3mf),
scrive blender/Stand_Controller_PS5.blend, gli STL in stl/ (orientati per la stampa)
e dati/geometria.json.

Coordinate di montaggio: X verso il retro (i controller stanno a -X), Y in larghezza,
Z in alto; base da Z 0 a 8, centro della base nell'origine.
"""
import bpy, bmesh, math, json, os
from mathutils import Matrix, Vector

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ORIG = os.path.join(ROOT, "originale")
STL = os.path.join(ROOT, "stl")

# --- misure -------------------------------------------------------------
BASE_TOP = 8.0
BASE_GROW = 5.0                          # raggio in più del piatto rispetto all'originale (Ø190)
SLOT_GAP, SLOT_DEEPER = 0.1, 0.3         # gioco per lato della sede del tenone e profondità in più
TEN_INSET = 2.0                          # tenone più stretto del piede: la spalla copre i bordi della sede
# due viti autofilettanti a testa svasata 4 × 20 da sotto, nel piede pieno davanti al tenone
SCREWS = [(-24.0, -20.0), (-24.0, 20.0)]
SCREW_HOLE, SCREW_CSK = 4.5, 8.6         # foro passante nella base e svasatura a 90°
SCREW_PILOT, SCREW_PILOT_DEPTH = 3.3, 16.0   # foro guida nel montante, dal piano della base
# filetto: il fondo del portapenne è la vite, la base ha la madrevite incassata
TH_X, TH_Y = -63.5, 0.0
TH_R, TH_P, TH_H = 20.5, 2.5, 1.25      # raggio esterno della vite, passo, profondità
TH_RECESS = 6.0                          # profondità della madrevite nella base (fondo da 2 mm)
TH_LEN = 5.7                             # lunghezza della vite sotto il portapenne
TH_GAP = 0.4                             # gioco radiale della madrevite
# portapenne
PP_R, PP_WALL, PP_H = 24.0, 2.2, 90.0    # raggio a metà altezza, parete, altezza
PP_R_END, PP_RIM = 22.5, 3.0             # raggio al piede e in cima, spessore del bordo
PP_HOLE_V0, PP_HOLE_V1 = 15.5, 83.5      # fascia forata (dal piede): sotto restano piene le punte delle penne
PP_CELL, PP_STRUT = 7.5, 2.0             # passo delle celle di Voronoi e larghezza delle nervature
PP_FLOOR = 2.0                           # fondo interno sopra la base (sotto c'è la vite piena)
# custodia HUAWEI FreeBuds 3: Ø60,9 × 21,8 mm (scheda Huawei), in una culla appoggiata alla base
# e agganciata alla guida del fianco opposto al telecomando (-Y), con le facce parallele al fianco
FB_D, FB_T = 60.9, 21.8
FB_R = FB_D / 2 + 0.55                   # raggio della tasca
FB_W = FB_T + 1.2                        # larghezza della fessura
FB_WALL = 2.8                            # sponda esterna
FB_FLOOR = 2.0                           # fondo della tasca sopra la base
FB_TOP = 34.0                            # altezza della culla sopra la base
FB_HALF_X = FB_R + 3.5
FB_NOTCH = 17.0                          # intaglio a U nella sponda esterna
# telecomando 37,5 × 14,3 × 150,7: modulo a parte, infilato in una guida a coda di rondine
# su uno dei due fianchi del montante (le guide sono due, il modulo è lo stesso girato di 180°)
TC_W, TC_T, TC_L = 37.5, 14.3, 150.7
TC_GAP = 0.5                             # gioco per lato nella tasca
TC_TILT = 20.0                           # la cima si allontana dal montante e passa fuori dal controller
TC_DEPTH = 55.0                          # tasca lungo l'asse del telecomando
TC_WALL = 2.0
TC_Z0 = BASE_TOP                         # i moduli appoggiano sulla base
TC_PLATE = 3.0                           # piastra contro il fianco
SIDE_Y = 34.3                            # fianchi piani del montante
DT_X = -17.0                             # asse delle guide
DT_W, DT_D = 10.0, 4.0                   # coda di rondine: larghezza in faccia e profondità, fianchi a 60°
DT_Z0, DT_Z1 = 18.0, 145.0               # fondo chiuso (battuta) e uscita dal bordo anteriore del montante
DT_GAP = 0.2                             # gioco della lingua per lato e sul fondo
DT_LIFT = 0.5                            # la lingua resta sopra la battuta: il peso va sulla base
DT_LEN = 50.0                            # lingua del modulo
# taglio del braccio basso, nel profilo del holder (x, y prima della rotazione)
ARM_CUT = [(-130, -75), (-57.65, -75), (-45.0, -28.0), (-130, -28.0)]

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.unit_settings.scale_length = 0.001
sc.unit_settings.length_unit = 'MILLIMETERS'


def coll(name, hide=False):
    c = bpy.data.collections.new(name)
    sc.collection.children.link(c)
    c.hide_viewport = c.hide_render = hide
    return c


C_ORIG, C_STAMPA, C_RIF = coll("ORIGINALE", True), coll("PEZZI_MONTATI"), coll("RIFERIMENTI")


def import_stl(path, name, c):
    bpy.ops.wm.stl_import(filepath=path)
    o = bpy.context.selected_objects[0]
    o.name = o.data.name = name
    for u in o.users_collection:
        u.objects.unlink(o)
    c.objects.link(o)
    return o


def obj_from_bm(bm, name, c):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me)
    c.objects.link(o)
    return o


def boolean(target, tool, op, tolerant=False):
    m = target.modifiers.new("b", 'BOOLEAN')
    m.operation, m.object, m.solver = op, tool, 'EXACT'
    m.use_hole_tolerant = tolerant
    bpy.context.view_layer.objects.active = target
    bpy.ops.object.modifier_apply(modifier=m.name)
    bpy.data.objects.remove(tool)


def prism(poly, z0, z1, name, c):
    bm = bmesh.new()
    bot = [bm.verts.new((x, y, z0)) for x, y in poly]
    top = [bm.verts.new((x, y, z1)) for x, y in poly]
    bm.faces.new(bot[::-1]); bm.faces.new(top)
    n = len(poly)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((bot[i], bot[j], top[j], top[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return obj_from_bm(bm, name, c)


def box(x0, x1, y0, y1, z0, z1, name, c):
    return prism([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1, name, c)


def radial_solid(rfun, z0, z1, cx, cy, name, c, seg=144, dz=0.1):
    """Solido chiuso con raggio r(theta, z): filetti, cilindri, smussi."""
    bm = bmesh.new()
    nz = max(2, int(round((z1 - z0) / dz)) + 1)
    rings = []
    for k in range(nz):
        z = z0 + (z1 - z0) * k / (nz - 1)
        ring = []
        for i in range(seg):
            t = 2 * math.pi * i / seg
            r = rfun(t, z)
            ring.append(bm.verts.new((cx + r * math.cos(t), cy + r * math.sin(t), z)))
        rings.append(ring)
    for k in range(nz - 1):
        a, b = rings[k], rings[k + 1]
        for i in range(seg):
            j = (i + 1) % seg
            bm.faces.new((a[i], a[j], b[j], b[i]))
    cb = bm.verts.new((cx, cy, z0)); ct = bm.verts.new((cx, cy, z1))
    for i in range(seg):
        j = (i + 1) % seg
        bm.faces.new((cb, rings[0][j], rings[0][i]))
        bm.faces.new((ct, rings[-1][i], rings[-1][j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return obj_from_bm(bm, name, c)


def thread_r(t, z, r_out, z_ref):
    """Profilo trapezoidale a 60°, filetto destro: cresta 0,24 p, fianchi 0,29 p."""
    p, h = TH_P, TH_H
    u = ((z - z_ref) - p * t / (2 * math.pi)) % p / p
    crest, flank = 0.24, 0.29
    if u < crest:
        f = 1.0
    elif u < crest + flank:
        f = 1 - (u - crest) / flank
    elif u < 1 - flank:
        f = 0.0
    else:
        f = (u - (1 - flank)) / flank
    return r_out - h + h * f


# --- originali in posa di montaggio ------------------------------------
base_o = import_stl(os.path.join(ORIG, "base_originale.stl"), "ORIG_base", C_ORIG)
hold_o = import_stl(os.path.join(ORIG, "holder_originale.stl"), "ORIG_holder", C_ORIG)

# piede del holder: tenone X -34,25…-1,35, spalla che appoggia sulla base
hv = [v.co for v in hold_o.data.vertices]
ten_x = [v.x for v in hv if v.y < -123]
tx = -(min(ten_x) + max(ten_x)) / 2
shoulder = min(v.y for v in hv if v.x < -38 and v.y < -100)
HOLD_M = Matrix.Translation((tx, 0, BASE_TOP - shoulder)) @ Matrix.Rotation(math.radians(90), 4, 'X')
BASE_M = Matrix.Translation((0, 0, 4.0))

# --- P02 sostegno: holder senza il braccio basso -----------------------
sup = hold_o.copy(); sup.data = hold_o.data.copy()
sup.name = sup.data.name = "P02_Sostegno"
C_STAMPA.objects.link(sup)
cut = prism(ARM_CUT, -40, 40, "taglio_braccio", C_STAMPA)
boolean(sup, cut, 'DIFFERENCE')
# l'STL originale ha un triangolo degenere (3 spigoli aperti a Y 46,4): lo dissolvo
bm = bmesh.new(); bm.from_mesh(sup.data)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
near = [v for v in bm.verts if (v.co.xy - Vector((-12.58, 46.41))).length < 0.1]
bmesh.ops.remove_doubles(bm, verts=near, dist=0.03)
bmesh.ops.dissolve_degenerate(bm, dist=0.001, edges=bm.edges)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
bm.to_mesh(sup.data); bm.free()
sup.data.transform(HOLD_M)
# fori guida per le viti autofilettanti, nel piede pieno davanti al tenone
for sx, sy in SCREWS:
    boolean(sup, radial_solid(lambda t, z: SCREW_PILOT / 2, BASE_TOP - 1.0, BASE_TOP + SCREW_PILOT_DEPTH, sx, sy,
                              "foro_guida", C_STAMPA, seg=32, dz=30), 'DIFFERENCE')

# guide a coda di rondine sui due fianchi: fondo chiuso in basso, aperte in alto dove
# il bordo anteriore del montante arretra
def dovetail(c, depth, half_face, s, gap=0.0, out=1.0):
    """Profilo XY della coda di rondine sul fianco s (+1/-1): stretta in faccia, larga sul fondo."""
    a = half_face - gap
    b = half_face + depth * math.tan(math.radians(30)) - gap
    y_out, y_face, y_bot = SIDE_Y + out, SIDE_Y, SIDE_Y - depth
    pts = [(c - a, y_out), (c - a, y_face), (c - b, y_bot), (c + b, y_bot), (c + a, y_face), (c + a, y_out)]
    return [(x, s * y) for x, y in pts]
for s_ in (1, -1):
    boolean(sup, prism(dovetail(DT_X, DT_D, DT_W / 2, s_), DT_Z0, DT_Z1, "guida", C_STAMPA), 'DIFFERENCE')

# tenone ristretto di TEN_INSET per lato: nell'originale è largo quanto il montante e la sede
# si vede ai fianchi. Sul fianco +Y (sul piatto in stampa) il gradino è a 45°, senza sbalzi
tv = [v.co for v in sup.data.vertices if v.co.z < BASE_TOP - 0.01]
tx0, tx1 = min(v.x for v in tv), max(v.x for v in tv)
ty0, ty1 = min(v.y for v in tv), max(v.y for v in tv)
tz0 = min(v.z for v in tv)
boolean(sup, box(tx0 - 1, tx1 + 1, ty0 - 1, ty1 + 1, tz0 - 1, BASE_TOP, "tenone_vecchio", C_STAMPA), 'DIFFERENCE')
ten = prism([(ty0 + TEN_INSET, tz0), (ty1 - TEN_INSET - (BASE_TOP - tz0), tz0),
             (ty1 - TEN_INSET + 0.5, BASE_TOP + 0.5), (ty0 + TEN_INSET, BASE_TOP + 0.5)],
            tx0 + TEN_INSET, tx1 - TEN_INSET, "tenone", C_STAMPA)
ten.data.transform(Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1))))
boolean(sup, ten, 'UNION')

# --- P01 base: perno filettato -----------------------------------------
base = base_o.copy(); base.data = base_o.data.copy()
base.name = base.data.name = "P01_Base"
C_STAMPA.objects.link(base)
base.data.transform(BASE_M)
# piatto da Ø180 a Ø190: sposto in fuori solo il bordo (raccordo R2 fra r 88 e 90);
# dentro r 50 ci sono solo gli angoli della sede (r 38), che restano dove sono
for v in base.data.vertices:
    r = v.co.xy.length
    if r > 50:
        v.co.xy *= (r + BASE_GROW) / r

# sede del tenone ristretto: 0,1 mm di gioco per lato e 0,3 mm più profonda, così il montante entra
# a mano e appoggia sempre con la spalla sul piano; sul fianco +Y la sede segue la cima del gradino a 45°
tx0, tx1 = tx0 + TEN_INSET, tx1 - TEN_INSET
ty0, ty1 = ty0 + TEN_INSET, ty1 - TEN_INSET
boolean(base, box(tx0 - SLOT_GAP, tx1 + SLOT_GAP, ty0 - SLOT_GAP, ty1 + SLOT_GAP,
                  tz0 - SLOT_DEEPER, BASE_TOP + 1.0, "sede_giocata", C_STAMPA), 'DIFFERENCE')
# fori passanti con svasatura a 90° sotto la base, per le viti a testa svasata
for sx, sy in SCREWS:
    boolean(base, radial_solid(lambda t, z: SCREW_HOLE / 2, -1.0, BASE_TOP + 1.0, sx, sy,
                               "foro_vite", C_STAMPA, seg=48, dz=20), 'DIFFERENCE')
    boolean(base, radial_solid(lambda t, z: SCREW_CSK / 2 - z, -0.5, SCREW_CSK / 2 - SCREW_HOLE / 2, sx, sy,
                               "svasatura", C_STAMPA, seg=48, dz=0.25), 'DIFFERENCE')

def female_r(t, z):
    r = thread_r(t, z, TH_R, BASE_TOP) + TH_GAP                  # stessa fase della vite
    return max(r, TH_R + TH_GAP + 0.3 - (BASE_TOP - z))          # invito a 45° alla bocca
sock = radial_solid(female_r, BASE_TOP - TH_RECESS, BASE_TOP + 1.0, TH_X, TH_Y, "madrevite", C_STAMPA)
base_piena = base.data.copy()            # senza madrevite: costruisci_occhiali.py la mette più avanti
boolean(base, sock, 'DIFFERENCE')

def rounded_rect(x0, x1, y0, y1, r, n=6):
    pts = []
    for cx, cy, a0 in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
        for k in range(n + 1):
            a = math.radians(a0 + 90 * k / n)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts

bm = bmesh.new(); bm.from_mesh(base.data)
# il piano superiore esce dalle booleane a ventaglio, con schegge lunghe dal perno agli angoli
# della sede (si vedono come righe nella guida): lo ritriangolo con spigoli scambiati alla Delaunay
# con punti interni: spezzo gli spigoli interni lunghi (il contorno resta com'è)
def top_faces():
    return [f for f in bm.faces if f.normal.z > 0.999 and all(abs(v.co.z - BASE_TOP) < 1e-4 for v in f.verts)]
for _ in range(8):
    top = set(top_faces())
    bmesh.ops.triangulate(bm, faces=list(top), quad_method='BEAUTY', ngon_method='BEAUTY')
    top = set(top_faces())
    inner = [e for e in {e for f in top for e in f.edges} if len(e.link_faces) == 2 and all(f in top for f in e.link_faces)]
    bmesh.ops.beautify_fill(bm, faces=list(top), edges=inner)
    top = set(top_faces())
    inner = [e for e in {e for f in top for e in f.edges} if len(e.link_faces) == 2 and all(f in top for f in e.link_faces)]
    long_e = [e for e in inner if e.calc_length() > 6.0]
    if not long_e:
        break
    bmesh.ops.subdivide_edges(bm, edges=long_e, cuts=1)
bmesh.ops.triangulate(bm, faces=top_faces(), quad_method='BEAUTY', ngon_method='BEAUTY')
bm.to_mesh(base.data); bm.free()

# --- P03 portapenne -----------------------------------------------------
def lathe(profile, cx, cy, name, c, seg=180):
    """Rivoluzione di un profilo chiuso (r, z) attorno a Z; i punti con r = 0 sono poli."""
    bm = bmesh.new()
    rings = []
    for r, z in profile:
        if r == 0:
            rings.append([bm.verts.new((cx, cy, z))] * seg)
        else:
            rings.append([bm.verts.new((cx + r * math.cos(2 * math.pi * i / seg),
                                        cy + r * math.sin(2 * math.pi * i / seg), z)) for i in range(seg)])
    n = len(rings)
    for k in range(n):
        a, b = rings[k], rings[(k + 1) % n]
        for i in range(seg):
            j = (i + 1) % seg
            q = list(dict.fromkeys((a[i], a[j], b[j], b[i])))
            if len(q) >= 3:
                bm.faces.new(q)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return obj_from_bm(bm, name, c)

def pp_radius(zr):
    """Botte: Ø45 alle estremità, Ø48 a metà altezza (zr dal piede del portapenne)."""
    return PP_R_END + (PP_R - PP_R_END) * math.sin(math.pi * min(max(zr, 0), PP_H) / PP_H)


def voronoi_holes(circ, v0, v1, spacing, strut, seed=7):
    """Celle di Voronoi sulla parete srotolata (u lungo la circonferenza, periodico; v in altezza),
    ristrette di metà nervatura per lato, tagliate fra v0 e v1 e arrotondate con Chaikin."""
    import random
    rnd = random.Random(seed)
    pts = []
    for _ in range(20000):                                   # Poisson disk a lanci
        p = (rnd.uniform(0, circ), rnd.uniform(v0 - spacing, v1 + spacing))
        if all(min(abs(p[0] - q[0]), circ - abs(p[0] - q[0])) ** 2 + (p[1] - q[1]) ** 2 >= spacing ** 2 for q in pts):
            pts.append(p)
    def clip(poly, n, c):                                    # tiene n·p <= c
        out = []
        for i, a in enumerate(poly):
            b = poly[(i + 1) % len(poly)]
            da, db = n[0] * a[0] + n[1] * a[1] - c, n[0] * b[0] + n[1] * b[1] - c
            if da <= 0:
                out.append(a)
            if (da < 0) != (db < 0) and da != db:
                t = da / (da - db)
                out.append((a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])))
        return out
    holes = []
    for s in pts:
        if not v0 - spacing / 2 < s[1] < v1 + spacing / 2:
            continue
        poly = [(s[0] - 3 * spacing, s[1] - 3 * spacing), (s[0] + 3 * spacing, s[1] - 3 * spacing),
                (s[0] + 3 * spacing, s[1] + 3 * spacing), (s[0] - 3 * spacing, s[1] + 3 * spacing)]
        for q0 in pts:
            for k in (-1, 0, 1):
                q = (q0[0] + k * circ, q0[1])
                d = math.hypot(q[0] - s[0], q[1] - s[1])
                if q0 is s and k == 0 or d > 3 * spacing:
                    continue
                n = ((q[0] - s[0]) / d, (q[1] - s[1]) / d)
                m = ((q[0] + s[0]) / 2, (q[1] + s[1]) / 2)
                poly = clip(poly, n, n[0] * m[0] + n[1] * m[1] - strut / 2)
                if len(poly) < 3:
                    break
        poly = clip(clip(poly, (0, -1), -v0), (0, 1), v1) if len(poly) >= 3 else []
        dedup = []                                           # il ritaglio duplica i vertici sulle rette
        for p in poly:
            if not dedup or math.hypot(p[0] - dedup[-1][0], p[1] - dedup[-1][1]) > 0.3:
                dedup.append(p)
        if len(dedup) > 2 and math.hypot(dedup[0][0] - dedup[-1][0], dedup[0][1] - dedup[-1][1]) <= 0.3:
            dedup.pop()
        poly = dedup if len(dedup) >= 3 else []
        for _ in range(3):                                   # angoli arrotondati
            poly = [p for i, a in enumerate(poly) for b in (poly[(i + 1) % len(poly)],)
                    for p in ((0.75 * a[0] + 0.25 * b[0], 0.75 * a[1] + 0.25 * b[1]),
                              (0.25 * a[0] + 0.75 * b[0], 0.25 * a[1] + 0.75 * b[1]))]
        if len(poly) >= 3:
            area = 0.5 * abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(poly, poly[1:] + poly[:1])))
            if area > 6.0:
                holes.append(poly)
    return holes


z0, z1 = BASE_TOP, BASE_TOP + PP_H
zf = z0 + PP_FLOOR
outer = [(0, z0), (pp_radius(0) - 0.3, z0), (pp_radius(0.3), z0 + 0.3)]   # spalla piana che appoggia sulla base
outer += [(pp_radius(zr), z0 + zr) for zr in range(2, int(PP_H) - 1, 2)]
outer += [(pp_radius(PP_H - 1.0), z1 - 1.0), (pp_radius(PP_H) - 1.0, z1)]
inner = [(pp_radius(PP_H) - PP_RIM + 0.5, z1), (pp_radius(PP_H) - PP_RIM, z1 - 0.5),
         (pp_radius(PP_H - 3) - PP_RIM, z1 - 3)]
inner += [(pp_radius(zr) - PP_WALL, z0 + zr) for zr in range(int(PP_H) - 5, int(PP_FLOOR), -2)]
inner += [(pp_radius(PP_FLOOR) - PP_WALL - 1.0, zf), (0, zf)]
cup = lathe(outer + inner, TH_X, TH_Y, "P03_Portapenne", C_STAMPA, seg=144)

# parete a celle di Voronoi, come il vaso di riferimento ma con poche facce
R_MID = PP_R_END + (PP_R - PP_R_END) / 2
holes = voronoi_holes(2 * math.pi * R_MID, PP_HOLE_V0, PP_HOLE_V1, PP_CELL, PP_STRUT)
bm = bmesh.new()
for poly in holes:
    ring_in, ring_out = [], []
    for u, v in poly:
        t = u / R_MID
        r = pp_radius(v)
        ring_in.append(bm.verts.new((TH_X + (r - PP_WALL - 1.5) * math.cos(t), TH_Y + (r - PP_WALL - 1.5) * math.sin(t), z0 + v)))
        ring_out.append(bm.verts.new((TH_X + (r + 1.5) * math.cos(t), TH_Y + (r + 1.5) * math.sin(t), z0 + v)))
    bm.faces.new(ring_in[::-1]); bm.faces.new(ring_out)
    for i in range(len(poly)):
        j = (i + 1) % len(poly)
        bm.faces.new((ring_in[i], ring_in[j], ring_out[j], ring_out[i]))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
boolean(cup, obj_from_bm(bm, "fori_voronoi", C_STAMPA), 'DIFFERENCE', tolerant=True)
z_bot = BASE_TOP - TH_LEN
def male_r(t, z):
    r = thread_r(t, z, TH_R, BASE_TOP)
    return min(r, TH_R - TH_H + (z - z_bot) + 0.2)               # invito a 45° in punta
screw = radial_solid(male_r, z_bot, z0 + 0.5, TH_X, TH_Y, "vite", C_STAMPA)
boolean(cup, screw, 'UNION')
# la booleana dei fori lascia spigoli lunghi zero e n-goni concavi, che l'export STL
# triangola male: fondo i punti coincidenti e triangolo qui
bm = bmesh.new(); bm.from_mesh(cup.data)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-4)
bmesh.ops.triangulate(bm, faces=bm.faces, quad_method='BEAUTY', ngon_method='BEAUTY')
bmesh.ops.dissolve_degenerate(bm, dist=1e-5, edges=bm.edges)
# a volte restano due schegge sugli stessi tre vertici, con normali opposte: le tolgo entrambe
seen = {}
for f in bm.faces:
    seen.setdefault(frozenset(v.index for v in f.verts), []).append(f)
twins = [f for fs in seen.values() if len(fs) > 1 for f in fs]
bmesh.ops.delete(bm, geom=twins, context='FACES_ONLY')
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
bm.to_mesh(cup.data); bm.free()

# --- P04 porta-telecomando ---------------------------------------------
# guscio = involucro convesso di piastra e tasca inclinata, poi la cavità e la lingua
TC_R = Matrix.Rotation(math.radians(-TC_TILT), 4, 'X')    # la cima va verso +Y
cw, ct = TC_W / 2 + TC_GAP, TC_T + 2 * TC_GAP
plate_y0 = SIDE_Y + DT_GAP
plate_y1 = plate_y0 + TC_PLATE
far_bottom = TC_R @ Vector((0, ct + TC_WALL, -TC_WALL))
near_bottom = TC_R @ Vector((0, -TC_WALL, -TC_WALL))
TC_M = Matrix.Translation((DT_X, plate_y1 - 0.5 - near_bottom.y, TC_Z0 - far_bottom.z)) @ TC_R
def box_pts(x0, x1, y0, y1, z0, z1):
    return [Vector((x, y, z)) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
bm = bmesh.new()
pts = box_pts(DT_X - cw - TC_WALL, DT_X + cw + TC_WALL, plate_y0, plate_y1, TC_Z0, DT_Z0 + DT_LEN + 2)
pts += [TC_M @ p for p in box_pts(-cw - TC_WALL, cw + TC_WALL, -TC_WALL, ct + TC_WALL, -TC_WALL, TC_DEPTH)]
for p in pts:
    bm.verts.new(p)
bmesh.ops.convex_hull(bm, input=bm.verts)
bmesh.ops.dissolve_limit(bm, angle_limit=0.001, verts=bm.verts, edges=bm.edges)
tcm = obj_from_bm(bm, "P04_Portatelecomando", C_STAMPA)
bev = tcm.modifiers.new("arrotonda", 'BEVEL'); bev.width = 1.2; bev.segments = 3
bev.limit_method = 'ANGLE'; bev.angle_limit = math.radians(30)
bpy.context.view_layer.objects.active = tcm
bpy.ops.object.modifier_apply(modifier=bev.name)
bm = bmesh.new()
for p in box_pts(-cw, cw, 0, ct, 0, 200):
    bm.verts.new(TC_M @ p)
bmesh.ops.convex_hull(bm, input=bm.verts)
boolean(tcm, obj_from_bm(bm, "cavita", C_STAMPA), 'DIFFERENCE')
def tongue(z1):
    return prism(dovetail(DT_X, DT_D - DT_GAP, DT_W / 2, 1, gap=DT_GAP, out=DT_GAP + 0.5),
                 DT_Z0 + DT_LIFT, z1, "lingua", C_STAMPA)
boolean(tcm, tongue(DT_Z0 + DT_LEN), 'UNION')

# --- P05 porta-FreeBuds -----------------------------------------------
# come il porta-telecomando: costruito sul fianco +Y e poi specchiato sul fianco -Y
def y_cylinder(r, y0, y1, cx, cz, name, seg=180):
    o = prism([(cx + r * math.cos(2 * math.pi * i / seg), cz + r * math.sin(2 * math.pi * i / seg)) for i in range(seg)],
              y0, y1, name, C_STAMPA)
    o.data.transform(Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1))))
    o.data.flip_normals()
    return o

fb_cz = BASE_TOP + FB_FLOOR + FB_R               # asse della custodia
fb_y1 = plate_y1 + FB_W                          # fine della fessura, poi la sponda esterna
fbm = prism(rounded_rect(DT_X - FB_HALF_X, DT_X + FB_HALF_X, plate_y0, fb_y1 + FB_WALL, 3.0),
            BASE_TOP, BASE_TOP + FB_TOP, "P05_Porta_FreeBuds", C_STAMPA)
boolean(fbm, y_cylinder(FB_R, plate_y1, fb_y1, DT_X, fb_cz, "tasca"), 'DIFFERENCE')
# intaglio a U nella sponda esterna: la custodia resta in vista e si spinge su col dito
boolean(fbm, y_cylinder(FB_NOTCH, fb_y1 - 0.5, fb_y1 + FB_WALL + 1, DT_X, fb_cz, "intaglio"), 'DIFFERENCE')
boolean(fbm, box(DT_X - FB_NOTCH, DT_X + FB_NOTCH, fb_y1 - 0.5, fb_y1 + FB_WALL + 1, fb_cz, fb_cz + 40,
                 "intaglio_alto", C_STAMPA), 'DIFFERENCE')
# smusso di 0,8 mm sugli spigoli alti
bm = bmesh.new(); bm.from_mesh(fbm.data)
# (tutto il contorno del piano alto, anche i tratti corti degli angoli tondi: saltandoli lo smusso
# usciva di sbieco e le facce si attraversavano)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
bmesh.ops.dissolve_limit(bm, angle_limit=0.001, verts=bm.verts, edges=bm.edges)
on_top = {f for f in bm.faces if all(abs(v.co.z - (BASE_TOP + FB_TOP)) < 1e-3 for v in f.verts)}
edges = [e for e in bm.edges if sum(f in on_top for f in e.link_faces) == 1]
bmesh.ops.bevel(bm, geom=edges, offset=0.8, segments=1, affect='EDGES')
bm.to_mesh(fbm.data); bm.free()
boolean(fbm, tongue(BASE_TOP + FB_TOP - 1.0), 'UNION')
fbm.data.transform(Matrix.Scale(-1, 4, (0, 1, 0)))
fbm.data.flip_normals()

# --- riferimento: telecomando ------------------------------------------
bm = bmesh.new()
for p in box_pts(-TC_W / 2, TC_W / 2, TC_GAP, TC_GAP + TC_T, 0, TC_L):
    bm.verts.new(TC_M @ p)
bmesh.ops.convex_hull(bm, input=bm.verts)
tc = obj_from_bm(bm, "RIF_Telecomando", C_RIF)
bev = tc.modifiers.new("arrotonda", 'BEVEL'); bev.width = 3; bev.segments = 4

# --- riferimento: custodia FreeBuds 3 ----------------------------------
bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=FB_D / 2, depth=FB_T,
                                    location=(DT_X, -(plate_y1 + FB_W / 2), fb_cz - FB_R + FB_D / 2),
                                    rotation=(math.radians(90), 0, 0))
fb = bpy.context.active_object
fb.name = fb.data.name = "RIF_FreeBuds3_custodia"
bev = fb.modifiers.new("arrotonda", 'BEVEL'); bev.width = 6; bev.segments = 6
for u in fb.users_collection:
    u.objects.unlink(fb)
C_RIF.objects.link(fb)

# --- materiali ---------------------------------------------------------
def mat(name, rgb):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*rgb, 1)
    m.use_nodes = True
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs[0].default_value = (*rgb, 1)
    return m
for o, rgb in [(base, (0.12, 0.12, 0.13)), (sup, (0.15, 0.15, 0.16)), (cup, (0.75, 0.75, 0.72)), (fb, (0.95, 0.95, 0.95)), (fbm, (0.75, 0.75, 0.72)),
               (tcm, (0.75, 0.75, 0.72)), (tc, (0.05, 0.05, 0.05))]:
    o.data.materials.append(mat("M_" + o.name, rgb))

# --- verifiche e STL --------------------------------------------------
def info(o):
    bm = bmesh.new(); bm.from_mesh(o.data)
    nm = sum(1 for e in bm.edges if not e.is_manifold)
    vol = bm.calc_volume(signed=True)
    bm.free()
    co = [o.matrix_world @ v.co for v in o.data.vertices]
    mn = [min(c[i] for c in co) for i in range(3)]; mx = [max(c[i] for c in co) for i in range(3)]
    return {"min": [round(a, 2) for a in mn], "max": [round(a, 2) for a in mx],
            "size": [round(b - a, 2) for a, b in zip(mn, mx)], "volume_mm3": round(vol), "non_manifold_edges": nm}

def clearance(a, b, samples=4000):
    """Distanza minima approssimata fra due mesh (vertici di a su superficie di b)."""
    from mathutils.bvhtree import BVHTree
    deps = bpy.context.evaluated_depsgraph_get()
    tb = BVHTree.FromObject(b, deps)
    vs = a.data.vertices
    step = max(1, len(vs) // samples)
    return round(min(tb.find_nearest(vs[i].co)[3] for i in range(0, len(vs), step)), 2)

def pilot_walls():
    """Plastica fra il foro guida e l'esterno del montante, con raggi dalla parete del foro."""
    from mathutils.bvhtree import BVHTree
    tree = BVHTree.FromPolygons([v.co for v in sup.data.vertices], [p.vertices[:] for p in sup.data.polygons])
    out = {}
    for name, d in (("davanti", (-1, 0, 0)), ("dietro", (1, 0, 0)), ("fianco", (0, 1, 0))):
        best = 1e9
        for sx, sy in SCREWS:
            for z in [BASE_TOP + 0.5 + k for k in range(int(SCREW_PILOT_DEPTH))]:
                dv = Vector(d)
                start = Vector((sx, sy, z)) + dv * (SCREW_PILOT / 2 + 0.01)
                hit = tree.ray_cast(start, dv)
                if hit[0] is not None:
                    best = min(best, hit[3])
        out[name] = round(best, 2)
    return out

geo = {"montaggio": {o.name: info(o) for o in (base, sup, cup, tcm, fbm)},
       "giochi_mm": {"portapenne-sostegno": round(min(v.co.x for v in sup.data.vertices
                                                           if BASE_TOP < v.co.z < BASE_TOP + PP_H) - (TH_X + PP_R), 2),
                     "custodia-culla_raggio": round(FB_R - FB_D / 2, 2)},
       "viti": {"posizioni": SCREWS, "foro_base": SCREW_HOLE, "svasatura": SCREW_CSK, "foro_guida": SCREW_PILOT,
                "profondita_guida": SCREW_PILOT_DEPTH,
                "materiale_attorno_al_foro_guida": pilot_walls(),
                "materiale_fra_svasatura_e_sede": round((tx0 - SLOT_GAP) - (SCREWS[0][0] + SCREW_CSK / 2), 2),
                "gioco_sede_per_lato": SLOT_GAP, "sede_piu_profonda": SLOT_DEEPER},
       "filetto": {"diametro_vite": TH_R * 2, "passo": TH_P, "profondita": TH_H, "lunghezza_vite": TH_LEN,
                   "gioco_radiale": TH_GAP, "madrevite_profonda": TH_RECESS},
       "porta_freebuds": {"fessura": FB_W, "raggio_tasca": round(FB_R, 2), "asse_z": round(fb_cz, 2),
                          "altezza": FB_TOP, "intaglio": FB_NOTCH},
       "tenone": {"rientro_per_lato": TEN_INSET, "x": [round(tx0, 2), round(tx1, 2)], "y": [round(ty0, 2), round(ty1, 2)]},
       "guida_telecomando": {"x_asse": DT_X, "larghezza_in_faccia": DT_W, "profondita": DT_D, "z": [DT_Z0, DT_Z1],
                             "gioco_lingua": DT_GAP, "lunghezza_lingua": DT_LEN, "lingua_sopra_battuta": DT_LIFT, "inclinazione_tasca": TC_TILT},
       "holder": {"traslazione_x": round(tx, 3), "spalla_y": round(shoulder, 3)}}

# STL nell'orientamento di stampa
os.makedirs(STL, exist_ok=True)
PRINT_M = {base: Matrix.Identity(4), cup: Matrix.Translation((-TH_X, -TH_Y, -z_bot)),
           sup: HOLD_M.inverted(), tcm: Matrix.Identity(4), fbm: Matrix.Identity(4)}
files = {base: "P01_Base.stl", sup: "P02_Sostegno.stl", cup: "P03_Portapenne.stl", tcm: "P04_Portatelecomando.stl", fbm: "P05_Porta_FreeBuds.stl"}
geo["stampa"] = {}
for o, fn in files.items():
    tmp = o.copy(); tmp.data = o.data.copy(); C_STAMPA.objects.link(tmp)
    tmp.data.transform(PRINT_M[o])
    zmin = min(v.co.z for v in tmp.data.vertices)
    tmp.data.transform(Matrix.Translation((0, 0, -zmin)))
    geo["stampa"][fn] = info(tmp)
    geo["stampa"][fn]["matrice_montaggio"] = [[round(x, 6) for x in r] for r in (PRINT_M[o].inverted()).to_3x3()]
    bpy.ops.object.select_all(action='DESELECT')
    tmp.select_set(True); bpy.context.view_layer.objects.active = tmp
    bpy.ops.wm.stl_export(filepath=os.path.join(STL, fn), export_selected_objects=True, apply_modifiers=True)
    bpy.data.objects.remove(tmp)

with open(os.path.join(ROOT, "dati", "geometria.json"), "w", encoding="utf-8") as f:
    json.dump(geo, f, indent=1, ensure_ascii=False)
print("GEOMETRIA", json.dumps(geo))

# accessori di riferimento (controller, penne, cuffie): blender/accessori.py
import importlib.util
acc_path = os.path.join(ROOT, "blender", "accessori.py")
spec = importlib.util.spec_from_file_location("accessori", acc_path)
acc = importlib.util.module_from_spec(spec); spec.loader.exec_module(acc)
acc.build()

# distanze del telecomando dagli accessori (vertici di uno sulla superficie dell'altro, coordinate mondo)
def world_gap(a, b):
    from mathutils.bvhtree import BVHTree
    deps = bpy.context.evaluated_depsgraph_get()
    def tree(o):
        me = o.evaluated_get(deps).to_mesh()
        t = BVHTree.FromPolygons([o.matrix_world @ v.co for v in me.vertices], [p.vertices[:] for p in me.polygons])
        pts = [o.matrix_world @ v.co for v in me.vertices]
        return t, pts
    ta, pa = tree(a); tb, pb = tree(b)
    if ta.overlap(tb):
        return 0.0
    return round(min(min(tb.find_nearest(p)[3] for p in pa), min(ta.find_nearest(p)[3] for p in pb)), 2)
geo["giochi_mm"]["telecomando-controller"] = world_gap(tc, bpy.data.objects["ACC_DualSense"])
geo["giochi_mm"]["telecomando-penne"] = min(world_gap(tc, o) for o in bpy.data.objects if o.name.startswith("ACC_Penna"))
geo["giochi_mm"]["modulo-portapenne"] = world_gap(tcm, cup)
geo["giochi_mm"]["freebuds-portapenne"] = world_gap(fbm, cup)
geo["giochi_mm"]["freebuds-controller"] = world_gap(fbm, bpy.data.objects["ACC_DualSense"])
geo["giochi_mm"]["freebuds-cuffie"] = world_gap(fbm, bpy.data.objects["ACC_Cuffie_esempio"])
geo["giochi_mm"]["cuffie-sostegno"] = world_gap(sup, bpy.data.objects["ACC_Cuffie_esempio"])
geo["giochi_mm"]["cuffie-portapenne"] = world_gap(cup, bpy.data.objects["ACC_Cuffie_esempio"])
geo["giochi_mm"]["freebuds-penne"] = min(world_gap(fbm, o) for o in bpy.data.objects if o.name.startswith("ACC_Penna"))
geo["giochi_mm"]["moduli-base"] = round(min(min(v.co.z for v in o.data.vertices) for o in (tcm, fbm)) - BASE_TOP, 3)
with open(os.path.join(ROOT, "dati", "geometria.json"), "w", encoding="utf-8") as f:
    json.dump(geo, f, indent=1, ensure_ascii=False)
print("DISTANZE", geo["giochi_mm"])

# accessori per la guida (riga "Accessori" nella legenda): una mesh per oggetto e materiale, col nome
# dell'oggetto e il pezzo ("Penne" raccoglie le cinque penne: si selezionano insieme o una per una),
# in coordinate di montaggio; li legge build_guide.py dalla voce "accessories" di guida_spec.json
PEN_NAMES = {"ACC_Penna_%d" % (k + 1): "Penna " + n for k, n in enumerate(("blu", "rossa", "verde", "gialla", "nera"))}  # colori di accessori.pens
ACC_NAMES = {"ACC_DualSense": "Controller DualSense", "ACC_Cuffie_esempio": "Cuffie",
             "RIF_Telecomando": "Telecomando", "RIF_FreeBuds3_custodia": "Custodia FreeBuds 3"}
acc_out = []
deps = bpy.context.evaluated_depsgraph_get()
for o in C_RIF.objects:
    me = o.evaluated_get(deps).to_mesh()
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.verts.ensure_lookup_table()
    for mi, m in enumerate(o.data.materials or [None]):
        faces = [f for f in bm.faces if f.material_index == mi]
        if not faces:
            continue
        idx = {}
        verts = []
        for f in faces:
            for v in f.verts:
                if v.index not in idx:
                    idx[v.index] = len(verts)
                    verts.append([round(c, 2) for c in o.matrix_world @ v.co])
        rgb = m.diffuse_color[:3] if m else (0.8, 0.8, 0.8)
        acc_out.append({"id": "%s_%d" % (o.name, mi),
                        "label": ACC_NAMES.get(o.name, PEN_NAMES.get(o.name, o.name)),
                        "piece": "Penne" if o.name.startswith("ACC_Penna") else ACC_NAMES.get(o.name, o.name),
                        "color": [round(255 * min(1.0, c ** (1 / 2.2))) for c in rgb],
                        "vertices": verts, "triangles": [[idx[v.index] for v in f.verts] for f in faces]})
    bm.free()
with open(os.path.join(ROOT, "dati", "accessori.json"), "w", encoding="utf-8") as f:
    json.dump(acc_out, f, separators=(",", ":"))
print("ACCESSORI", sum(len(a["triangles"]) for a in acc_out), "triangoli")

for path in (os.path.abspath(__file__), acc_path):
    txt = bpy.data.texts.new(os.path.basename(path))
    txt.from_string(open(path, encoding="utf-8").read())
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "blender", "Stand_Controller_PS5.blend"))
