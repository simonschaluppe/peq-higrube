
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
<p class="sd-eyebrow">GEBÄUDESEKTOR · STROMBILANZ</p>
<h2>Nationales Energiesystem und Gebäudesektor</h2>
<p class="sd-muted">Top-down-Referenz 2040 im Vergleich mit dem ausgewählten Bottom-up-Gebäudeszenario. Primärenergie- und GFZ-Bewertungen sind nicht Teil dieser Darstellung.</p>
<div class="sd-panel">
  <div class="sd-controls">
    <label>Sektorszenario <select id="sd-scenario" title="Gelieferte Szenarioflächen und Typenkennwerte. Bestand 2024 ist eine zeitliche Referenz; Zielvergleich ist Transition 2040 V3."></select></label>
    <label>Freiflächenanteil an nationaler PV: <span id="sd-pv-label"></span>
      <input id="sd-pv-share" type="range" min="0" max="100" value="0" step="0.01" title="Anteil der nationalen PV-Erzeugung außerhalb der Gebäude. Mehr Freiflächen-PV senkt die dem Gebäude zugeordnete PV und erhöht die zentrale Restdeckung; die nationale PV-Summe bleibt konstant.">
    </label>
    <label>MIV-Anteil am Verkehrsstrom: <span id="sd-miv-label"></span>
      <input title="MIV-Anteil am Verkehrsstrom. Bedarf und zentrale Restdeckung ändern sich gleich stark. Der reine Gebäudevergleich bleibt unverändert." id="sd-miv" type="range" min="0" max="100" value="80" step="1">
    </label>
  </div>
</div>
<div class="sd-panel">
<h3>Bottom Up: Versorgung, Hülle und Nutzung</h3>
<p class="sd-muted">0 % Umstellung erhält den Ausgangszustand. 100 % bedeutet alle ursprünglich geeigneten WP-Flächen, nicht alle Gebäude. Die separate GFZ-/PE-Auswertung bleibt unverändert.</p>
<div class="sd-controls">
<label>WP → Fernwärme · MFH/GWB: <span id="sd-fw-label"></span><input id="sd-fw" type="range" min="0" max="100" value="0" step="1" title="Anteil der ursprünglichen Wärmepumpenfläche in MFH_2G, MFH_4G, GWB_5G und GWB_7G. Andere Versorgungen bleiben unverändert."></label>
<label>WP → Biomasse · EFH: <span id="sd-bio-label"></span><input id="sd-bio" type="range" min="0" max="100" value="0" step="1" title="Anteil der ursprünglichen Wärmepumpenfläche in EFH_1G und EFH_2G. Keine Umstellung von Fernwärme oder anderen bestehenden Versorgungen."></label>
<label>Zusätzliche Hüllverbesserung bis 2040: <span id="sd-hull-label"></span><input id="sd-hull" type="range" min="0" max="100" value="0" step="1" title="Anteil der noch unter dem gewählten Zielstandard liegenden Fläche. 0 % = Bottom Up; bereits bessere Hüllen bleiben erhalten. Keine Rücknahme ursprünglicher Sanierungen."></label>
<label>Nutzerstrom · Faktor in %: <span id="sd-plug-label"></span><input id="sd-plug" type="range" min="50" max="150" value="100" step="1" title="100 % = simulierter Nutzerstrom; 50 % halbiert und 150 % erhöht ihn um die Hälfte. Nur Geräte/IT, ohne Beleuchtung oder Heizung."></label>
<label>Beleuchtungsstrom · Faktor in %: <span id="sd-light-label"></span><input id="sd-light" type="range" min="50" max="150" value="100" step="1" title="Skaliert ausschließlich den simulierten Beleuchtungsstrom. 100 % erhält den Ausgangswert."></label>
<label>PV-Fläche · Faktor in %: <span id="sd-pv-scale-label"></span><input id="sd-pv-scale" type="range" min="0" max="200" value="100" step="1" title="Proportionale Skalierung der Bottom-Up-PV-Erzeugung bei gleichem spezifischem Ertrag. 100 % = gelieferte PV-Ausstattung. Flächenpotenzial nicht geprüft; unabhängig von nationaler Freiflächen-Allokation."></label>
<label>Sanierungstiefe<select id="sd-hull-target" title="Zielhülle nur für schlechtere Ausgangsklassen; bereits bessere bleiben erhalten."><option value="Neu_20cm">Neu_20cm</option><option value="Neu_30cm" selected>Neu_30cm</option></select></label>
</div><button id="sd-reset-variants" type="button">Bottom-Up-Ausgangswerte</button>
<p id="sd-variant-summary" class="sd-note"></p><div id="sd-thermal"></div></div>
<div class="sd-panel">
  <h3>Gebäude-Betriebsenergie-Bilanz [PJ Strom/a]</h3>
  <p class="sd-muted">Bottom-Up-Szenarienlieferung · 30.11.2026 · Bestand 2024 v3red und Transition 2040 v3. Ohne Mobilität und ohne virtuelle Gutschriften. Differenz = Typologisch − Top-down; negativer Saldoabstand bedeutet eine Lücke zum zugeordneten Ziel.</p>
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
<details class="sd-panel">
  <summary>Quellen und Datengrundlage</summary>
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

const variantIds = ['fw','bio','hull','plug','light','pv-scale'];
function variantParameters() {
 return Object.fromEntries([...variantIds.map(id=>[id,Number(el(id).value)/100]),['hull_target',el('hull-target').value]]);
}
function calculateVariant(name, params) {
 const v=S.variants[name][params.hull_target], energy={}, shares={};
 for (const c of v.corners) {
  const w=(c.h?params.hull:1-params.hull)*(c.f?params.fw:1-params.fw)*(c.b?params.bio:1-params.bio);
  for(const [k,x] of Object.entries(c.energy)) energy[k]=(energy[k]||0)+w*x;
  for(const [k,x] of Object.entries(c.shares)) shares[k]=(shares[k]||0)+w*x;
 }
 energy.Strom+=(params.plug-1)*energy.EUI_plugloads+(params.light-1)*energy.EUI_lighting;
 energy.EUI_plugloads*=params.plug; energy.EUI_lighting*=params.light;
 energy.PV_total*=params['pv-scale'];
 return {energy,shares,pv_pj:energy.PV_total,demand_pj:energy.Strom};
}

function render() {
  const name = el('scenario').value;
  const original = S.scenarios[name];
  const params=variantParameters();
  const bu=calculateVariant(name,params);
  for(const id of variantIds) el(id+"-label").textContent=fmt(params[id]*100)+" %";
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
  el('building-comparison').innerHTML = `<table><thead><tr><th>Größe</th><th>Top-down</th><th>Bottom Up</th><th>Variante</th><th>Δ zu Top-down</th></tr></thead><tbody>${[
    ['Bedarf', tdD, buD, original.demand_pj], ['PV-Erzeugung', tdPV, buPV, original.pv_pj], ['Saldo: PV − Bedarf', tdPV - tdD, buPV - buD, original.pv_pj-original.demand_pj]
  ].map(([label, td, bottom, initial]) => `<tr><th scope="row">${label}</th><td>${fmt(td)}</td><td>${fmt(initial)}</td><td>${fmt(bottom)}</td><td title="Typologisch minus Top-down: ${fmt(bottom)} − (${fmt(td)})">${fmt(bottom - td)}</td></tr>`).join('')}</tbody></table>`;

  const fBalance = 1 - (buPV - buD + tdD) / g.pv;
  const fPV = 1 - buPV / g.pv;
  const feasible = value => Number.isFinite(value) && value >= 0 && value <= 1;
  el('fit-balance').disabled = !feasible(fBalance);
  el('fit-pv').disabled = !feasible(fPV);
  el('fit-balance').dataset.value = fBalance * 100;
  el('fit-pv').dataset.value = fPV * 100;
  const scope = name === 'Bestand_2024_v3red' ? 'Bestand 2024: Vergleich mit 2040 nur zur Einordnung. ' : '';
  el('calibration').textContent = scope +
    `Freiflächenanteil zur Saldoangleichung: ${fmt(fBalance * 100)} %${feasible(fBalance) ? '' : ' (außerhalb 0–100 %, nicht umsetzbar)'}. ` +
    `Zur simulierten Gebäude-PV passende Zuordnung: ${fmt(fPV * 100)} %${feasible(fPV) ? '' : ' (außerhalb 0–100 %, nicht umsetzbar)'}. ` +
    `Bedarfsabstand: ${fmt(buD - tdD)} PJ/a. Die Differenz der beiden Anteile (${fmt((fBalance - fPV)*100)} Prozentpunkte) entspricht diesem Bedarfsabstand geteilt durch die nationale PV. ` +
    `Saldoangleichung ist keine Bestätigung der Effizienz oder des physischen PV-Ausbaus.`;
  const v=S.variants[name][params.hull_target], sh=bu.shares;
  el('variant-summary').textContent=`FW-Anteil im Geschosswohnbau: ${fmt(100*sh.MFH_FW_m2/v.mfh_area_m2)} %. Biomasseanteil EFH: ${fmt(100*sh.EFH_Bio_m2/sh.EFH_m2)} %. Gute Hülle (Neu_20/30cm): ${fmt(100*sh.Gute_Huelle_m2/original.ngf_m2)} %. Zusätzlich hüllverbessert: ${fmt(sh.Zusaetzliche_Huellverbesserung_m2/1e6)} Mio. m² NGF. `+(name==='Transition_2040_v3'?`Zusätzliche jährliche Quote 2024–2040: ${fmt(100*sh.Zusaetzliche_Huellverbesserung_m2/S.area_2024_m2/16)} % der Bestands-NGF pro Jahr (keine gesamte Sanierungsrate). `:'Bestandsvariante: keine Jahresquote abgeleitet. ')+`Stromabstand zu Top-down: ${fmt(100*(buD/tdD-1))} %.`;
  const baseEnergy=v.corners.find(c=>!c.h&&!c.f&&!c.b).energy;
  el('thermal').innerHTML='<table><thead><tr><th>Endenergie [PJ/a]</th><th>Bottom Up</th><th>Variante</th></tr></thead><tbody>'+[['Fernwärme','EUI_district_heating'],['Biomasse','EUI_biomass'],['Nutzerstrom','EUI_plugloads'],['Beleuchtung','EUI_lighting']].map(([label,key])=>`<tr><th>${label}</th><td>${fmt(baseEnergy[key])}</td><td>${fmt(bu.energy[key])}</td></tr>`).join('')+'</tbody></table><p class="sd-muted">Ein geringerer Strombedarf durch Versorgungswechsel verlagert Bedarf zu Wärme/Brennstoffen. Kein Nachweis von Netz- oder Biomassepotenzialen.</p>';
  // Building-only view makes the scale and signs explicit beside the national comparison.
  const series = [['Top-down', tdD, tdPV], ['Bottom Up', original.demand_pj, original.pv_pj], ['Variante', buD, buPV]];
  const extent = Math.max(1, tdD, tdPV, buD, buPV, original.demand_pj, original.pv_pj);
  const low = Math.min(0, tdPV-tdD, buPV-buD, original.pv_pj-original.demand_pj);
  const yBuilding = value => 235 - (value-low)/(extent-low)*195;
  let buildingSVG = '<svg viewBox="0 0 720 300" role="img" aria-label="Gebäudestrom: Bedarf und PV als Säulen, Saldo als Punkt">';
  buildingSVG += `<line x1="55" x2="690" y1="${yBuilding(0)}" y2="${yBuilding(0)}" stroke="#64798d"/>`;
  series.forEach(([label, demand, pv], i) => {
    const x = 75 + i*215;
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
      ['Gebäude-PV', buPV], ['Zentrale Restdeckung', Math.max(credit, 0)]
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
  const extra = name === 'Bestand_2024_v3red' ? 'Bestand 2024 gegenüber der Referenz 2040. ' : '';
  el('national-note').textContent = extra +
    `Nationaler Modellrest: ${fmt(nationalBalance)} PJ/a. ` +
    `Nettoexport: ${fmt(netExportAssumption)} PJ/a Modellannahme (7 PJ/a in der Quelle). ` +
    `Zentrale Restdeckung: ${fmt(credit)} PJ/a; zugeordnetes Budget, keine zusätzliche nationale Erzeugung. ` +
    `Allokationsregler verändern Top-down; Maßnahmenregler verändern die Bottom-Up-Variante. Die gelieferten Ausgangswerte bleiben als Referenz erhalten.`;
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
  const result = {schema_version: 2, scenario: name, free_pv_share: Number(el('pv-share').value)/100,
    miv_share: Number(el('miv').value)/100, net_export_pj: S.net_export_pj,
    bottom_up: S.scenarios[name], variant_parameters: variantParameters(), variant_result: calculateVariant(name,variantParameters()), variant_rules: S.variant_rules, top_down: S.national_full, provenance: S.provenance,
    data_sha256: S.data_sha256, interpretation: 'Flächengewichtete Typenumschichtung; separate Nutzerstrom-, Licht- und PV-Skalierung'};
  const url = URL.createObjectURL(new Blob([JSON.stringify(result, null, 2)], {type:'application/json'}));
  const a = document.createElement('a'); a.href = url; a.download = 'kalibrierung-' + name + '.json'; a.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
});
for(const id of variantIds) el(id).addEventListener('input',safeRender);
el('hull-target').addEventListener('change',safeRender);
el('reset-variants').addEventListener('click',()=>{for(const id of variantIds) el(id).value=['fw','bio','hull'].includes(id)?0:100; el('hull-target').value='Neu_30cm';safeRender();});
el('scenario').addEventListener('change', safeRender);
el('pv-share').addEventListener('input', safeRender);
el('miv').addEventListener('input', safeRender);
safeRender();
