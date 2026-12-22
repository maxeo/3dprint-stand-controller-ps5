"""Variante occhiali dello stand: culla per occhiali al posto del braccio del controller
e vano laterale regolabile con paratie.

Uso (dalla cartella del progetto):
    blender -b --factory-startup --python blender/costruisci_occhiali.py

Esegue prima costruisci.py (stessi pezzi, stesse misure: rigenera anche lo stand originale), poi
costruisce i pezzi della variante e scrive i loro STL, dati/geometria_occhiali.json,
dati/accessori_occhiali.json e blender/Stand_Occhiali.blend.
"""
import os

QUI = os.path.dirname(os.path.abspath(__file__))
_file = __file__
__file__ = os.path.join(QUI, "costruisci.py")
exec(compile(open(__file__, encoding="utf-8").read(), __file__, "exec"))
__file__ = _file

# --- misure: culla per occhiali -----------------------------------------
# faccia anteriore del montante dove c'era il braccio: due punti (X, Z) del profilo originale
FACE_A, FACE_B = (5.8, 173.0), (13.4, 203.1)
OC_Z = 175.0                             # quota del fondo della culla e della sua guida
OC_SLOT = 70.0                           # lunghezza del taglio della guida (esce in alto da sola)
OC_TONGUE = 40.0                         # lunghezza della lingua
OC_W = 110.0                             # larghezza della culla
OC_BACK, OC_LIP = 4.0, 3.0               # spessore di schienale e labbro
OC_DEPTH = 46.0                          # vano: spessore massimo degli occhiali piegati
OC_FLOOR, OC_SLOPE = 3.0, 8.0            # fondo e sua pendenza verso lo schienale, oltre a quella del montante
OC_H, OC_LIP_H = 45.0, 22.0              # altezza di schienale e labbro
NOSE_H, NOSE_B, NOSE_T = 12.0, 10.0, 4.0 # rilievo per il naso: altezza, semilarghezza alla base e in cima

# --- misure: base ---
BO_R = 120.0                             # raggio di partenza (Ø240); nella guida il diametro è libero

# --- misure: portapenne largo, tenuto da una vite separata -----
PL_X = -74.0                             # asse: 10,5 mm più avanti dell'originale, così il portapenne può allargarsi
PL_R, PL_BOTTE = 32.0, 1.2               # raggio di partenza a metà altezza (nella guida è libero), quanto stringe alle estremità
PL_MIN, PL_FISSO, PL_MAX = 56, 70, 100   # sotto non ci sta la testa della vite; fino a PL_FISSO l'asse è PL_X, oltre avanza di metà dell'aumento
PL_SCORRE = (-51.0, -37.0)               # la base davanti alla prima quota scorre tutta insieme, dietro la seconda è ferma
PL_BORDO, PL_FONDO = 2.0, 4.6            # spessore del bordino e del fondo (la testa della vite resta a filo)
PV_TESTA, PV_GIOCO = 23.5, 0.3           # raggio della testa; aria sopra il bordino: il portapenne gira

# --- misure: vano regolabile --------------------------------------------
VR_W, VR_T, VR_H = 82.0, 38.0, 40.0      # vano interno: larghezza, spessore, altezza
VR_TILT = 20.0                           # inclinazione verso l'esterno: gli oggetti alti escono di lato agli occhiali
VR_SIDE, VR_WALL, VR_FLOOR = 4.0, 3.2, 2.0
PA_T, PA_GAP = 2.4, 0.2                  # spessore delle paratie, gioco per lato nelle scanalature
GR_SIDE, GR_FACE = 1.8, 1.6              # profondità delle scanalature sui fianchi e sulle pareti lunghe
SP_CLEAR = [8.0 + 5 * k for k in range(6)]           # spessori utili con la paratia lunga
LA_X = [6.0 * k for k in range(-6, 7)]   # posizioni delle paratie corte
LA_H = 20.0                              # altezza delle paratie corte
END_GAP = 0.35                           # gioco alle estremità delle paratie
# porta-telecomandi per tre: tasche su misura in una forma continua.
# Misure col calibro sulle foto in originale/telecomandi; lunghezze dal metro (circa)
TELE = {"Sky": (49.0, 27.5, 185.0), "Fire TV": (38.0, 18.1, 142.0), "Telecomando": (TC_W, TC_T, TC_L)}
TT_GAP, TT_WALL, TT_DIV = 2.5, 2.6, 2.4  # gioco totale di ogni tasca, pareti, divisorio fra i due davanti
TT_TILT, TT_SHIFT = 20.0, -8.0           # inclinato verso l'esterno e spostato in avanti, lontano dalle cuffie
TT_UP = 22.0                             # i due dietro sono rialzati: spuntano ai lati e sopra Sky
TT_H1, TT_H2 = 36.0, 45.0                # profondità delle tasche dietro e davanti
TT_LAP = 0.4                             # la tasca di Sky entra di poco nella parete dei due dietro: niente facce complanari
TT_SCOOP = 13.0                          # quanto scende il bordo davanti, per il pollice
TT_VOX = 0.6                             # passo della griglia della forma continua
TT_FONDO = 6.0                           # fondo dei moduli morbidi: lascia posto alla curva verso la base
TT_PIEDE, TT_PANCIA, TT_ORLO = 26.0, 2.2, 0.7   # raggio con cui rientrano in basso, bombatura a metà, parete in più per il bordo tondo

# attacco frontale: piede tenuto dalla stessa vite, colonnina con la guida dei fianchi rivolta in avanti
AF_X, AF_DIETRO, AF_GIOCO = -50.3, -37.38, 0.3      # faccia della guida, faccia del montante, aria fra i due (il retro piatto non lo lascia girare)
AF_BORDO, AF_PIEDE, AF_R = 2.6, 5.2, 28.0   # bordino più alto che nel portapenne: qui la vite stringe davvero
AF_LARGO, AF_ALTO = 24.0, 64.0           # mezza larghezza della colonnina, altezza sopra il piede
# portapenne da fianco: vano, profondità, raggio degli angoli, parete
PN_W, PN_D, PN_H, PN_R, PN_WALL = 58.0, 36.0, 80.0, 15.0, 2.4

C_VAR = coll("VARIANTE_OCCHIALI")


def matrix_axes(ax, ay, az, o):
    return Matrix.Translation(o) @ Matrix((ax, ay, az)).transposed().to_4x4()


# prismi estrusi lungo X o Y, da un profilo nel piano (y, z) o (x, z)
def prism_x(poly, x0, x1, name):
    o = prism(poly, x0, x1, name, C_VAR)
    o.data.transform(Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1))))
    return o


def prism_y(poly, y0, y1, name):
    o = prism(poly, -y1, -y0, name, C_VAR)
    o.data.transform(Matrix.Rotation(math.radians(90), 4, 'X'))
    return o


def fillet(pts, n=6):
    """Poligono con gli angoli raccordati: pts = [(x, y, raggio)]."""
    out = []
    for i, (x, y, r) in enumerate(pts):
        if r == 0:
            out.append((x, y)); continue
        p = Vector((x, y))
        a = (Vector(pts[i - 1][:2]) - p).normalized()
        b = (Vector(pts[(i + 1) % len(pts)][:2]) - p).normalized()
        half = math.acos(max(-1, min(1, a.dot(b)))) / 2
        c = p + (a + b).normalized() * (r / math.sin(half))
        p0, p1 = p + a * (r / math.tan(half)), p + b * (r / math.tan(half))
        a0 = math.atan2(p0.y - c.y, p0.x - c.x)
        d = (math.atan2(p1.y - c.y, p1.x - c.x) - a0 + math.pi) % (2 * math.pi) - math.pi
        out += [(c.x + r * math.cos(a0 + d * k / n), c.y + r * math.sin(a0 + d * k / n)) for k in range(n + 1)]
    return out


def clean(o):
    """Fonde i punti coincidenti e triangola qui, non nell'export."""
    b = bmesh.new(); b.from_mesh(o.data)
    bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-4)
    bmesh.ops.dissolve_limit(b, angle_limit=0.0005, verts=b.verts, edges=b.edges)
    bmesh.ops.triangulate(b, faces=b.faces, quad_method='BEAUTY', ngon_method='BEAUTY')
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    b.to_mesh(o.data); b.free()


# --- P02 variante: montante senza braccio, con guida frontale --------------
# riferimento della faccia: x laterale, y verso il montante, z lungo la faccia; origine sul fondo della guida
fz = Vector((FACE_B[0] - FACE_A[0], 0, FACE_B[1] - FACE_A[1])).normalized()
fy = Vector((fz.z, 0, -fz.x))
org = Vector((FACE_A[0] + fz.x / fz.z * (OC_Z - FACE_A[1]), 0, OC_Z))
FACE_M = matrix_axes(Vector((0, -1, 0)), fy, fz, org)

supo = sup.copy(); supo.data = sup.data.copy()
supo.name = supo.data.name = "P02_Sostegno_Occhiali"
C_VAR.objects.link(supo)
v0 = (FACE_A[1] - OC_Z) / fz.z
taglio = prism_x([(-60, v0), (0, v0), (0, 60), (-60, 60)], -40, 40, "taglio_braccio_alto")
taglio.data.transform(FACE_M)
boolean(supo, taglio, 'DIFFERENCE')


def front_dovetail(gap, out):
    a, b = DT_W / 2 - gap, DT_W / 2 + DT_D * math.tan(math.radians(30)) - gap
    d = DT_D - gap
    b = a + d * math.tan(math.radians(30))
    return [(-a, -out), (a, -out), (a, 0), (b, d), (-b, d), (-a, 0)]


guida = prism(front_dovetail(0, 1.0), 0, OC_SLOT, "guida_frontale", C_VAR)
guida.data.transform(FACE_M)
boolean(supo, guida, 'DIFFERENCE')

# --- P01 variante: stessa base, allargata con un anello (raccordo R2 in alto come l'originale) --
# la madrevite è la stessa, ma sull'asse del portapenne largo
baso = base.copy(); baso.data = base_piena
baso.name = baso.data.name = "P01_Base_Occhiali"
C_VAR.objects.link(baso)
NC = 180
ang = lambda v: math.atan2(v.co.y, v.co.x) % (2 * math.pi)
def cerniera(bm, a_, b_):
    """Triangoli fra due giri di punti ordinati per angolo, anche con numeri di punti diversi."""
    i = j = 0
    na, nb = len(a_), len(b_)
    fa = lambda k: ang(a_[k % na]) + 2 * math.pi * (k // na)
    fb = lambda k: ang(b_[k % nb]) + 2 * math.pi * (k // nb)
    while i < na or j < nb:
        if j >= nb or (i < na and fa(i + 1) <= fb(j + 1)):
            bm.faces.new((a_[i % na], b_[j % nb], a_[(i + 1) % na])); i += 1
        else:
            bm.faces.new((a_[i % na], b_[j % nb], b_[(j + 1) % nb])); j += 1
def bordo(o, rc, profilo):
    """Toglie la parete cilindrica di raggio rc e salda una corona pulita con il profilo [(r, z)] dall'alto in basso."""
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if abs(f.normal.z) < 0.1 and all(v.co.xy.length > rc - 0.1 for v in f.verts)], context='FACES')
    giro = lambda z: sorted((v for v in bm.verts if v.co.xy.length > rc - 0.1 and abs(v.co.z - z) < 1e-3), key=ang)
    giri = [giro(BASE_TOP)]
    sotto = giro(0.0)
    for rr, zz in profilo:
        giri.append([bm.verts.new((rr * math.cos(2 * math.pi * k / NC), rr * math.sin(2 * math.pi * k / NC), zz)) for k in range(NC)])
    giri.append(sotto)
    for a_, b_ in zip(giri, giri[1:]):
        cerniera(bm, a_, b_)
    bmesh.ops.triangulate(bm, faces=bm.faces, quad_method='BEAUTY', ngon_method='BEAUTY')
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(o.data); bm.free()
def piani(o):                            # via i punti interni ai piani: i tagli devono trovare facce intere
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.dissolve_limit(bm, angle_limit=0.0005, verts=bm.verts, edges=bm.edges)
    bm.to_mesh(o.data); bm.free()
piani(baso)
boolean(baso, radial_solid(lambda t, z: 88.0, -1.0, BASE_TOP + 1.0, 0, 0, "disco", C_VAR, seg=NC, dz=20), 'INTERSECT')
RC = 97.0                                # la madrevite arriva a 95,3 mm dal centro: fino a qui la base non cambia mai
bordo(baso, 88.0, [(RC, BASE_TOP), (RC, 0.0)])
piani(baso)
boolean(baso, radial_solid(female_r, BASE_TOP - TH_RECESS, BASE_TOP + 1.0, PL_X, 0, "madrevite", C_VAR), 'DIFFERENCE')
# tagli ai confini della zona che si allunga: ogni triangolo sta in una zona sola e non si rovescia mai
bm = bmesh.new(); bm.from_mesh(baso.data)
for x_ in PL_SCORRE:
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-5, plane_co=(x_, 0, 0), plane_no=(1, 0, 0))
bm.to_mesh(baso.data); bm.free()
# il bordo è una corona a parte: la guida la allarga per fare la base di ogni diametro
bordo(baso, RC, [(BO_R - 2 + 2 * math.sin(math.radians(a_)), BASE_TOP - 2 + 2 * math.cos(math.radians(a_))) for a_ in range(0, 91, 15)] + [(BO_R, 0.0)])
def salva_mesh(o, nome):
    b = bmesh.new(); b.from_mesh(o.data)
    bmesh.ops.triangulate(b, faces=b.faces); b.verts.index_update()
    with open(os.path.join(ROOT, "dati", nome), "w", encoding="utf-8") as f:
        json.dump({"mesh": {"vertices": [[round(c_, 5) for c_ in v.co] for v in b.verts], "triangles": [[v.index for v in f_.verts] for f_ in b.faces]}}, f, separators=(",", ":"))
    b.free()
salva_mesh(baso, "base_libera.json")

# --- P06 culla per occhiali (nel riferimento della faccia = posa di stampa) --
yb = -DT_GAP - OC_BACK                   # faccia dello schienale
yf = yb - OC_DEPTH                       # faccia interna del labbro
rise = OC_DEPTH * math.tan(math.radians(OC_SLOPE))
prof = fillet([(-DT_GAP, 0, 0), (-DT_GAP, OC_H, 1.9), (yb, OC_H, 1.9), (yb, OC_FLOOR, 5), (yf, OC_FLOOR + rise, 5),
               (yf, OC_LIP_H, 1.4), (yf - OC_LIP, OC_LIP_H, 1.4), (yf - OC_LIP, 0, 0)])
cul = prism_x(prof, -OC_W / 2, OC_W / 2, "P06_Portaocchiali")
# rilievo per il naso, parallelo al fondo
bm = bmesh.new()
sez = fillet([(-NOSE_B, -1.5, 0), (NOSE_B, -1.5, 0), (NOSE_T, NOSE_H, 3.0), (-NOSE_T, NOSE_H, 3.0)])
ends = [[bm.verts.new((x, y, zf_ + z)) for x, z in sez] for y, zf_ in ((yb + 1.0, OC_FLOOR), (yf - 1.0, OC_FLOOR + rise))]
bm.faces.new(ends[0]); bm.faces.new(ends[1][::-1])
for i in range(len(sez)):
    j = (i + 1) % len(sez)
    bm.faces.new((ends[0][i], ends[0][j], ends[1][j], ends[1][i]))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
boolean(cul, obj_from_bm(bm, "naso", C_VAR), 'UNION')
# angoli tondi in pianta (davanti) e in cima allo schienale
W2 = OC_W / 2
boolean(cul, prism(fillet([(-W2 , 1, 0), (-W2, yf - OC_LIP, 9), (W2, yf - OC_LIP, 9), (W2, 1, 0)]),
                   -1, OC_H + 1, "pianta", C_VAR), 'INTERSECT')
boolean(cul, prism_y(fillet([(-W2, -1, 0), (W2, -1, 0), (W2, OC_H, 14), (-W2, OC_H, 14)]),
                     yf - 10, 5, "fronte"), 'INTERSECT')
boolean(cul, prism(front_dovetail(DT_GAP, DT_GAP + 0.5), 0, OC_TONGUE, "lingua", C_VAR), 'UNION')

# --- P07 vano regolabile (disegnato sul fianco +Y) ----
g, h = PA_T / 2 + PA_GAP, VR_W / 2
la_x = sorted(LA_X)

def vano(name, depth, clears, tilt, shift):
    """Vano inclinato con le scanalature; restituisce il pezzo e la matrice del suo interno
    (x larghezza, y spessore dal montante verso fuori, z altezza)."""
    rot = Matrix.Rotation(math.radians(-tilt), 4, 'X')
    near = rot @ Vector((0, -VR_WALL, -VR_FLOOR))
    far = rot @ Vector((0, depth + VR_WALL, -VR_FLOOR))
    M = Matrix.Translation((DT_X + shift, plate_y1 - 0.5 - near.y, BASE_TOP - far.z)) @ rot
    xo = h + VR_SIDE
    top_in = (M @ Vector((0, -VR_WALL, VR_H))).z
    pts = box_pts(DT_X + shift - xo, DT_X + shift + xo, plate_y0, plate_y1, BASE_TOP, top_in - 6)
    pts += [M @ p for p in box_pts(-xo, xo, -VR_WALL, depth + VR_WALL, -VR_FLOOR, VR_H)]
    bm = bmesh.new()
    for p in pts:
        bm.verts.new(p)
    bmesh.ops.convex_hull(bm, input=bm.verts)
    bmesh.ops.dissolve_limit(bm, angle_limit=0.001, verts=bm.verts, edges=bm.edges)
    v = obj_from_bm(bm, name, C_VAR)
    bev = v.modifiers.new("arrotonda", 'BEVEL'); bev.width = 1.0; bev.segments = 3
    bev.limit_method = 'ANGLE'; bev.angle_limit = math.radians(30)
    bpy.context.view_layer.objects.active = v
    bpy.ops.object.modifier_apply(modifier=bev.name)
    # cavità con tutte le scanalature in un solo profilo (x, y)
    sp_y = [c + PA_T / 2 for c in clears]    # centro della paratia lunga
    prof = [(-h, 0)]
    for x in la_x:
        prof += [(x - g, 0), (x - g, -GR_FACE), (x + g, -GR_FACE), (x + g, 0)]
    prof += [(h, 0)]
    for y in sp_y:
        prof += [(h, y - g), (h + GR_SIDE, y - g), (h + GR_SIDE, y + g), (h, y + g)]
    prof += [(h, depth)]
    for x in reversed(la_x):
        prof += [(x + g, depth), (x + g, depth + GR_FACE), (x - g, depth + GR_FACE), (x - g, depth)]
    prof += [(-h, depth)]
    for y in reversed(sp_y):
        prof += [(-h, y + g), (-h - GR_SIDE, y + g), (-h - GR_SIDE, y - g), (-h, y - g)]
    cav = prism(prof, 0, VR_H + 30, "cavita", C_VAR)
    cav.data.transform(M)
    boolean(v, cav, 'DIFFERENCE')
    # scasso nella parete esterna, per prendere l'oggetto con due dita
    sc_z = LA_H + 2
    sca = prism_y([(-20, sc_z), (20, sc_z), (20 + VR_H + 5 - sc_z, VR_H + 5), (-20 - VR_H - 5 + sc_z, VR_H + 5)],
                  depth - 1.0, depth + 20, "scasso")
    sca.data.transform(M)
    boolean(v, sca, 'DIFFERENCE')
    # sotto la lingua uno smusso a 45°: in stampa non parte a sbalzo
    lin = tongue(top_in - 8)
    zl, yl = DT_Z0 + DT_LIFT, SIDE_Y - DT_D
    boolean(lin, prism_x([(yl - 1, zl - 1), (plate_y0 + 1, zl - 1), (yl - 1, zl + plate_y0 - yl + 1)], DT_X - 20, DT_X + 20,
                         "smusso_lingua"), 'DIFFERENCE')
    boolean(v, lin, 'UNION')
    return v, M

van, VR_M = vano("P07_Vano_Regolabile", VR_T, SP_CLEAR, VR_TILT, 0.0)
# --- P10 porta-telecomandi per tre (fianco +Y; per -Y si specchia) ----
def tasca(k):
    return TELE[k][0] + TT_GAP, TELE[k][1] + TT_GAP
(w1, d1), (w2, d2), (w3, d3) = tasca("Sky"), tasca("Fire TV"), tasca("Telecomando")
db = max(d2, d3)                         # i due dietro sono a filo della parete verso Sky
yo = db + TT_WALL - TT_LAP + d1                   # faccia interna della parete esterna
ALTO = TT_UP + TT_H1
# tasche: x0, x1, y0, y1, fondo, bocca
POSTI = {"Sky": (-w1 / 2, w1 / 2, yo - d1, yo, 0.0, TT_H2), "Fire TV": (-TT_DIV / 2 - w2, -TT_DIV / 2, db - d2, db, TT_UP, ALTO),
         "Telecomando": (TT_DIV / 2, TT_DIV / 2 + w3, db - d3, db, TT_UP, ALTO)}
rot = Matrix.Rotation(math.radians(-TT_TILT), 4, 'X')
near = rot @ Vector((0, -TT_WALL, -TT_FONDO))
far = rot @ Vector((0, yo + TT_WALL, -TT_FONDO))
VT_M = Matrix.Translation((DT_X + TT_SHIFT, plate_y1 - 0.5 - near.y, BASE_TOP - far.z)) @ rot

def unisci(tool, op, o=None):
    """Booleana col solutore MANIFOLD: con tante facce inclinate EXACT lascia spigoli aperti o tasche piene."""
    o = o or tre
    v0 = info(o)["volume_mm3"]
    m = o.modifiers.new("b", 'BOOLEAN')
    m.operation, m.object, m.solver = op, tool, 'MANIFOLD'
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.modifier_apply(modifier=m.name)
    bpy.data.objects.remove(tool)
    i_ = info(o)
    assert i_["non_manifold_edges"] == 0, (op, i_)
    assert (i_["volume_mm3"] - v0) * (1 if op == 'UNION' else -1) > 0, (op, o.name, v0, i_)

b1 = w1 / 2 + TT_WALL + 0.4              # mezza larghezza davanti (Sky)
b2 = max(w2, w3) + TT_DIV / 2 + TT_WALL + 1.0      # e dietro
top_in = (VT_M @ Vector((0, -TT_WALL, ALTO))).z
# forma continua: campo di distanza (numpy) con unioni e bordi raccordati, poi superficie con OpenVDB
import numpy as np, openvdb
def smin(a, b, k):                       # unione con raccordo concavo
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)
def rmax(a, b, r):                       # intersezione con lo spigolo tondo
    return np.minimum(-r, np.maximum(a, b)) + np.hypot(np.maximum(a + r, 0), np.maximum(b + r, 0))
def ret(x, y, x0, x1, y0, y1, r):        # rettangolo tondo in pianta
    qx, qy = abs(x - (x0 + x1) / 2) - (x1 - x0) / 2 + r, abs(y - (y0 + y1) / 2) - (y1 - y0) / 2 + r
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r
def liscio(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)
def forma(name, M_, mx, my, mz, sagoma, bocca, tasche, cx, mezzo_collo):
    """Corpo continuo: sagoma(x, y) in pianta, bocca(x, y) quota del bordo, tasche [(x0, x1, y0, y1, fondo, raggio)], collo piatto verso il montante."""
    lo, n_ = (-mx - 4, -32.0, -34.0), [int(v_ / TT_VOX) for v_ in (2 * mx + 8, 32 + my + 4, 34 + mz + 4)]
    x, y, z = np.meshgrid(*[lo[i] + TT_VOX * np.arange(n_[i], dtype=np.float32) for i in range(3)], indexing="ij", sparse=True)
    pianta, orlo = sagoma(x, y), bocca(x, y)
    gx, gy = np.gradient(np.broadcast_to(orlo, (n_[0], n_[1], 1)), TT_VOX, axis=(0, 1))
    # collo verso il montante, in coordinate dello stand
    m = np.array(M_)
    X, Y, Z = [m[i, 0] * x + m[i, 1] * y + m[i, 2] * z + m[i, 3] for i in range(3)]
    # fianchi appena bombati che si richiudono verso la bocca; in basso rientrano con una curva ampia. La curva è già inclinata
    # dove tocca la base (0,45 r sotto il piano), così in stampa non parte a sbalzo
    corpo = pianta - TT_ORLO - TT_PANCIA * np.sin(np.pi * np.clip(z / orlo, 0, 1)) ** 2
    corpo = rmax(corpo, BASE_TOP - 0.45 * TT_PIEDE - Z, TT_PIEDE)
    c = rmax(corpo, (z - orlo) / np.sqrt(1 + gx * gx + gy * gy), 2.0)
    collo = rmax(rmax(abs(X - cx) - mezzo_collo, Y - plate_y0 - 22, 8), Z - top_in + 18, 9)
    collo = rmax(collo, BASE_TOP - 0.45 * 12 - Z, 12)
    c = smin(c, collo, 12)
    c = rmax(c, plate_y0 - 1.5 - Y, 5)       # spigolo morbido anche contro il montante
    for x0, x1, y0, y1, zf_, r_ in tasche:
        c = rmax(c, -np.maximum(np.maximum(ret(x, y, x0, x1, y0, y1, r_), zf_ - z), corpo + 2.0), 1.3)   # almeno 2 mm di parete anche nella curva
    g_ = openvdb.FloatGrid(4.0)
    g_.copyFromArray(np.clip(c, -4, 4).astype(np.float32))
    pt, _, qd = g_.convertToPolygons(isovalue=0.0, adaptivity=0.0)
    me = bpy.data.meshes.new(name)
    me.from_pydata((np.asarray(pt) * TT_VOX + np.array(lo)).tolist(), [], np.asarray(qd).tolist())
    b = bmesh.new(); b.from_mesh(me)
    b.transform(M_)
    bmesh.ops.triangulate(b, faces=b.faces)
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    b.to_mesh(me); b.free()
    o = bpy.data.objects.new(me.name, me); C_VAR.objects.link(o)
    d_ = o.modifiers.new("d", 'DECIMATE'); d_.ratio = min(1.0, 30000 / len(me.polygons))
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.modifier_apply(modifier="d")
    unisci(box(-150, 150, -60, plate_y0, -80, 150, "nel_montante", C_VAR), 'DIFFERENCE', o)
    unisci(box(-150, 150, -60, 200, -80, BASE_TOP, "sotto", C_VAR), 'DIFFERENCE', o)
    return o
# il bordo scende a onda dai due dietro a Sky, e davanti ancora per il pollice
tre = forma("P10_Porta_Tre_Telecomandi", VT_M, b2, yo + TT_WALL, ALTO,
            lambda x, y: smin(ret(x, y, -b2, b2, -TT_WALL, db + TT_WALL, 10), ret(x, y, -b1, b1, db - 8, yo + TT_WALL, 11), 16),
            lambda x, y: ALTO - (ALTO - TT_H2) * liscio((y - db - 1) / 18) - TT_SCOOP * np.where(abs(x) < 23, np.cos(np.pi * x / 46) ** 2, 0) * liscio((y - yo + 9) / 8),
            [(*p_[:5], 4.3) for p_ in POSTI.values()], DT_X + TT_SHIFT, 34)

def trafori(u0, u1, v0, v1, punto, seed):
    """Celle di Voronoi del portapenne in un riquadro di parete: tiene solo quelle intere. punto(u, v, t) è nel riferimento inclinato."""
    b, k = bmesh.new(), 0
    for poly in voronoi_holes(160.0, v0, v1, PP_CELL, PP_STRUT, seed=seed):
        us = [u - 80 for u, v in poly]
        if min(us) < u0 or max(us) > u1:
            continue
        a_ = [b.verts.new(VT_M @ punto(u, v, 0)) for u, (_, v) in zip(us, poly)]
        c_ = [b.verts.new(VT_M @ punto(u, v, 1)) for u, (_, v) in zip(us, poly)]
        b.faces.new(a_[::-1]); b.faces.new(c_)
        for i in range(len(a_)):
            j = (i + 1) % len(a_)
            b.faces.new((a_[i], a_[j], c_[j], c_[i]))
        k += 1
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    unisci(obj_from_bm(b, "trafori", C_VAR), 'DIFFERENCE', tref)
    return k
def lingua():
    lin = tongue(top_in - 26)
    zl, yl = DT_Z0 + DT_LIFT, SIDE_Y - DT_D
    boolean(lin, prism_x([(yl - 1, zl - 1), (plate_y0 + 1, zl - 1), (yl - 1, zl + plate_y0 - yl + 1)], DT_X - 20, DT_X + 20, "smusso_lingua"), 'DIFFERENCE')
    return lin
unisci(lingua(), 'UNION')
def doppio(o, name):
    c = o.copy(); c.data = o.data.copy(); c.name = c.data.name = name; C_VAR.objects.link(c)
    return c
# di base è liscio; la versione coi fori è un file a parte, che la guida scambia con un interruttore
tref = doppio(tre, "P10_Porta_Tre_Telecomandi_Traforato")
n_fori = 0
n_fori += trafori(-23, 23, 3.0, TT_H2 - TT_SCOOP - 0.5, lambda u, v, t: Vector((u, yo - 2 + t * (TT_WALL + 7), v)), 3)      # fronte
for s_, seed in ((-1, 11), (1, 12)):     # fianchi di Sky
    n_fori += trafori(-5.0, 12.0, 5.0, TT_H2 - 4, lambda u, v, t: Vector((s_ * (w1 / 2 - 2 + t * 17), yo - d1 / 2 + u, v)), seed)
print("TRAFORI", n_fori)

# --- P12 portapenne da fianco: stessa forma morbida, una tasca sola, simmetrico (va su tutti e due i lati) ---
near = rot @ Vector((0, -PN_WALL, -TT_FONDO)); far = rot @ Vector((0, PN_D + PN_WALL, -TT_FONDO))
PN_M = Matrix.Translation((DT_X, plate_y1 - 0.5 - near.y, BASE_TOP - far.z)) @ rot
pw = PN_W / 2
pen = forma("P12_Portapenne_Fianco", PN_M, pw + PN_WALL, PN_D + PN_WALL, PN_H + 4,
            lambda x, y: ret(x, y, -pw - PN_WALL, pw + PN_WALL, -PN_WALL, PN_D + PN_WALL, PN_R + PN_WALL),
            lambda x, y: PN_H - 8 * liscio(y / PN_D) + 0 * x, [(-pw, pw, 0, PN_D, 0.0, PN_R)], DT_X, 24)
unisci(lingua(), 'UNION', pen)
penl = doppio(pen, "P12_Portapenne_Fianco_Liscio")
giro_p = rounded_rect(-pw, pw, 0, PN_D, PN_R, 16)
gl = [0.0]
for a_, b_ in zip(giro_p, giro_p[1:] + giro_p[:1]):
    gl.append(gl[-1] + math.dist(a_, b_))
def sul_giro(u, d_):                     # punto della parete a distanza u lungo il contorno, d_ mm in fuori
    u %= gl[-1]
    i = max(k for k in range(len(giro_p)) if gl[k] <= u)
    a_, b_ = Vector(giro_p[i]), Vector(giro_p[(i + 1) % len(giro_p)])
    p_ = a_.lerp(b_, (u - gl[i]) / (gl[i + 1] - gl[i]))
    c_ = Vector((min(max(p_.x, -pw + PN_R), pw - PN_R), min(max(p_.y, PN_R), PN_D - PN_R)))      # centro dell'angolo: direzione continua
    return p_ + (p_ - c_).normalized() * d_
bm = bmesh.new()
for poly in voronoi_holes(gl[-1], 7.0, PN_H - 14, PP_CELL * 1.1, PP_STRUT, seed=9):
    if min(sul_giro(u, 0).y for u, v in poly) < 12:      # dietro c'è il collo pieno
        continue
    giri = [[bm.verts.new(PN_M @ sul_giro(u, d_).to_3d() + PN_M.to_3x3() @ Vector((0, 0, v))) for u, v in poly] for d_ in (-2.0, PN_WALL + 4.5)]
    bm.faces.new(giri[0][::-1]); bm.faces.new(giri[1])
    for i in range(len(poly)):
        j = (i + 1) % len(poly)
        bm.faces.new((giri[0][i], giri[0][j], giri[1][j], giri[1][i]))
bmesh.ops.triangulate(bm, faces=bm.faces)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
unisci(obj_from_bm(bm, "fori_fianco", C_VAR), 'DIFFERENCE', pen)

# --- P03 portapenne largo e P11 vite ----
# il fondo ha un foro con un bordino; la vite entra dall'alto, lo attraversa e si avvita nella base
def pl_r(zr):
    return PL_R - PL_BOTTE + PL_BOTTE * math.sin(math.pi * min(max(zr, 0), PP_H) / PP_H)
fo, cb = TH_R + 0.4, PV_TESTA + 0.4      # foro nel bordino e sede della testa
prof = [(pl_r(0) - 0.5, 0), (pl_r(0.5), 0.5)] + [(pl_r(k), k) for k in range(2, int(PP_H) - 1, 2)]
prof += [(pl_r(PP_H - 1), PP_H - 1), (pl_r(PP_H) - 1, PP_H), (pl_r(PP_H) - PP_RIM + 0.5, PP_H), (pl_r(PP_H) - PP_RIM, PP_H - 0.5), (pl_r(PP_H - 3) - PP_RIM, PP_H - 3)]
prof += [(pl_r(k) - PP_WALL, k) for k in range(int(PP_H) - 5, 6, -2)] + [(pl_r(5.1) - PP_WALL, 5.1), (pl_r(4.6) - PP_WALL - 0.5, PL_FONDO)]
prof += [(cb, PL_FONDO), (cb, PL_BORDO), (fo, PL_BORDO), (fo, 0.4), (fo + 0.4, 0)]
largo = lathe([(r_, z0 + z_) for r_, z_ in prof], PL_X, 0, "P03_Portapenne_Largo", C_VAR, seg=144)
largol = doppio(largo, "P03_Portapenne_Largo_Liscio")
bm = bmesh.new()
rm = PL_R - PL_BOTTE / 2
for poly in voronoi_holes(2 * math.pi * rm, 15.5, 83.5, PP_CELL * 1.1, PP_STRUT, seed=5):
    giri = [[bm.verts.new((PL_X + (pl_r(v) + d_) * math.cos(u / rm), (pl_r(v) + d_) * math.sin(u / rm), z0 + v)) for u, v in poly] for d_ in (-PP_WALL - 1.5, 1.5)]
    bm.faces.new(giri[0][::-1]); bm.faces.new(giri[1])
    for i in range(len(poly)):
        j = (i + 1) % len(poly)
        bm.faces.new((giri[0][i], giri[0][j], giri[1][j], giri[1][i]))
bmesh.ops.triangulate(bm, faces=bm.faces)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
unisci(obj_from_bm(bm, "fori_largo", C_VAR), 'DIFFERENCE', largo)
# la vite si ferma sul fondo della madrevite, non sul bordino: stretta la vite, il portapenne gira ancora
zv, zt0 = BASE_TOP - TH_RECESS, BASE_TOP + PL_BORDO + PV_GIOCO
zt1 = BASE_TOP + PL_FONDO - 0.1
def vite_r(t, z):
    return min(thread_r(t, z, TH_R, BASE_TOP), TH_R - TH_H + (z - zv) + 0.2) if z < BASE_TOP else TH_R
vite = lathe([(0, zt0), (PV_TESTA - 0.3, zt0), (PV_TESTA, zt0 + 0.3), (PV_TESTA, zt1 - 0.5), (PV_TESTA - 0.5, zt1), (0, zt1)], PL_X, 0, "P11_Vite_Portapenne", C_VAR, seg=144)
unisci(radial_solid(vite_r, zv, zt0 + 0.4, PL_X, 0, "gambo", C_VAR), 'UNION', vite)
unisci(box(PL_X - 17, PL_X + 17, -1.8, 1.8, zt1 - 3.5, zt1 + 1, "taglio", C_VAR), 'DIFFERENCE', vite)

# --- P13 attacco frontale ---
zp = BASE_TOP + AF_PIEDE
att = radial_solid(lambda t, z: AF_R - max(0, z - zp + 0.6), BASE_TOP, zp, PL_X, 0, "P13_Attacco_Frontale", C_VAR, dz=0.6)
xr = AF_DIETRO - AF_GIOCO
unisci(prism(fillet([(PL_X, -AF_LARGO, 0), (xr, -AF_LARGO, 3), (xr, AF_LARGO, 3), (PL_X, AF_LARGO, 0)]), BASE_TOP, zp - 0.01, "piede", C_VAR), 'UNION', att)
unisci(lathe([(0, BASE_TOP - 1), (fo, BASE_TOP - 1), (fo, BASE_TOP + AF_BORDO), (cb, BASE_TOP + AF_BORDO), (cb, zp + 1), (0, zp + 1)], PL_X, 0, "foro", C_VAR, seg=144), 'DIFFERENCE', att)
col_ = prism(fillet([(AF_X, -AF_LARGO, 1), (xr, -AF_LARGO, 3), (xr, AF_LARGO, 3), (AF_X, AF_LARGO, 1)]), BASE_TOP + 1, zp + AF_ALTO, "colonnina", C_VAR)
unisci(prism_x(fillet([(-AF_LARGO - 1, 0, 0), (AF_LARGO + 1, 0, 0), (AF_LARGO + 1, zp + AF_ALTO - 0.5, 14), (-AF_LARGO - 1, zp + AF_ALTO - 0.5, 14)], 12), -80, 0, "cima"), 'INTERSECT', col_)
unisci(col_, 'UNION', att)
AF_M = Matrix.Translation((AF_X, 0, zp)) @ Matrix.Rotation(math.pi / 2, 4, 'Z') @ Matrix.Translation((-DT_X, -SIDE_Y, -BASE_TOP))      # dal fianco +Y al davanti
gu = prism(dovetail(DT_X, DT_D, DT_W / 2, 1), DT_Z0, BASE_TOP + AF_ALTO + 5, "guida", C_VAR)
gu.data.transform(AF_M)
unisci(gu, 'DIFFERENCE', att)

# --- P08 paratia lunga (spessore) e P09 paratia corta (larghezza), sdraiate --
# la lunga scavalca le corte: un pettine di tagli dal basso, in tutte le loro posizioni
a = h + GR_SIDE - END_GAP
s2, sh = PA_T / 2 + 0.25, LA_H + 1.0
prof = [(-a, 0)]
for x in la_x:
    prof += [(x - s2, 0), (x - s2, sh), (x + s2, sh), (x + s2, 0)]
prof += [(a, 0), (a, VR_H), (18, VR_H), (12, VR_H + 5), (-12, VR_H + 5), (-18, VR_H), (-a, VR_H)]
par_s = prism(prof, 0, PA_T, "P08_Paratia_Spessore", C_VAR)
lc = VR_T + 2 * (GR_FACE - END_GAP)
par_l = prism(fillet([(0, 0, 0), (lc, 0, 0), (lc, LA_H, 1.5), (0, LA_H, 1.5)]), 0, PA_T, "P09_Paratia_Larghezza", C_VAR)
for o in (supo, cul, van, par_s, par_l, tre, tref, largo, largol, vite, pen, penl, att):
    clean(o)
def specchiato(o, name):
    c = doppio(o, name)
    c.data.transform(Matrix.Scale(-1, 4, (0, 1, 0)))
    c.data.flip_normals()
    return c
tred, trefd = specchiato(tre, "P10_Porta_Tre_Telecomandi_Destra"), specchiato(tref, "P10_Porta_Tre_Telecomandi_Destra_Traforato")

# --- pose di montaggio: da STL (posa di stampa) a coordinate dello stand ----
GIRO = Matrix.Translation((DT_X, 0, 0)) @ Matrix.Rotation(math.pi, 4, 'Z') @ Matrix.Translation((-DT_X, 0, 0))
def pose_s(M, clear):                    # paratia lunga in piedi, con "clear" mm fra lei e il montante
    return M @ Matrix.Translation((0, clear + PA_T, 0)) @ Matrix.Rotation(math.pi / 2, 4, 'X')
def pose_l(M, x, y0=-GR_FACE + END_GAP):     # paratia corta: lungo lo spessore, da y0
    return M @ matrix_axes(Vector((0, 1, 0)), Vector((0, 0, 1)), Vector((1, 0, 0)),
                              Vector((x - PA_T / 2, y0, 0)))
Z8 = Matrix.Translation((0, 0, BASE_TOP))
# tre telecomandi sul fianco +Y, custodia FreeBuds sul fianco -Y (23 × 63,6 mm, spostata in avanti)
FB_X = (-30.0, 36.0)
POSE = {"P01O": (baso, Matrix.Identity(4)), "P02O": (supo, HOLD_M), "P06": (cul, FACE_M),
        "P07": (van, GIRO), "P08B": (par_s, GIRO @ pose_s(VR_M, 23.0)),
        "P09A": (par_l, GIRO @ pose_l(VR_M, FB_X[0])), "P09B": (par_l, GIRO @ pose_l(VR_M, FB_X[1])),
        "P10": (tre, Matrix.Identity(4)), "P03": (largo, Matrix.Identity(4)), "P11": (vite, Matrix.Identity(4)), "P12": (pen, Matrix.Identity(4)), "P13": (att, Matrix.Identity(4))}

# STL nella posa di stampa
PRINT_V = {baso: Matrix.Identity(4), supo: HOLD_M.inverted(), cul: Matrix.Identity(4), van: Matrix.Identity(4),
           par_s: Matrix.Identity(4), par_l: Matrix.Identity(4), tre: Matrix.Identity(4), tred: Matrix.Identity(4),
           largo: Matrix.Translation((-PL_X, 0, 0)), largol: Matrix.Translation((-PL_X, 0, 0)),
           vite: Matrix.Rotation(math.pi, 4, 'X') @ Matrix.Translation((-PL_X, 0, 0)),      # testa sul piatto, filetto in su
           att: Matrix.Identity(4), pen: Matrix.Identity(4), penl: Matrix.Identity(4), tref: Matrix.Identity(4), trefd: Matrix.Identity(4)}
vgeo = {"stampa": {}, "pose": {}, "montaggio": {}, "giochi_mm": {}}
lift = {}
for o, m in PRINT_V.items():
    tmp = o.copy(); tmp.data = o.data.copy(); C_VAR.objects.link(tmp)
    tmp.data.transform(m)
    lift[o] = -min(v.co.z for v in tmp.data.vertices)
    tmp.data.transform(Matrix.Translation((0, 0, lift[o])))
    vgeo["stampa"][o.name + ".stl"] = info(tmp)
    bpy.ops.object.select_all(action='DESELECT')
    tmp.select_set(True); bpy.context.view_layer.objects.active = tmp
    bpy.ops.wm.stl_export(filepath=os.path.join(STL, o.name + ".stl"), export_selected_objects=True, apply_modifiers=True)
    bpy.data.objects.remove(tmp)

# copie montate
C_MON = coll("MONTAGGIO_OCCHIALI")
mon = {}
for key, (o, m) in POSE.items():
    c = o.copy(); c.data = o.data.copy(); c.name = "M_" + key; C_MON.objects.link(c)
    if o is not supo:                    # il montante è già in coordinate dello stand
        c.data.transform(m)
    c.data.materials.clear()
    c.data.materials.append(mat("MV_" + key, (0.15, 0.15, 0.16) if o in (supo, baso) else (0.75, 0.75, 0.72) if o in (cul, van, tre) else (0.85, 0.5, 0.15)))
    mon[key] = c
    from_stl = m @ (PRINT_V[o].inverted() if o in (largo, vite) else Matrix.Identity(4)) @ Matrix.Translation((0, 0, -lift[o]))
    vgeo["pose"][key] = {"file": o.name + ".stl", "matrice": [[round(x, 6) for x in r] for r in from_stl.to_3x3()],
                         "sposta": [round(x, 4) for x in from_stl.translation]}
    vgeo["montaggio"][key] = info(c)

# --- riferimenti: occhiali piegati, telecomando e custodia nei vani -----------
def glasses(name, w_lens=58.0, h_lens=44.0, dbl=16.0, hinge=74.0):
    """Occhiali piegati come nelle foto (calibro 56, ponte 16, aste 145; frontale 148 mm): x laterale, y 0 sul piano dei cerchi (aste verso +y), z 0 sotto i cerchi."""
    b = bmesh.new()
    side = Vector((0, 1, 0))
    cx = (w_lens + dbl) / 2
    for s in (-1, 1):
        ring = []
        for i in range(49):
            t = 2 * math.pi * i / 48
            ct_, st_ = math.cos(t), math.sin(t)
            ring.append(Vector((s * cx + (w_lens / 2) * math.copysign(abs(ct_) ** 0.6, ct_), 0,
                                h_lens / 2 + h_lens / 2 * math.copysign(abs(st_) ** 0.6, st_))))
        acc.sweep(b, ring, side, 2.0, 1.6, 0)
        # nasello del frontale e asta piegata, con il terminale curvo in basso
        acc.sweep(b, [Vector((s * (cx + w_lens / 2), 0, 31)), Vector((s * hinge, 1, 32)), Vector((s * hinge, 7, 32))],
                  Vector((0, 0, 1)), 3, 1.8, 0)
        yy = 9.0 if s > 0 else 15.0
        acc.sweep(b, [Vector((s * hinge, 6, 32)), Vector((s * (hinge - 5), yy, 32)), Vector((-s * 28, yy + 1, 31)),
                      Vector((-s * 48, yy + 2, 24)), Vector((-s * 62, yy + 2, 10))], Vector((0, 0, 1)), 2.6, 1.5, 0)
    acc.sweep(b, [Vector((-dbl / 2, 0, 27)), Vector((0, -1, 30)), Vector((dbl / 2, 0, 27))], side, 2.2, 1.6, 0)
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    return acc.add_object(name, b, [acc.material("M_ACC_occhiali", (0.24, 0.17, 0.13), 0.5)], C_RIF)

occ = glasses("ACC_Occhiali")
# scivolano verso lo schienale: aste a contatto, cerchi sul fondo
ty = yb - 20.0
occ.matrix_world = FACE_M @ Matrix.Translation((0, ty, OC_FLOOR + (yb - ty + 2.0) * math.tan(math.radians(OC_SLOPE)) + 1.7))
def in_vano(o, name, m):
    c = o.copy(); c.data = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.copy()
    c.modifiers.clear(); c.name = name; c.matrix_world = Matrix.Identity(4); C_RIF.objects.link(c)
    c.data.transform(m)
    return c
def remote(name, dims, x, y, buttons, z0=0.0):
    """Telecomando: scatola con i bordi tondi appoggiata alla paratia o alla parete esterna (y), al centro del posto (x)."""
    w, t, l = dims
    b = acc.rounded_cube(w, t, l, min(t / 2 - 1, 8.0))
    b.transform(VT_M @ Matrix.Translation((x, y - t / 2 - 0.3, z0 + l / 2 + 0.1)))
    o = acc.add_object(name, b, [acc.material("M_ACC_nero", (0.03, 0.03, 0.03))], C_RIF)
    b = bmesh.new()                      # tasti, solo per riconoscerli: verso l'esterno
    for bx, bz, r_, mi in buttons:
        cy_ = acc.cylinder(r_, 1.6)
        acc.put(b, cy_, VT_M @ Matrix.Translation((x + bx, y + 0.4, z0 + bz)) @ Matrix.Rotation(math.pi / 2, 4, 'X'), mi)
    return o, acc.add_object(name + "_tasti", b, [acc.material("M_ACC_tasti", (0.35, 0.42, 0.5)), acc.material("M_ACC_rosso", (0.8, 0.08, 0.08)),
                                               acc.material("M_ACC_azzurro", (0.1, 0.45, 0.85))], C_RIF)
def centro(k):
    return (POSTI[k][0] + POSTI[k][1]) / 2
sky, sky_t = remote("ACC_Sky", TELE["Sky"], centro("Sky"), yo, [(0, 128, 12, 0), (-10, 170, 3.5, 0), (10, 170, 3.5, 0), (0, 98, 5, 2), (0, 85, 5, 1)]
                    + [(a, z, 4, 0) for a in (-14, 0, 14) for z in (50, 62)])
fir, fir_t = remote("ACC_FireTV", TELE["Fire TV"], centro("Fire TV"), db, [(0, 102, 13, 0), (0, 124, 3.5, 0), (9, 134, 3, 0)]
                    + [(a, z, 3.8, 0) for a in (-11, 0, 11) for z in (68, 80)], TT_UP)
ter, ter_t = remote("ACC_Terzo", TELE["Telecomando"], centro("Telecomando"), db, [(0, 118, 9, 0), (-10, 140, 3, 1), (10, 140, 3, 0)]
                    + [(a, z, 3.5, 0) for a in (-10, 0, 10) for z in (66, 78, 90)], TT_UP)
TRE = (sky, fir, ter)
fianco = []                              # quattro penne nel portapenne da fianco
for k_, (x_, y_, dx_, dy_, rgb) in enumerate(((-19, 10, -4, -2, (0.1, 0.25, 0.75)), (-6, 27, -3, 3, (0.8, 0.1, 0.1)), (7, 9, 3, -2, (0.1, 0.55, 0.2)), (19, 25, 4, 3, (0.95, 0.75, 0.1)))):
    a_ = PN_M @ Vector((x_, y_, 1.2)); b_ = PN_M @ Vector((x_ + dx_, y_ + dy_, 141))
    b = bmesh.new()
    acc.put(b, acc.cylinder(4.5, 1, 16), acc.segment(a_, b_) @ Matrix.Diagonal((1, 1, (b_ - a_).length, 1)), 0)
    c_ = b_ + (a_ - b_).normalized() * 28
    acc.put(b, acc.cylinder(4.8, 1, 16), acc.segment(c_, b_) @ Matrix.Diagonal((1, 1, 28, 1)), 1)
    fianco.append(acc.add_object("ACC_PennaF_%d" % (k_ + 1), b, [acc.material("M_ACC_penna_%d" % k_, rgb), acc.material("M_ACC_nero", (0.03, 0.03, 0.03))], C_RIF))
cen = Vector((DT_X, -(plate_y1 + FB_W / 2), fb_cz - FB_R + FB_D / 2))
cus = in_vano(fb, "RIF_FreeBuds_vano", GIRO @ VR_M @ Matrix.Translation((sum(FB_X) / 2, 23.0 - FB_T / 2 - 0.6, FB_D / 2 + 0.1))
              @ Matrix.Rotation(math.radians(90), 4, 'X'))

# --- controlli --------------------------------------------------------------
cuf = bpy.data.objects["ACC_Cuffie_esempio"]
acc.CUP, acc.CUP_R_IN, acc.CUP_TOP = Vector((PL_X, 0, BASE_TOP + PL_FONDO)), PL_MIN / 2 - PL_BOTTE - PP_RIM - 0.4, BASE_TOP + PP_H
pens = acc.pens(C_RIF, [(0.1, 0.25, 0.75), (0.8, 0.1, 0.1), (0.1, 0.55, 0.2), (0.95, 0.75, 0.1), (0.05, 0.05, 0.05)])
for o, k_ in zip(pens, range(1, 6)):
    o.name = "ACC_PennaL_%d" % k_
V = vgeo["giochi_mm"]
def gap(a, b):
    return world_gap(a, b)
bpy.context.view_layer.update()
V["base-montante"] = gap(mon["P01O"], mon["P02O"])
V["base-portapenne"] = gap(mon["P01O"], mon["P03"])
V["culla-montante"] = gap(mon["P06"], mon["P02O"])
for k, n in (("P07", "vano"), ("P10", "tre")):
    V[n + "-montante"] = gap(mon[k], mon["P02O"])
    V[n + "-cuffie"] = gap(mon[k], cuf)
    V[n + "-portapenne"] = gap(mon[k], mon["P03"])
    V[n + "-culla"] = gap(mon[k], mon["P06"])
V["culla-cuffie"] = gap(mon["P06"], cuf)
V["culla-penne"] = min(gap(mon["P06"], o) for o in pens)
V["occhiali-cuffie"] = gap(occ, cuf)
V["occhiali-culla"] = gap(occ, mon["P06"])
V["occhiali-montante"] = gap(occ, mon["P02O"])
V["occhiali-penne"] = min(gap(occ, o) for o in pens)
V["telecomandi-occhiali"] = min(gap(o, occ) for o in TRE)
V["telecomandi-culla"] = min(gap(o, mon["P06"]) for o in TRE)
V["telecomandi-cuffie"] = min(gap(o, cuf) for o in TRE)
V["telecomandi-penne"] = min(gap(o, p_) for o in TRE for p_ in pens)
V["telecomandi_fra_loro"] = min(gap(sky, fir), gap(sky, ter), gap(fir, ter))
V["telecomandi-vano_e_paratie"] = min(gap(o, mon["P10"]) for o in TRE)
V["custodia-paratie"] = min(gap(cus, mon[k]) for k in ("P08B", "P09A", "P09B"))
V["custodia-vano"] = gap(cus, mon["P07"])
V["custodia-cuffie"] = gap(cus, cuf)
V["paratie_fra_loro"] = gap(mon["P08B"], mon["P09A"])
# ogni telecomando si sfila lungo il suo asse senza toccare occhiali, culla e cuffie
sf = []
for o in TRE:
    for k in range(0, 9):
        c = o.copy(); c.data = o.data.copy(); C_RIF.objects.link(c)
        c.data.transform(Matrix.Translation((VT_M.to_3x3() @ Vector((0, 0, 1))) * 24 * k))
        sf.append(min(gap(c, occ), gap(c, mon["P06"]), gap(c, cuf)))
        bpy.data.objects.remove(c)
V["telecomandi_sfilati"] = min(sf)
# la culla scende nella guida: distanza minima dal montante lungo la corsa
sf = []
for k in range(0, 13):
    c = mon["P06"].copy(); c.data = mon["P06"].data.copy(); C_MON.objects.link(c)
    c.data.transform(Matrix.Translation(fz * (1 + 5 * k)))
    sf.append(gap(c, mon["P02O"]))
    bpy.data.objects.remove(c)
V["culla_in_inserimento"] = min(sf)
from mathutils.bvhtree import BVHTree
tr = BVHTree.FromPolygons([v.co for v in supo.data.vertices], [p.vertices[:] for p in supo.data.polygons])
fondo, dfy = [], fy
for k in range(0, 40, 2):
    s0 = FACE_M @ Vector((0, DT_D + 0.01, 1.0 + k))
    hit = tr.ray_cast(s0, dfy)
    if hit[0] is not None:
        fondo.append(round(hit[3], 2))
vgeo["montante_dietro_la_guida"] = min(fondo)
print("DIETRO LA GUIDA", fondo)
# ogni modulo su ogni lato, contro tutto quello che può stare davanti e dietro (la guida li combina liberamente)
def fuso(names, m):
    P, F = [], []
    for n in names:
        o = bpy.data.objects[n]
        me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
        k = len(P)
        P += [m @ o.matrix_world @ v.co for v in me.vertices]
        F += [tuple(i + k for i in p.vertices) for p in me.polygons]
    return P, BVHTree.FromPolygons(P, F)
def dist(a, b):
    if a[1].overlap(b[1]):
        return 0.0
    return round(min(min(b[1].find_nearest(p)[3] for p in a[0]), min(a[1].find_nearest(p)[3] for p in b[0][::2])), 2)
ID, SPE = Matrix.Identity(4), Matrix.Scale(-1, 4, (0, 1, 0))
# il portapenne ai due estremi, contro tutto il resto
PL_FERMO = 26.0                          # entro questo raggio (foro, bordino, sede della testa) non cambia niente
def largo_a(d_):
    c = largol.copy(); c.data = largol.data.copy(); c.name = "PROVA_LARGO_%d" % d_; C_MON.objects.link(c)
    for v in c.data.vertices:
        q = v.co.xy - Vector((PL_X, 0))
        if q.length > PL_FERMO:
            v.co.xy = q * ((q.length + d_ / 2 - PL_R) / q.length) + Vector((PL_X, 0))
        v.co.x -= max(0, (d_ - PL_FISSO) / 2)
    return c
vgeo["largo"] = {"base": PL_R * 2, "min": PL_MIN, "max": PL_MAX, "fisso": PL_FISSO, "scorre": PL_SCORRE, "fermo": PL_FERMO, "centro": [PL_X, 0], "vite": TH_R * 2, "testa": PV_TESTA * 2, "alto": PP_H,
                 "base_min": math.ceil(2 * (RC + 3)), "giochi_mm": {}}
grande = largo_a(PL_FISSO)
moduli = {"telecomando": (["P04_Portatelecomando", "RIF_Telecomando"], ID, GIRO), "freebuds": (["P05_Porta_FreeBuds", "RIF_FreeBuds3_custodia"], GIRO, ID),
          "regolabile": (["M_P07", "M_P08B", "RIF_FreeBuds_vano"], GIRO, ID), "tre": (["M_P10", "ACC_Sky", "ACC_FireTV", "ACC_Terzo"], ID, SPE),
          "penne": (["M_P12"] + [o.name for o in fianco], ID, GIRO)}
fissi = {"cuffie": fuso(["ACC_Cuffie_esempio"], ID), "portapenne": fuso([grande.name], ID),
         "controller": fuso(["ACC_DualSense"], ID), "occhiali": fuso(["ACC_Occhiali", "M_P06"], ID)}
vgeo["incroci_mm"] = {m: {lato: {k: dist(fuso(ns, mm), f) for k, f in fissi.items()} for lato, mm in (("sinistra", a_), ("destra", b_))}
                      for m, (ns, a_, b_) in moduli.items()}
piccolo = largo_a(PL_MIN); bpy.context.view_layer.update()
for d_, c in ((PL_MIN, piccolo), (PL_FISSO, grande)):
    vgeo["largo"]["giochi_mm"][str(d_)] = {"montante": gap(c, sup), "montante_occhiali": gap(c, mon["P02O"]), "controller": gap(c, bpy.data.objects["ACC_DualSense"]),
        "occhiali": min(gap(c, occ), gap(c, mon["P06"])), "vite": gap(c, mon["P11"]), "penne": min(gap(c, o) for o in pens)}
vgeo["largo"]["giochi_mm"]["vite-base"] = gap(mon["P11"], mon["P01O"])
# diametro massimo con ogni modulo (almeno 1 mm d'aria); "niente" = solo il montante
def nuvola(names, m):
    """Punti fitti (4 mm) sulle superfici, alla quota del portapenne."""
    out = []
    for n_ in names:
        o = bpy.data.objects[n_]
        me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
        me.calc_loop_triangles()
        M_ = np.array(m @ o.matrix_world)
        v_ = np.array([v.co[:] for v in me.vertices]) @ M_[:3, :3].T + M_[:3, 3]
        t_ = v_[np.array([t.vertices[:] for t in me.loop_triangles])]
        k_ = np.ceil(np.linalg.norm(t_ - np.roll(t_, 1, axis=1), axis=2).max(axis=1) / 4).astype(int).clip(1)
        for n in np.unique(k_):
            w = np.array([(a, b, n - a - b) for a in range(n + 1) for b in range(n + 1 - a)]) / n
            out.append(np.einsum("wk,tkc->twc", w, t_[k_ == n]).reshape(-1, 3))
    q = np.concatenate(out)
    return q[(q[:, 2] > BASE_TOP + 0.5) & (q[:, 2] < BASE_TOP + PP_H + 1)][:, :2]
def massimo(q):
    ok = PL_FISSO
    while ok < PL_MAX and np.hypot(q[:, 0] - PL_X + (ok + 1 - PL_FISSO) / 2, q[:, 1]).min() - (ok + 1) / 2 >= 1.0:
        ok += 1
    return ok
vgeo["largo"]["massimi"] = {m: min(massimo(nuvola(ns, mm)) for mm in (a1, b1_)) for m, (ns, a1, b1_) in moduli.items()}
vgeo["largo"]["massimi"]["niente"] = massimo(nuvola(["P02_Sostegno", "M_P02O"], ID))
bpy.data.objects.remove(piccolo); grande.hide_set(True); grande.hide_render = True
print("LARGO", json.dumps(vgeo["largo"]), json.dumps({m: {l: x["portapenne"] for l, x in d.items()} for m, d in vgeo["incroci_mm"].items()}))
salva_mesh(largo, "portapenne_libero.json"); salva_mesh(largol, "portapenne_liscio_libero.json")
up = VT_M.to_3x3() @ Vector((0, 0, 1))
V["telecomandi_sfilati-controller"] = min(dist(fuso([o.name], Matrix.Translation(up * 24 * k)), fissi["controller"]) for o in TRE for k in range(9))
vgeo["culla"] = {"larghezza": OC_W, "spessore_utile": OC_DEPTH, "inclinazione_montante": round(math.degrees(math.atan2(fz.x, fz.z)), 1),
                 "pendenza_fondo": OC_SLOPE, "lingua": OC_TONGUE, "gioco_lingua": DT_GAP}
vgeo["vano"] = {"interno": [VR_W, VR_T, VR_H], "inclinazione": VR_TILT, "spessori": SP_CLEAR + [VR_T],
                "larghezze": [round(6.0 * k - PA_T, 1) for k in range(2, 13)] + [VR_W], "paratia": PA_T, "gioco": PA_GAP}
# --- davanti, sull'attacco: ogni modulo contro quello che può stare sui fianchi e in alto ---
def ingombro(names, m):
    q = np.concatenate([np.array([(m @ bpy.data.objects[n_].matrix_world @ v.co)[:] for v in bpy.data.objects[n_].data.vertices]) for n_ in names])
    return q
D_ = {}
fermi = {"montante": fuso(["P02_Sostegno"], ID), "montante_occhiali": fuso(["M_P02O"], ID), "controller": fissi["controller"], "occhiali": fissi["occhiali"], "cuffie": fissi["cuffie"]}
lati_ = {(m, l): fuso(ns, mm) for m, (ns, a_, b_) in moduli.items() for l, mm in (("sinistra", a_), ("destra", b_))}
piede = fuso(["M_P13"], ID)
for m, (ns, a_, b_) in moduli.items():
    f_ = fuso(ns, AF_M @ a_)
    q = ingombro(ns[:1], AF_M @ a_)
    D_[m] = {"attacco": dist(f_, piede), "raggio": round(float(np.hypot(q[:, 0], q[:, 1])[q[:, 2] < zp + 0.5].max()), 1), **{k: dist(f_, v) for k, v in fermi.items()},
             "fianchi": {m2: min(dist(f_, lati_[m2, l]) for l in ("sinistra", "destra")) for m2 in moduli}}
vgeo["davanti"] = {"moduli": D_, "attacco": {"montante": dist(piede, fermi["montante"]), "montante_occhiali": dist(piede, fermi["montante_occhiali"]), "fianchi": {m: min(dist(piede, lati_[m, l]) for l in ("sinistra", "destra")) for m in moduli}},
                   "matrice": [list(x) for x in AF_M], "bordino_stretto": round(AF_BORDO - PL_BORDO - PV_GIOCO, 2)}
print("DAVANTI", json.dumps(vgeo["davanti"]))
V["penne_fianco-vano"] = min(gap(o, mon["P12"]) for o in fianco)
up = PN_M.to_3x3() @ Vector((0, 0, 1))
V["penne_fianco_sfilate"] = min(dist(fuso([o.name], m_ @ Matrix.Translation(up * 24 * k)), fissi[f_]) for o in fianco for k in range(6) for m_ in (ID, GIRO) for f_ in ("controller", "occhiali", "cuffie"))
vgeo["penne"] = {"vano": [PN_W, PN_D, PN_H], "inclinazione": TT_TILT, "appoggio_raggio_max": round(max(v.co.xy.length for v in pen.data.vertices if v.co.z < BASE_TOP + 0.1), 1)}
print("FIANCO", json.dumps(vgeo["penne"]), json.dumps(vgeo["incroci_mm"]["penne"]), V["penne_fianco-vano"], V["penne_fianco_sfilate"], json.dumps(vgeo["largo"]["massimi"]))
vgeo["tre"] = {"telecomandi": TELE, "tasche": {k: [round(p_[1] - p_[0], 1), round(p_[3] - p_[2], 1), p_[5] - p_[4]] for k, p_ in POSTI.items()},
               "inclinazione": TT_TILT, "rialzo": TT_UP, "parete": TT_WALL, "trafori": n_fori,
               "appoggio_raggio_max": round(max(v.co.xy.length for v in tre.data.vertices if v.co.z < BASE_TOP + 0.1), 1)}
with open(os.path.join(ROOT, "dati", "geometria_occhiali.json"), "w", encoding="utf-8") as f:
    json.dump(vgeo, f, indent=1, ensure_ascii=False)
print("VARIANTE", json.dumps(vgeo["stampa"])); print("GIOCHI", json.dumps(V, indent=1))

# accessori per la guida, solo quelli nuovi (li unisce agli altri dati/scrivi_spec.py)
keep = []
for o, lab in ((occ, "Occhiali"), (cus, "Custodia FreeBuds 3"), (sky, "Telecomando Sky"), (sky_t, "Telecomando Sky"),
               (fir, "Telecomando Fire TV"), (fir_t, "Telecomando Fire TV"), (ter, "Terzo telecomando"), (ter_t, "Terzo telecomando"),
               *zip(pens, ("Penna blu", "Penna rossa", "Penna verde", "Penna gialla", "Penna nera")),
               *zip(fianco, ("Penna blu di lato", "Penna rossa di lato", "Penna verde di lato", "Penna gialla di lato"))):
  for mi, m_ in enumerate(o.data.materials):
    b = bmesh.new(); b.from_mesh(o.data); b.transform(o.matrix_world)
    bmesh.ops.delete(b, geom=[f for f in b.faces if f.material_index != mi], context='FACES')
    if not b.faces:
        b.free(); continue
    bmesh.ops.triangulate(b, faces=b.faces); b.verts.index_update()
    rgb = m_.diffuse_color[:3]
    keep.append({"id": o.name + ("_%d" % mi if mi else ""), "label": lab, "piece": "Telecomandi" if "elecomando" in lab else "Penne di lato" if lab.endswith("di lato") else "Penne" if lab.startswith("Penna") else lab, "color": [round(255 * c ** (1 / 2.2)) for c in rgb],
                 "vertices": [[round(c, 2) for c in v.co] for v in b.verts],
                 "triangles": [[v.index for v in f.verts] for f in b.faces]})
    b.free()
with open(os.path.join(ROOT, "dati", "accessori_occhiali.json"), "w", encoding="utf-8") as f:
    json.dump(keep, f, separators=(",", ":"))

# nel .blend della variante si vede solo il montaggio con gli occhiali
C_VAR.hide_viewport = C_VAR.hide_render = True
for o in (base, sup, cup, tcm, fbm, tc, fb, bpy.data.objects["ACC_DualSense"], *[bpy.data.objects["ACC_Penna_%d" % k_] for k_ in range(1, 6)]):
    o.hide_set(True); o.hide_render = True
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "blender", "Stand_Occhiali.blend"))
