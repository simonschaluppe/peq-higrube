"""Darstellung von Flächenströmen und Maßnahmenraten nach dem Styleguide (styles/plotly_formatting.py).

Liest nur ein vorhandenes, gültiges Flussergebnis (Status MACHBAR) und die Tabellen aus massnahmen.py.
Keine Optimierung, keine Zustandsbildung; geschrieben wird nur in exportiere_abbildungen() und nur auf
ausdrücklichen Aufruf. Gruppen, Ansichten und Schwellen: config/flaechenstroeme/darstellung.json;
Versorgungsgruppen: massnahmen.json (versorgungswechsel.gruppen); Farben der Einzelkategorien:
TYPOLOGY_COLORS im Styleguide. Fehlt der Styleguide (z. B. in Testprojekten), wird neutral grau gezeichnet
und das in fig.layout.meta['stil'] vermerkt.
"""
from pathlib import Path
import importlib.util
import json
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from distribution_to_json import DOMAENEN

SCHEMA = '1.0'
MACHBAR = 'MACHBAR'
DIMS = ['geometry', 'quality', 'energy', 'pv', 'flex', 'weather', 'mass']
DOM = {'geometry': DOMAENEN['geometrie'], 'quality': DOMAENEN['qualitaet'], 'energy': DOMAENEN['versorgung'],
       'pv': DOMAENEN['pv'], 'flex': DOMAENEN['flex'], 'weather': ['Wien', 'Innsbruck'], 'mass': DOMAENEN['masse']}
LABEL = {'quality': 'Qualität', 'energy': 'Versorgung', 'pv': 'PV', 'flex': 'Flexibilität',
         'geometry': 'Geometrie', 'weather': 'Wetter', 'mass': 'Speichermasse'}
NEUBAU, ABRISS = 'Neubau (Zeitraum)', 'Abriss (Zeitraum)'
GRAU = '#90969b'
STIL_DATEI = Path('styles') / 'plotly_formatting.py'


# ---------------------------------------------------------------------------
# Konfiguration und Styleguide
# ---------------------------------------------------------------------------
def lade_darstellung(projekt):
    """Liest darstellung.json (neben uebergaenge.json) und ergänzt die Versorgungsgruppen aus massnahmen.json."""
    pfad = Path(projekt['konfiguration']['uebergaenge']).parent / 'darstellung.json'
    cfg = json.loads(pfad.read_text(encoding='utf-8'))
    ms = json.loads(Path(projekt['konfiguration']['massnahmen']).read_text(encoding='utf-8'))
    cfg['gruppen']['energy'] = ms['versorgungswechsel']['gruppen']
    pruefe_darstellung(cfg)
    cfg['datei'] = pfad.name
    return cfg


def pruefe_darstellung(cfg):
    """Jede Kategorie gehört genau einer Gruppe an; Ansichten nennen nur bekannte Merkmale."""
    if str(cfg.get('schema_version')) != SCHEMA:
        raise ValueError(f'darstellung.json: schema_version {SCHEMA} erwartet.')
    for dim, gruppen in cfg['gruppen'].items():
        if dim not in DOM:
            raise ValueError(f'darstellung.json: unbekanntes Merkmal {dim!r}.')
        werte = [k for v in gruppen.values() for k in v]
        if sorted(werte) != sorted(DOM[dim]) or len(werte) != len(set(werte)):
            raise ValueError(f'darstellung.json: Gruppen für {dim} müssen jede Kategorie genau einmal enthalten.')
    for a in cfg['ansichten']:
        if not a['merkmale'] or not set(a['merkmale']) <= set(DIMS) or not set(a['gruppiert']) <= set(a['merkmale']):
            raise ValueError(f"darstellung.json: Ansicht {a.get('name')!r} ungültig.")
        if not set(a['gruppiert']) <= set(cfg['gruppen']):
            raise ValueError(f"darstellung.json: Ansicht {a['name']!r} gruppiert ein Merkmal ohne Gruppen.")
    return True


def lade_stil(projekt):
    """Styleguide-Modul aus dem nächsten übergeordneten Ordner mit styles/plotly_formatting.py oder None."""
    for ordner in [Path(projekt['root']).resolve(), *Path(projekt['root']).resolve().parents]:
        datei = ordner / STIL_DATEI
        if datei.is_file():
            spec = importlib.util.spec_from_file_location('peq_plotly_formatting', datei)
            modul = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(modul)
            return modul
    return None


def _rgba(farbe, alpha):
    farbe = farbe.lstrip('#')
    return 'rgba(' + ','.join(str(int(farbe[i:i + 2], 16)) for i in (0, 2, 4)) + f',{alpha})'


def farbe(dim, wert, cfg, stil):
    """Farbe einer Kategorie oder Gruppe aus TYPOLOGY_COLORS (grau ohne Styleguide)."""
    if stil is None:
        return GRAU
    tc = stil.TYPOLOGY_COLORS
    schluessel = cfg['gruppenfarbe_aus'].get(dim, {}).get(wert) or cfg['kategoriefarbe_aus'].get(wert, wert)
    return tc.get(schluessel, GRAU)


def _layout(fig, titel, stil, cfg, hoehe):
    if stil is not None:
        stil.format_figure(fig, titel, unit='', height=hoehe)
    else:
        fig.update_layout(template='plotly_white', title=dict(text=titel, font=dict(size=18)), height=hoehe,
                          font=dict(family='Arial, sans-serif', size=13), separators=',.')
    fig.update_layout(font_color=cfg['neutralfarben']['schrift'], meta={'stil': 'styleguide' if stil is not None else 'ohne Styleguide'})
    return fig


# ---------------------------------------------------------------------------
# Sankey
# ---------------------------------------------------------------------------
def _schluessel(frame, prefix, merkmale, gruppiert, cfg):
    teile = []
    for d in merkmale:
        s = frame[prefix + d].astype(str)
        if d in gruppiert:
            zuordnung = {k: g for g, v in cfg['gruppen'][d].items() for k in v}
            s = s.map(zuordnung)
            if s.isna().any():
                raise ValueError(f'Kategorie ohne Gruppe in {d}.')
        teile.append(s)
    return pd.Series(list(zip(*teile)), index=frame.index) if teile else pd.Series(dtype=object)


def reihenfolge(dim, gruppiert, cfg):
    """Feste Reihenfolge der Kategorien bzw. Gruppen eines Merkmals."""
    return list(cfg['gruppen'][dim]) if dim in gruppiert else list(DOM[dim])


def sankey_daten(result, merkmale, gruppiert=(), cfg=None, nur_aenderungen=False, schwelle_anteil=None):
    """Aggregierte Flüsse Herkunft → Ziel für eine Ansicht; Neubau und Abriss als eigene Knoten.

    Rückgabe: DataFrame (q, z, NGF_m2, unveraendert); attrs: ausgeblendet_m2/anzahl (Schwelle bzw. unverändert),
    gesamt_m2. Knoten sind Tupel der (gruppierten) Kategorien in der Reihenfolge von `merkmale`."""
    if result.get('status') != MACHBAR:
        raise ValueError('Keine gültigen Flüsse verfügbar (Status ≠ MACHBAR).')
    gruppiert = list(gruppiert)
    f = result['fluesse']
    t = pd.DataFrame({'q': _schluessel(f, 'pre_', merkmale, gruppiert, cfg), 'z': _schluessel(f, 'post_', merkmale, gruppiert, cfg),
                      'NGF_m2': f.NGF_m2.astype(float)})
    n = result.get('neubau'); a = result.get('abriss')
    if isinstance(a, pd.DataFrame) and len(a):
        t = pd.concat([t, pd.DataFrame({'q': _schluessel(a, 'pre_', merkmale, gruppiert, cfg), 'z': ABRISS, 'NGF_m2': pd.to_numeric(a.NGF_m2)})])
    if isinstance(n, pd.DataFrame) and len(n):
        t = pd.concat([t, pd.DataFrame({'q': NEUBAU, 'z': _schluessel(n, 'post_', merkmale, gruppiert, cfg), 'NGF_m2': pd.to_numeric(n.NGF_m2)})])
    t = t.groupby(['q', 'z'], as_index=False, sort=False).NGF_m2.sum()
    t = t[t.NGF_m2 > 0].reset_index(drop=True)
    t['unveraendert'] = t.q.eq(t.z)
    gesamt = float(t.NGF_m2.sum())
    schwelle = (cfg or {}).get('schwelle_anteil', 0.0) if schwelle_anteil is None else schwelle_anteil
    weg = t.NGF_m2 < schwelle * gesamt
    if nur_aenderungen:
        weg |= t.unveraendert
    out = t[~weg].reset_index(drop=True)
    out.attrs.update({'gesamt_m2': gesamt, 'ausgeblendet_m2': float(t.NGF_m2[weg].sum()), 'ausgeblendet_anzahl': int(weg.sum()),
                      'unveraendert_m2': float(t.NGF_m2[t.unveraendert].sum()), 'nur_aenderungen': bool(nur_aenderungen)})
    return out


def _knotenfolge(werte, merkmale, gruppiert, cfg, extern):
    rang = [{v: i for i, v in enumerate(reihenfolge(d, gruppiert, cfg))} for d in merkmale]
    innen = sorted([w for w in werte if isinstance(w, tuple)], key=lambda w: [r[v] for r, v in zip(rang, w)])
    if extern == NEUBAU:
        return ([NEUBAU] if NEUBAU in werte else []) + innen
    return innen + ([ABRISS] if ABRISS in werte else [])


def _ypos(knoten, groesse, luecke=0.008, mindest=0.026):
    """Knotenmitten (0..1); kleine Knoten erhalten einen Mindestplatz, damit Beschriftungen nicht überlappen."""
    gesamt = sum(groesse[k] for k in knoten)
    if gesamt <= 0:
        return [0.5] * len(knoten), 1.0
    frei = 0.98 - luecke * max(len(knoten) - 1, 0)
    anteil = np.array([groesse[k] / gesamt for k in knoten])
    platz = anteil * frei
    klein = np.zeros(len(knoten), bool)
    for _ in range(len(knoten) + 1):
        klein = klein | (platz < mindest)
        rest = frei - mindest * klein.sum()
        if rest <= 0 or anteil[~klein].sum() <= 0:
            platz = np.full(len(knoten), frei / len(knoten)); break
        neu = np.where(klein, mindest, anteil * rest / anteil[~klein].sum())
        if np.allclose(neu, platz):
            break
        platz = neu
    y, out = 0.01, []
    for h in platz:
        out.append(y + h / 2)
        y += h + luecke
    gross = ~klein
    skala = float((platz[gross] / (anteil[gross] * gesamt)).min()) if gross.any() else frei / gesamt
    return out, skala


def sankey_spur(result, ansicht, cfg, stil=None, nur_aenderungen=False, hoehe=None):
    """Eine Sankey-Spur (go.Sankey) und die Kenndaten der Ansicht."""
    merkmale, gruppiert = ansicht['merkmale'], ansicht['gruppiert']
    t = sankey_daten(result, merkmale, gruppiert, cfg, nur_aenderungen)
    farbdim = merkmale[-1]
    links = _knotenfolge(set(t.q), merkmale, gruppiert, cfg, NEUBAU)
    rechts = _knotenfolge(set(t.z), merkmale, gruppiert, cfg, ABRISS)
    gq, gz = {}, {}   # Summen je Knoten (Knoten sind Tupel oder Text, daher ohne groupby)
    for q, z, v in zip(t.q, t.z, t.NGF_m2):
        gq[q] = gq.get(q, 0.0) + v; gz[z] = gz.get(z, 0.0) + v
    name = lambda k: k if isinstance(k, str) else ' · '.join(k)
    knotenfarbe = lambda k: cfg['neutralfarben']['extern'] if isinstance(k, str) else farbe(farbdim, k[-1], cfg, stil)
    gesamt = t.attrs['gesamt_m2']
    grenze = cfg.get('beschriftung_ab_anteil', 0) * (t.NGF_m2.sum() if nur_aenderungen else gesamt)
    beschriftung = [name(k) if gq[k] >= grenze else '' for k in links] + [name(k) if gz[k] >= grenze else '' for k in rechts]
    idx = {('q', k): i for i, k in enumerate(links)}
    idx.update({('z', k): len(links) + i for i, k in enumerate(rechts)})
    neutral = cfg['neutralfarben']
    linkfarbe = [_rgba(neutral['unveraendert'], .5) if u else (_rgba(neutral['extern'], .45) if z == ABRISS else _rgba(knotenfarbe(z), .45))
                 for z, u in zip(t.z, t.unveraendert)]
    hq = 100 * t.NGF_m2.to_numpy() / np.array([gq[k] for k in t.q]); hz = 100 * t.NGF_m2.to_numpy() / np.array([gz[k] for k in t.z])
    ja, jb = result['jahr_a'], result['jahr_b']
    hoehe = hoehe or max(520, min(1100, 30 * max(len(links), len(rechts)) + 200))
    flaeche = max(hoehe - 155, 200)  # Zeichenhöhe in px (Ränder oben 125, unten 30)
    mindest = 17 / flaeche  # Platz für eine Beschriftungszeile
    yl, sl = _ypos(links, gq, mindest=mindest); yr, sr = _ypos(rechts, gz, mindest=mindest)
    # Plotly skaliert Knotenhöhen selbst: pad so wählen, dass Plotlys Skala höchstens der eigenen entspricht
    s_px = 0.97 * min(sl, sr) * flaeche
    pad = max(2.0, max((flaeche - s_px * float(sum(g.values()))) / max(len(g) - 1, 1) for g in (gq, gz)))
    spur = go.Sankey(
        arrangement='fixed', valueformat=',.2f', valuesuffix=' Mio. m²',
        node=dict(label=beschriftung, x=[0.001] * len(links) + [0.999] * len(rechts), y=yl + yr,
                  color=[knotenfarbe(k) for k in links + rechts], pad=pad, thickness=14, line=dict(width=.3, color=neutral['knotenrand']),
                  customdata=[f'{name(k)} · {ja}' if k != NEUBAU else name(k) for k in links] + [f'{name(k)} · {jb}' if k != ABRISS else name(k) for k in rechts],
                  hovertemplate='%{customdata}<br>%{value:,.2f} Mio. m² NGF<extra></extra>'),
        link=dict(source=[idx['q', k] for k in t.q], target=[idx['z', k] for k in t.z], value=t.NGF_m2 / 1e6, color=linkfarbe,
                  customdata=np.column_stack([hq, hz]),
                  hovertemplate='%{source.customdata} → %{target.customdata}<br>%{value:,.3f} Mio. m² NGF<br>'
                                '%{customdata[0]:.1f} % der Herkunft · %{customdata[1]:.1f} % des Ziels<extra></extra>'))
    info = {'Ansicht': ansicht['name'], 'Knoten_links': len(links), 'Knoten_rechts': len(rechts), 'Fluesse': len(t),
            'Gesamt_Mio_m2': gesamt / 1e6, 'Unveraendert_Mio_m2': t.attrs['unveraendert_m2'] / 1e6,
            'Ausgeblendet_Mio_m2': t.attrs['ausgeblendet_m2'] / 1e6, 'Ausgeblendet_Fluesse': t.attrs['ausgeblendet_anzahl'],
            'Nur_Aenderungen': nur_aenderungen, 'Hoehe_px': hoehe}
    return spur, info


def zahl(wert, stellen=1):
    """Zahl im deutschen Format (Tausender mit schmalem Leerzeichen, Dezimalkomma)."""
    return f'{wert:,.{stellen}f}'.replace(',', '\u202f').replace('.', ',')


def _untertitel(info):
    teile = []
    if info['Nur_Aenderungen']:
        teile.append(f"ohne unveränderte Flächen ({zahl(info['Unveraendert_Mio_m2'])} Mio. m²)")
        klein = info['Ausgeblendet_Mio_m2'] - info['Unveraendert_Mio_m2']
        if klein > 0.005:
            teile.append(f"kleine Flüsse ausgeblendet ({zahl(klein, 2)} Mio. m²)")
        teile.append('Bandfarbe: Ziel')
    else:
        if info['Ausgeblendet_Fluesse']:
            teile.append(f"{info['Ausgeblendet_Fluesse']} kleine Flüsse ausgeblendet ({zahl(info['Ausgeblendet_Mio_m2'], 2)} Mio. m²)")
        teile.append('graue Bänder: unverändert, farbige Bänder: Ziel')
    return ' · '.join(teile)


def _jahreskoepfe(fig, result):
    for x, jahr, anker in [(0, result['jahr_a'], 'left'), (1, result['jahr_b'], 'right')]:
        fig.add_annotation(x=x, y=1.0, yshift=22, xref='paper', yref='paper', text=f'<b>{jahr}</b>', showarrow=False, xanchor=anker, font_size=14)


def sankey(result, ansicht, cfg, stil=None, nur_aenderungen=False, hoehe=None):
    """Ein Sankey für eine Ansicht aus darstellung.json (Dict mit name, merkmale, gruppiert) oder ihren Namen."""
    if isinstance(ansicht, str):
        ansicht = next(a for a in cfg['ansichten'] if a['name'] == ansicht)
    spur, info = sankey_spur(result, ansicht, cfg, stil, nur_aenderungen, hoehe)
    hoehe = info['Hoehe_px']
    fig = go.Figure(spur)
    titel = f"Flächenströme {result['szenario_a']} → {result['szenario_b']} · {ansicht['name']}<br><sup>{_untertitel(info)}</sup>"
    _layout(fig, titel, stil, cfg, hoehe)
    fig.update_layout(margin=dict(l=25, r=25, t=125, b=30))
    _jahreskoepfe(fig, result)
    fig.layout.meta = dict(fig.layout.meta or {}, info=info)
    return fig


def sankey_auswahl(result, cfg, stil=None, nur_aenderungen=False, hoehe=900):
    """Alle Ansichten aus darstellung.json in einer Abbildung mit Auswahlmenü."""
    fig = go.Figure(); titel = []
    for i, a in enumerate(cfg['ansichten']):
        spur, info = sankey_spur(result, a, cfg, stil, nur_aenderungen, hoehe)
        spur.visible = i == 0
        fig.add_trace(spur)
        titel.append(f"Flächenströme · {a['name']}<br><sup>{_untertitel(info)}</sup>")
    _layout(fig, titel[0], stil, cfg, hoehe)
    fig.update_layout(margin=dict(l=25, r=25, t=140, b=30), updatemenus=[dict(
        x=0, y=1.16, xanchor='left', buttons=[dict(label=a['name'], method='update',
            args=[{'visible': [j == i for j in range(len(cfg['ansichten']))]}, {'title.text': titel[i]}]) for i, a in enumerate(cfg['ansichten'])])])
    _jahreskoepfe(fig, result)
    return fig


def sankey_uebersicht(result, cfg):
    """Kenndaten aller Ansichten (Knoten, Flüsse, ausgeblendete Fläche) als Tabelle."""
    return pd.DataFrame([sankey_spur(result, a, cfg, None)[1] for a in cfg['ansichten']])


# ---------------------------------------------------------------------------
# Maßnahmenraten (Grafiken zu den Tabellen aus massnahmen.py)
# ---------------------------------------------------------------------------
RATE_TA = 'Rate_pct_pro_Jahr'                          # % der Ausgangs-NGF T_A pro Jahr
RATE_TM = 'Rate_mittlerer_Bestand_pct_pro_Jahr'        # % des mittleren Bestands T_M = (T_A + T_B)/2 pro Jahr


def _zeile(raten, name, spalte=RATE_TA):
    r = raten.loc[raten.Massnahme.eq(name), spalte]
    return float(r.iloc[0]) if len(r) and pd.notna(r.iloc[0]) else 0.0


def _davon(raten, start, praefix, spalte=RATE_TA):
    """'davon'-Zeilen direkt unter der Hauptzeile `start` mit dem gegebenen Präfix."""
    i = raten.index[raten.Massnahme.eq(start)]
    if not len(i):
        return []
    out = []
    for _, r in raten.loc[i[0] + 1:].iterrows():
        if r.Ebene not in ('davon', 'Rückwärts'):
            break
        if r.Ebene == 'davon' and r.Massnahme.startswith(praefix):
            out.append((r.Massnahme[len(praefix):].strip(), float(r[spalte] or 0)))
    return out


def ratenbalken(raten, d, cfg, spalte=RATE_TA):
    """Daten für die Ratenübersicht: Balken × Teil × Rate (%/a; Spalte `spalte`, Standard Nenner T_A) und Farbschlüssel."""
    g = d['versorgungswechsel']['gruppen']; s, v, k, p, fl = (d[x]['bezeichnung'] for x in ['thermische_sanierung', 'versorgungswechsel', 'dekarbonisierung', 'pv', 'flex'])
    zeilen = []
    farbe_art = cfg.get('sanierungsart_farbe', {})
    for teil, rate in _davon(raten, s, 'davon Sanierungsart', spalte):
        zeilen.append(('Thermische Sanierung', teil, rate, ('quality', farbe_art.get(teil, 'Neu_30cm'))))
    for teil, rate in _davon(raten, v, 'davon nach', spalte):
        zeilen.append(('Versorgungswechsel', 'nach ' + teil, rate, ('energy', teil)))
    for teil, rate in _davon(raten, k, 'davon fossil →', spalte):
        zeilen.append(('Dekarbonisierung', 'fossil → ' + teil, rate, ('energy', teil)))
    erst = sum(r for _, r in _davon(raten, p, 'davon Erstausstattung', spalte))
    zeilen += [('PV-Ausbau', 'Erstausstattung (PV0 → PV > 0)', erst, ('pv', 'PV70')), ('PV-Ausbau', 'Aufstockung', _zeile(raten, p, spalte) - erst, ('pv', 'PV90')),
               ('Flexibilisierung', 'noFlex → Flex', _zeile(raten, fl, spalte), ('flex', 'Flex')),
               ('Neubau', 'Neubau', _zeile(raten, 'Neubaurate', spalte), ('extern', 'Neubau')),
               ('Abriss', 'Abriss', _zeile(raten, 'Abrissrate', spalte), ('extern', 'Abriss')),
               ('Mindestens eine Änderung', 'Bestand ohne Doppelzählung', _zeile(raten, 'Bestandsfläche mit mindestens einer Änderung (ohne Doppelzählung)', spalte), ('extern', 'Summe'))]
    for _, r in raten[raten.Ebene.eq('Rückwärts')].iterrows():
        if (r[RATE_TA] or 0) > 0:
            zeilen.append(('Nicht klassifiziert / rückwärts', r.Massnahme, float(r[spalte] or 0), ('extern', 'Rueckwaerts')))
    t = pd.DataFrame(zeilen, columns=['Balken', 'Teil', 'Rate_pct_pro_Jahr', 'Farbe'])
    t = t[t.Rate_pct_pro_Jahr.abs() > 1e-12].reset_index(drop=True)
    if not len(t):
        return t
    hauptzeile = {'Thermische Sanierung': s, 'Versorgungswechsel': v, 'Dekarbonisierung': k, 'PV-Ausbau': p}
    for b, name in hauptzeile.items():   # Kontrolle: Teile ergeben die Hauptzeile
        soll, ist = _zeile(raten, name, spalte), t.loc[t.Balken.eq(b), 'Rate_pct_pro_Jahr'].sum()
        if abs(soll - ist) > 1e-9 * max(1, abs(soll)):
            raise ValueError(f'Ratenaufteilung {b} geschlossen? Soll {soll}, Teile {ist}.')
    return t


def _farbe_teil(schluessel, cfg, stil):
    art, wert = schluessel
    if art == 'extern':
        return {'Neubau': '#609c42', 'Abriss': GRAU, 'Summe': '#283f50', 'Rueckwaerts': '#bbc5cc'}[wert] if stil is not None else GRAU
    if art == 'energy':
        return farbe('energy', wert, cfg, stil)
    return farbe(art, wert, cfg, stil)


# Englische Bezeichnungen der Ratenabbildung (Paper-Sprache). Unbekannte Bezeichnungen (z. B. neue Sanierungsarten
# in massnahmen.json) bleiben unverändert stehen; test_darstellung_flaechenstroeme prüft die aktuelle Konfiguration.
RATEN_EN = {
    'Thermische Sanierung': 'Thermal refurbishment', 'Versorgungswechsel': 'Heat supply switch',
    'Dekarbonisierung': 'Decarbonisation', 'PV-Ausbau': 'PV expansion', 'Flexibilisierung': 'Flexibilisation',
    'Neubau': 'New construction', 'Abriss': 'Demolition', 'Mindestens eine Änderung': 'At least one change',
    'Nicht klassifiziert / rückwärts': 'Reverse changes',
    'Tiefe Sanierung (Altbestand → Neu_20/30cm)': 'Deep refurbishment (old stock → Neu_20/30cm)',
    'Teilsanierung (Altbestand → Neu_10cm)': 'Partial refurbishment (old stock → Neu_10cm)',
    'Nachsanierung (1990-99/Neu_10cm → Neu_20/30cm)': 'Follow-up refurbishment (1990-99/Neu_10cm → Neu_20/30cm)',
    'Wärmepumpe': 'Heat pump', 'Fernwärme': 'District heating', 'Biomasse': 'Biomass',
    'Fossil (Erdgas/Öl)': 'Fossil (gas/oil)', 'Strom direkt': 'Direct electric',
    'Erstausstattung (PV0 → PV > 0)': 'First installation (PV0 → PV > 0)', 'Aufstockung': 'Extension',
    'noFlex → Flex': 'noFlex → Flex', 'Bestand ohne Doppelzählung': 'Existing stock, no double counting',
    'Qualitätswechsel nicht als Sanierung klassifiziert': 'Quality change not classified as refurbishment',
    'Wechsel erneuerbar → fossil': 'Renewable → fossil', 'PV-Rückbau (niedrigere PV-Kategorie)': 'PV reduction (lower PV category)',
    'Flex-Rückbau (Flex → noFlex)': 'Flex removal (Flex → noFlex)',
}
NICHT_KLASSIFIZIERT = 'Qualitätswechsel nicht als Sanierung klassifiziert'


def _en(text):
    """Englische Bezeichnung; 'nach X' → 'to x', 'fossil → X' → 'fossil → x' (Teil klein geschrieben)."""
    for de, en in (('nach ', 'to '), ('fossil → ', 'fossil → ')):
        if text.startswith(de):
            t = RATEN_EN.get(text[len(de):], text[len(de):])
            return en + t[:1].lower() + t[1:]
    return RATEN_EN.get(text, text)


def _kurz(teil):
    for p in ('to ', 'fossil → '):
        if teil.startswith(p):
            return teil[len(p):][:1].upper() + teil[len(p):][1:]
    return teil.split(' (')[0]


def zahl_en(wert, stellen=2):
    """Zahl im englischen Format (Dezimalpunkt) für die englischen Paper-Abbildungen."""
    return f'{wert:,.{stellen}f}'


def abbildung_raten(raten, d, cfg, stil=None, titel=None):
    """Waagrechte Balken der Maßnahmenraten (englisch), gestapelt nach den 'davon'-Teilen, direkt beschriftet.

    Primäre Größe: Rate bezogen auf den mittleren Bestand T_M = (T_A + T_B)/2 in %/a (Balkenlänge und Zahl);
    in Klammern die Rate bezogen auf den Ausgangsbestand T_A. Beide Raten beruhen auf derselben Fläche."""
    if RATE_TM not in raten or not raten.attrs.get('nenner_mittel_m2'):
        raise ValueError('Rate bezogen auf den mittleren Bestand fehlt (Spalte ' + RATE_TM + '); massnahmenraten neu ausführen.')
    t = ratenbalken(raten, d, cfg, spalte=RATE_TM)
    t_a = ratenbalken(raten, d, cfg, spalte=RATE_TA)
    if list(zip(t.Balken, t.Teil)) != list(zip(t_a.Balken, t_a.Teil)):
        raise ValueError('Ratenbalken T_M und T_A passen nicht zusammen.')
    nk = t.Teil.eq(NICHT_KLASSIFIZIERT)
    t['Balken_en'] = t.Balken.map(_en); t['Teil_en'] = t.Teil.map(_en)
    if nk.any():   # nur falls massnahmen.json einen zulässigen Qualitätswechsel nicht klassifiziert
        t.loc[t.Balken.eq('Nicht klassifiziert / rückwärts'), 'Balken_en'] = 'Reverse or unclassified changes'
    folge = list(dict.fromkeys(t.Balken_en))
    summe = t.groupby('Balken_en', sort=False).Rate_pct_pro_Jahr.sum()
    summe_a = t_a.assign(Balken_en=t.Balken_en).groupby('Balken_en', sort=False).Rate_pct_pro_Jahr.sum()
    breite = max(summe.max(), 1e-9)
    fig = go.Figure()
    for i, r in t.iterrows():
        einzeln = t.Balken_en.eq(r.Balken_en).sum() == 1
        text = '' if einzeln or r.Rate_pct_pro_Jahr < 0.07 * breite else _kurz(r.Teil_en)
        ra = t_a.Rate_pct_pro_Jahr.iat[i]
        fig.add_trace(go.Bar(y=[r.Balken_en], x=[r.Rate_pct_pro_Jahr], orientation='h', name=r.Teil_en, text=[text],
                             textposition='inside', insidetextanchor='middle', textfont_size=11,
                             marker=dict(color=_farbe_teil(r.Farbe, cfg, stil), line=dict(width=.6, color='white'),
                                         pattern_shape='/' if r.Balken == 'Nicht klassifiziert / rückwärts' else ''),
                             hovertemplate=(f'{r.Balken_en}<br>{r.Teil_en}: ' + '%{x:.2f} %/a (mean stock)'
                                            + f'<br>{ra:.2f} %/a (initial stock)<extra></extra>'), showlegend=False))
    for b, v in summe.items():
        zusatz = f' <span style="font-size:10px">({zahl_en(summe_a[b])})</span>'
        fig.add_annotation(y=b, x=v, text=f'{zahl_en(v)} %/a' + zusatz, showarrow=False, xanchor='left', xshift=6, font_size=12)
    titel = titel or 'Measure rates in the existing stock, new construction and demolition'
    titel += ('<br><sup>Rates relative to the mean stock T_M = (T_A + T_B)/2; in brackets: relative to the initial stock T_A'
              '<br>Individual rates overlap and must not be added; the total extent is given by “At least one change”</sup>')
    _layout(fig, titel, stil, cfg, 500)
    fig.update_layout(barmode='stack', showlegend=False, separators='.,',
                      yaxis=dict(categoryorder='array', categoryarray=folge[::-1], title=''),
                      xaxis=dict(title='% of mean stock NFA per year', range=[0, breite * 1.25]),
                      margin=dict(l=210, r=25, t=115, b=60))
    return fig


def fossilschritte(raten, fossil, d):
    """Wasserfall-Schritte der fossil versorgten Fläche F_A → F_B in Mio. m² NGF (aus Fossilbilanz und Raten)."""
    w = lambda pos: float(fossil.loc[fossil.Position.str.startswith(pos), 'Flaeche_m2'].sum())
    t_a = raten.attrs['nenner_m2']; jahre = raten.attrs['jahre']
    schritte = [('F_A ' + 'Ausgangszustand', w('Fossil versorgte Fläche im Ausgangszustand'), 'absolute'),
                ('Abriss', -w('davon abgerissen'), 'relative')]
    for teil, rate in _davon(raten, d['dekarbonisierung']['bezeichnung'], 'davon fossil →'):
        if rate > 0:
            schritte.append(('→ ' + teil, -rate * t_a * jahre / 100, 'relative'))
    for name, pos, vz in [('erneuerbar → fossil', 'Wechsel erneuerbar → fossil', 1), ('Neubau fossil', 'Neubau fossil', 1)]:
        if w(pos):
            schritte.append((name, vz * w(pos), 'relative'))
    schritte.append(('F_B Zielzustand', w('Fossil versorgte Fläche im Zielzustand'), 'total'))
    t = pd.DataFrame(schritte, columns=['Schritt', 'Flaeche_m2', 'Art'])
    rest = t.loc[t.Art.ne('total'), 'Flaeche_m2'].sum() - t.Flaeche_m2.iloc[-1]
    if abs(rest) > max(1.0, 1e-7 * t_a):
        raise ValueError(f'Fossilbilanz nicht geschlossen (Rest {rest:.1f} m²).')
    return t


def _farbe_schritt(schritt, cfg, stil):
    if schritt.startswith('→ '):
        return farbe('energy', schritt[2:], cfg, stil)
    if schritt == 'Abriss':
        return cfg['neutralfarben']['extern']
    return farbe('energy', 'Fossil (Erdgas/Öl)', cfg, stil)


def abbildung_fossilbilanz(raten, fossil, d, cfg, stil=None):
    """Wasserfall der fossil versorgten Fläche: Ausgangszustand, Abriss, Wechsel je Zielgruppe (in Zielfarbe), Zielzustand."""
    t = fossilschritte(raten, fossil, d)
    stand, basis, hoehe, niveau = 0.0, [], [], []
    for _, r in t.iterrows():
        v = r.Flaeche_m2 / 1e6
        if r.Art in ('absolute', 'total'):
            basis.append(0.0); hoehe.append(v); stand = v
        else:
            basis.append(min(stand, stand + v)); hoehe.append(abs(v)); stand += v
        niveau.append(stand)
    fig = go.Figure(go.Bar(x=t.Schritt, y=hoehe, base=basis, marker_color=[_farbe_schritt(x, cfg, stil) for x in t.Schritt],
                           text=[zahl(v / 1e6) if a != 'relative' else ('−' if v < 0 else '+') + zahl(abs(v) / 1e6)
                                 for v, a in zip(t.Flaeche_m2, t.Art)],
                           textposition='outside', cliponaxis=False, hovertemplate='%{x}: %{text} Mio. m²<extra></extra>'))
    for i in range(len(t) - 1):
        fig.add_shape(type='line', xref='x', yref='y', x0=i + .32, x1=i + .68, y0=niveau[i], y1=niveau[i], line=dict(color='#bbc5cc', width=1))
    _layout(fig, 'Fossil versorgte Fläche: Ausgangszustand → Zielzustand<br><sup>Abnahmen in der Farbe der Zielversorgung</sup>', stil, cfg, 480)
    fig.update_layout(yaxis_title='Mio. m² NGF', showlegend=False, bargap=.35, margin=dict(l=65, r=25, t=95, b=60))
    return fig


def abbildung_kombinationen(kombi, cfg, stil=None):
    """Überschneidungsfreie Maßnahmenkombinationen (Anteil der Ausgangs-NGF), Farbe nach Anzahl der Maßnahmen."""
    t = kombi.sort_values(['Anzahl_Massnahmen', 'Flaeche_m2'], ascending=[False, True])
    stufen = {0: '#cdd2d6', 1: '#8cc5c4', 2: '#159a98', 3: '#0d5e5d', 4: '#283f50'} if stil is not None else {i: GRAU for i in range(5)}
    fig = go.Figure()
    for n, g in t.groupby('Anzahl_Massnahmen', sort=False):
        fig.add_trace(go.Bar(y=g.Kombination, x=g.Anteil_Ausgangs_NGF_pct, orientation='h', name=f'{n} Maßnahme(n)', marker_color=stufen.get(int(n), GRAU),
                             hovertemplate='%{y}: %{x:.1f} % der Ausgangs-NGF<extra></extra>'))
    _layout(fig, 'Maßnahmenkombinationen im Bestand (jede Fläche genau einmal)', stil, cfg, 520)
    fig.update_layout(xaxis_title='% der Ausgangs-NGF im Zeitraum', yaxis=dict(categoryorder='array', categoryarray=list(t.Kombination), title=''),
                      margin=dict(l=330, r=25, t=85, b=120), legend=dict(orientation='h', y=-.18, x=0))
    return fig


def abbildung_wechselmatrix(matrix, cfg, stil=None):
    """Versorgungswechsel Herkunftsgruppe × Zielgruppe als Heatmap in Mio. m² NGF."""
    m = matrix / 1e6
    m = m.loc[m.sum(axis=1) > 0, m.sum(axis=0) > 0]
    text = [[('' if v == 0 else zahl(v)) for v in row] for row in m.to_numpy()]
    fig = go.Figure(go.Heatmap(z=m.to_numpy(), x=list(m.columns), y=list(m.index), text=text, texttemplate='%{text}',
                               colorscale=[[0, '#f3f7f6'], [1, '#159a98']], colorbar=dict(title='Mio. m²'),
                               hovertemplate='%{y} → %{x}: %{z:,.2f} Mio. m²<extra></extra>'))
    _layout(fig, 'Versorgungswechsel im Bestand (Herkunft → Ziel)', stil, cfg, 460)
    fig.update_layout(xaxis_title='Ziel', yaxis=dict(title='Herkunft', autorange='reversed'), margin=dict(l=150, r=25, t=85, b=60))
    return fig


def neubau_abriss_anteile(neubau, abriss, cfg):
    """100-%-Anteile je Art (Neubau/Abriss) und Merkmal (Qualität, Versorgungsgruppe, PV) aus extern_merkmale()."""
    zeilen = []
    for t in [neubau, abriss]:
        if t is None or not len(t):
            continue
        gesamt = float(t.loc[t.Merkmal.eq('Gesamt'), 'Flaeche_m2'].sum())
        for merkmal in ['Qualität', 'Versorgungsgruppe', 'PV']:
            x = t[t.Merkmal.eq(merkmal) & (t.Flaeche_m2 > 0)]
            for _, r in x.iterrows():
                zeilen.append((r.Art, merkmal, r.Kategorie, 100 * r.Flaeche_m2 / gesamt if gesamt else np.nan))
            if merkmal == 'PV':
                zeilen.append((t.Art.iloc[0], merkmal, 'ohne PV (PV0)', 100 - x.Flaeche_m2.sum() / gesamt * 100 if gesamt else np.nan))
    return pd.DataFrame(zeilen, columns=['Art', 'Merkmal', 'Kategorie', 'Anteil_pct'])


def abbildung_neubau_abriss(neubau, abriss, cfg, stil=None):
    """Zusammensetzung von Neubau und Abriss je Merkmal als 100-%-Balken."""
    t = neubau_abriss_anteile(neubau, abriss, cfg)
    t['Zeile'] = t.Merkmal + ' · ' + t.Art
    def c(r):
        if r.Merkmal == 'Qualität':
            return farbe('quality', r.Kategorie, cfg, stil)
        if r.Merkmal == 'Versorgungsgruppe':
            return farbe('energy', r.Kategorie, cfg, stil)
        return farbe('pv', 'PV70', cfg, stil) if r.Kategorie.startswith('mit') else farbe('pv', 'PV0', cfg, stil)
    fig = go.Figure()
    for _, r in t.iterrows():
        fig.add_trace(go.Bar(y=[r.Zeile], x=[r.Anteil_pct], orientation='h', name=r.Kategorie, marker=dict(color=c(r), line=dict(width=.4, color='white')),
                             text=[r.Kategorie if r.Anteil_pct >= 8 else ''], textposition='inside', insidetextanchor='middle',
                             hovertemplate=f'{r.Zeile}<br>{r.Kategorie}: ' + '%{x:.1f} %<extra></extra>', showlegend=False))
    folge = [f'{m} · {a}' for m in ['Qualität', 'Versorgungsgruppe', 'PV'] for a in ['Neubau', 'Abriss'] if f'{m} · {a}' in set(t.Zeile)]
    _layout(fig, 'Zusammensetzung von Neubau und Abriss', stil, cfg, 420)
    fig.update_layout(barmode='stack', xaxis=dict(title='% der Neubau- bzw. Abrissfläche', range=[0, 100]),
                      yaxis=dict(categoryorder='array', categoryarray=folge[::-1], title=''), margin=dict(l=190, r=25, t=85, b=60))
    return fig


def tabelle_raten(raten):
    """Kompakte Ratentabelle: Hauptzeilen, eingerückte Aufschlüsselung, Mio. m², % und %/a (Nenner T_A und mittlerer Bestand T_M);
    Nullzeilen der Aufschlüsselung entfallen."""
    t = raten[~(raten.Ebene.isin(['davon', 'Rückwärts']) & raten.Flaeche_m2.fillna(0).eq(0))].copy()
    t['Maßnahme'] = np.where(t.Ebene.isin(['davon']), '    ' + t.Massnahme, t.Massnahme)
    out = pd.DataFrame({'Bereich': t.Bereich, 'Ebene': t.Ebene, 'Maßnahme': t['Maßnahme'], 'Fläche (Mio. m²)': t.Flaeche_m2 / 1e6,
                        'Anteil T_A (%)': t.Anteil_Ausgangs_NGF_pct, 'Rate T_A (%/a)': t.Rate_pct_pro_Jahr}).reset_index(drop=True)
    if 'Rate_mittlerer_Bestand_pct_pro_Jahr' in t:
        out['Rate T_M (%/a)'] = t.Rate_mittlerer_Bestand_pct_pro_Jahr.to_numpy()
    try:
        sty = out.style.format({c: '{:,.2f}' for c in out.columns if c not in ('Bereich', 'Ebene', 'Maßnahme')}, na_rep='–', decimal=',', thousands=' ')
        sty = sty.hide(axis='index').set_properties(subset=['Maßnahme'], **{'white-space': 'pre', 'text-align': 'left'})
        sty = sty.apply(lambda r: ['font-weight: bold' if r['Ebene'] in ('Rate', 'Summe') else '' for _ in r], axis=1)
        return sty
    except ImportError:   # ohne jinja2: unformatierte Tabelle
        return out


# ---------------------------------------------------------------------------
# Export (nur auf ausdrücklichen Aufruf)
# ---------------------------------------------------------------------------
def abbildungen(result, d, cfg, stil=None, matrix=None, kombi=None, fossil=None, raten=None, neubau=None, abriss=None):
    """Alle Abbildungen als Dict Dateiname → Figure (ohne Schreiben)."""
    figs = {}
    for a in cfg['ansichten']:
        name = 'Sankey_' + a['name'].replace(' × ', '_x_').replace(' ', '_').replace('ä', 'ae').replace('ö', 'oe').replace('ü', 'ue')
        figs[name] = sankey(result, a, cfg, stil)
        if len(a['merkmale']) > 1:
            figs[name + '_nur_Aenderungen'] = sankey(result, a, cfg, stil, nur_aenderungen=True)
    if raten is not None:
        figs['Massnahmenraten'] = abbildung_raten(raten, d, cfg, stil)
        if fossil is not None:
            figs['Fossilbilanz'] = abbildung_fossilbilanz(raten, fossil, d, cfg, stil)
    if kombi is not None:
        figs['Massnahmenkombinationen'] = abbildung_kombinationen(kombi, cfg, stil)
    if matrix is not None:
        figs['Versorgungswechsel_Matrix'] = abbildung_wechselmatrix(matrix, cfg, stil)
    if neubau is not None or abriss is not None:
        figs['Neubau_Abriss'] = abbildung_neubau_abriss(neubau, abriss, cfg, stil)
    return figs


def exportiere_abbildungen(figs, projekt, rek_id, stil=None, ersetzen=False, svg=True):
    """Schreibt HTML (Styleguide save_figure) und, falls kaleido verfügbar, SVG nach results/abbildungen/flaechenstroeme/<rek_id>/.

    Getrennt vom geprüften Flussergebnis (dessen Ordner wird beim Ersetzen neu geschrieben). Vorhandener Ordner nur mit ersetzen=True."""
    ziel = Path(projekt['root']) / 'results' / 'abbildungen' / 'flaechenstroeme' / rek_id
    if ziel.exists() and any(ziel.iterdir()) and not ersetzen:
        raise FileExistsError(f'{ziel.name} enthält bereits Abbildungen; ERSETZEN=True setzen, um sie zu überschreiben.')
    ziel.mkdir(parents=True, exist_ok=True)
    zeilen = []
    for name, fig in figs.items():
        html = ziel / f'{name}.html'
        if stil is not None:
            stil.save_figure(fig, html)
        else:
            fig.write_html(html, include_plotlyjs='directory', full_html=True)
        status_svg = 'nicht angefordert'
        if svg:
            try:
                fig.write_image(ziel / f'{name}.svg', width=1200, height=fig.layout.height or 700)
                status_svg = 'geschrieben'
            except Exception as e:   # kaleido fehlt oder kann nicht starten
                status_svg = 'nicht geschrieben: ' + type(e).__name__
        zeilen.append({'Abbildung': name, 'HTML': html.name, 'SVG': status_svg})
    return pd.DataFrame(zeilen), ziel
