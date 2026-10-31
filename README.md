# Stand Controller PS5

Stand da scrivania ricavato dal "Dual PS5 Controller stand": un controller sul braccio alto, cuffie sul gancio, portapenne avvitato alla base al posto del controller basso e, sui due fianchi del montante, un porta-telecomando e una culla per la custodia delle HUAWEI FreeBuds 3, agganciati a coda di rondine e appoggiati alla base. Apri **guida.html** per la vista 3D, il montaggio e la lista di stampa.

**Guida di stampa e montaggio:** https://maxeo.github.io/3dprint-guide/stand-ps5/guida.html

## Contenuto

- `guida.html`: istruzioni, parametri di stampa e vista 3D interattiva
- `stl/`: i 5 pezzi da stampare, una copia ciascuno, orientati per la stampa
  - `P01_Base` (basamento): base originale allargata da Ø180 a Ø190 + madrevite incassata Ø41,8 profonda 6 mm (passo 2,5) + sede del tenone 29,1 × 64,8 mm (0,1 mm di gioco per lato, nascosta sotto il piede) + due fori svasati per le viti
  - `P02_Sostegno` (montante): holder originale senza il braccio basso, tenone ristretto di 2 mm per lato (la spalla copre la sede; gradino a 45° sul lato del piatto), due fori guida Ø3,3 per le viti e una guida a coda di rondine su ciascun fianco (10 mm in faccia, profonda 4, chiusa in basso)
  - `P03_Portapenne`: a botte Ø45–48 × 90, parete forata a celle di Voronoi, vite Ø41 sul fondo (gioco radiale 0,4 mm)
  - `P04_Portatelecomando`: tasca inclinata di 20° per un telecomando 37,5 × 14,3 × 150,7 mm, con lingua a coda di rondine (0,2 mm di gioco), appoggiato alla base; va sul fianco +Y
  - `P05_Porta_FreeBuds`: culla della custodia in piedi con le facce parallele al montante, alta 34 mm, intaglio a U sulla sponda esterna, lingua a coda di rondine; appoggiata alla base sul fianco -Y (dietro, sotto le cuffie, non c'è più niente)
- Viteria: 2 viti autofilettanti a testa svasata 4 × 20 mm, da sotto la base nel piede del montante
- `blender/Stand_Controller_PS5.blend`: assieme (collezione `PEZZI_MONTATI`), originali (`ORIGINALE`, nascosta) e accessori di riferimento (`RIFERIMENTI`: DualSense, custodia FreeBuds 3, cinque penne, cuffie d'esempio, telecomando)
- `blender/costruisci.py`: genera .blend, STL e `dati/geometria.json` dagli originali (anche come testo nel .blend)
- `blender/accessori.py`: forme semplificate degli accessori, solo per vedere gli ingombri; il controller è appoggiato alla quota in cui tocca il braccio
- `dati/`: `guida_spec.json` (sorgente della guida), `geometria.json` (ingombri, volumi, giochi, mesh chiuse), `accessori.json` (mesh degli accessori per la guida) e `applica_accessori_guida.js` (aggiunge alla guida il pulsante Accessori)
- `originale/`: i due 3mf scaricati, le loro mesh in STL, l'anteprima e `riferimento_portapenne_voronoi.stl`, il vaso a Voronoi da cui viene lo stile del portapenne (semplificato da 5,8 milioni a 29 000 triangoli)

Rigenerare i pezzi e la guida:

```
blender -b --factory-startup --python blender/costruisci.py
python ~/.claude/skills/guida-stampa-3d/scripts/build_guide.py dati/guida_spec.json
node dati/applica_accessori_guida.js
```

## Note

- Custodia FreeBuds 3: Ø60,9 × 21,8 mm dalla scheda Huawei; tasca Ø62 × 23 mm. Da verificare sulla custodia reale: se non va si ristampa solo il modulo.
- Prima stampa (31/10/2026): filetto del portapenne e posizione delle viti ok. Rivisti: gioco del montante nella sede (tenone ristretto, si vedeva la sede ai fianchi), sede della vecchia culla tolta, porta-telecomando che restava 3 mm sopra la base, culla spostata dal retro (sotto le cuffie) al fianco libero. Da ristampare: base, montante, porta-telecomando, porta-FreeBuds.
- Per montare o spostare i moduli va tolto il controller: la lingua entra dall'alto, dove la guida esce dal bordo anteriore del montante.
- La colonna sdraiata misura 248,8 mm: sul piatto da 250 va messa in diagonale.
