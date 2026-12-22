"""Scrive dati/guida_spec.json e dati/accessori_guida.json: una guida sola in cui si scelgono,
ognuno per conto suo, cosa mettere davanti, a sinistra, a destra, e il diametro della base.

spec_controller.json: testi dello stand originale, scritti a mano. I numeri dei pezzi nuovi vengono
da geometria_occhiali.json. Sinistra (+Y) e destra (-Y) guardando lo stand dal davanti.
"""
import copy, json, os

QUI = os.path.dirname(os.path.abspath(__file__))
def leggi(f_):
    with open(os.path.join(QUI, f_), encoding="utf-8") as f:
        return json.load(f)
base, geo = leggi("spec_controller.json"), leggi("geometria_occhiali.json")
lar, pn, dav = geo["largo"], geo["penne"], geo["davanti"]
cu, va, gi, vt, inc = geo["culla"], geo["vano"], geo["giochi_mm"], geo["tre"], geo["incroci_mm"]
def n(x, d=1):
    s = ("%." + str(d) + "f") % x
    return (s.rstrip("0").rstrip(".") if "." in s else s).replace(".", ",")
def misura(f):
    return " × ".join(n(x) for x in geo["stampa"][f]["size"]) + " mm"
DB = n(geo["stampa"]["P01_Base_Occhiali.stl"]["size"][0], 0)
T3, TASCHE = vt["telecomandi"], vt["tasche"]
DMIN, DMAX = lar["base_min"], 400                    # base a diametro libero
import math
D_TRE = 2 * math.ceil(vt["appoggio_raggio_max"] + 2)     # il modulo appoggia tutto, raccordo del bordo escluso
def tele(k):
    return "%s × %s mm" % (n(T3[k][0]), n(T3[k][1]))
wi, ti, hi = va["interno"]

# --- trasformazioni: mezzo giro attorno all'asse delle guide, specchio per il lato destro --
def per(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(4)) for j in range(4)] for i in range(4)]
ID = [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]]
GIRO = [[-1, 0, 0, -34], [0, -1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]]
SPECCHIO = [[1, 0, 0, 0], [0, -1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]]
SU = [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 8], [0, 0, 0, 1]]                        # i moduli appoggiano sulla base
def posa(k):
    p = geo["pose"][k]
    return [r + [t] for r, t in zip(p["matrice"], p["sposta"])] + [[0, 0, 0, 1]]

# --- pezzi ------------------------------------------------------------------
P = {p["id"]: p for p in base["parts"]}
parts = []
def pezzo(id_, label, group, prof, nota, file, m, tri=6000):
    parts.append({"id": id_, "label": label, "group": group, "file": "stl/" + file, "print": prof, "mode": "mesh",
                  "max_triangles": tri, "matrix": m, "note_html": nota if nota.startswith("<") else "<p>%s</p>" % nota})
    return id_
pezzo("P01", "Basamento", "Basamento", "base", "La base, spessa 8 mm, del diametro che scegli in cima alla pagina: il pulsante STL genera la misura scritta lì. Cambia solo il bordo: sede del montante, fori svasati per le viti e madrevite del portapenne restano dove sono, uguali per tutte le misure.", "P01_Base_Occhiali.stl", ID, 300)
parts[-1]["tiles"] = {"file": "dati/base_libera.json", "radial": 97.5, "view_triangles": 6000, "slide": lar["scorre"], "base": int(DB), "min": DMIN, "max": DMAX}
parts.append(dict(copy.deepcopy(P["P02"]), label="Montante per controller"))
pezzo("P02O", "Montante per occhiali", "Montante", "colonna_o", "Il montante senza il braccio del controller. Al suo posto, sulla faccia inclinata di %s°, c'è una guida a coda di rondine chiusa in basso. Tenone, fori per le viti, guide sui fianchi e gancio per le cuffie sono uguali." % n(cu["inclinazione_montante"]), "P02_Sostegno_Occhiali.stl", posa("P02O"))
pezzo("P03", "Portapenne", "Portapenne", "portapenne", "Alto %s mm, del diametro scelto in cima alla pagina: il pulsante STL genera quella misura. Sul fondo ha un foro con un bordino, che la testa della vite tiene fermo; foro e bordino sono uguali per ogni diametro. Montato può girare." % n(lar["alto"]), "P03_Portapenne_Largo.stl", posa("P03"), 9000)
parts[-1]["tiles"] = {"file": "dati/portapenne_libero.json", "radial": lar["fermo"], "base": int(lar["base"]), "min": lar["min"], "max": lar["max"], "center": lar["centro"]}
pezzo("P11", "Vite del portapenne", "Portapenne", "vite", "Si infila dall'alto dentro il portapenne, passa dal bordino e si avvita nella base. È la stessa per tutti i diametri: per cambiare portapenne basta svitarla. Il taglio sulla testa si gira con una moneta grande o un righello.", "P11_Vite_Portapenne.stl", posa("P11"), 9000)
pezzo("P06", "Portaocchiali", "Occhiali", "occhiali", "Per occhiali piegati: i cerchi appoggiano sul fondo ai lati del rilievo, che entra sotto il ponte e li tiene al centro. Il fondo scende verso lo schienale, quindi gli occhiali ci si appoggiano da soli.", "P06_Portaocchiali.stl", posa("P06"))

LATI = (("sinistra", "S"), ("destra", "D"))
POSTI = LATI + (("centro", "F"),)        # davanti, sull'attacco: gli stessi moduli, girati in avanti
DOVE = {"sinistra": "a sinistra", "destra": "a destra", "centro": "davanti"}
pezzo("P13", "Attacco frontale", "Montante", "attacco", "Prende il posto del portapenne: la stessa vite, dall'alto, lo stringe alla base. Il retro è piatto e resta a filo del montante, quindi non può girare e guarda sempre in avanti. Davanti ha la stessa guida a coda di rondine dei fianchi.", "P13_Attacco_Frontale.stl", posa("P13"), 7000)
n12 = "Un portapenne da agganciare al fianco: vano %s × %s × %s mm, inclinato di %s° verso l'esterno. Va su entrambi i lati girandolo di mezzo giro." % (*(n(x) for x in pn["vano"]), n(pn["inclinazione"]))
n4 = "Una tasca per un telecomando 37,5 × 14,3 mm (0,5 mm di gioco per lato, profonda 55 mm), inclinata di 20° verso l'esterno. Va su entrambi i lati: a destra si gira di mezzo giro."
n5 = "Una culla per la custodia delle FreeBuds 3, in piedi con le facce parallele al montante: tasca Ø62 × 23 mm, con un intaglio a U verso l'esterno. Va su entrambi i lati: a sinistra si gira di mezzo giro."
n7 = "Vano %s × %s × %s mm con scanalature ogni 5 mm sui fianchi (paratia lunga) e ogni 6 mm sulle pareti lunghe (paratie corte). Va su entrambi i lati, girandolo di mezzo giro." % (n(wi), n(ti), n(hi))
n10 = ("Un pezzo unico dalla forma continua, senza spigoli, con tre tasche su misura: dietro, rialzati di %s mm e affiancati, il Fire TV e il terzo telecomando; davanti Sky. È inclinato di %s° verso l'esterno e davanti è più stretto, così non esce dal bordo della base. "
       "I bordi sono tondi, davanti il bordo scende per il pollice. Di base è liscio; con l'interruttore Fori, accanto alla scelta, si passa alla versione coi fori. È spostato in avanti per stare lontano dalle cuffie: sinistra e destra sono due file, uno lo specchio dell'altro." % (n(vt["rialzo"]), n(vt["inclinazione"])))
n8 = "Divide il vano per spessore. Il pettine in basso scavalca le paratie corte in qualunque posizione."
n9 = "Regola la larghezza del vano, di 6 mm in 6 mm."
MOD = {}
for lato, s in POSTI:
    sx = s != "D"
    F_ = (lambda m: per(dav["matrice"], m)) if s == "F" else (lambda m: m)      # dal fianco sinistro al davanti
    g = lambda m: F_(per(GIRO, m)) if sx else m                   # pezzi disegnati a destra
    MOD[lato] = {
        "telecomando": [pezzo("P04" + s, "Porta-telecomando · " + lato, "Moduli", "telecomando", n4, "P04_Portatelecomando.stl", F_(SU) if sx else per(GIRO, SU))],
        "freebuds": [pezzo("P05" + s, "Porta-FreeBuds · " + lato, "Moduli", "culla", n5, "P05_Porta_FreeBuds.stl", g(SU))],
        "regolabile": [pezzo("P07" + s, "Vano regolabile · " + lato, "Moduli", "vano", n7, "P07_Vano_Regolabile.stl", g(posa("P07"))),
                       pezzo("P08" + s, "Paratia lunga · " + lato, "Paratie", "paratie", n8, "P08_Paratia_Spessore.stl", g(posa("P08B"))),
                       pezzo("P09" + s + "1", "Paratia corta · " + lato, "Paratie", "paratie", n9, "P09_Paratia_Larghezza.stl", g(posa("P09A"))),
                       pezzo("P09" + s + "2", "Paratia corta · " + lato, "Paratie", "paratie", n9, "P09_Paratia_Larghezza.stl", g(posa("P09B")))],
        "tre": [pezzo("P10" + s, "Porta tre telecomandi · " + lato, "Moduli", "tre", n10, "P10_Porta_Tre_Telecomandi%s.stl" % ("" if sx else "_Destra"), F_(SU), 8000)],
        "penne": [pezzo("P12" + s, "Portapenne da fianco · " + lato, "Moduli", "penne", n12, "P12_Portapenne_Fianco.stl", F_(posa("P12")) if sx else per(GIRO, posa("P12")), 8000)]}
del MOD["centro"]["penne"]               # davanti c'è già il portapenne largo
parts[:] = [p for p in parts if p["id"] != "P12F"]

# --- accessori: ognuno agganciato al pezzo che lo regge, quindi segue la scelta ----
def muovi(a, id_, attach, m, label=None):
    a = dict(a, id=id_, attach=attach, label=label or a["label"],
             vertices=[[round(sum(m[i][k] * w for k, w in enumerate(v + [1])), 2) for i in range(3)] for v in a["vertices"]])
    a.setdefault("piece", a["label"])
    if m is SPECCHIO:
        a["triangles"] = [[t[0], t[2], t[1]] for t in a["triangles"]]
    return a
vecchi, nuovi = leggi("accessori.json"), leggi("accessori_occhiali.json")
mesh = [dict(a, attach="P01") for a in vecchi if a["piece"] == "Cuffie"]
mesh += [dict(a, attach="P03") for a in nuovi if a["piece"] == "Penne"]
mesh += [dict(a, attach="P02") for a in vecchi if a["label"] == "Controller DualSense"]
mesh += [dict(a, attach="P06") for a in nuovi if a["label"] == "Occhiali"]
OGG = {}
for lato, s in POSTI:
    sx = s != "D"
    F_ = (lambda m: per(dav["matrice"], m)) if s == "F" else (lambda m: m)
    for tipo, src, m in (("telecomando", [a for a in vecchi if a["label"] == "Telecomando"], F_(ID) if sx else GIRO),
                         ("freebuds", [a for a in vecchi if a["label"] == "Custodia FreeBuds 3"], F_(GIRO) if sx else ID),
                         ("regolabile", [a for a in nuovi if a["label"] == "Custodia FreeBuds 3"], F_(GIRO) if sx else ID),
                         ("tre", [a for a in nuovi if a["piece"] == "Telecomandi"], F_(ID) if sx else SPECCHIO),
                         ("penne", [dict(a, piece="Penne") for a in nuovi if a["piece"] == "Penne di lato"], ID if sx else GIRO)):
        if tipo not in MOD[lato]:
            continue
        assert src, tipo
        nuove = [muovi(a, "%s_%s_%s" % (a["id"], tipo, s), MOD[lato][tipo][0], m, "%s (%s)" % (a["label"], DOVE[lato])) for a in src]
        OGG[lato, tipo] = [a["id"] for a in nuove]
        mesh += nuove
with open(os.path.join(QUI, "accessori_guida.json"), "w", encoding="utf-8") as f:
    json.dump(mesh, f, separators=(",", ":"))

# --- passaggi: "built" elenca tutto, la pagina tiene solo i pezzi scelti --------
fz = [geo["pose"]["P06"]["matrice"][i][2] for i in range(3)]
a3 = math.radians(vt["inclinazione"])
incl = {"regolabile": [geo["pose"]["P08B"]["matrice"][i][1] for i in range(3)], "tre": [0, math.sin(a3), math.cos(a3)]}
def asse(tipo, lato):
    x, y, z = incl[tipo]
    if lato == "centro":
        return [-abs(y), x, z]
    return [x, abs(y) if lato == "sinistra" else -abs(y), z]
B, M = ["P01"], ["P02", "P02O"]
steps = []
fatti = []
def passo(title, short, text, parti, muove=(), dir_=(0, 0, 1), corsa=0, when=None, monta=()):
    global fatti
    fatti = fatti + [x for x in list(monta) + list(muove) if x not in fatti]
    t = {"title": title, "short": short, "text": text, "parts": list(parti), "built": list(fatti)}
    if muove:
        t.update(moving=list(muove), dir=list(dir_), travel=corsa)
    if when:
        t["when"] = when
    steps.append(t)
passo(base["steps"][0]["title"], base["steps"][0]["short"], base["steps"][0]["text"].replace("con il braccio verso la madrevite", "con il davanti verso la madrevite"), B + M, M, corsa=70, monta=B)
passo(base["steps"][1]["title"], base["steps"][1]["short"], base["steps"][1]["text"], B + M)
passo("Appoggia il portapenne", "sulla madrevite della base", "Metti il portapenne davanti al montante, con il foro del fondo sopra la filettatura della base.", B + ["P03"], ["P03"], corsa=40, when={"centro": "penne"})
passo("Avvita la vite dall'alto", "dentro il portapenne", "Cala la vite nel portapenne con il filetto in giù e gira in senso orario con una moneta grande o un righello nel taglio, finché si ferma sul fondo della filettatura. La testa resta %s mm sopra il bordino: il portapenne non si sfila e può girare." % n(lar["giochi_mm"]["56"]["vite"]), B + ["P03", "P11"], ["P11"], corsa=130, when={"centro": "penne"})
FR = [t for t in MOD["centro"]]
passo("Appoggia l'attacco frontale", "retro piatto contro il montante", "Metti il foro del piede sopra la filettatura della base, con la colonnina a filo del montante: così la guida guarda dritta in avanti e l'attacco non può girare.", B + ["P13"], ["P13"], corsa=40, when={"centro": FR})
passo("Stringi la vite dall'alto", "blocca l'attacco", "Infila la vite nel piede con il filetto in giù e stringila con una moneta grande o un righello nel taglio. Qui il bordino è più alto che nel portapenne, quindi la testa lo stringe davvero.", B + ["P13", "P11"], ["P11"], corsa=100, when={"centro": FR})
passo("Infila il portaocchiali", "dall'alto nella guida frontale", "Porta la lingua dietro lo schienale sopra la guida, dove il montante arretra, e falla scendere lungo la faccia inclinata finché si ferma sul fondo.", ["P02O", "P06"], ["P06"], fz, 70, {"davanti": "occhiali"})
NOMI = {"telecomando": "il porta-telecomando", "freebuds": "il porta-FreeBuds", "regolabile": "il vano regolabile", "tre": "il porta-telecomandi", "penne": "il portapenne da fianco"}
for lato, s in POSTI:
    a_lato = DOVE[lato]
    for tipo, ids in MOD[lato].items():
        passo("Aggancia %s %s" % (NOMI[tipo], a_lato), "dall'alto nella guida", ("Porta la lingua sopra la guida dell'attacco frontale e falla scendere finché il modulo appoggia sul piede e copre la vite." if s == "F" else "Guardando dal davanti, sul fianco %s: porta la lingua sopra la guida, dove esce dal bordo anteriore del montante, e falla scendere finché il modulo appoggia sulla base. Se il controller è già sul braccio, toglilo prima." % ("sinistro" if s == "S" else "destro")),
              (["P13"] if s == "F" else M) + ids[:1], ids[:1], corsa=120, when={lato: tipo})
    ids = MOD[lato]["regolabile"]
    passo("Regola il vano " + a_lato, "prima le corte, poi la lunga", "Metti una paratia corta per lato dell'oggetto, poi la lunga nella prima coppia di scanalature oltre l'oggetto, con il pettine in basso. Nella vista è regolato per la custodia delle FreeBuds 3. Se l'oggetto è largo quasi quanto il vano, lascia fuori le corte.",
          ids, ids[1:], asse("regolabile", lato), 60, {lato: "regolabile"})
occ = ["ACC_Occhiali"]
passo("Appoggia gli occhiali", "piegati · lenti in avanti", "Occhiali piegati, aste verso lo schienale, ponte sopra il rilievo. Se vuoi proteggere la montatura, incolla una striscia di feltro sottile sul fondo.", ["P06"] + occ, occ, fz, 60, {"davanti": "occhiali"})
for lato, s in POSTI:
    o = OGG[lato, "tre"]
    passo("Infila i telecomandi " + DOVE[lato], "i due piccoli dietro · Sky davanti", "Fire TV e il terzo vanno nelle due tasche dietro, quelle rialzate; Sky davanti. Tasti verso l'esterno. Ogni tasca ha 2,5 mm di gioco: entrano ed escono senza forzare.", MOD[lato]["tre"][:1] + o, o, asse("tre", lato), 90, {lato: "tre"})

# --- profili di stampa ---------------------------------------------------------
prof = {p["key"]: copy.deepcopy(p) for p in base["print"]["profiles"]}
prof["base"]["title"] = "P01 · basamento"
prof["base"]["rows"] = [[a, "il diametro scelto × 8 mm" if a == "Ingombro" else b] for a, b in prof["base"]["rows"]]
prof["base"]["why"] += " Con un diametro vicino a quello del piatto centrala e togli brim e skirt."
prof["colonna"]["title"] = "P02 · montante per controller"
co = dict(copy.deepcopy(prof["colonna"]), key="colonna_o", title="P02O · montante per occhiali")
co["why"] += " Anche la guida frontale resta orizzontale: il suo fianco in alto è uno sbalzo di soli 4 mm."
def profilo(key, title, orient, ingombro, why):
    return {"key": key, "title": title, "rows": [["Orientamento", orient], ["Pareti", "3"], ["Riempimento", "15% griglia"], ["Supporti", "no"], ["Ingombro", ingombro]],
            "why": why, "summary": orient + " · 3 pareti · senza supporti"}
profili = [prof["base"], prof["colonna"], co, 
    profilo("portapenne", "P03 · portapenne", "in piedi, fondo sul piatto", "Ø %s × %s mm, o il diametro scelto" % (n(lar["base"]), n(lar["alto"])), "La parete è verticale e il cielo dei fori è largo pochi millimetri: niente supporti."),
    profilo("vite", "P11 · vite del portapenne", "capovolta, testa sul piatto e filetto in su", misura("P11_Vite_Portapenne.stl"), "Con la testa sul piatto non ci sono sbalzi; il taglio è largo 3,6 mm e si chiude a ponte."),
    profilo("attacco", "P13 · attacco frontale", "in piedi, piede sul piatto", misura("P13_Attacco_Frontale.stl"), "La guida è verticale e aperta in alto: nessuno sbalzo. 3 pareti e almeno il 25% di riempimento, perché la colonnina porta il peso del modulo."),
    profilo("penne", "P12 · portapenne da fianco", "in piedi, fondo sul piatto", misura("P12_Portapenne_Fianco.stl"), "È inclinato di %s° e sotto il fondo è pieno fino al piatto: niente supporti." % n(pn["inclinazione"])),
    profilo("occhiali", "P06 · portaocchiali", "in piedi, fondo sul piatto", misura("P06_Portaocchiali.stl"), "La lingua è un profilo verticale che parte dal piatto, come lo schienale e il labbro: nessuno sbalzo."),
    prof["telecomando"], prof["culla"],
    profilo("vano", "P07 · vano regolabile", "in piedi, fondo sul piatto", misura("P07_Vano_Regolabile.stl"), "Le pareti sono inclinate di 20° e le scanalature corrono lungo le pareti: si stampano senza supporti. Sotto la lingua lo smusso è a 45°."),
    profilo("tre", "P10 · porta tre telecomandi", "in piedi, fondo sul piatto", misura("P10_Porta_Tre_Telecomandi.stl"), "Le pareti sono inclinate di %s°, sotto i fondi il pezzo è pieno fino al piatto: niente supporti, nemmeno nella versione coi fori." % n(vt["inclinazione"])),
    profilo("paratie", "P08 e P09 · paratie", "sdraiate", "la più grande " + misura("P08_Paratia_Spessore.stl"), "Sdraiate gli strati corrono lungo i denti del pettine, che così non si spezzano. Il gioco nelle scanalature è di 0,2 mm per lato.")]

# --- versioni con e senza fori: la guida le scambia con un interruttore ---------
ALT = {"P03": {"file": "stl/P03_Portapenne_Largo_Liscio.stl", "tiles": "dati/portapenne_liscio_libero.json"},
       "P10S": {"file": "stl/P10_Porta_Tre_Telecomandi_Traforato.stl"}, "P10D": {"file": "stl/P10_Porta_Tre_Telecomandi_Destra_Traforato.stl"},
       "P10F": {"file": "stl/P10_Porta_Tre_Telecomandi_Traforato.stl"}, "P12S": {"file": "stl/P12_Portapenne_Fianco_Liscio.stl"}, "P12D": {"file": "stl/P12_Portapenne_Fianco_Liscio.stl"}}
for p in parts:
    if p["id"] in ALT:
        p["alt"] = ALT[p["id"]]

# --- mappa, note, scelte ---------------------------------------------------------
carte = []
for d_, tit, su in (("controller", "Stand e controller", ["P02"]), ("occhiali", "Stand e occhiali", ["P06", "P02O"])):
    carte += [{"title": tit, "columns": len(su) + 3, "ids": su + ["P03", "P11", "P01"], "when": {"davanti": d_, "centro": "penne"}},
              {"title": tit, "columns": len(su) + 3, "ids": su + ["P13", "P11", "P01"], "when": {"davanti": d_, "centro": FR}}]
for lato, _ in POSTI:
    for tipo, ids in MOD[lato].items():
        carte.append({"title": "Davanti" if lato == "centro" else lato.capitalize(), "columns": len(ids), "ids": ids, "when": {lato: tipo}, "note_html": "Sull'attacco frontale P13." if lato == "centro" else "Guardando lo stand dal davanti."})
def uno(*tipi):
    return [{l: list(tipi)} for l, _ in POSTI]
sp = " · ".join(n(x) for x in va["spessori"]); la = " · ".join(n(x) for x in va["larghezze"])
nb = copy.deepcopy(base["notes"]["cards"])
nb[2] = {"title": "Moduli sui fianchi", "html": "<p>Le due guide sono uguali e ogni modulo va su entrambi i lati. Il modulo scende finché appoggia sulla base; la coda di rondine lo tiene contro il montante. In alto la guida esce dal bordo anteriore del montante: è da lì che entra la lingua.</p><p>Tutte le combinazioni sono state controllate sul modello: fra un modulo con il suo oggetto e quello che c'è davanti o dietro restano almeno %s mm.</p>" % n(min(d for m in inc.values() for l in m.values() for d in l.values()))}
nb[3]["when"] = uno("freebuds")
nb[0] = {"title": "La vite del portapenne", "html": "<p>Vite Ø%s mm, passo 2,5, lunga 6 mm sotto il piano della base. Attraversa il fondo del portapenne e si ferma sul fondo della filettatura prima di stringere il bordino: resta un filo d'aria di %s mm, per questo il portapenne gira anche a vite stretta.</p><p>Il diametro parte da %d mm, perché sotto non ci starebbe la testa della vite (Ø%s); il massimo dipende dai moduli sui fianchi e dalla base.</p><p><b>Fino a %d mm</b> i portapenne sono intercambiabili sulla stessa base. <b>Oltre</b>, la filettatura si sposta in avanti per non toccare il montante: la base va scaricata con lo stesso diametro di portapenne impostato (è scritto nel nome del file).</p>" % (n(lar["vite"]), n(lar["giochi_mm"]["56"]["vite"]), lar["min"], n(lar["testa"]), lar["fisso"])}
nb += [{"title": "I tre telecomandi", "when": uno("tre"), "html": "<table><tr><th>Telecomando</th><th>Misura</th><th>Tasca</th></tr>" + "".join("<tr><td>%s</td><td>%s</td><td>%s × %s mm</td></tr>" % (nome, tele(k), n(TASCHE[k][0]), n(TASCHE[k][1])) for nome, k in (("Sky", "Sky"), ("Fire TV", "Fire TV"), ("Terzo", "Telecomando")))
        + "</table><p>Sky e Fire TV sono misurati col calibro. Il terzo ha le misure del telecomando già usato nello stand: <b>controllale se è un altro</b>.</p>"},
       {"title": "Il vano regolabile", "when": uno("regolabile"), "html": "<p><b>Spessore</b> (mm): %s.<br><b>Larghezza</b> fra due paratie corte (mm): %s.</p><p>Scegli la misura appena sopra quella dell'oggetto. Le paratie corte servono anche a dividere il vano in scomparti. Un oggetto molto alto e largo può arrivare vicino alle cuffie.</p>" % (sp, la)},
       {"title": "Gli occhiali", "when": {"davanti": "occhiali"}, "html": "<p>La culla è pensata per occhiali <b>piegati</b>: aperti, le aste finirebbero contro le cuffie. Lo spessore utile è %s mm; le montature sportive molto avvolgenti vanno misurate prima. Quelli disegnati sono 56□16 con aste da 145.</p>" % n(cu["spessore_utile"])}]
def scelte(lato):
    d = MOD[lato]
    if lato == "centro":
        return [{"id": "penne", "label": "Portapenne", "detail": "largo quanto vuoi, può girare", "parts": ["P03"]},
                {"id": "telecomando", "label": "Un telecomando", "detail": "37,5 × 14,3 mm, sull'attacco frontale", "parts": ["P13"] + d["telecomando"]},
                {"id": "tre", "label": "Tre telecomandi", "detail": "su misura, sull'attacco frontale", "parts": ["P13"] + d["tre"]},
                {"id": "regolabile", "label": "Vano regolabile", "detail": "paratie da spostare, sull'attacco frontale", "parts": ["P13"] + d["regolabile"]},
                {"id": "freebuds", "label": "FreeBuds 3", "detail": "custodia in piedi, sull'attacco frontale", "parts": ["P13"] + d["freebuds"]}]
    return [{"id": "tre", "label": "Tre telecomandi", "detail": "Sky, Fire TV e un terzo, su misura", "parts": d["tre"]},
            {"id": "regolabile", "label": "Vano regolabile", "detail": "paratie da spostare: telefono, custodie, altro", "parts": d["regolabile"]},
            {"id": "telecomando", "label": "Un telecomando", "detail": "37,5 × 14,3 mm", "parts": d["telecomando"]},
            {"id": "freebuds", "label": "FreeBuds 3", "detail": "custodia in piedi", "parts": d["freebuds"]},
            {"id": "penne", "label": "Portapenne", "detail": "da fianco, inclinato verso l'esterno", "parts": d["penne"]},
            {"id": "niente", "label": "Niente", "detail": "fianco libero", "parts": []}]
g = copy.deepcopy(base)
g["title"] = base["title"]
g["header"] = {"eyebrow": "Stand Controller PS5 · da comporre", "h1": "Scegli cosa va davanti e ai lati.",
    "intro_html": "<b>Uno stand da scrivania a moduli.</b> Davanti un controller o gli occhiali, dietro le cuffie, un portapenne largo quanto vuoi o un altro modulo. A sinistra e a destra scegli tu il modulo, anche lo stesso su tutti e due i lati: vista 3D, passaggi e lista di stampa si aggiornano.",
    "facts": [{"value": "{pezzi}", "label": "pezzi con le scelte attuali"}, {"value": "2 viti 4 × 20", "label": "autofilettanti a testa svasata"}, {"value": "niente colla", "label": "moduli a coda di rondine"}]}
g["caption"] = "Vista dal davanti. Cambia i moduli con le scelte in cima alla pagina."
g["model_note_html"] = "<span class='badge'>Quote del modello</span><p>Base del diametro scelto, spessa 8 mm; montante alto 248,8 mm. Vano regolabile %s × %s × %s mm, porta tre telecomandi %s, culla per occhiali larga %s mm.</p>" % (n(wi), n(ti), n(hi), misura("P10_Porta_Tre_Telecomandi.stl"), n(cu["larghezza"]))
g["groups"] = {k: base["groups"][k] for k in ("Basamento", "Montante", "Portapenne")}
g["groups"].update({"Occhiali": {"color": "#4aa3b5"}, "Moduli": {"color": "#8a6fb0"}, "Paratie": {"color": "#d9793a"}})
g["parts"], g["steps"] = parts, steps
g["steps_section"] = {"eyebrow": "01 / Montaggio", "h2": "Infila, fissa, avvita, aggancia.", "intro_html": "Davanti è il lato del portapenne; sinistra e destra si intendono guardando da lì. Serve un cacciavite a croce e due viti autofilettanti a testa svasata 4 × 20 mm; niente colla."}
g["map"] = {"eyebrow": "02 / Sigle", "h2": "{Pezzi_parola} pezzi.", "cards": carte}
g["print"] = {"eyebrow": "03 / Stampa", "h2": "{stampe} stampe, senza supporti.", "profiles": profili,
    "common_html": "<b>Profilo comune:</b> PETG, ugello 0,4 mm, strato 0,20 mm, 5 strati sopra e 3 sotto, niente supporti. È un <b>punto di partenza da verificare</b>: portapenne largo con la sua vite, portaocchiali, vano regolabile, portapenne da fianco, attacco frontale, porta tre telecomandi e base allargata non sono ancora stati stampati. STL in millimetri, scala 100%, già orientati.",
    "note_html": base["print"]["note_html"] + " Per le paratie il gioco è <code>PA_GAP</code> in <code>blender/costruisci_occhiali.py</code>: prova prima un vano solo."}
g["notes"] = dict(base["notes"], cards=nb)
g["configurations"] = {"eyebrow": "00 / Componi", "h2": "Che cosa ci metti?",
    "intro_html": "Sinistra e destra guardando lo stand dal davanti.",
    "choices": [{"key": "davanti", "label": "In alto", "default": "occhiali", "options": [
                    {"id": "occhiali", "label": "Occhiali", "detail": "culla per occhiali piegati", "parts": ["P02O", "P06"]},
                    {"id": "controller", "label": "Controller", "detail": "braccio per un controller PS5", "parts": ["P02"]}]},
                {"key": "centro", "label": "Davanti", "default": "penne", "options": scelte("centro")},
                {"key": "sinistra", "label": "Sinistra", "default": "tre", "options": scelte("sinistra")},
                {"key": "destra", "label": "Destra", "default": "regolabile", "options": scelte("destra")}],
    "switches": [{"key": "fori_penne", "label": "Fori", "default": True, "parts": ["P03"], "at": {"size": "P03"}}]
              + [{"key": "fori_tre" + s, "label": "Fori", "default": False, "parts": ["P10" + s], "at": {"choice": lato}} for lato, s in POSTI]
              + [{"key": "fori_fianco" + s, "label": "Fori", "default": True, "parts": ["P12" + s], "at": {"choice": lato}} for lato, s in LATI],
    "warnings": [{"when": {"centro": a, lato: b}, "text": "Davanti %s e %s %s si toccano: cambiane uno." % (NOMI[a], DOVE[lato], NOMI[b])}
                 for a in FR for b, d in dav["moduli"][a]["fianchi"].items() if d < 1 for lato, _ in LATI],
    "sizes": [{"part": "P01", "label": "Diametro base", "default": int(DB), "detail": "La Kobra S1 arriva a 250.",
               "need": [{"when": uno("tre"), "min": D_TRE}, {"when": uno("regolabile"), "min": 206}] + [{"when": {"centro": a}, "min": 2 * math.ceil(dav["moduli"][a]["raggio"] + 2)} for a in FR],
               "small": "Troppo piccola: qualcosa sporge dal bordo."},
              {"part": "P03", "label": "Diametro portapenne", "default": int(lar["base"]), "detail": "La vite è sempre la stessa.",
               "max_by": [{"when": {lato: tipo}, "max": lar["massimi"][tipo], "why": "a %s c'è %s" % (lato, NOMI[tipo])} for lato, _ in LATI for tipo in NOMI]
                         + [{"of": "P01", "mul": 0.5, "add": lar["fisso"] // 2 + int(lar["centro"][0]), "why": "per andare oltre allarga la base"}],
               "shift": {"beyond": lar["fisso"], "by": 0.5, "parts": ["P03", "P11"], "slide": "P01", "name": "portapenne"}}]}
g["files"]["links"] += [{"label": "File Blender con occhiali e vani", "href": "blender/Stand_Occhiali.blend"}, {"label": "Misure, verifiche e incroci fra i moduli", "href": "dati/geometria_occhiali.json"}]
g["accessories"] = dict(base["accessories"], file="dati/accessori_guida.json", attach="P03", tip="Controller, occhiali, cuffie, penne, telecomandi e custodia: solo per vedere gli ingombri")
with open(os.path.join(QUI, "guida_spec.json"), "w", encoding="utf-8") as f:
    json.dump(g, f, ensure_ascii=False, indent=1)
