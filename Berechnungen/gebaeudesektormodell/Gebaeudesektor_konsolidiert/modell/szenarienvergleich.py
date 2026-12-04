"""Gebäudesektormodell – Mehrszenarienvergleich (AP2).

Liest ausschließlich gespeicherte Szenarioergebnisse (results/szenarien/<ID>/Kennwerte.csv,
Verteilung.csv, laufprotokoll.json). Keine Zustandsbildung, keine Energieberechnung,
keine Flussrekonstruktion. Drei Ansichten:

- Übersicht: alle ausgewählten Szenarien in einer gemeinsamen Kennwerttabelle;
- Referenzvergleich: alle Szenarien gegen eine gewählte Referenz;
- Paarvergleich: zwei Zustände im Detail (Merkmale, Typen, Flächen-/Struktureffekt).

Vergleichbarkeit je Kennwert: VERGLEICHBAR, BEDINGT_VERGLEICHBAR, NICHT_VERGLEICHBAR, KENNWERT_FEHLT.
Nicht vergleichbare Energiewerte sperren den Flächenvergleich nicht.
"""
from pathlib import Path
import json, html, platform
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import gebaeudesektor as gs

SCHEMA_VERSION = '1.0'
VERGLEICHBAR = 'VERGLEICHBAR'
BEDINGT = 'BEDINGT_VERGLEICHBAR'
NICHT = 'NICHT_VERGLEICHBAR'
FEHLT = 'KENNWERT_FEHLT'
STATUSFOLGE = [VERGLEICHBAR, BEDINGT, NICHT, FEHLT]
SCHLUESSEL = ['Bereich', 'Gruppe', 'Kennwert', 'Kategorie', 'Einheit']
ANTEILSEINHEIT = '% NGF'
STANDARD_MINDESTABDECKUNG_PCT = 95.0
LABELS = {'geometry': 'Geometrie', 'quality': 'Qualität', 'energy': 'Planversorgung', 'pv': 'PV', 'flex': 'Flexibilität', 'weather': 'Wetter', 'mass': 'Speichermasse'}
ORDERS = {'geometry': gs.GEOS, 'quality': gs.QUAL, 'energy': gs.ENERGY_PLAN, 'pv': gs.PVS, 'flex': gs.FLEX, 'weather': gs.WEATHER, 'mass': gs.MASS}
EXPORTDATEIEN = ['Kennwerte_Alle_Szenarien.csv', 'Vergleichbarkeit.csv', 'Referenzvergleich.csv', 'Paarvergleich.csv',
                 'Typenvergleich.csv', 'Vergleich.xlsx', 'Vergleich.html', 'vergleichsprotokoll.json']

# ---------------------------------------------------------------------------
# Register und Laden
# ---------------------------------------------------------------------------

def _projektfassung():
    import fassung
    return fassung.FASSUNG


def lade_vergleichsregister(projekt=None):
    projekt = gs.lade_projekt(projekt)
    cfg = json.loads(projekt['konfiguration']['vergleiche'].read_text(encoding='utf-8'))
    if cfg.get('schema_version') != SCHEMA_VERSION:
        raise ValueError('Unbekanntes Schema in config/vergleiche.json.')
    for vid, v in cfg.get('vergleiche', {}).items():
        _pruefe_auswahl(vid, v.get('szenarien'), v.get('referenz'), v.get('paar'))
    return cfg

def _pruefe_auswahl(vid, szenarien, referenz, paar):
    if not gs.re.fullmatch(r'[A-Za-z0-9_-]+', str(vid)):
        raise ValueError(f'Vergleichs-ID {vid!r} ist kein sicherer Ordnername.')
    if not isinstance(szenarien, list) or len(szenarien) < 2 or len(set(szenarien)) != len(szenarien):
        raise ValueError(f'Vergleich {vid}: mindestens zwei verschiedene Szenarien angeben.')
    if referenz is not None and referenz not in szenarien:
        raise ValueError(f'Vergleich {vid}: Referenz {referenz} ist nicht unter den Szenarien.')
    if paar is not None:
        if not isinstance(paar, list) or len(paar) != 2 or paar[0] == paar[1] or not set(paar) <= set(szenarien):
            raise ValueError(f'Vergleich {vid}: Paar muss aus zwei verschiedenen ausgewählten Szenarien bestehen.')

def registrierte_vergleiche(projekt=None):
    cfg = lade_vergleichsregister(projekt)
    return pd.DataFrame([{'Vergleich_ID': k, 'Szenarien': ', '.join(v['szenarien']), 'Referenz': v.get('referenz'),
                          'Paar': ' → '.join(v['paar']) if v.get('paar') else '', 'Beschreibung': v.get('beschreibung', '')}
                         for k, v in cfg.get('vergleiche', {}).items()])

def vergleichsauswahl(vergleich_id, projekt=None):
    cfg = lade_vergleichsregister(projekt)
    if vergleich_id not in cfg['vergleiche']:
        raise KeyError(f'Vergleich {vergleich_id!r} ist nicht in config/vergleiche.json registriert.')
    v = cfg['vergleiche'][vergleich_id]
    return {'vergleich_id': vergleich_id, 'szenarien': list(v['szenarien']), 'referenz': v.get('referenz') or v['szenarien'][0],
            'paar': list(v['paar']) if v.get('paar') else None,
            'mindestabdeckung_pct': float(v.get('mindestabdeckung_pct', cfg.get('mindestabdeckung_pct', STANDARD_MINDESTABDECKUNG_PCT)))}

def _abdeckung_summen(k):
    """Summenzeilen (z. B. 'SUMME ohne Umgebungswärme') tragen in Kennwerte.csv keine eigene Abdeckung.
    Für den Vergleich gilt die kleinste Abdeckung der Einzelwerte derselben Gruppe und desselben Bereichs.
    Nur im Vergleich abgeleitet; Kennwerte.csv bleibt unverändert."""
    k = k.copy()
    summe = k.Kategorie.str.upper().str.startswith('SUMME') & k.Abdeckung_pct.isna()
    if summe.any():
        mins = k[~summe].groupby(['Bereich', 'Gruppe', 'Kennwert']).Abdeckung_pct.min()
        for i in k.index[summe]:
            key = (k.at[i, 'Bereich'], k.at[i, 'Gruppe'], k.at[i, 'Kennwert'])
            if key in mins.index:
                k.at[i, 'Abdeckung_pct'] = mins[key]
    return k

def lade_kennwerte(szenarien, projekt=None):
    """Lädt die gespeicherten Ergebnisse (mit Integritätsprüfung) und die gemeinsame Kennwerttabelle. Nur lesen."""
    projekt = gs.lade_projekt(projekt)
    teile, meta, zustaende = [], [], {}
    for sid in szenarien:
        z = gs.lade_gespeichertes_szenario(sid, projekt)
        if z['kennwerte'] is None:
            raise FileNotFoundError(f'{sid}: Kennwerte.csv fehlt (Ergebnis vor AP1). In 01_Szenario neu speichern.')
        k = z['kennwerte'].copy()
        fehlend = [c for c in gs.KENNWERTSPALTEN if c not in k]
        if fehlend:
            raise ValueError(f'{sid}: Kennwerte.csv ohne Spalten {fehlend}.')
        k['Kategorie'] = k['Kategorie'].fillna('').astype(str)
        k['Einheit'] = k['Einheit'].fillna('').astype(str)
        k['Bezugsflaeche'] = k['Bezugsflaeche'].fillna('').astype(str)
        if (k.Szenario_ID != sid).any() or (k.Zustand_ID != z['zustand_id']).any():
            raise ValueError(f'{sid}: Kennwerte gehören nicht zum gespeicherten Zustand.')
        if k.duplicated(SCHLUESSEL).any():
            raise ValueError(f'{sid}: doppelte Kennwerte.')
        k = _abdeckung_summen(k)
        teile.append(k[gs.KENNWERTSPALTEN])
        vb = z['protokoll'].get('vergleichsbasis', {})
        meta.append({'Szenario_ID': sid, 'Jahr': z['jahr'], 'Zustand_ID': z['zustand_id'], 'NGF_m2': float(z['df'].NGF_m2.sum()),
                     'Positive_Typen': int(z['df'].NGF_m2.gt(0).sum()), 'Energie': z['energiestatus'],
                     'Flaechenbasis': vb.get('flaeche'), 'Energiebasis': vb.get('energie'), 'Integritaet': z['integritaet'],
                     'Ordner': gs._relativ(projekt['root'], z['ordner'])})
        zustaende[sid] = z
    return {'kennwerte': pd.concat(teile, ignore_index=True), 'szenarien': pd.DataFrame(meta), 'zustaende': zustaende}

# ---------------------------------------------------------------------------
# Vergleichbarkeit
# ---------------------------------------------------------------------------

def _wert_vorhanden(r):
    return r is not None and pd.notna(r['Wert']) and np.isfinite(float(r['Wert'])) and r['Status'] not in ('NICHT_AUSGEFUEHRT', 'KENNWERT_FEHLT', 'KEINE_FLAECHE')

def status_paar(a, b, mindestabdeckung=STANDARD_MINDESTABDECKUNG_PCT):
    """Vergleichbarkeit eines Kennwerts zwischen zwei Szenarien. a/b: Zeilen (dict/Series) oder None. Gibt (Status, Grund) zurück."""
    if a is None or b is None:
        return FEHLT, 'Kennwert in einem Szenario nicht vorhanden'
    if not _wert_vorhanden(a) or not _wert_vorhanden(b):
        return FEHLT, 'Wert fehlt oder Analyse nicht ausgeführt'
    if a['Einheit'] != b['Einheit'] or a['Bezugsflaeche'] != b['Bezugsflaeche']:
        return NICHT, 'Einheit oder Bezugsfläche verschieden'
    basis_hinweis = None
    if a['Vergleichsbasis_ID'] != b['Vergleichsbasis_ID']:
        basis_hinweis = ('Unterschiedliche Datenbasis (Flächen-/Energiebasis): '
                         f"{a['Vergleichsbasis_ID']} vs. {b['Vergleichsbasis_ID']}")
    cov = [float(x) if pd.notna(x) else np.nan for x in (a['Abdeckung_pct'], b['Abdeckung_pct'])]
    if any(not np.isfinite(c) for c in cov) or min(cov) < mindestabdeckung:
        return NICHT, f'Abdeckung unter {mindestabdeckung:g} %'   # bleibt Sperre
    if min(cov) < 100 - 1e-9 or a['Status'] != 'OK' or b['Status'] != 'OK':
        return BEDINGT, ' · '.join(filter(None, ['Abdeckung unter 100 %...', basis_hinweis]))
    if basis_hinweis:
        return BEDINGT, basis_hinweis
    return VERGLEICHBAR, ''

def _zeile(index, key):
    if key not in index.index:
        return None
    return {**dict(zip(SCHLUESSEL, key)), **index.loc[key].to_dict()}

def _schlimmster(statusliste):
    return max(statusliste, key=STATUSFOLGE.index) if statusliste else FEHLT

def vergleichbarkeit(kennwerte, referenz, mindestabdeckung=STANDARD_MINDESTABDECKUNG_PCT):
    """Je Kennwert und Szenario: Status gegenüber der Referenz; Gesamtstatus = ungünstigster Status."""
    szen = list(dict.fromkeys(kennwerte.Szenario_ID))
    idx = {s: g.set_index(SCHLUESSEL) for s, g in kennwerte.groupby('Szenario_ID', sort=False)}
    keys = list(dict.fromkeys(map(tuple, kennwerte[SCHLUESSEL].itertuples(index=False, name=None))))
    rows = []
    for key in keys:
        ref = _zeile(idx[referenz], key)
        row = dict(zip(SCHLUESSEL, key))
        stati, gruende = [], []
        for s in szen:
            if s == referenz:
                continue
            other = _zeile(idx[s], key)
            st, grund = status_paar(ref, other, mindestabdeckung)
            row['Status_' + s] = st
            stati.append(st)
            if grund:
                gruende.append(f'{s}: {grund}')
        row['Status'] = _schlimmster(stati)
        row['Hinweis'] = '; '.join(gruende)
        rows.append(row)
    return pd.DataFrame(rows)

# ---------------------------------------------------------------------------
# Ansichten
# ---------------------------------------------------------------------------

def uebersicht(kennwerte, szenarien=None):
    """Breite Tabelle: ein Kennwert je Zeile, ein Szenario je Spalte (Werte unverändert, fehlende bleiben leer)."""
    szenarien = szenarien or list(dict.fromkeys(kennwerte.Szenario_ID))
    wide = kennwerte.pivot_table(index=SCHLUESSEL, columns='Szenario_ID', values='Wert', aggfunc='first', dropna=False, sort=False)
    wide = wide.reindex(columns=szenarien)
    order = list(dict.fromkeys(map(tuple, kennwerte[SCHLUESSEL].itertuples(index=False, name=None))))
    return wide.reindex(pd.MultiIndex.from_tuples(order, names=SCHLUESSEL)).reset_index()

def _differenz(a, b, jahre, anteil):
    out = {'Delta': b - a, 'Relative_Aenderung_pct': 100 * (b - a) / a if a != 0 else np.nan}
    out['Delta_pp'] = b - a if anteil else np.nan
    out['Netto_pro_Jahr'] = (b - a) / jahre if jahre > 0 else np.nan
    return out

def referenzvergleich(kennwerte, meta, referenz, mindestabdeckung=STANDARD_MINDESTABDECKUNG_PCT):
    """Alle Szenarien gegen die Referenz. Differenzen nur für VERGLEICHBAR/BEDINGT_VERGLEICHBAR."""
    jahre = meta.set_index('Szenario_ID').Jahr
    idx = {s: g.set_index(SCHLUESSEL) for s, g in kennwerte.groupby('Szenario_ID', sort=False)}
    rows = []
    for key in idx[referenz].index:
        r = _zeile(idx[referenz], key)
        for s in meta.Szenario_ID:
            if s == referenz:
                continue
            o = _zeile(idx[s], key)
            st, grund = status_paar(r, o, mindestabdeckung)
            dj = int(jahre[s] - jahre[referenz])
            row = {**dict(zip(SCHLUESSEL, key)), 'Referenz': referenz, 'Szenario_ID': s, 'Jahre': dj,
                   'Wert_Referenz': r['Wert'], 'Wert_Szenario': o['Wert'] if o is not None else np.nan, 'Status': st, 'Hinweis': grund}
            if st in (VERGLEICHBAR, BEDINGT):
                row.update(_differenz(float(r['Wert']), float(o['Wert']), dj, key[4] == ANTEILSEINHEIT))
            else:
                row.update({'Delta': np.nan, 'Relative_Aenderung_pct': np.nan, 'Delta_pp': np.nan, 'Netto_pro_Jahr': np.nan})
            if dj <= 0:
                row['Hinweis'] = (row['Hinweis'] + '; ' if row['Hinweis'] else '') + ('gleiches Jahr: keine Jahresrate' if dj == 0 else 'Szenario vor Referenz: keine Jahresrate')
            rows.append(row)
    cols = SCHLUESSEL + ['Referenz', 'Szenario_ID', 'Jahre', 'Wert_Referenz', 'Wert_Szenario', 'Delta', 'Relative_Aenderung_pct', 'Delta_pp', 'Netto_pro_Jahr', 'Status', 'Hinweis']
    return pd.DataFrame(rows, columns=cols)

def differenzen(a, b, total_a, total_b, jahre):
    """Kategoriedifferenzen mit exakter symmetrischer Zerlegung Delta = Flächeneffekt + Struktureffekt."""
    idx = a.index.union(b.index, sort=False)
    a = a.reindex(idx, fill_value=0.); b = b.reindex(idx, fill_value=0.)
    pa = a / total_a; pb = b / total_b
    out = pd.DataFrame({'NGF_A_m2': a, 'NGF_B_m2': b, 'Delta_NGF_m2': b - a, 'Anteil_A_pct': pa * 100, 'Anteil_B_pct': pb * 100, 'Delta_pp': (pb - pa) * 100})
    out['Relative_Aenderung_pct'] = np.divide((b - a).to_numpy() * 100, a.to_numpy(), out=np.full(len(a), np.nan), where=a.to_numpy() != 0)
    out['Netto_m2_pro_Jahr'] = (b - a) / jahre if jahre > 0 else np.nan
    out['Netto_pp_pro_Jahr'] = (pb - pa) * 100 / jahre if jahre > 0 else np.nan
    out['Flaecheneffekt_m2'] = (total_b - total_a) * (pa + pb) / 2
    out['Struktureffekt_m2'] = (total_a + total_b) / 2 * (pb - pa)
    if not np.allclose(out.Delta_NGF_m2, out.Flaecheneffekt_m2 + out.Struktureffekt_m2, rtol=1e-10, atol=.01):
        raise ValueError('Zerlegungsidentität verletzt.')
    return out

def _planversorgung(df):
    return df.assign(energy=df.energy.replace({'FW_Wien': 'DH', 'FW_erneu': 'DH'}))

def paarvergleich(za, zb):
    """Detailvergleich zweier gespeicherter Zustände (aus lade_gespeichertes_szenario)."""
    A = _planversorgung(za['df']); B = _planversorgung(zb['df'])
    ta, tb = float(A.NGF_m2.sum()), float(B.NGF_m2.sum())
    jahre = int(zb['jahr'] - za['jahr'])
    gleiche = abs(ta - tb) <= .01
    kontrollen, teile, grenzen = [], [], []
    def check(label, ist, soll=0., tol=.01):
        ok = bool(np.isfinite(ist) and abs(ist - soll) <= tol)
        kontrollen.append({'Pruefung': label, 'Ist': float(ist), 'Soll': float(soll), 'Status': 'OK' if ok else 'FEHLER'})
        if not ok:
            raise ValueError(f'{label}: {ist} statt {soll}')
    for d in gs.DIMS:
        a = A.groupby(d).NGF_m2.sum().reindex(ORDERS[d], fill_value=0)
        b = B.groupby(d).NGF_m2.sum().reindex(ORDERS[d], fill_value=0)
        tab = differenzen(a, b, ta, tb, jahre).reindex(ORDERS[d])
        check('Delta-Summe ' + d, tab.Delta_NGF_m2.sum(), tb - ta)
        teile.append(tab.rename_axis('Kategorie').reset_index().assign(Merkmal=LABELS[d], Eigenschaft=d))
        lower = .5 * abs(b - a).sum() if gleiche else np.nan
        grenzen.append({'Merkmal': LABELS[d], 'Minimale_Umverteilung_m2': lower, 'Anteil_am_Bestand_pct': lower / ta * 100 if gleiche else np.nan})
    aa = za['df'].set_index(gs.DIMS).NGF_m2; bb = zb['df'].set_index(gs.DIMS).NGF_m2
    typen = differenzen(aa, bb, ta, tb, jahre).reset_index()
    typen.insert(0, 'Archetype', typen[gs.DIMS].agg('|'.join, axis=1))
    check('Typen-Delta-Summe', typen.Delta_NGF_m2.sum(), tb - ta)
    lower = .5 * typen.Delta_NGF_m2.abs().sum() if gleiche else np.nan
    grenzen.append({'Merkmal': 'Vollständiger Typenschlüssel', 'Minimale_Umverteilung_m2': lower, 'Anteil_am_Bestand_pct': lower / ta * 100 if gleiche else np.nan})
    qa = A.pivot_table(index='quality', columns='energy', values='NGF_m2', aggfunc='sum', fill_value=0).reindex(index=gs.QUAL, columns=gs.ENERGY_PLAN, fill_value=0)
    qb = B.pivot_table(index='quality', columns='energy', values='NGF_m2', aggfunc='sum', fill_value=0).reindex(index=gs.QUAL, columns=gs.ENERGY_PLAN, fill_value=0)
    check('Qualität×Versorgung-Delta-Summe', (qb - qa).to_numpy().sum(), tb - ta)
    merkmale = pd.concat(teile, ignore_index=True)
    merkmale = merkmale[['Merkmal', 'Eigenschaft', 'Kategorie'] + [c for c in merkmale.columns if c not in ('Merkmal', 'Eigenschaft', 'Kategorie')]]
    return {'szenario_a': za['name'], 'szenario_b': zb['name'], 'jahr_a': za['jahr'], 'jahr_b': zb['jahr'], 'jahre': jahre,
            'ngf_a': ta, 'ngf_b': tb, 'gleiche_ngf': gleiche, 'merkmale': merkmale, 'untergrenzen': pd.DataFrame(grenzen),
            'typen': typen, 'qe_a': qa, 'qe_b': qb, 'qe_delta': qb - qa, 'kontrollen': pd.DataFrame(kontrollen)}

# ---------------------------------------------------------------------------
# Gesamtablauf
# ---------------------------------------------------------------------------

def vergleiche(szenarien, referenz=None, paar=None, projekt=None, vergleich_id=None, mindestabdeckung=STANDARD_MINDESTABDECKUNG_PCT):
    """Liest gespeicherte Ergebnisse und erstellt Übersicht, Vergleichbarkeit, Referenz- und optional Paarvergleich."""
    projekt = gs.lade_projekt(projekt)
    referenz = referenz or szenarien[0]
    vergleich_id = vergleich_id or '__'.join(szenarien)
    _pruefe_auswahl(vergleich_id, szenarien, referenz, paar)
    daten = lade_kennwerte(szenarien, projekt)
    k, meta = daten['kennwerte'], daten['szenarien']
    erg = {'vergleich_id': vergleich_id, 'szenarien': list(szenarien), 'referenz': referenz, 'paar': paar,
           'mindestabdeckung_pct': mindestabdeckung, 'meta': meta, 'kennwerte': k,
           'uebersicht': uebersicht(k, szenarien), 'vergleichbarkeit': vergleichbarkeit(k, referenz, mindestabdeckung),
           'referenzvergleich': referenzvergleich(k, meta, referenz, mindestabdeckung), 'paarvergleich': None, 'projekt': projekt}
    if paar:
        erg['paarvergleich'] = paarvergleich(daten['zustaende'][paar[0]], daten['zustaende'][paar[1]])
    erg['_eingaben'] = {s: {n: {'datei': gs._relativ(projekt['root'], Path(z['ordner']) / n), 'sha256': gs._sha(Path(z['ordner']) / n)}
                            for n in ['Verteilung.csv', 'Kennwerte.csv', 'laufprotokoll.json']} for s, z in daten['zustaende'].items()}
    return erg

def vergleiche_registriert(vergleich_id, projekt=None):
    projekt = gs.lade_projekt(projekt)
    a = vergleichsauswahl(vergleich_id, projekt)
    return vergleiche(a['szenarien'], a['referenz'], a['paar'], projekt, vergleich_id, a['mindestabdeckung_pct'])

def statusuebersicht(erg):
    """Anzahl Kennwerte je Szenario (gegenüber der Referenz) und Vergleichbarkeitsstatus, getrennt nach Fläche und Energie."""
    r = erg['referenzvergleich'].assign(Art=lambda x: np.where(x.Gruppe.str.startswith('Energie'), 'Energie', 'Fläche'))
    t = r.pivot_table(index=['Szenario_ID', 'Art'], columns='Status', values='Kennwert', aggfunc='count', fill_value=0)
    t = t.reindex(columns=STATUSFOLGE, fill_value=0).reset_index()
    t.insert(0, 'Referenz', erg['referenz'])
    t.columns.name = None
    return t

# ---------------------------------------------------------------------------
# Grafiken
# ---------------------------------------------------------------------------

FARBEN = ['#7B8D9D', '#3F7861', '#C27C2C', '#6B5B95', '#B04A4A', '#2F6690', '#8A9A5B', '#A0522D']

def grafik_uebersicht(erg):
    """Anteile der Merkmalskategorien je Szenario; Auswahl des Merkmals per Menü."""
    k = erg['kennwerte']; szen = erg['szenarien']
    d = k[(k.Bereich == 'Gesamt') & (k.Kennwert == 'NGF-Anteil') & (k.Einheit == ANTEILSEINHEIT)]
    gruppen = list(dict.fromkeys(d.Gruppe))
    fig = go.Figure()
    for gi, g in enumerate(gruppen):
        for si, s in enumerate(szen):
            x = d[(d.Gruppe == g) & (d.Szenario_ID == s)]
            fig.add_bar(y=x.Kategorie, x=x.Wert, name=s, orientation='h', marker_color=FARBEN[si % len(FARBEN)], visible=gi == 0, legendgroup=s, showlegend=True)
    n = len(szen)
    fig.update_layout(template='plotly_white', barmode='group', height=650, title=(gruppen[0] if gruppen else '') + ' · Anteil an der NGF',
                      xaxis_title='% der NGF', yaxis=dict(autorange='reversed'),
                      updatemenus=[dict(x=0, y=1.15, buttons=[dict(label=g, method='update', args=[{'visible': [j // n == i for j in range(n * len(gruppen))]}, {'title': g + ' · Anteil an der NGF'}]) for i, g in enumerate(gruppen)])])
    return fig

def grafik_referenz(erg):
    """Änderung der Kategorieanteile gegenüber der Referenz in Prozentpunkten."""
    r = erg['referenzvergleich']
    d = r[(r.Bereich == 'Gesamt') & (r.Kennwert == 'NGF-Anteil') & r.Status.isin([VERGLEICHBAR, BEDINGT])]
    gruppen = list(dict.fromkeys(d.Gruppe)); szen = [s for s in erg['szenarien'] if s != erg['referenz']]
    fig = go.Figure()
    for gi, g in enumerate(gruppen):
        for si, s in enumerate(szen):
            x = d[(d.Gruppe == g) & (d.Szenario_ID == s)]
            fig.add_bar(y=x.Kategorie, x=x.Delta_pp, name=s, orientation='h', marker_color=FARBEN[(si + 1) % len(FARBEN)], visible=gi == 0)
    n = max(len(szen), 1)
    fig.update_layout(template='plotly_white', barmode='group', height=650, title=(gruppen[0] if gruppen else '') + ' · Änderung gegenüber ' + erg['referenz'],
                      xaxis_title='Prozentpunkte', yaxis=dict(autorange='reversed'),
                      updatemenus=[dict(x=0, y=1.15, buttons=[dict(label=g, method='update', args=[{'visible': [j // n == i for j in range(n * len(gruppen))]}, {'title': g + ' · Änderung gegenüber ' + erg['referenz']}]) for i, g in enumerate(gruppen)])])
    return fig

def grafik_energie(erg):
    """Energiekennwerte (GWh/a, Bereich Gesamt): Referenz und alle Szenarien mit vergleichbaren Werten; None, wenn keine vergleichbar sind."""
    r = erg['referenzvergleich']
    ok = r[(r.Bereich == 'Gesamt') & r.Gruppe.str.startswith('Energie') & ~r.Gruppe.isin([gs.GRUPPE_NUTZUNG, gs.GRUPPE_STROMDECKUNG])
           & (r.Einheit == 'GWh/a') & r.Status.isin([VERGLEICHBAR, BEDINGT])]
    if not len(ok):
        return None
    label = lambda x: x.Kennwert + (' · ' + x.Kategorie).where(x.Kategorie != '', '')
    ref = ok.drop_duplicates(SCHLUESSEL)
    fig = go.Figure()
    fig.add_bar(y=label(ref), x=ref.Wert_Referenz / 1000, name=erg['referenz'], orientation='h', marker_color=FARBEN[0])
    for si, s in enumerate([x for x in erg['szenarien'] if x != erg['referenz']]):
        x = ok[ok.Szenario_ID == s]
        if len(x):
            fig.add_bar(y=label(x), x=x.Wert_Szenario / 1000, name=s, orientation='h', marker_color=FARBEN[(si + 1) % len(FARBEN)])
    fig.update_layout(template='plotly_white', barmode='group', title='Energiekennwerte · Gesamt (nur vergleichbare Werte)', xaxis_title='TWh/a', height=850, yaxis=dict(autorange='reversed'))
    return fig

def grafik_paar_matrix(p):
    fig = go.Figure(); cap = max(float(p['qe_a'].to_numpy().max()), float(p['qe_b'].to_numpy().max())) / 1e6
    labels = [p['szenario_a'], p['szenario_b'], 'B minus A']
    for i, values in enumerate([p['qe_a'], p['qe_b'], p['qe_delta']]):
        z = values.to_numpy() / 1e6; extent = max(float(np.abs(z).max()), 1e-12)
        fig.add_trace(go.Heatmap(x=gs.ENERGY_PLAN, y=gs.QUAL, z=z, visible=i == 2, zmin=-extent if i == 2 else 0, zmax=extent if i == 2 else cap,
                                 colorscale='RdBu' if i == 2 else 'Greens', colorbar=dict(title='Mio. m² NGF'), hovertemplate='%{y} / %{x}<br>%{z:.3f} Mio. m²<extra></extra>'))
    fig.update_layout(template='plotly_white', title='Qualität × Versorgung · B minus A', height=650, yaxis=dict(autorange='reversed'),
                      updatemenus=[dict(x=0, y=1.15, buttons=[dict(label=l, method='update', args=[{'visible': [j == i for j in range(3)]}, {'title': 'Qualität × Versorgung · ' + l}]) for i, l in enumerate(labels)])])
    return fig

BEREICHSNAMEN = {'Haushalte': 'Wohnen', 'Nichtwohnen': 'Nichtwohnen'}
GRUPPE_RW_GEO = 'Energie: Raumwärme je Geometrie'
PRAEFIX_RW = 'Endenergie Raumwärme · '
GRUPPE_ENDENERGIE = 'Energie: Endenergieträger'
TRAEGERFARBEN = {'Fernwärme': '#2F6690', 'Erdgas': '#C27C2C', 'Biomasse': '#8A9A5B', 'Heizöl': '#A0522D',
                 'Sonstige thermisch': '#7B8D9D', 'Elektrische Energie': '#B04A4A', 'Strom ohne Mobilität': '#B04A4A'}
BEREICHSFARBEN = {'Wohnen': '#3F7861', 'Nichtwohnen': '#C27C2C'}


def _energie_hinweise(d, szenarien):
    """Hinweistext zu fehlenden Szenarien, abweichender Energiebasis und Abdeckung unter 100 %."""
    h = []
    fehlt = [s for s in szenarien if s not in set(d.Szenario_ID)]
    if fehlt:
        h.append('Keine Daten (Szenario mit aktuellem Modell neu rechnen): ' + ', '.join(fehlt))
    if d.Vergleichsbasis_ID.nunique() > 1:
        h.append('Unterschiedliche Energiebasis: nur bedingt vergleichbar')
    if (d.Abdeckung_pct < 100 - 1e-9).any():
        h.append('Abdeckung unter 100 %')
    return ' · '.join(h)


def _hinweis_annotation(fig, text):
    if text:
        fig.add_annotation(text=text, xref='paper', yref='paper', x=0, y=-0.28, showarrow=False, align='left', font=dict(size=11, color='#B04A4A'))


def grafik_rw_geometrie(erg, einheit='GWh/a', szenario=None):
    """Endenergie Raumwärme (ohne Umgebungswärme) je Geometrie, nach Energieträgern gestapelt; Ebenen Wohnen/Nichtwohnen > Geometrie.
    Zeigt jeweils ein Szenario, per Dropdown wählbar (Startauswahl: `szenario`, sonst das erste mit Daten).
    Die y-Achse ist über alle Szenarien fest, damit die Auswahl vergleichbar bleibt. einheit: 'GWh/a' oder 'kWh/(m² NGF a)'.
    None, wenn keine Daten vorliegen."""
    k = erg['kennwerte']
    d = k[(k.Gruppe == GRUPPE_RW_GEO) & (k.Einheit == einheit) & ~k.Kennwert.str.endswith('SUMME') & k.Wert.notna()].copy()
    if d.empty:
        return None
    d['Traeger'] = d.Kennwert.str.removeprefix(PRAEFIX_RW)
    szen = [s for s in erg['szenarien'] if s in set(d.Szenario_ID)]
    start = szenario if szenario in szen else szen[0]
    geos = sorted((g for g in gs.GEOS if g in set(d.Kategorie)), key=lambda g: (g not in gs.WOHN_GEOS, gs.GEOS.index(g)))
    traeger = [t for t in TRAEGERFARBEN if t in set(d.Traeger)] + sorted(set(d.Traeger) - set(TRAEGERFARBEN))
    x = [['Wohnen' if g in gs.WOHN_GEOS else 'Nichtwohnen' for g in geos], geos]
    ymax = float(d.groupby(['Szenario_ID', 'Kategorie']).Wert.sum().max()) * 1.12
    fig, titel, notiz = go.Figure(), {}, {}
    for s in szen:
        ds = d[d.Szenario_ID == s]
        for t in traeger:
            sub = ds[ds.Traeger == t].set_index('Kategorie').Wert
            fig.add_bar(x=x, y=[float(sub.get(g, np.nan)) for g in geos], name=t, marker_color=TRAEGERFARBEN.get(t, '#999999'), legendgroup=t,
                        showlegend=s == start, visible=s == start, hovertemplate='%{x}<br>' + t + ': %{y:,.1f} ' + einheit + '<extra></extra>')
        tot = ds.groupby('Kategorie').Wert.sum(min_count=1).reindex(geos)
        fig.add_scatter(x=x, y=tot.to_numpy(), mode='text', text=[f'{v:,.0f}' if np.isfinite(v) else '' for v in tot], textposition='top center',
                        showlegend=False, hoverinfo='skip', visible=s == start)
        titel[s] = f'Endenergie Raumwärme je Geometrie · {s}'
        h = _energie_hinweise(ds, [s])
        notiz[s] = [dict(text=h, xref='paper', yref='paper', x=0, y=-0.2, showarrow=False, align='left', font=dict(size=11, color='#B04A4A'))] if h else []
    n = len(traeger) + 1
    fig.update_layout(template='plotly_white', barmode='stack', height=650, title=titel[start], yaxis=dict(title=einheit, range=[0, ymax]),
                      margin=dict(t=120, b=150), legend_title_text='Energieträger', annotations=notiz[start],
                      updatemenus=[dict(x=0, y=1.14, xanchor='left', active=szen.index(start), buttons=[
                          dict(label=s, method='update', args=[{'visible': [j // n == i for j in range(n * len(szen))]},
                                                               {'title': titel[s], 'annotations': notiz[s]}]) for i, s in enumerate(szen)])])
    return fig

def grafik_endenergie_summe(erg, nach_traeger=False):
    """Endenergie gesamt (alle Träger, ohne Umgebungswärme, ohne Mobilität) je Szenario, gestapelt nach Wohnen/Nichtwohnen (TWh/a).
    nach_traeger=True: je Szenario und Bereich nach Energieträgern gestapelt. None, wenn keine Daten vorliegen."""
    k = erg['kennwerte']
    summe = k.Kategorie.str.upper().str.startswith('SUMME')
    sel = ((k.Gruppe == GRUPPE_ENDENERGIE) & (k.Kennwert == 'Endenergie') & (k.Einheit == 'GWh/a')
           & k.Bereich.isin(list(BEREICHSNAMEN)) & k.Wert.notna() & (~summe if nach_traeger else summe))
    d = k[sel].copy()
    if d.empty:
        return None
    d['Bereich_Name'] = d.Bereich.map(BEREICHSNAMEN)
    d['TWh'] = d.Wert / 1000.0
    szen = [s for s in erg['szenarien'] if s in set(d.Szenario_ID)]
    fig = go.Figure()
    if nach_traeger:
        combos = [(s, b) for s in szen for b in BEREICHSFARBEN]
        x = [[c[0] for c in combos], [c[1] for c in combos]]
        for t in [t for t in TRAEGERFARBEN if t in set(d.Kategorie)] + sorted(set(d.Kategorie) - set(TRAEGERFARBEN)):
            sub = d[d.Kategorie == t].set_index(['Szenario_ID', 'Bereich_Name']).TWh
            fig.add_bar(x=x, y=[float(sub.get(c, np.nan)) for c in combos], name=t, marker_color=TRAEGERFARBEN.get(t, '#999999'),
                        hovertemplate='%{x}<br>' + t + ': %{y:,.2f} TWh/a<extra></extra>')
        titel = 'Endenergie gesamt nach Energieträgern · Wohnen / Nichtwohnen'
    else:
        tab = d.pivot_table(index='Szenario_ID', columns='Bereich_Name', values='TWh', aggfunc='first').reindex(szen)
        for b, farbe in BEREICHSFARBEN.items():
            if b in tab:
                fig.add_bar(x=tab.index, y=tab[b], name=b, marker_color=farbe, hovertemplate='%{x}<br>' + b + ': %{y:,.2f} TWh/a<extra></extra>')
        tot = tab.sum(axis=1, min_count=1)
        fig.add_scatter(x=tot.index, y=tot, mode='text', text=[f'{v:,.1f}' for v in tot], textposition='top center', showlegend=False, hoverinfo='skip')
        titel = 'Endenergie gesamt · Wohnen / Nichtwohnen'
    fig.update_layout(template='plotly_white', barmode='stack', height=600, title=titel, yaxis_title='TWh/a', margin=dict(b=150),
                      legend_title_text='Energieträger' if nach_traeger else 'Bereich')
    _hinweis_annotation(fig, _energie_hinweise(d, erg['szenarien']))
    return fig

def grafik_effizienz_beitrag(erg, szenario=None):
    """Marimekko je Geometrie: Breite = NGF (Mio. m²), Höhe = spezifische Endenergie Raumwärme (kWh/(m² NGF a)), Fläche = Jahresenergie (GWh/a).
    Balken nach Effizienz sortiert (sparsamste links); Farbe Wohnen/Nichtwohnen; gestrichelt: flächengewichteter Mittelwert. Szenario per Dropdown."""
    k = erg['kennwerte']
    summe = k[(k.Gruppe == GRUPPE_RW_GEO) & (k.Kennwert == PRAEFIX_RW + 'SUMME') & k.Wert.notna()]
    spez = summe[summe.Einheit == 'kWh/(m² NGF a)'].set_index(['Szenario_ID', 'Kategorie']).Wert
    gwh = summe[summe.Einheit == 'GWh/a'].set_index(['Szenario_ID', 'Kategorie']).Wert
    ngf = k[(k.Gruppe == 'Geometrie') & (k.Kennwert == 'NGF') & (k.Einheit == 'm²')].set_index(['Szenario_ID', 'Kategorie']).Wert
    szen = [s for s in erg['szenarien'] if s in set(spez.index.get_level_values(0))]
    if not szen:
        return None
    start = szenario if szenario in szen else szen[0]
    daten = {}
    for s in szen:
        t = pd.DataFrame({'spez': spez.xs(s, level=0), 'gwh': gwh.xs(s, level=0), 'ngf': ngf.xs(s, level=0)}).dropna()
        t = t[t.ngf > 0].sort_values('spez')
        t['breite'] = t.ngf / 1e6
        t['x0'] = t.breite.cumsum() - t.breite
        daten[s] = t
    xmax = max(t.breite.sum() for t in daten.values()) * 1.01
    ymax = max(t.spez.max() for t in daten.values()) * 1.15
    fig, titel, linien = go.Figure(), {}, {}
    for s in szen:
        t = daten[s]
        total = t.gwh.sum()
        fig.add_bar(x=t.x0 + t.breite / 2, width=t.breite, y=t.spez, text=t.index, textposition='inside', textangle=-90, insidetextanchor='middle',
                    marker=dict(color=['#3F7861' if g in gs.WOHN_GEOS else '#C27C2C' for g in t.index], line=dict(color='white', width=1.5)),
                    customdata=np.c_[t.index, t.ngf / 1e6, t.gwh, t.gwh / total * 100], name=s, visible=s == start, showlegend=False,
                    hovertemplate='<b>%{customdata[0]}</b><br>NGF: %{customdata[1]:,.1f} Mio. m²<br>Spezifisch: %{y:,.1f} kWh/(m² NGF a)'
                                  '<br>Energie: %{customdata[2]:,.0f} GWh/a (%{customdata[3]:.1f} % des Gesamtbedarfs)<extra></extra>')
        mittel = total * 1e6 / t.ngf.sum()
        linien[s] = [dict(type='line', xref='x', yref='y', x0=0, x1=t.breite.sum(), y0=mittel, y1=mittel, line=dict(dash='dash', color='#333', width=1.5))]
        titel[s] = f'Raumwärme: Effizienz und Beitrag je Geometrie · {s} · Gesamt {total / 1000:,.1f} TWh/a, Mittel {mittel:,.0f} kWh/(m² NGF a)'
    fig.update_layout(template='plotly_white', height=650, title=titel[start], bargap=0, margin=dict(t=120), shapes=linien[start],
                      xaxis=dict(title='kumulierte NGF (Mio. m²), sparsamste Geometrie links', range=[0, xmax]),
                      yaxis=dict(title='Endenergie Raumwärme, kWh/(m² NGF a)', range=[0, ymax]),
                      updatemenus=[dict(x=0, y=1.14, xanchor='left', active=szen.index(start), buttons=[
                          dict(label=s, method='update', args=[{'visible': [j == i for j in range(len(szen))]}, {'title': titel[s], 'shapes': linien[s]}])
                          for i, s in enumerate(szen)])])
    fig.add_annotation(text='Fläche eines Balkens = Jahresenergie · grün: Wohnen, orange: Nichtwohnen · gestrichelt: flächengewichteter Mittelwert',
                       xref='paper', yref='paper', x=0, y=-0.12, showarrow=False, font=dict(size=11))
    return fig

NUTZUNGSFARBEN = {'Nutzerstrom': '#7B8D9D', 'Heizen': '#B04A4A', 'Kühlen': '#2F6690', 'Warmwasser': '#C27C2C', 'Lüftung': '#8A9A5B'}
QUELLENFARBEN = {'PV direkt': '#E3B505', 'PV Überdeckung': '#F2D675', 'E-Batterie': '#6B5B95', 'Flexibel direkt': '#3F7861',
                 'Flexibel Überdeckung': '#9CC5A1', 'Netzstrom': '#7B8D9D'}
ALLE_TRAEGER = 'Alle Träger'


def _bereich_daten(erg, gruppe):
    """Kennwerte einer Energiegruppe (GWh/a, Wohnen/Nichtwohnen, ohne Umgebungswärme) mit TWh-Spalte; leer, wenn keine Daten."""
    k = erg['kennwerte']
    d = k[(k.Gruppe == gruppe) & (k.Einheit == 'GWh/a') & k.Bereich.isin(list(BEREICHSNAMEN)) & (k.Kategorie != gs.TRAEGER_UMWELT) & k.Wert.notna()].copy()
    d['Bereich_Name'] = d.Bereich.map(BEREICHSNAMEN)
    d['Nutzung'] = d.Kennwert.str.split(' ', n=1).str[1]
    d['TWh'] = d.Wert / 1000.0
    return d


def grafik_endenergie_nutzung(erg, traeger='Strom'):
    """Endenergie nach Nutzung je Szenario und Bereich (Wohnen/Nichtwohnen), gestapelt nach Nutzung (TWh/a), ohne Umgebungswärme.
    Dropdown: Energieträger oder 'Alle Träger' (Summe ohne Umgebungswärme). Startauswahl `traeger` (Kurzform genügt, z. B. 'Strom').
    y-Achse je Auswahl fest (über alle Szenarien), Summenbeschriftung. None, wenn keine Daten vorliegen."""
    d = _bereich_daten(erg, gs.GRUPPE_NUTZUNG)
    if d.empty:
        return None
    vorhanden = [t for t in TRAEGERFARBEN if t in set(d.Kategorie)] + sorted(set(d.Kategorie) - set(TRAEGERFARBEN) - {gs.SUMME_NUTZUNG})
    auswahl = [ALLE_TRAEGER] + vorhanden if gs.SUMME_NUTZUNG in set(d.Kategorie) else vorhanden
    start = next((t for t in auswahl if t == traeger), None) or next((t for t in auswahl if str(traeger).lower() in t.lower()), auswahl[0])
    szen = [s for s in erg['szenarien'] if s in set(d.Szenario_ID)]
    combos = [(s, b) for s in szen for b in BEREICHSFARBEN]
    x = [[c[0] for c in combos], [c[1] for c in combos]]
    nutzungen = [n for n in gs.NUTZUNGEN if n in set(d.Nutzung)]
    fig, titel, yrange = go.Figure(), {}, {}
    for t in auswahl:
        dt = d[d.Kategorie == (gs.SUMME_NUTZUNG if t == ALLE_TRAEGER else t)]
        tab = dt.pivot_table(index=['Szenario_ID', 'Bereich_Name'], columns='Nutzung', values='TWh', aggfunc='first')
        nt = [n for n in nutzungen if n in tab]
        for n in nutzungen:
            werte = [float(tab[n].get(c, np.nan)) if n in tab else np.nan for c in combos]
            fig.add_bar(x=x, y=werte, name=n, marker_color=NUTZUNGSFARBEN.get(n, '#999999'), legendgroup=n, showlegend=(t == start and n in nt), visible=t == start,
                        hovertemplate='%{x}<br>' + n + ': %{y:,.2f} TWh/a<extra></extra>')
        tot = tab[nt].sum(axis=1, min_count=1).reindex(combos) if nt else pd.Series(np.nan, index=pd.MultiIndex.from_tuples(combos))
        fig.add_scatter(x=x, y=tot.to_numpy(), mode='text', text=[f'{v:,.1f}' if np.isfinite(v) else '' for v in tot], textposition='top center',
                        showlegend=False, hoverinfo='skip', visible=t == start)
        top = float(np.nanmax(tot.to_numpy())) if np.isfinite(tot.to_numpy()).any() else 1.0
        yrange[t] = [0, max(top, 1e-9) * 1.15]
        titel[t] = f'Endenergie nach Nutzung · {t} · Wohnen / Nichtwohnen'
    n = len(nutzungen) + 1
    fig.update_layout(template='plotly_white', barmode='stack', height=650, title=titel[start], yaxis=dict(title='TWh/a', range=yrange[start]),
                      margin=dict(t=120, b=150), legend_title_text='Nutzung',
                      updatemenus=[dict(x=0, y=1.14, xanchor='left', active=auswahl.index(start), buttons=[
                          dict(label=t, method='update', args=[{'visible': [j // n == i for j in range(n * len(auswahl))]},
                                                               {'title': titel[t], 'yaxis.range': yrange[t]}]) for i, t in enumerate(auswahl)])])
    _hinweis_annotation(fig, _energie_hinweise(d, erg['szenarien']))
    return fig


def grafik_stromdeckung(erg, szenario=None):
    """Deckung des Strombedarfs (ohne Mobilität) je Bereich und Nutzung, gestapelt nach Quelle (TWh/a).
    Dropdown: Szenario (Startauswahl `szenario`, sonst das erste mit Daten). y-Achse über alle Szenarien fest. None, wenn keine Daten vorliegen."""
    d = _bereich_daten(erg, gs.GRUPPE_STROMDECKUNG)
    if d.empty:
        return None
    szen = [s for s in erg['szenarien'] if s in set(d.Szenario_ID)]
    start = szenario if szenario in szen else szen[0]
    nutzungen = [n for n in gs.NUTZUNGEN if n in set(d.Nutzung)]
    combos = [(b, n) for b in BEREICHSFARBEN for n in nutzungen]
    x = [[c[0] for c in combos], [c[1] for c in combos]]
    quellen = [q for q in QUELLENFARBEN if q in set(d.Kategorie)] + sorted(set(d.Kategorie) - set(QUELLENFARBEN))
    summen = d.groupby(['Szenario_ID', 'Bereich_Name', 'Nutzung']).TWh.sum(min_count=1)
    ymax = float(summen.max()) * 1.15 if len(summen) and np.isfinite(summen.max()) and summen.max() > 0 else 1.0
    fig, titel, notiz = go.Figure(), {}, {}
    for s in szen:
        ds = d[d.Szenario_ID == s]
        for q in quellen:
            sub = ds[ds.Kategorie == q].set_index(['Bereich_Name', 'Nutzung']).TWh
            fig.add_bar(x=x, y=[float(sub.get(c, np.nan)) for c in combos], name=q, marker_color=QUELLENFARBEN.get(q, '#999999'), legendgroup=q,
                        showlegend=s == start, visible=s == start, hovertemplate='%{x}<br>' + q + ': %{y:,.3f} TWh/a<extra></extra>')
        tot = ds.groupby(['Bereich_Name', 'Nutzung']).TWh.sum(min_count=1).reindex(combos)
        fig.add_scatter(x=x, y=tot.to_numpy(), mode='text', text=[f'{v:,.1f}' if np.isfinite(v) else '' for v in tot], textposition='top center',
                        showlegend=False, hoverinfo='skip', visible=s == start)
        titel[s] = f'Deckung des Strombedarfs nach Quelle · {s}'
        h = _energie_hinweise(ds, [s])
        notiz[s] = [dict(text=h, xref='paper', yref='paper', x=0, y=-0.28, showarrow=False, align='left', font=dict(size=11, color='#B04A4A'))] if h else []
    n = len(quellen) + 1
    fig.update_layout(template='plotly_white', barmode='stack', height=650, title=titel[start], yaxis=dict(title='TWh/a', range=[0, ymax]),
                      margin=dict(t=120, b=150), legend_title_text='Quelle', annotations=notiz[start],
                      updatemenus=[dict(x=0, y=1.14, xanchor='left', active=szen.index(start), buttons=[
                          dict(label=s, method='update', args=[{'visible': [j // n == i for j in range(n * len(szen))]},
                                                               {'title': titel[s], 'annotations': notiz[s]}]) for i, s in enumerate(szen)])])
    return fig


def grafiken(erg):
    figs = {'Uebersicht': grafik_uebersicht(erg), 'Referenzvergleich': grafik_referenz(erg)}
    e = grafik_energie(erg)
    if e is not None:
        figs['Energie'] = e
    if erg['paarvergleich'] is not None:
        figs['Paar_Qualitaet_Versorgung'] = grafik_paar_matrix(erg['paarvergleich'])
    for key, fn in [('Endenergie_Summe', grafik_endenergie_summe), ('Endenergie_RW_Geometrie', grafik_rw_geometrie),
                    ('Endenergie_Nutzung', grafik_endenergie_nutzung), ('Stromdeckung', grafik_stromdeckung)]:
        f = fn(erg)
        if f is not None:
            figs[key] = f
    return figs

# ---------------------------------------------------------------------------
# Export
# ---------------------------------------------------------------------------

def exportiere(erg, ersetzen=False, ergebnisordner=None):
    """Schreibt den Vergleich geprüft nach results/vergleiche/<Vergleich_ID>/ (Arbeitsordner, dann veröffentlichen)."""
    projekt = erg['projekt']
    base = Path(ergebnisordner) if ergebnisordner is not None else projekt['ergebnisse']['vergleiche']
    target = base / erg['vergleich_id']
    if target.exists() and not ersetzen:
        raise FileExistsError(f'{target} existiert; ERSETZEN=True setzen, um den Vergleich zu ersetzen.')
    base.mkdir(parents=True, exist_ok=True)
    stage = gs._neuer_arbeitsordner(base, erg['vergleich_id'])
    try:
        p = erg['paarvergleich']
        erg['kennwerte'].to_csv(stage / 'Kennwerte_Alle_Szenarien.csv', sep=';', index=False, encoding='utf-8-sig', float_format='%.12g')
        erg['vergleichbarkeit'].to_csv(stage / 'Vergleichbarkeit.csv', sep=';', index=False, encoding='utf-8-sig')
        erg['referenzvergleich'].to_csv(stage / 'Referenzvergleich.csv', sep=';', index=False, encoding='utf-8-sig', float_format='%.12g')
        paar = p['merkmale'].assign(Szenario_A=p['szenario_a'], Szenario_B=p['szenario_b']) if p is not None else pd.DataFrame(columns=['Hinweis'])
        paar.to_csv(stage / 'Paarvergleich.csv', sep=';', index=False, encoding='utf-8-sig', float_format='%.12g')
        (p['typen'] if p is not None else pd.DataFrame(columns=['Hinweis'])).to_csv(stage / 'Typenvergleich.csv', sep=';', index=False, encoding='utf-8-sig', float_format='%.10f')
        blaetter = {'Szenarien': erg['meta'], 'Status': statusuebersicht(erg), 'Uebersicht': erg['uebersicht'], 'Vergleichbarkeit': erg['vergleichbarkeit'],
                    'Referenzvergleich': erg['referenzvergleich']}
        if p is not None:
            blaetter.update({'Paar_Merkmale': p['merkmale'], 'Paar_Umverteilung': p['untergrenzen'],
                             'Paar_Qual_Vers_Delta': p['qe_delta'].rename_axis('Qualitaet').reset_index(), 'Paar_Kontrollen': p['kontrollen']})
        with pd.ExcelWriter(stage / 'Vergleich.xlsx', engine='openpyxl') as w:
            for name, df in blaetter.items():
                df.to_excel(w, sheet_name=name[:31], index=False)
                w.sheets[name[:31]].freeze_panes = 'B2'
        figs = grafiken(erg)
        seite = ['<!doctype html><html><head><meta charset="utf-8"><title>Szenarienvergleich</title></head><body style="font-family:sans-serif">',
                 '<h1>Szenarienvergleich ' + html.escape(erg['vergleich_id']) + '</h1>',
                 '<p>Referenz: ' + html.escape(erg['referenz']) + ' · Szenarien: ' + html.escape(', '.join(erg['szenarien'])) + '</p>',
                 '<p>Zustandsvergleich gespeicherter Ergebnisse. Jahreswerte sind mittlere Nettoänderungen, keine Brutto-Maßnahmenraten. Gleichjährige Szenarien erhalten keine Jahresraten.</p>',
                 statusuebersicht(erg).to_html(index=False)]
        seite += [f.to_html(full_html=False, include_plotlyjs=(i == 0)) for i, f in enumerate(figs.values())]
        seite.append('</body></html>')
        (stage / 'Vergleich.html').write_text('\n'.join(seite), encoding='utf-8')
        protokoll = {'schema_version': SCHEMA_VERSION, 'vergleich_id': erg['vergleich_id'], 'szenarien': erg['szenarien'], 'referenz': erg['referenz'],
                     'paar': erg['paar'], 'mindestabdeckung_pct': erg['mindestabdeckung_pct'], 'eingaben': erg['_eingaben'],
                     'szenariometadaten': json.loads(erg['meta'].to_json(orient='records', force_ascii=False)),
                     'statusuebersicht': json.loads(statusuebersicht(erg).to_json(orient='records', force_ascii=False)),
                     'regeln': {'differenzen_nur_bei': [VERGLEICHBAR, BEDINGT], 'relative_aenderung': 'nur bei Referenzwert ungleich 0',
                                'jahresrate': 'nur bei positiver Zeitspanne; mittlere Nettoänderung', 'energie_sperrt_flaeche': False,
                                'flussrekonstruktion': False},
                     'paarvergleich': None if p is None else {'szenario_a': p['szenario_a'], 'szenario_b': p['szenario_b'], 'jahre': p['jahre'],
                                                               'gleiche_ngf': p['gleiche_ngf'], 'kontrollen': p['kontrollen'].to_dict('records')},
                     'software': {**gs._software(), 'projektfassung': _projektfassung()}, 'modul_sha256': gs._sha(Path(__file__))}
        protokoll['ausgaben'] = {n: gs._sha(stage / n) for n in EXPORTDATEIEN if n != 'vergleichsprotokoll.json'}
        (stage / 'vergleichsprotokoll.json').write_text(json.dumps(protokoll, ensure_ascii=False, indent=2, allow_nan=False, default=str), encoding='utf-8')
        for n in EXPORTDATEIEN:
            if not (stage / n).is_file():
                raise IOError(f'Export unvollständig: {n}')
        gs.veroeffentliche_ordner(stage, target)
    finally:
        if stage.exists():
            gs.shutil.rmtree(stage)
    return target

def lade_vergleich(vergleich_id, projekt=None, ordner=None):
    """Lädt einen gespeicherten Vergleich und prüft die Ausgabehashes (nur lesen)."""
    if ordner is None:
        ordner = gs.lade_projekt(projekt)['ergebnisse']['vergleiche'] / vergleich_id
    ordner = Path(ordner)
    log = json.loads((ordner / 'vergleichsprotokoll.json').read_text(encoding='utf-8'))
    bad = [n for n, h in log.get('ausgaben', {}).items() if not (ordner / n).is_file() or gs._sha(ordner / n) != h]
    if bad:
        raise ValueError('Gespeicherter Vergleich verändert oder unvollständig: ' + ', '.join(bad))
    lies = lambda n: pd.read_csv(ordner / n, sep=';', encoding='utf-8-sig', keep_default_na=False, na_values=[''])
    return {'protokoll': log, 'kennwerte': lies('Kennwerte_Alle_Szenarien.csv'), 'vergleichbarkeit': lies('Vergleichbarkeit.csv'),
            'referenzvergleich': lies('Referenzvergleich.csv'), 'integritaet': 'OK (SHA-256 der Ausgaben geprüft)' if 'ausgaben' in log else 'ALTFORMAT'}
