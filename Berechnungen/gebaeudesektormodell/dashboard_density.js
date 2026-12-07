
// National electricity comparison only. Expects `S` injected by the notebook.
const root = document.getElementById('sector-dashboard');
const mount = root?.querySelector('#sd-content');
if (!mount) throw new Error('Missing #sd-content container');

const esc = value => String(value).replace(/[&<>"']/g, char => ({
  '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'
}[char]));
const fmt = value => Number.isFinite(value)
  ? new Intl.NumberFormat('de-DE', { maximumFractionDigits: 2 }).format(Math.abs(value) < 0.005 ? 0 : value)
  : '–';

mount.innerHTML = `
<style>
#sector-dashboard { font: 15px/1.5 system-ui, sans-serif; color: #203b49; max-width: 1200px; margin: 0 auto; padding: 20px; }
#sector-dashboard * { box-sizing: border-box; }
#sector-dashboard h2 { margin: 4px 0 8px; font-size: 24px; }
#sector-dashboard h3 { margin: 0 0 6px; font-size: 18px; }
#sector-dashboard p { margin: 8px 0 14px; }
#sector-dashboard .sd-eyebrow { font-size: 12px; letter-spacing: .12em; color: #127b78; font-weight: 700; }
#sector-dashboard .sd-muted { color: #536a76; font-size: 13px; }
#sector-dashboard .sd-panel { border: 1px solid #d5e1e5; border-radius: 12px; padding: 18px; margin: 16px 0; background: #fff; }
#sector-dashboard .sd-controls { display: grid; grid-template-columns: repeat(3, minmax(180px, 1fr)); gap: 20px; }
#sector-dashboard button { margin: 6px 8px 0 0; padding: 8px 12px; border: 1px solid #aabfc9; border-radius: 6px; background: #f0f5fa; color: #203b49; cursor:pointer; }
#sector-dashboard button:disabled { opacity:.5; cursor:default; }
#sector-dashboard label { display: block; font-size: 13px; font-weight: 600; }
#sector-dashboard select, #sector-dashboard input { width: 100%; margin-top: 6px; }
#sector-dashboard select { padding: 9px; border: 1px solid #aabfc9; border-radius: 5px; background: white; color: #203b49; }
#sector-dashboard input[type=range] { accent-color: #126663; }
#sector-dashboard table { width: 100%; border-collapse: collapse; font-size: 14px; }
#sector-dashboard th, #sector-dashboard td { padding: 8px 6px; text-align: right; border-bottom: 1px solid #d5e1e5; }
#sector-dashboard th:first-child { text-align: left; }
#sector-dashboard .sd-chart svg { display: block; width: 100%; height: auto; }
#sector-dashboard .sd-legend { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 5px 12px; margin: 8px 0 16px; }
#sector-dashboard .sd-legend-item { display: flex; align-items: center; gap: 7px; font-size: 12px; }
#sector-dashboard .sd-swatch { flex: 0 0 12px; width: 12px; height: 12px; border-radius: 2px; }
#sector-dashboard .sd-note { padding: 12px 15px; background: #f0f5fa; border-left: 4px solid #377b99; }
#sector-dashboard .sd-error { color: #a44736; }
#sector-dashboard details summary { cursor: pointer; }
#sector-dashboard pre { white-space: pre-wrap; overflow-wrap: anywhere; font-size: 12px; }
@media (max-width: 720px) {
  #sector-dashboard .sd-controls { grid-template-columns: 1fr; gap: 12px; }
  #sector-dashboard .sd-legend { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}
</style>
<p class="sd-eyebrow">ÖSTERREICH · V4.2 · 04.12.2026</p>
<h2>Nationales Energiesystem und Gebäudesektor</h2>
<div class="sd-controls"><label>Referenz für den Stromvergleich<select id="sd-ref"></select></label><label>Einheit der Übersicht<select id="sd-unit"><option>TWh</option><option>PJ</option></select></label></div><div id="sd-overview" class="sd-panel"></div>
<div class="sd-panel">
  <div class="sd-controls">
    <label>Sektorszenario <select id="sd-scenario" title="Gelieferte Szenarioflächen und Typenkennwerte. Bestand 2024 ist eine zeitliche Referenz; Zielvergleich ist Transition 2040 V4.2."></select></label>
    <label>Freiflächenanteil an nationaler PV: <span id="sd-pv-label"></span>
      <input id="sd-pv-share" type="range" min="0" max="100" value="0" step="0.01" title="Anteil der nationalen PV-Erzeugung außerhalb der Gebäude. Mehr Freiflächen-PV senkt die dem Gebäude zugeordnete PV und erhöht die zentrale Restdeckung; die nationale PV-Summe bleibt konstant.">
    </label>
    <label>MIV-Anteil am Verkehrsstrom: <span id="sd-miv-label"></span>
      <input title="MIV-Anteil am Verkehrsstrom. Bedarf und zentrale Restdeckung ändern sich gleich stark. Der reine Gebäudevergleich bleibt unverändert." id="sd-miv" type="range" min="0" max="100" value="80" step="1">
    </label>
  </div>
</div>
<div class="sd-panel">
  <h3>Gebäudestrom und PV · Transition als feste Referenz [PJ/a]</h3>
  <p>Lieferung 04.12.2026 · V4.2 · Betriebsstrom ohne EV</p>
  <div id="sd-building-comparison"></div>
  <div id="sd-building-chart" class="sd-chart"></div>
  <p id="sd-calibration" class="sd-note"></p>
  <button id="sd-fit-balance" type="button" title="Berechnet f = 1 − (PV Bottom-up − Bedarf Bottom-up + Bedarf Top-down) / nationale PV. Gleicht nur den Saldo an, nicht die Einzelgrößen.">Saldo angleichen</button>
  <button id="sd-fit-pv" type="button" title="Berechnet f = 1 − Gebäude-PV Bottom-up / nationale PV. Zeigt die zum simulierten Gebäude-PV-Ertrag passende nationale Zuordnung.">Gebäude-PV angleichen</button>
  <button id="sd-export" type="button" title="Speichert Szenario, Allokationsparameter, Ergebnisse und Quelldaten-Hashes als JSON.">Einstellung als JSON speichern</button>
</div>
<div class="sd-panel">
  <h3>Nationale Strombilanz [PJ/a]</h3>
  <p class="sd-muted">Top-down: Gesamtsystem (Bedarf und Erzeugung). Bottom-up: Gebäudestrom und Gebäude-PV zuzüglich MIV-Allokation und zentraler Restdeckung.</p>
  <div id="sd-national-chart" class="sd-chart" role="group" aria-label="Gestapelte Strombilanzen"></div>
  <div id="sd-national-legend" class="sd-legend"></div>
  <p id="sd-comparison"></p>
  <p id="sd-national-note" class="sd-note"></p>
</div>
<div class="sd-panel"><h3>Flächen und Anwendungen</h3>
<label>Flächen nach <select id="sd-area"><option>geometry</option><option>quality</option><option>energy</option><option>pv</option><option>weather</option></select></label><div id="sd-mix"></div>
<label>Nutzung<select id="sd-use"><option>Gesamt</option><option>Haushalte</option><option>Nichtwohnen</option></select></label><div id="sd-anwendungen_vergleich"></div><h3>Endenergie ohne Umgebungswärme</h3><p>UBA REP-0880, Tab. 17 nennt 78 PJ Fernwärme für Gebäude 2040. Die 129 PJ „Wärme“ in UBA_Transition!D8 haben eine andere Bezeichnung und bleiben separat.</p><div id="sd-energietraeger_vergleich"></div></div>
<details class="sd-panel"><summary>Flächenströme 2024–2040 · beide Zustände</summary><p>Ein zulässiger Pfad. Raten bezogen auf die Ausgangs-NGF, Überschneidungen möglich. Sankeys im Analyse-Notebook, Abschnitt 10.</p><div id="sd-rates"></div></details>
<div class="sd-panel"><h3>Beitrag der Zielerreicher</h3><div id="sd-peq"></div>
<p>NGF und PV als Anteile am gewählten Gesamtbestand. Deckungsbeitrag = positiver Gruppensaldo / Summe der Defizite außerhalb der Gruppe. Die PE-Schwelle gilt für Typenflächen. Reale Quartiersgrenzen und eine separate Mobilitätsbewertung fehlen.</p>
<h3>Typen untersuchen</h3><div id="sd-filters" class="sd-controls"></div><p id="sd-stats" class="sd-note"></p><button id="sd-csv">Alle Treffer als CSV</button><p>Die 100 flächengrößten Treffer. Filter gelten nur für diesen Abschnitt.</p><div id="sd-hits"></div></div>
<details class="sd-panel">
  <summary>Quellen und Datengrundlage</summary><div id="sd-refs"></div>
  <p id="sd-sources" class="sd-muted"></p>
  <pre id="sd-audit"></pre>
</details>
<p id="sd-error" class="sd-error" role="alert"></p>
`;

const el = id => root.querySelector('#sd-' + id);
const scenarios = Object.keys(S.scenarios);
if (!scenarios.length) throw new Error('No scenarios available');

el('scenario').innerHTML = scenarios.map(name =>
  `<option value="${esc(name)}">${esc(name.replaceAll('_', ' '))}</option>`
).join('');
el('scenario').value = scenarios.includes(S.start) ? S.start : scenarios[0];

const palette = {
  'Gebäude': '#437caa', 'MIV': '#9563b1', 'Übriger Verkehr': '#b39cc5',
  'Industrie': '#64798d', 'Landwirtschaft': '#a9a653',
  'Energiebranche': '#84846c', 'Netzverluste': '#bd8a63',
  'Umwandlung': '#9d735d', 'Nettoexport': '#b1bbc2',
  'Gebäude-PV': '#e4b936', 'Freiflächen-PV': '#b5952d',
  'Wasserkraft': '#3994bb', 'Wind': '#67b7b2', 'Biomasse': '#7c9a4b',
  'Geothermie': '#bb795b', 'H₂-Strom': '#9bc7cb', 'Fossil': '#5e6169',
  'Zentrale Restdeckung': '#63a47c', 'Zentraler Fehlbetrag': '#b75a46'
};

const tab = (rows,limit=100) => {
 if (!rows.length) return '<p>Keine Treffer</p>';
 const keys=Object.keys(rows[0]);
 return '<div style="overflow:auto;max-height:460px"><table><thead><tr>'+keys.map(k=>'<th>'+esc(k)+'</th>').join('')+'</tr></thead><tbody>'+rows.slice(0,limit).map(r=>'<tr>'+keys.map(k=>'<td>'+(typeof r[k]==='number'?fmt(r[k]):esc(r[k]??'–'))+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>';
};
const T=S.tables;
const filters=['geometry','quality','energy','pv'];
const options=(values)=>values.map(x=>'<option>'+esc(x)+'</option>').join('');
const nationalRows=T.szenarienvergleich;
el('ref').innerHTML=options(nationalRows.slice(0,-1).map(r=>r.Szenario));
el('ref').value='transition_2040';
el('unit').value='TWh';
function overview(){
 const unit=el('unit').value, factor=unit==='PJ'?3.6:1;
 const ref=nationalRows.find(r=>r.Szenario===el('ref').value);
 const gap=(nationalRows.at(-1).Gebäudestrom-ref.Gebäudestrom)*factor;
 const rows=nationalRows.map(r=>Object.fromEntries(Object.entries(r).map(([k,v])=>[k,typeof v==='number'?v*factor:v])));
 el('overview').innerHTML='<h3>Österreich 2040 · '+unit+'/a</h3><p class="sd-note">Gebäudestrom Bottom-up gegenüber '+esc(ref.Szenario)+' · '+(gap>0?'+':'')+fmt(gap)+' '+unit+'/a</p>'+tab(rows)+
 '<p>Bottom-up ersetzt nur den Gebäudestrom in der veröffentlichten Transition-Summe. Nationale PV umfasst auch Freiflächen. Leere Felder liegen außerhalb des Vergleichs.</p>'+
 '<h3>Implizites Nutzerstrombudget · Transition 2040</h3>'+tab(T.nutzerstrombudget)+
 '<p class="sd-muted">Bei unverändertem technischem Strombedarf. Der berechnete Abstand lässt offen, wie viel davon auf Geräte, Effizienz oder Suffizienz entfällt.</p>';
}
el('ref').onchange=el('unit').onchange=overview;
overview();
el('refs').innerHTML=tab(T.fundstellen)+tab(T.quellen,1000);
el('rates').innerHTML=tab(T.massnahmenraten.filter(x=>['Rate','Extern','Summe'].includes(x.Ebene)));
el('filters').innerHTML=filters.map((k,i)=>'<label>'+['Geometrie','Hülle','Versorgung','PV'][i]+'<select id="sd-'+k+'"><option value="">Alle</option>'+options([...new Set(S.types.map(r=>r[i+1]))].sort())+'</select></label>').join('');
let hits=[];
function details(name){
 const area=el('area').value;
 el('mix').innerHTML=tab(T.flaechenmix.filter(x=>x.Szenario===name&&x.Merkmal===area));
 const use=el('use').value;
 for(const k of ['anwendungen_vergleich','energietraeger_vergleich'])
  el(k).innerHTML=tab(T[k].filter(x=>x.Szenario_ID===name&&x.Bereich===use));
 el('peq').innerHTML=tab(T.peq_beitrag.filter(x=>x.Szenario===name));
 const values=filters.map(k=>el(k).value);
 hits=S.types.filter(r=>r[0]===name&&values.every((v,i)=>!v||r[i+1]===v)).sort((a,b)=>b[5]-a[5]);
 const sum=f=>hits.reduce((s,r)=>s+f(r),0);
 const ngf=sum(r=>r[5]);
 el('stats').textContent=hits.length+' Typen · '+fmt(ngf/1e6)+' Mio. m² NGF · '+fmt(sum(r=>r[6])/1e9)+' TWh/a Saldo · '+fmt(100*sum(r=>r[8]>=0?r[5]:0)/ngf)+' % PE-Ziel erreicht · '+fmt(100*sum(r=>r[9]*r[5])/ngf)+' % mit GFZ-Gewichtung 2021';
 el('hits').innerHTML=tab(hits.slice(0,100).map(r=>Object.fromEntries(S.fields.slice(1).map((k,i)=>[k,r[i+1]]))));
}
for(const k of [...filters,'area','use']) el(k).onchange=()=>details(el('scenario').value);
el('csv').onclick=()=>{
 const a=document.createElement('a');
 a.href=URL.createObjectURL(new Blob(['\ufeff'+[S.fields,...hits].map(r=>r.join(';')).join('\n')],{type:'text/csv;charset=utf-8'}));
 a.download='Typen-V42.csv';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000);
};
function render() {
  const name = el('scenario').value;
  const original = S.scenarios[name];
  const bu=original; details(name);
  const g = S.national_full.g;
  const d = S.national_full.d;
  const f = Number(el('pv-share').value) / 100;
  const p = 1 - f;
  const mivShare = Number(el('miv').value) / 100;

  if (!bu || !g || !d) throw new Error('Scenario or national reference data missing');
  const buPV = bu.pv_pj;
  const buD = bu.demand_pj;
  const tdPV = g.pv * p;
  const tdD = d.gebaeude;
  const miv = d.verkehr * mivShare;
  el('building-comparison').innerHTML = `<table><thead><tr><th>Größe</th><th>Top-down</th><th>Bottom Up</th><th>Δ zu Top-down</th></tr></thead><tbody>${[
    ['Bedarf', tdD, buD, original.demand_pj], ['PV-Erzeugung', tdPV, buPV, original.pv_pj], ['Saldo: PV − Bedarf', tdPV - tdD, buPV - buD, original.pv_pj-original.demand_pj]
  ].map(([label, td, bottom, initial]) => `<tr><th scope="row">${label}</th><td>${fmt(td)}</td><td>${fmt(bottom)}</td><td title="Typologisch minus Top-down: ${fmt(bottom)} − (${fmt(td)})">${fmt(bottom - td)}</td></tr>`).join('')}</tbody></table>`;

  const fBalance = 1 - (buPV - buD + tdD) / g.pv;
  const fPV = 1 - buPV / g.pv;
  const feasible = value => Number.isFinite(value) && value >= 0 && value <= 1;
  el('fit-balance').disabled = !feasible(fBalance);
  el('fit-pv').disabled = !feasible(fPV);
  el('fit-balance').dataset.value = fBalance * 100;
  el('fit-pv').dataset.value = fPV * 100;
  const scope = name === 'Bestand_2024_v4_2red' ? 'Bestand 2024: Vergleich mit 2040 nur zur Einordnung. ' : '';
  el('calibration').textContent = scope +
    `Freiflächenanteil zur Saldoangleichung: ${fmt(fBalance * 100)} %${feasible(fBalance) ? '' : ' (außerhalb 0–100 %, nicht umsetzbar)'}. ` +
    `Zur simulierten Gebäude-PV passende Zuordnung: ${fmt(fPV * 100)} %${feasible(fPV) ? '' : ' (außerhalb 0–100 %, nicht umsetzbar)'}. ` +
    `Bedarfsabstand: ${fmt(buD - tdD)} PJ/a. Die Differenz der beiden Anteile (${fmt((fBalance - fPV)*100)} Prozentpunkte) entspricht diesem Bedarfsabstand geteilt durch die nationale PV. ` +
    `Saldoangleichung ist keine Bestätigung der Effizienz oder des physischen PV-Ausbaus.`;
  // Building-only view makes the scale and signs explicit beside the national comparison.
  const series = [['Top-down', tdD, tdPV], ['Bottom Up', original.demand_pj, original.pv_pj]];
  const extent = Math.max(1, tdD, tdPV, buD, buPV, original.demand_pj, original.pv_pj);
  const low = Math.min(0, tdPV-tdD, buPV-buD, original.pv_pj-original.demand_pj);
  const yBuilding = value => 235 - (value-low)/(extent-low)*195;
  let buildingSVG = '<svg viewBox="0 0 720 300" role="img" aria-label="Gebäudestrom: Bedarf und PV als Säulen, Saldo als Punkt">';
  buildingSVG += `<line x1="55" x2="690" y1="${yBuilding(0)}" y2="${yBuilding(0)}" stroke="#64798d"/>`;
  series.forEach(([label, demand, pv], i) => {
    const x = 165 + i*295;
    [[demand, palette['Gebäude'], 'Bedarf'], [pv, palette['Gebäude-PV'], 'PV']].forEach(([value, color, title], j) => {
      const bx = x+j*65;
      buildingSVG += `<rect x="${bx}" y="${yBuilding(value)}" width="50" height="${yBuilding(0)-yBuilding(value)}" fill="${color}"><title>${label} ${title}: ${fmt(value)} PJ/a</title></rect>`;
      buildingSVG += `<text x="${bx+31}" y="${yBuilding(value)-7}" text-anchor="middle" font-size="13">${fmt(value)}</text><text x="${bx+31}" y="260" text-anchor="middle" font-size="12">${title}</text>`;
    });
    buildingSVG += `<circle cx="${x+70}" cy="${yBuilding(pv-demand)}" r="6" fill="#127b78"><title>${label} Saldo = PV − Bedarf: ${fmt(pv-demand)} PJ/a</title></circle><text x="${x+85}" y="${yBuilding(pv-demand)+5}" font-size="12">Saldo ${fmt(pv-demand)}</text><text x="${x+70}" y="285" text-anchor="middle" font-size="14">${label}</text>`;
  });
  buildingSVG += '<text x="55" y="18" font-size="13">PJ Strom/a · ohne Mobilität</text></svg>';
  el('building-chart').innerHTML = buildingSVG;

  // Same allocation assumptions as in the previous national() chart.
  const otherDemand = d.industrie + d.landwirtschaft + d.verbrauch_sektor_energie
    + d.transportverluste + d.umwandlungseinsatz;
  const central = g.hydro + g.wind + g.biomass + g.geothermal
    + g.hydrogen_electricity + g.fossil + g.pv * (1 - p);
  const netExportAssumption = S.net_export_pj;
  const credit = central - otherDemand - (d.verkehr - miv) - netExportAssumption;

  el('pv-label').textContent = `${fmt(f * 100)} %`;
  el('miv-label').textContent = `${fmt(mivShare * 100)} %`;

  const columns = [
    {title: 'Top-down Bedarf', parts: [
      ['Gebäude', tdD], ['MIV', miv], ['Übriger Verkehr', d.verkehr - miv],
      ['Industrie', d.industrie], ['Landwirtschaft', d.landwirtschaft],
      ['Energiebranche', d.verbrauch_sektor_energie], ['Netzverluste', d.transportverluste],
      ['Umwandlung', d.umwandlungseinsatz], ['Nettoexport', netExportAssumption]
    ]},
    {title: 'Top-down Deckung', parts: [
      ['Gebäude-PV', tdPV], ['Wasserkraft', g.hydro], ['Wind', g.wind],
      ['Biomasse', g.biomass], ['Geothermie', g.geothermal],
      ['H₂-Strom', g.hydrogen_electricity], ['Fossil', g.fossil],
      ['Freiflächen-PV', g.pv * (1 - p)]
    ]},
    {title: 'Bottom-up Bedarf', parts: [
      ['Gebäude', buD], ['MIV', miv], ['Zentraler Fehlbetrag', Math.max(-credit, 0)]
    ]},
    {title: 'Bottom-up Deckung', parts: [
      ['Gebäude-PV', Math.min(buPV,tdPV)], ['Zentrale Restdeckung', Math.max(credit, 0)]
    ]}
  ];

  const totals = columns.map(c => c.parts.reduce((sum, [, value]) => sum + value, 0));
  const max = Math.max(1, ...totals) * 1.12;
  const y = v => 375 - (v / max) * 335;
  const xPositions = [105, 310, 565, 770];
  const gridStep = max > 600 ? 200 : max > 300 ? 100 : 50;

  let svg = '<svg viewBox="0 0 960 445" role="img" aria-label="Vier gestapelte Strombilanzen in PJ pro Jahr">';
  for (let v = 0; v <= max; v += gridStep) {
    svg += `<line x1="66" x2="924" y1="${y(v)}" y2="${y(v)}" stroke="#dbe4e7"/>`;
    svg += `<text x="57" y="${y(v) + 4}" text-anchor="end" font-size="12">${fmt(v)}</text>`;
  }
  columns.forEach((column, i) => {
    let sum = 0;
    for (const [label, value] of column.parts) {
      if (value <= 0) continue;
      const h = value / max * 335;
      svg += `<rect x="${xPositions[i]}" y="${y(sum + value)}" width="108" height="${h}" fill="${palette[label]}">`;
      svg += `<title>${esc(label)}: ${fmt(value)} PJ/a</title></rect>`;
      sum += value;
    }
    svg += `<text x="${xPositions[i] + 54}" y="${y(sum) - 11}" text-anchor="middle" font-size="14" font-weight="600">${fmt(sum)}</text>`;
    svg += `<text x="${xPositions[i] + 54}" y="406" text-anchor="middle" font-size="13">${esc(column.title)}</text>`;
  });
  svg += '<text x="66" y="20" font-size="13">PJ Strom/a · einheitlicher Maßstab</text></svg>';
  el('national-chart').innerHTML = svg;

  const labels = [...new Set(columns.flatMap(c => c.parts.filter(([, value]) => value > 0).map(([label]) => label)))];
  el('national-legend').innerHTML = labels.map(label =>
    `<span class="sd-legend-item"><span class="sd-swatch" style="background:${palette[label]}"></span>${esc(label)}</span>`
  ).join('');

  el('comparison').textContent =
    `Gebäude-PV: Bottom-up ${fmt(buPV)} vs. Top-down ${fmt(tdPV)} PJ/a ` +
    `(Δ ${fmt(buPV - tdPV)} PJ/a). ` +
    `Gebäudestrombedarf: Bottom-up ${fmt(buD)} vs. Top-down ${fmt(tdD)} PJ/a ` +
    `(Δ ${fmt(buD - tdD)} PJ/a). ` +
    `Gebäudesaldo: Bottom-up ${fmt(buPV - buD)} vs. Top-down ${fmt(tdPV - tdD)} PJ/a.`;

  const nationalBalance = totals[1] - totals[0];
  const extra = name === 'Bestand_2024_v4_2red' ? 'Bestand 2024 gegenüber der Referenz 2040. ' : '';
  el('national-note').textContent = extra +
    `Nationaler Modellrest: ${fmt(nationalBalance)} PJ/a. ` +
    `Nettoexport: ${fmt(netExportAssumption)} PJ/a Modellannahme (7 PJ/a in der Quelle). ` +
    `Zentrale Restdeckung: ${fmt(credit)} PJ/a; zugeordnetes Budget, keine zusätzliche nationale Erzeugung. ` +
    `Saldo Gebäude und MIV nach Zuordnung: ${fmt(totals[3]-totals[2])} PJ/a. Für die Deckung zählt höchstens die zugeordnete Gebäude-PV. Nicht zugeordneter Überschuss: ${fmt(Math.max(0,buPV-tdPV))} PJ/a. Fehlende Gebäude-PV: ${fmt(Math.max(0,tdPV-buPV))} PJ/a. Die nationale Erzeugung bleibt fix.`;
}

el('sources').textContent = (S.sources || []).map(s =>
  `${s.Quelle}, ${s.Fundstelle}: ${fmt(s.Wert_PJ)} PJ/a (${s.Datei})`
).join(' · ');
el('audit').textContent = JSON.stringify({
  data_sha256: S.data_sha256, provenance: S.provenance
}, null, 2);

function safeRender() {
  try {
    el('error').textContent = '';
    render();
  } catch (error) {
    el('error').textContent = `Dashboard-Fehler: ${error.message}`;
    console.error(error);
  }
}
for (const id of ['fit-balance', 'fit-pv']) {
  el(id).addEventListener('click', () => { el('pv-share').value = el(id).dataset.value; safeRender(); });
}
el('export').addEventListener('click', () => {
  const name = el('scenario').value;
  const result = {schema_version: 3, reference_overview: el('ref').value, unit: el('unit').value, scenario: name, free_pv_share: Number(el('pv-share').value)/100,
    miv_share: Number(el('miv').value)/100, net_export_pj: S.net_export_pj,
    bottom_up: S.scenarios[name], top_down: S.national_full, provenance: S.provenance,
    data_sha256: S.data_sha256, interpretation: 'Fixe Typenflächen, variable Allokation'};
  const url = URL.createObjectURL(new Blob([JSON.stringify(result, null, 2)], {type:'application/json'}));
  const a = document.createElement('a'); a.href = url; a.download = 'kalibrierung-' + name + '.json'; a.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
});
el('scenario').addEventListener('change', safeRender);
el('pv-share').addEventListener('input', safeRender);
el('miv').addEventListener('input', safeRender);
safeRender();