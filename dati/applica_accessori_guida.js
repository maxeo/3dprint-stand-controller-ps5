// Stand controller PS5 · aggiunge gli accessori alla vista 3D della guida.
// Da lanciare dopo build_guide.py, dalla cartella del progetto:
//     node dati/applica_accessori_guida.js
// Legge dati/accessori.json (scritto da blender/costruisci.py) e inietta in guida.html
// le mesh come copie di sola vista (fuori da lista, mappa e quantità) e un pulsante
// "Accessori" nella barra della vista, spento all'avvio.
const fs = require('fs'), path = require('path');
const root = path.join(__dirname, '..'), file = path.join(root, 'guida.html');
let html = fs.readFileSync(file, 'utf8');
if (html.includes('id="accBtn"')) { console.log('accessori già presenti: rigenera prima la guida'); process.exit(1) }
const acc = JSON.parse(fs.readFileSync(path.join(__dirname, 'accessori.json'), 'utf8'));

function rep(a, b) {
  const i = html.indexOf(a);
  if (i < 0 || html.indexOf(a, i + 1) >= 0) throw new Error('punto di aggancio non unico: ' + a.slice(0, 60));
  html = html.slice(0, i) + b + html.slice(i + a.length);
}

// copie agganciate al montante (P02): initCopies calcola le normali, visibleP le mostra solo col pulsante
const copies = acc.map(a => {
  const xs = a.vertices.map(v => v[0]), ys = a.vertices.map(v => v[1]), zs = a.vertices.map(v => v[2]);
  return { id: a.id, main: 'P02', acc: true, kind: 'mesh', label: a.label, group: 'Accessori',
    color: a.color, css_color: `rgb(${a.color.join(',')})`, vertices: a.vertices, triangles: a.triangles,
    box: [Math.min(...xs), Math.min(...ys), Math.min(...zs), Math.max(...xs), Math.max(...ys), Math.max(...zs)] };
});
const d0 = html.indexOf('const DATA='), d1 = html.indexOf('\n', d0) + 1;
if (d0 < 0 || d1 <= 0) throw new Error('DATA non trovato');
html = html.slice(0, d1) + `DATA.copies=(DATA.copies||[]).concat(${JSON.stringify(copies)});let SHOW_ACC=false;\n` + html.slice(d1);

rep('function visibleP(p){', 'function visibleP(p){if(p.acc)return SHOW_ACC&&!explode&&!(isolate&&ISO);');

const icon = '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 15v-3a8 8 0 0 1 16 0v3"/><rect x="3" y="14" width="4.5" height="6.5" rx="1.5"/><rect x="16.5" y="14" width="4.5" height="6.5" rx="1.5"/></svg>';
rep('<button class="ib" data-tip="Tratteggi', `<button class="ib" data-tip="Accessori (controller, cuffie, penne, telecomando, FreeBuds)" aria-label="Mostra gli accessori" id="accBtn" aria-pressed="false">${icon}</button><button class="ib" data-tip="Tratteggi`);

const handler = `\n$('accBtn').onclick=()=>{SHOW_ACC=!SHOW_ACC;$('accBtn').setAttribute('aria-pressed',SHOW_ACC);$('viewcaption').textContent=SHOW_ACC?'Con gli accessori: controller, cuffie, penne, telecomando e custodia FreeBuds, solo per vedere gli ingombri.':CAPTION0;requestDraw()};\n`;
const end = html.lastIndexOf('</script>');
html = html.slice(0, end) + handler + html.slice(end);

fs.writeFileSync(file, html);
console.log(`accessori aggiunti: ${copies.length} mesh, ${copies.reduce((s, c) => s + c.triangles.length, 0)} triangoli`);
