# Stand Controller PS5

Stand da scrivania ricavato dal "Dual PS5 Controller stand": un controller sul braccio alto, cuffie sul gancio, portapenne avvitato alla base al posto del controller basso e, sui due fianchi del montante, un porta-telecomando e una culla per la custodia delle HUAWEI FreeBuds 3, agganciati a coda di rondine e appoggiati alla base. Apri **guida.html** per la vista 3D, il montaggio e la lista di stampa.

**Guida di stampa e montaggio:** https://maxeo.github.io/3dprint-guide/stand-ps5/guida.html

## Contenuto

- `guida.html`: istruzioni, parametri di stampa e vista 3D interattiva
- `stl/`: i pezzi da stampare, orientati per la stampa. Stand originale, una copia ciascuno:
  - `P01_Base` (basamento): base originale allargata da Ø180 a Ø190 + madrevite incassata Ø41,8 profonda 6 mm (passo 2,5) + sede del tenone 29,1 × 64,8 mm (0,1 mm di gioco per lato, nascosta sotto il piede) + due fori svasati per le viti
  - `P02_Sostegno` (montante): holder originale senza il braccio basso, tenone ristretto di 2 mm per lato (la spalla copre la sede; gradino a 45° sul lato del piatto), due fori guida Ø3,3 per le viti e una guida a coda di rondine su ciascun fianco (10 mm in faccia, profonda 4, chiusa in basso)
  - `P03_Portapenne`: a botte Ø45–48 × 90, parete forata a celle di Voronoi, vite Ø41 sul fondo (gioco radiale 0,4 mm)
  - `P04_Portatelecomando`: tasca inclinata di 20° per un telecomando 37,5 × 14,3 × 150,7 mm, con lingua a coda di rondine (0,2 mm di gioco), appoggiato alla base; va sul fianco +Y
  - `P05_Porta_FreeBuds`: culla della custodia in piedi con le facce parallele al montante, alta 34 mm, intaglio a U sulla sponda esterna, lingua a coda di rondine; appoggiata alla base sul fianco -Y (dietro, sotto le cuffie, non c'è più niente)
- Pezzi a scelta: nella guida si compone lo stand scegliendo in alto (controller o occhiali), davanti (portapenne, oppure un telecomando, tre telecomandi, vano regolabile o FreeBuds 3 sull'attacco frontale), sinistra e destra (tre telecomandi, vano regolabile, un telecomando, FreeBuds 3, portapenne, niente), diametro della base e del portapenne, fori sì o no. La guida segnala le combinazioni in cui due moduli si toccano.
  - `P01_Base_Occhiali`: base a Ø240 con la madrevite 10,5 mm più avanti, per il portapenne largo. Per un altro diametro (200–400 mm) si scrive la misura nella guida e si scarica l'STL da lì; servono almeno 210 mm con i tre telecomandi, 206 col vano regolabile; per i moduli davanti lo dice la guida
  - `P03_Portapenne_Largo` (e `_Liscio`, senza fori) con `P11_Vite_Portapenne`: il portapenne ha un foro con un bordino sul fondo; la vite si infila dall'alto, lo tiene e si avvita nella base, lasciandolo girare. Lo STL è Ø64; dalla guida si scarica da 56 fino a 100 mm (il massimo dipende dai moduli sui fianchi e dalla base), con la vite sempre uguale. Fino a 70 mm va bene qualsiasi base; oltre, la madrevite avanza e la base va scaricata con lo stesso diametro di portapenne
  - `P02_Sostegno_Occhiali`: montante senza il braccio del controller, con una guida a coda di rondine sulla faccia anteriore
  - `P06_Portaocchiali`: culla larga 110 mm per occhiali piegati, spessi fino a 46 mm
  - `P07_Vano_Regolabile`: 82 × 38 × 40 mm, da adattare con una `P08_Paratia_Spessore` e due `P09_Paratia_Larghezza`
  - `P10_Porta_Tre_Telecomandi` (sinistra) e `P10_Porta_Tre_Telecomandi_Destra` (specchiato): pezzo unico liscio dalla forma continua, inclinato di 20° verso l'esterno; Fire TV (38 × 18,1 mm) e il terzo (37,5 × 14,3) affiancati dietro e rialzati di 22 mm, Sky (49 × 27,5) davanti; 2,5 mm di gioco totale per tasca. I file `_Traforato` sono la versione coi fori
  - `P12_Portapenne_Fianco` (e `_Liscio`): portapenne da agganciare a un fianco, vano 58 × 36 × 80 mm, inclinato di 20°; va su entrambi i lati
  - `P13_Attacco_Frontale`: al posto del portapenne centrale; lo stringe la stessa `P11_Vite_Portapenne`, il retro piatto a 0,3 mm dal montante non lo lascia girare e davanti ha la guida a coda di rondine dei fianchi, per gli stessi moduli
- Viteria: 2 viti autofilettanti a testa svasata 4 × 20 mm, da sotto la base nel piede del montante
- `blender/Stand_Controller_PS5.blend`: assieme (collezione `PEZZI_MONTATI`), originali (`ORIGINALE`, nascosta) e accessori di riferimento (`RIFERIMENTI`: DualSense, custodia FreeBuds 3, cinque penne, cuffie d'esempio, telecomando)
- `blender/costruisci.py`: genera .blend, STL e `dati/geometria.json` dagli originali (anche come testo nel .blend)
- `blender/costruisci_occhiali.py`: esegue `costruisci.py` e poi genera i pezzi per occhiali e vani e controlla gli incroci fra tutti i moduli (`Stand_Occhiali.blend`, STL, `dati/geometria_occhiali.json`)
- `blender/accessori.py`: forme semplificate degli accessori, solo per vedere gli ingombri; il controller è appoggiato alla quota in cui tocca il braccio
- `dati/`: `spec_controller.json` (testi dello stand originale, scritti a mano), `scrivi_spec.py` (scrive le scelte in `guida_spec.json` e `accessori_guida.json`), `geometria.json` (ingombri, volumi, giochi, mesh chiuse), `accessori.json` e `accessori_occhiali.json` (mesh degli accessori delle due versioni), `base_libera.json` (base che la guida allarga al diametro scelto), `portapenne_libero.json` e `portapenne_liscio_libero.json` (lo stesso per il portapenne)
- `originale/telecomandi/`: foto con le misure al calibro di Sky e Fire TV (solo in locale, non nel repo)
- `originale/`: i due 3mf scaricati, le loro mesh in STL, l'anteprima e `riferimento_portapenne_voronoi.stl`, il vaso a Voronoi da cui viene lo stile del portapenne (semplificato da 5,8 milioni a 29 000 triangoli)

Rigenerare i pezzi e la guida:

```
blender -b --factory-startup --python blender/costruisci_occhiali.py
python dati/scrivi_spec.py
python ~/.claude/skills/guida-stampa-3d/scripts/build_guide.py dati/guida_spec.json
```

## Note

- 22/12/2026: corretto lo smusso di `P05_Porta_FreeBuds`, che agli angoli usciva di sbieco. Portapenne largo con la sua vite, portapenne da fianco, attacco frontale, pezzi per occhiali, vano e tre telecomandi e la base allargata non sono ancora stati stampati; il terzo telecomando ha le misure di quello già usato nello stand, le lunghezze di Sky e Fire TV sono lette dal metro.
- Custodia FreeBuds 3: Ø60,9 × 21,8 mm dalla scheda Huawei; tasca Ø62 × 23 mm. Da verificare sulla custodia reale: se non va si ristampa solo il modulo.
- Prima stampa (31/10/2026): filetto del portapenne e posizione delle viti ok. Rivisti: gioco del montante nella sede (tenone ristretto, si vedeva la sede ai fianchi), sede della vecchia culla tolta, porta-telecomando che restava 3 mm sopra la base, culla spostata dal retro (sotto le cuffie) al fianco libero. Da ristampare: base, montante, porta-telecomando, porta-FreeBuds.
- Per montare o spostare i moduli va tolto il controller: la lingua entra dall'alto, dove la guida esce dal bordo anteriore del montante.
- La colonna sdraiata misura 248,8 mm: sul piatto da 250 va messa in diagonale.
